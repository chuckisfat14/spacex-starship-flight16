from place import *
from collections import Counter
def read_mesh(record,home):
    data=(lib/home/(record['name']+'.mesh')).read_bytes()
    nv,nf=struct.unpack_from('<II',data,17)
    a=np.ndarray((nv,8),'<f4',data,offset=25,strides=(40,4)).astype('f8')
    idx=np.frombuffer(data,'<u4',offset=25+40*nv).reshape(-1,3)
    uv=a[:,6:][idx].mean(axis=1)
    pos=(a[:,:3]+record['ctr'])/3.5
    return pos[idx],uv
def readcity(lod=0):
    results=defaultdict(list)
    for record in json.loads((p.parent/'starbase/checks/City'/f'L{lod}.json').read_text()):
        tris,uv=read_mesh(record,f'City/L{lod}')
        dist=record['name'].split('_')[1]
        slot=(uv[:,0]*8).astype(int)+(uv[:,1]*8).astype(int)*8
        mag=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
        valid=(mag[:,1]>.41)&(tris[:,:,1].mean(axis=1)<.16)&(np.abs(mag[:,1])>.55*np.linalg.norm(mag,axis=1))
        for q in np.unique(slot[valid]):
            results[dist,q].extend(tris[valid & (slot==q)])
    return {k:np.array(q) for k,q in results.items()}
def area(t):
    return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]*.5
if __name__=='__main__':
    data=readcity()
    for dist in ['PadTwo','Approach','Civic','Village','Dunes','Farm','Massey','Bays']:
        print(dist,sorted([(int(q),len(t),round(area(t).sum())) for (d,q),t in data.items() if d==dist and area(t).sum()>4500],key=lambda u:-u[-1])[:9])
    for q in [0,1,2,3,4,5,43,45,46,50,23]:
        if not any(q==k for (d,k) in data):continue
        t=np.concatenate([l for (d,k),l in data.items() if k==q])
        rows=Counter()
        for y,a in zip(t[:,:,1].mean(axis=1).round(3),area(t)):
            rows[float(y)]+=round(float(a))
        print(q,len(t),rows.most_common(7))

