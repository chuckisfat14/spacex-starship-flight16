import sys
from pathlib import Path
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w.parents[1]/'studio'))
from place import *
from scipy.spatial import cKDTree
def angle(a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def check(k,orig):
    pose=rows('Tpose')
    art=rows(k)
    def verts(row,kind,center,mat=I,size=None):
        data=(lib/kind/(row['name']+'.mesh')).read_bytes()
        nv,nf=struct.unpack_from('<II',data,17)
        a=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))
        points=a[:,:3]
        if size is not None:points=points*(np.array(size)/np.array(row['size']))
        return points@mat.T+center
    q=np.concatenate([verts(n,k,n['ctr'],angle(n['yaw'])) for n in art if not n['zone'].startswith('Shard')])
    tree=cKDTree(q)
    result={}
    for r in rows(orig):
        n=r['name']
        if n.split('_')[2] in ('Head','SQD'):v=verts(r,orig,r['ctr'])
        else:
            c,rot,d=pose[n]
            v=verts(r,orig,c,np.reshape(rot,(3,3)),d)
        diff,id=tree.query(v)
        stats=(len(v),float(np.median(diff)),float(np.percentile(diff,99)),float(diff.max()),int(np.count_nonzero(diff>.04)))
        result[n]=stats
        if stats[-1]>0:print(n,'mismatch',stats,'at',v[diff.argmax()],'nearest',q[id[diff.argmax()]])
    print('TOTAL',k,sum(j[-1] for j in result.values()),'of',sum(j[0] for j in result.values()))
    return result
if __name__=='__main__':
    report={k:check(k,orig) for k,orig in [('DF','T0'),('EF','T1')]}
    (w/'mesh_check.json').write_text(json.dumps(report,indent=1))
