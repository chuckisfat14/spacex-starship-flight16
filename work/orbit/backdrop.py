"""High-altitude coast transfer around Starbase. Local 96 km NASA map sample."""
from terrain import *
from collect import fetch
import concurrent.futures as cf
for key,src,z in [('Laguna','BM',7),('Gulf','VIIRS',8)]:
    sources[key]=sources[src][:2]+(z,)
n=512
width=96.
y,x=(np.indices((n,n))+.5-n*.5)/n
lat=np.degrees(lat0)-y*width/111.195
lon=np.degrees(lon0)+x*width/(111.195*cos(lat0))
def collect():
    todo=[]
    for key in ('Laguna','Gulf'):
        step=288/(2**sources[key][2])
        tiles={(i,j) for i in range(math.floor((90-lat.max())/step),1+math.floor((90-lat.min())/step))
                     for j in range(math.floor((lon.min()+180)/step),1+math.floor((lon.max()+180)/step))}
        todo.extend((key,ij) for ij in sorted(tiles))
    for key,ij in todo:print(url(key,ij),flush=True)
    with cf.ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(fetch,todo))
    assert all(path(key,k).exists() for key,k in todo)
def make():
    (HERE/'QA').mkdir(exist_ok=True)
    relief=raster(lat,lon,'Laguna')
    reflect=raster(lat,lon,'Gulf')
    ocean=ramp(blur(relief[...,2]-relief[...,0],.9),.001,.065)
    clouds=ramp(np.min(reflect,axis=2),.35,.88)
    # Suppress sensor haze over the ocean. Mix coast relief into the reflectance
    # pass, then add an elevation-dependent diffuse tint toward the periphery.
    land=col([25,59,62])+col([212,222,212])*reflect+col([67,65,73])*relief
    sea=col([8,54,101])+col([85,192,241])*reflect
    rgb=mix(land,sea,ocean)
    rgb=mix(rgb,col([236,243,247]),clouds)
    rgb=rgb+(rgb-blur(rgb,1.4))*.78
    r=np.hypot(x,y)
    mist=.18+.16*ramp(r,.03,.4)
    rgb=mix(rgb,col([160,190,212]),mist)
    alpha=1-ramp(r,.19,.34)
    field=np.uint8(np.clip(np.rint(np.concatenate([rgb,up(alpha)*255],axis=2)),0,255))
    Image.fromarray(field).save(HERE/'QA'/'Boca.png')
    file=cache/'Boca.zst'
    file.write_bytes(zstd.ZstdCompressor(level=12).compress(field.tobytes()))
    print(file.name,file.stat().st_size)
if __name__=='__main__':
    if '--collect' in sys.argv:collect()
    make()
