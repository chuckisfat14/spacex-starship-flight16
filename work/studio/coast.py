"""Build the nearshore landscape from classified land-cover and water geometry.
All distances in metres. Source data remain in work/, separate from deliverables.
"""
from pathlib import Path
import sys,json,struct,math
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'deps'))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import shore
from place import lib
x0,y0=-11000,-7000
x1,y1=4000,5000
shore.x0=x0;shore.x1=x1;shore.y0=y0;shore.y1=y1
folder=lib/'Coast'
folder.mkdir(exist_ok=True)
rng=np.random.default_rng(604321)
land=np.load(p/'classes.npy')
census=np.array(shore.drawMask(10,False))
# Avoid replacing newer urban ground with legacy building classifications.
yy,xx=np.indices(land.shape,dtype='f')
xx=xx*10+x0+5;yy=y1-yy*10-5
water=(land==80)
mainSea=((census==240)|(xx>1150))&(xx>300)
inland=(census==100)&water
dry=ndi.distance_transform_edt(~water).astype('f')
wet=ndi.distance_transform_edt(water).astype('f')
gulf=ndi.gaussian_filter(mainSea.astype('f'),4)
fresh=ndi.gaussian_filter(inland.astype('f'),5)
def sm(x):return np.clip(x,0,1)
def seed(h,w):return rng.standard_normal((h,w),dtype='f')
def zoom(a,h,w):
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
coastness=ndi.gaussian_filter((land==60).astype('f'),3)
hills=(zoom(seed(123,157),1200,1500)*.57+zoom(seed(286,354),1200,1500)*.23+1.25)
veg=ndi.gaussian_filter((land==10).astype('f'),1.7)
dist=sm((np.hypot(xx,yy)-205)*.013)*sm((np.hypot(xx-247,yy+708)-156)*.03)*sm((np.hypot(xx-480,yy+1553)-205)*.025)
dist*=sm((-xx-9700)/100)+sm((xx+8800)/150)
slope=sm((xx-320)/200)+sm((yy-645)/178)+sm((-yy-2100)/250)
dune=sm(slope)*dist*(sm((xx-270)/170)*coastness*3.35+2.3*veg+.4)
elev=sm(dry/3)*dune*hills-1.1*sm(wet/3)
elev=ndi.gaussian_filter(elev,1.04).astype('f')
elev*=sm(np.abs(yy+1000)/1300)*.5+.5
# Keep cartographic land uses and roads on common level. Visible land coincides with proxy top.
facility=(np.maximum(0,np.maximum((xx-505),-9870-xx))+np.maximum(0,np.maximum(yy-367,-5550-yy)))
elev*=sm((facility-6)/78)
# Preserve the mapped SH 4 pavement, along with the roadside buildings,
# where raised terrain cells would otherwise overlap the east and west ends.
beach=np.maximum.reduce([xx-760,-yy-185,yy-230])
highway=np.maximum.reduce([xx+9680,-yy-4000,yy+3400])
westgate=np.maximum.reduce([xx+8580,-yy-5680,yy+5340])
elev*=sm((np.minimum(np.minimum(beach,highway),westgate)-132)/82)
elev-=13.046
palette={10:[72,76,45],20:[99,98,57],30:[138,129,76],40:[143,132,80],50:[174,158,128],60:[192,174,137],80:[58,101,99],90:[121,115,76],95:[72,88,60]}
bands=np.zeros((*land.shape,3),'f')
for key,val in palette.items():bands[land==key]=val
bands=ndi.gaussian_filter(bands,(.72,.72,0))
border=ndi.gaussian_filter((dry-wet)*10,1.2)
def shader(n=4096):
    grid=seed(148,157)
    tex=np.zeros((n,n,3),np.uint8)
    # Colour a geographic classification field with multi-scale erosion features and wave bands.
    def field(o):return seed(o,o)
    ns=[field(a) for a in (19,61,198,583,1301,2518)]
    def sample(a,u,v):
        return ndi.map_coordinates(a,(v*(a.shape[0]-1),u*(a.shape[1]-1)),order=1,mode='nearest',prefilter=False)
    for i in range(0,n,192):
        b=min(i+192,n)
        v,u=np.indices((b-i,n),dtype='f')
        u=(u+.5)/n;v=(v+i+.5)/n
        x=u*15000+x0;y=y1-v*12000
        q=[sample(a,u,v) for a in ns]
        a0=q[1]*9+q[2]*5+q[3]*3+q[4]*1.6+q[5]*1.4
        a1=q[0]*7+q[2]*4-q[3]*2+q[5]
        tx=u+a0/15000;ty=v+a1/12000
        base=np.stack([sample(bands[:,:,j],tx,ty) for j in range(3)],-1)
        d=sample(border,tx,ty)
        w=sample(gulf,tx,ty)
        sh=sample(fresh,tx,ty)
        roll=(q[0]*4.7+q[1]*5.8+q[2]*5.6+q[3]*6.8+q[4]*7.2+q[5]*9.2+seed(*u.shape)*4)
        rolling=roll[...,None]
        grass=sm((base[:,:,0]-85)/28)*sm((174-base[:,:,0])/31)
        base+=rolling*np.array([1.,.94,.81],'f')+grass[...,None]*np.clip(rolling*.4,-5,13)
        base-=sm(q[4]+q[3]-.7)[...,None]*np.array([22,21,14],'f')*grass[...,None]
        # Off-white swash line, sandy bottom, dark offshore water and quieter lagoon water.
        mix=lambda a,b,f:a+(np.array(b,dtype='f')-a)*f[...,None]
        wsurf=sm((x-240)/318)
        shallow=(1-sm((-d)/265))**2
        rip=sample(ns[4],v,u*4%1)+q[5]
        sea=mix(np.array([55,99,99],'f'),[32,81,113],sm(w*1.3+.1*wsurf))
        sea+=shallow[...,None]*np.array([34,55,38],'f')+rolling*.123+rip[...,None]*2.6
        sea+=(1-sm(sh))[...,None]*q[3][...,None]*1.47
        foam=sm((np.sin((d+q[2]*3+q[4]*1.47)*.39)-.31)*1.92)*wsurf*sm((110+d)/121)**1.5
        sea=mix(sea,[217,222,213],foam*.75)
        base=mix(base,[208,192,162],wsurf*sm((66-abs(d))/36)*.88)
        base=mix(base,sea,sm((3-d)/7))
        base=mix(base,[236,229,208],wsurf*sm(1-abs(d+2)*.146)*.85)
        tex[i:b]=np.clip(base,0,255)
    Image.fromarray(tex).save(folder/'Boca.png',compress_level=3)
    print('Boca surface',tex.shape)
def make(out,lod):
    folder2=lib/out
    folder2.mkdir(exist_ok=True)
    rows=[]
    for i in range(30):
        for j in range(24):
            x=x0+500*i
            y=y1-500*j
            near=abs(x+1400)<3000 and abs(y+500)<3300
            if lod and not (-5500<=x<3500 and -4000<y<=3500 or -11000<=x<-4500 and -6000<y<=500):continue
            n=16 if near else 6
            if lod:n=8 if near else 4
            t,u=np.indices((n+1,n+1),dtype='f')
            X=x+500*u/n;Y=y-500*t/n
            z=ndi.map_coordinates(elev,((5000-Y)/10-.5,(X+11000)/10-.5),order=1,mode='nearest')
            if z.max()-z.min()<.01:z[n//2,n//2]+=.02
            positions=np.stack([X,z,-Y],-1)*3.5
            lo=positions.min((0,1));hi=positions.max((0,1))
            c=(hi+lo)/2
            f=np.gradient(z,500/n)
            normal=np.stack((-f[1],np.ones_like(z),-f[0]),-1)
            normal/=np.linalg.norm(normal,axis=2,keepdims=True)
            uv=np.stack(((X-x0)/15000,(y1-Y)/12000),-1)
            a=np.concatenate((positions-c,normal,uv),axis=-1).astype('<f4').reshape(-1,8)
            arr=np.ones((len(a),40),'u1')*255
            arr[:,:32]=a.view('u1')
            arr[:,32:36]=[127,0,0,127]
            h=np.arange(len(a)).reshape(n+1,n+1)[:-1,:-1].ravel()
            faces=np.stack((h,h+n+1,h+1,h+n+1,h+n+2,h+1),1).reshape(-1,3).astype('<u4')
            name=f'Land_{i:02d}_{j:02d}'
            (folder2/(name+'.mesh')).write_bytes(b'version 2.00\n'+struct.pack('<HBBII',12,40,12,len(a),len(faces))+arr.tobytes()+faces.tobytes())
            rows.append(dict(name=name,mat='Boca',ctr=c.tolist(),pivot=c.tolist(),size=(hi-lo).tolist(),tri=len(faces)))
    (p/(out+'.json')).write_text(json.dumps(rows))
    print(out,len(rows),sum(o['tri'] for o in rows))
if __name__=='__main__':
    shader()
    make('Coast',False);make('Banks',True)

