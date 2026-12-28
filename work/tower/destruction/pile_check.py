from snapshots import *
import sys
sys.path.insert(0,str(s.parent/'deps'))
from scipy.spatial import cKDTree
def examine():
    meta={r['name']:r for r in json.loads(read(s/'DF.json')) if not r['zone'].startswith('Shard')}
    def verts(n):
        data=(s/'Flight16_Stack'/'DF'/(n+'.mesh')).read_bytes()
        nv,nf=struct.unpack_from('<II',data,17)
        pts=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))[:,:3]
        a=np.frombuffer(data,dtype='<u4',offset=25+40*nv).reshape((-1,3))
        tri=pts[a]
        edges=np.hstack((a[:,[0,1]],a[:,[1,2]],a[:,[2,0]])).reshape((-1,2))
        ed=pts[np.unique(np.sort(edges,axis=1),axis=0)]
        segs=np.ceil(np.linalg.norm(ed[:,1]-ed[:,0],axis=1)/.82).astype('i')
        rows=[pts,tri.mean(1)]
        for count in np.unique(segs):
            if count<=1:continue
            p=ed[segs==count]
            u=(np.arange(1,count,dtype='f')/count)[None,:,None]
            rows.append((p[:,0,None,:]*(1-u)+p[:,1,None,:]*u).reshape((-1,3)))
        return np.unique(np.round(np.vstack(rows),3),axis=0)
    library={n:verts(n) for n in meta}
    gaps=json.loads(read(w/'support_test.json'))
    shots=json.loads(read(w/'shots.json'))
    output={}
    for tag in ['4_7','5_7']:
        geom={}
        for row in shots[tag]['parts']:
            n=row[0]
            if n not in meta:continue
            p=np.array(row[1:4]);r=np.array(row[4:13]).reshape((3,3));pts=library[n]@r+p
            lo=pts.min(0);hi=pts.max(0)
            geom[n]=(lo,hi,cKDTree(pts),pts)
        result={}
        for n,(lo,hi,tree,pts) in geom.items():
            if n=='T2F_Foot':continue
            d=gaps[tag][n]
            if d<.6:result[n]=d;continue
            near=[]
            for other,(a,b,tr,cloud) in geom.items():
                if other==n:continue
                bound=np.linalg.norm(np.maximum(np.maximum(lo-b,a-hi),0))
                if bound<d:near.append((bound,other))
            for bound,other in sorted(near):
                if bound>=d or d<.6:break
                a,b,tr,q=geom[other]
                if len(q)<len(pts):dist=tree.query(q,distance_upper_bound=d)[0].min()
                else:dist=tr.query(pts,distance_upper_bound=d)[0].min()
                d=min(d,float(dist))
            result[n]=d
        output[tag]=result
        print(tag,'max',round(max(result.values()),2),'unconnected above one stud',[(n,round(x,2)) for n,x in result.items() if x>1.])
    (w/'pile_test.json').write_text(json.dumps(output,indent=2))
if __name__=='__main__': examine()
