"""Lossless reordering for the existing Portable model records."""
import sys
from pathlib import Path
here=Path(__file__).absolute().parent
root=here.parents[1]
sys.path.insert(0,str(root/'work/studio'))
from packing import *
import xml.etree.ElementTree as ET
import re
def name(v):return v.findtext('Properties/string[@name="Name"]')
def kids(v):return {name(t):t for t in v.findall('Item')}
def record(v):
    val=v.findtext('Properties/string[@name="Value"]')
    if val is None:
        slices=kids(v)
        val=''.join(slices[str(i+1)].findtext('Properties/string[@name="Value"]') for i in range(len(slices)))
    return zstd.ZstdDecompressor().decompress(base64.b64decode(val))
def sections(raw):
    nv,nn,nt,nf=struct.unpack_from('<4H',raw)
    assert nv and nn and nt and nf and len(raw)==8+12*(nv+nn)+8*nt+18*nf
    pos=8
    arrays=[]
    for n,w in [(nv,3),(nn,3),(nt,2)]:
        arrays.append(np.frombuffer(raw,dtype='<u4',count=n*w,offset=pos).reshape(n,w))
        pos+=n*w*4
    return arrays,np.frombuffer(raw,dtype='<u2',offset=pos).reshape(-1,3)
def encode(raw):
    arrays,idx=sections(raw)
    out=[b'\x00\x00V3',raw[:8]]
    indices=[]
    for col,a in enumerate(arrays):
        seq=idx[:,col]
        found,first=np.unique(seq,return_index=True)
        order=found[np.argsort(first)]
        if len(order)!=len(a):
            order=np.r_[order,np.setdiff1d(np.arange(len(a)),order)]
        inv=np.empty(len(a),dtype='<u2')
        inv[order]=np.arange(len(a))
        values=a[order].copy()
        # Keep exact floats. Arrange bytes by attribute and significance.
        out.append(values.view('u1').T.tobytes())
        ids=inv[seq]
        diff=np.diff(ids,prepend=np.uint16(0)).astype('<u2')
        indices.append(diff.view('u1').reshape(-1,2).T.tobytes())
    return b''.join(out+indices)
def decode(data):
    assert data[:4]==b'\x00\x00V3'
    nv,nn,nt,nf=struct.unpack_from('<4H',data,4)
    k=12
    blocks=[]
    for n,width in ((nv,12),(nn,12),(nt,8)):
        blocks.append(np.frombuffer(data,dtype='u1',offset=k,count=n*width).reshape(width,n).T.tobytes())
        k+=n*width
    corners=[]
    for j in range(3):
        diffs=np.frombuffer(data,dtype='u1',offset=k,count=nf*6).reshape(2,-1).T.copy().view('<u2')
        corners.append(np.cumsum(diffs,dtype='<u2'))
        k+=nf*6
    assert k==len(data)
    return data[4:12]+b''.join(blocks)+np.stack(corners,axis=1).astype('<u2').tobytes()
def compare(raw,new):
    a,i=sections(raw);b,j=sections(decode(new))
    for col in range(3):
        assert np.array_equal(a[col][i[:,col]],b[col][j[:,col]])
if __name__=='__main__':
    for key in ['S0','B0','T0']:
        src=ET.parse(here/(key+'.xml')).getroot()
        total=0;old=0
        for k,v in kids(src).items():
            if k=='Manifest':continue
            raw=record(v)
            enc=encode(raw)
            compare(raw,enc)
            total+=len(z.compress(enc))
            old+=len(z.compress(raw))
        print(key,old,total,round(total*4/3/1e6,2),flush=True)
