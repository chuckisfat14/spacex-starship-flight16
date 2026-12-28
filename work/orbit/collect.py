"""Collect only the geographic strip visible in the camera, with bounded public requests."""
from geo import *
import concurrent.futures as cf,urllib.request as web,time,threading,http.client,ssl
from PIL import Image
from io import BytesIO
local=threading.local()
def fetch(pair):
    src,key=pair
    loc=path(src,key)
    if loc.exists():return
    loc.parent.mkdir(exist_ok=True,parents=True)
    link=url(src,key)
    msg=''
    for t in range(4):
        try:
            req=web.Request(link,headers={'User-Agent':'Starbase-Flight-16-Local-3D-Orbit/1.0'})
            with web.urlopen(req,timeout=22) as r:
                data=r.read()
                assert r.status==200
            im=Image.open(BytesIO(data))
            assert im.size==(512,512)
            im.verify()
            loc.write_bytes(data)
            return
        except Exception as exc:
            msg=f'{type(exc).__name__} {exc}'
            time.sleep(.7+2*t)
    print('Missing',link,msg,flush=True)
def main():
    todo=[]
    for src in sources:
        keys=set()
        for i in range(N): keys.update(tiles(i,src))
        gone=[(src,k) for k in sorted(keys) if not path(src,k).exists()]
        print(src,len(keys),len(gone),'to collect',flush=True)
        todo.extend(gone)
    with cf.ThreadPoolExecutor(max_workers=3) as pool:
        for i,ok in enumerate(pool.map(fetch,todo)):
            if i%50==0:print(i+1,'of',len(todo),flush=True)
    print('Bytes',sum(f.stat().st_size for f in (HERE/'wmts').rglob('*') if f.is_file()))
if __name__=='__main__':main()
