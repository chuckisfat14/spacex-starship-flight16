"""Turn public WMTS reflectance data into an along-track game texture and cloud field.
Geo-reproject the band covering visible rays at up to 957 km. Vertical coordinates
are concentrated near nadir to preserve cloud detail where apparent motion is largest.
"""
from geo import *
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
import zstandard as zstd
import struct
from functools import lru_cache
cache=HERE/'wide'
cache.mkdir(exist_ok=True)
@lru_cache(64)
def load(file):
    with Image.open(file) as im:
        return np.asarray(im.convert('RGB') if file.suffix=='.jpeg' else im.convert('L'))
def raster(lat,lon,kind):
    step=288/2**sources[kind][2]
    period=int(360/step)
    center=lon[lat.shape[0]//2,lat.shape[1]//2]
    sx=(center+180+(lon-center+180)%360-180)*(512/step)-.5
    sy=(90-lat)*(512/step)-.5
    x0,x1=math.floor(sx.min()/512),math.ceil((sx.max()+1)/512)
    y0,y1=math.floor(sy.min()/512),math.ceil((sy.max()+1)/512)
    x=sx-x0*512
    y=sy-y0*512
    channels=3 if kind!='Night' else 1
    grid=np.zeros(((y1-y0)*512,(x1-x0)*512,channels),dtype='u1')
    for i in range(y0,y1):
        for j in range(x0,x1):
            file=path(kind,(i,j%period))
            if not file.exists():
                if kind!='Night':
                    assert not np.any((sy>i*512-1)&(sy<(i+1)*512)&(sx>j*512-1)&(sx<(j+1)*512)),file
                continue
            xx,yy=(j-x0)*512,(i-y0)*512
            grid[yy:yy+512,xx:xx+512]=load(file).reshape((512,512,channels))
    out=[]
    for k in range(channels):
        out.append(map_coordinates(grid[...,k],[y,x],order=1,output=np.float32,mode='nearest')/255.)
    return np.stack(out,axis=2) if channels==3 else out[0]
def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def col(c):return np.asarray(c,dtype=np.float32)
def mix(a,b,t):
    return a+(b-a)*t[...,None]
def up(x):return x[...,None]
def blur(x,q):
    return gaussian_filter(x,q if x.ndim==2 else (q,q,0),mode='nearest')
def swath(i,alpha,sy,sx):
    # NOAA-20's North Pacific swaths meet at 46.25 N, 151.86 W. Two
    # observations of the same front are offset by about 19 samples in the
    # along-row image. Register their edges locally before blending them.
    if i!=14:return alpha
    rect=np.s_[63:148,466:665]
    y,x=sy[rect],sx[rect]
    dx=x-563.5-.124*(y-108)
    weight=ramp(y,72,101)*ramp(y,138,111)*ramp(np.abs(dx),89,0)
    offset=9.4*weight
    a=map_coordinates(alpha,[y+offset,x-np.clip(dx+3,0,11)],order=1)
    b=map_coordinates(alpha,[y-offset,x+np.clip(3-dx,0,11)],order=1)
    # Keep the surrounding cloud texture intact and treat the closest
    # pixels as samples of each respective overlapping pass.
    blend=ramp(dx,-8,8)
    corrected=a+(b-a)*blend
    alpha[rect]=np.where(weight>0,corrected,alpha[rect])
    return alpha
def tile(i):
    lat,lon,sun=domain(i)
    s,b=curves(i)
    h,w=lat.shape
    sy,sx=np.indices((h,w),dtype='f4')
    bm=raster(lat,lon,'BM')
    obs=raster(lat,lon,'VIIRS')
    lum=raster(lat,lon,'Night')
    sun=sun.astype('f4')
    # Map shallow/coastal water, relief and land cover to a daylight albedo.
    ocean=ramp(bm[...,2]-bm[...,0],.01,.083)*ramp(bm[...,0],.26,.04)
    water=col([10,54,105])+bm*col([70,169,113])
    water[:,:,2]+=9
    land=(bm**.90)*col([208,208,198])+col([22,40,58])
    surface=mix(land,water,ocean)
    # The afternoon pass gives the actual cloud systems for 21 Dec over each region.
    # It is a daily mosaic. Use the albedo map below to suppress across-swath seams.
    min_obs=np.min(obs,axis=2)
    min_land=np.min(bm,axis=2)
    thresh=.125+.71*min_land
    thresh-=.022*ramp(obs[...,2]-obs[...,0],-.08,.07)
    alpha=np.clip((min_obs-thresh)/np.maximum(.29,.93-thresh),0,1)
    alpha*=ramp(obs[...,2]-obs[...,0],-.25,-.06)
    alpha=np.clip(alpha*1.04,0,1)**.87
    alpha*=ramp(obs[...,0]+obs[...,1]+obs[...,2],.18,.51)
    alpha=swath(i,alpha,sy,sx)
    # Persistent sensor glint over water is softened to keep the sun in our own frame.
    alpha=np.clip(alpha-ramp(blur(alpha,11),.045,.34)*ocean*.037,0,1)
    cloudshapes=alpha-blur(alpha,1.18)
    dense=ramp(alpha,.32,.86)
    cloudRGB=col([191,209,229])+up(alpha)*col([64,47,29])+up(cloudshapes)*46
    # Cloud base projected along the Sun normal, around 4 km above the sphere.
    east=solar[0]*np.cos(s)-solar[1]*np.sin(s)
    north=-np.sin(b)[:,None]*(solar[0]*np.sin(s)+solar[1]*np.cos(s))-np.cos(b)[:,None]*solar[2]
    ds=6371*float(s[1]-s[0])
    dt=6371*(np.gradient(b))
    sh=(2.95+2.9*dense)/np.maximum(.25,sun)
    oy=np.clip(north/dt[:,None]*sh,-13,13).astype('f4')
    ox=np.clip(east[None,:]/ds*sh,-13,13).astype('f4')
    shadow=map_coordinates(blur(alpha,1.5),[sy+oy,sx+ox],order=1,mode='nearest')
    surface*=up(1-shadow*.44)
    twilight=np.exp(-(sun/.078)**2)
    day=ramp(sun,-.083,.135)
    dayStrength=.43+.57*ramp(sun,-.03,.43)**.52
    dayLight=up(dayStrength)*col([1.07,1.025,.99])+up(twilight)*col([.27,-.08,-.185])
    skylight=mix(col([8.4,12,24.5]),col([10.6,24.7,48.7]),ramp(sun,-.44,.16))
    daylightCloud=cloudRGB*dayLight+up(twilight)*col([47,14,2])
    daylightGround=surface*dayLight+up(twilight)*col([20,10,17])
    # Twilight extends higher and farther east at the cloud tops.
    cloudlit=ramp(sun,-.128,.105)
    nightside=skylight+bm*col([21,21,16])+up(1-ocean)*col([4,2,1])
    light_raw=np.clip(lum*1.34+blur(lum,1.6)*1.4,0,1)**.63
    warm=up(light_raw)*col([255,184,91])+up(light_raw**3)*col([38,45,80])
    warm+=up(blur(light_raw,4.2))*col([116,65,22])
    warm*=up((1-.35*alpha)*(1-ramp(sun,-.09,.06)))
    nightside+=warm
    base=mix(nightside,daylightGround,day)
    nightcloud=skylight*1.4+col([15,19,24])+up(alpha)*col([8,15,28])+warm*.61
    clouds=mix(nightcloud,daylightCloud,cloudlit)
    # Retain thin and low clouds in the surface composite. Put a fraction of the
    # upper cloud opacity on a second 3D shell so the shades separate in motion.
    veil=alpha*.34*dense
    low=np.clip((alpha-veil)/(1-veil),0,1)
    ground=mix(base,clouds,low)
    high=np.concatenate((clouds,up(veil*255)),axis=2)
    # Crop to our UV gutters, generate the alpha shell at half linear resolution.
    def cut(x):return np.uint8(np.clip(np.rint(x[edge:-edge,edge:-edge]),0,255))
    final=cut(ground)
    high=cut(high)
    cloud=high.reshape(n//2,2,n//2,2,4).mean(axis=(1,3)).astype('u1')
    cloud[cloud[...,3]<5]=np.array([157,184,222,0],dtype='u1')
    np.savez(cache/(f'R{i:02d}.npz'),low=final,high=cloud)
    print(i,'Water',round(float(np.mean(ocean)),2),'Cloud',round(float(np.mean(alpha)),2),'Dark',round(float(np.mean(day<.5)),2),'Missing',round(float(np.mean(np.sum(obs,axis=2)<.03)),5),flush=True)
def quantize(i,kind,save=True):
    a=np.load(cache/(f'R{i:02d}.npz'))[kind]
    q=a.reshape(-1,a.shape[-1]).astype(np.float32)
    if kind=='high':
        # Enforce an exact zero-alpha entry for genuinely clear pixels.
        weight=col([.4,.4,.4,1.6])
        subset=q[q[:,3]>0]
    else:
        weight=col([1,1.12,1])
        subset=q
    rng=np.random.default_rng(i+16)
    samples=subset[rng.choice(len(subset),size=min(64000,len(subset)),replace=False)]
    # Preserve compact light sources and shoreline colors among dark ocean pixels.
    bright=subset[(subset[:,0]-subset[:,2]>18)|(subset[:,1]-subset[:,2]>8)]
    if len(bright): samples=np.concatenate((samples,bright[rng.choice(len(bright),size=min(7600,len(bright)),replace=False)]))
    m=255 if kind=='high' else 256
    X=np.unique(samples.astype('u1'),axis=0).astype('f4')*weight
    from scipy.spatial import cKDTree
    if len(X)>m:
        init=X[rng.choice(len(X),size=m,replace=False)]
        data=samples*weight
        for j in range(13):
            distance,ids=cKDTree(init).query(data,workers=1)
            counts=np.bincount(ids,minlength=m)
            errors=np.argsort(-distance)
            for c in range(init.shape[1]):
                total=np.bincount(ids,weights=data[:,c],minlength=m)
                init[:,c]=total/np.maximum(1,counts)
            if np.any(~(counts>0)):init[counts==0]=data[errors[:sum(counts==0)]]
        table=np.clip(np.rint(init/weight),0,255).astype('u1')
    else:
        table=np.clip(np.rint(X/weight),0,255).astype('u1')
    if kind=='high':
        table=np.vstack((np.array([[157,184,222,0]],dtype='u1'),table))
    table=np.vstack((table,np.tile(table[0],(256-len(table),1))))
    _,indexes=cKDTree(table*weight).query(q*weight,workers=2)
    if kind=='high': indexes[q[:,3]==0]=0
    mapped=table[indexes].reshape(a.shape)
    err=abs(mapped.astype('f4')-a)
    if kind=='low': table=np.concatenate((table,np.full((len(table),1),255,dtype='u1')),axis=1)
    raw=table.tobytes()+indexes.astype('u1').tobytes()
    data=zstd.ZstdCompressor(level=12).compress(raw)
    if save:
        f=cache/(('T' if kind=='low' else 'C')+f'{i:02d}.zst')
        f.write_bytes(data)
        print(f.name,len(data),f'mean error {err.mean():.2f} p99 {np.percentile(err,99):.1f}',flush=True)
    return mapped
def overview(compressed=False):
    w,h=322,262
    im=Image.new('RGB',(w*6,h*4))
    for i in range(N):
        if compressed:
            a,b=read(i,'T')[:,:,:3],read(i,'C')
        else:
            x=np.load(cache/(f'R{i:02d}.npz'))
            a,b=x['low'],x['high']
        b=np.repeat(np.repeat(b,2,axis=0),2,axis=1)
        a=np.uint8(a*(1-b[...,3:4]/255.)+b[...,:3]*(b[...,3:4]/255.))
        im.paste(Image.fromarray(a).resize((w-2,h-2)),((i%6)*w,(i//6)*h))
    im.save(HERE/('Packed.png' if compressed else 'Model.png'))
def read(i,kind):
    q=zstd.ZstdDecompressor().decompress((cache/(kind+f'{i:02d}.zst')).read_bytes())
    tbl=np.frombuffer(q[:1024],dtype='u1').reshape(256,4)
    ids=np.frombuffer(q[1024:],dtype='u1')
    sz=int(len(ids)**.5)
    return tbl[ids].reshape(sz,sz,4)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode!='overview':
        for i in (range(N) if len(sys.argv)<3 else map(int,sys.argv[2:])):
            if mode=='terrain':tile(i)
            elif mode=='pack':
                quantize(i,'low')
                quantize(i,'high')
    if len(sys.argv)<3:overview(mode=='pack')
