"""Compact local support points for the final bank angles of resting rubble."""
import itertools,struct,math,numpy as np
from pathlib import Path
alphabet='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_'
def encode(data):
    return ''.join(alphabet[int(q)//64]+alphabet[int(q)%64] for q in np.rint(np.clip(data+.5,0,1).flatten()*4095))
def probes(k,r,lib):
    data=(lib/k/(r['name']+'.mesh')).read_bytes()
    nv,nf=struct.unpack_from('<II',data,17)
    m=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))[:,:3]
    a=m.astype(float)
    size=np.array(r['size'])
    assert np.max(np.abs(a/size))<.5005, (r['name'],np.max(np.abs(a/size)))
    thin=int(np.argmin(size))
    orient=[(p,q) for p,q in itertools.product([-.42,0,.42],repeat=2)]+[(p,q) for p,q in itertools.product([-.112,.112],repeat=2)]
    axes=np.array([s*np.roll([1,p,q],thin) for s in [-1,1] for p,q in orient])
    ids=np.arange(len(a)) if r['zone'].startswith('Shard') else np.unique(np.argmax(a@axes.T,axis=0))
    points=np.unique(np.round(a[ids]/size,5),axis=0)
    return encode(points)
def compile_support(native,portable,lib):
    src=['-- Encoded corners supporting each cell on the ground at its settling angle.','support={']
    for r,p in zip(native,portable):
        assert r['zone']==p['zone']
        a,b=probes('DF',r,lib),probes('EF',p,lib)
        src.append(r['zone']+'={"'+a+'"'+(',"'+b+'"' if b!=a else '')+'},')
    src.append('},')
    return src
