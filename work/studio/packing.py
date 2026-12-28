from place import *
import zstandard as zstd
from PIL import Image
z=zstd.ZstdCompressor(level=9)
def compactmesh(key,name):
    data=(lib/key/(name+'.mesh')).read_bytes()
    assert data[:13]==b'version 2.00\n'
    nv,nf=struct.unpack_from('<II',data,17)
    a=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))
    idx=np.frombuffer(data,dtype='<u4',offset=25+40*nv)
    blocks=[];arrays=[];counts=[]
    for raw in (a[:,:3],a[:,3:6],a[:,6:]):
        raw=np.ascontiguousarray(np.round(raw,6))
        u,v=np.unique(raw.view('V'+str(raw.strides[0])).ravel(),return_inverse=True)
        arrays.append(v.ravel()[idx])
        blocks.append(u.tobytes())
        counts.append(len(u))
    assert max(counts)<65536 and nf<65536
    return struct.pack('<HHHH',*counts,nf)+b''.join(blocks)+np.stack(arrays,axis=1).astype('<u2').tobytes()
def blob(name,data):
    buf=z.compress(data)
    assert zstd.ZstdDecompressor().decompress(buf)==data
    blob=base64.b64encode(buf).decode()
    if len(blob)<128000:return item('StringValue',name,txt('Value',blob))
    return folder(name,''.join(item('StringValue',str(i//128000+1),txt('Value',blob[i:i+128000])) for i in range(0,len(blob),128000)))
def rnd(x):return [float(round(i,5)) for i in x]
def collection(key):
    boxes=rows(key)
    group=owners(key) if key in ('S1','B1','S0','B0','S2','B2') else {}
    meta=[]
    out=[]
    for r in boxes:
        n=r['name']
        d=[n,r['mat'],group.get(n,n.split('_')[2] if key[0]=='T' else 'Land' if key in ('Banks','Scrub') else n),*rnd(r['ctr']),*rnd(r['size']),*rnd(np.array(r['pivot'])-r['ctr'])]
        meta.append(d)
        out.append(blob(n,compactmesh(key,n)))
    return folder(key,item('StringValue','Manifest',txt('Value',json.dumps(meta,separators=(',',':'))))+''.join(out))
def pack():
    mats=[]
    for maps in ('Realtime','FX'):
        for path in sorted((lib/maps).glob('*.png')):
            im=Image.open(path).convert('RGBA')
            if maps=='Realtime' and im.width==1024:im=im.resize((768,768),Image.Resampling.LANCZOS)
            if maps=='FX' and im.width==512:im=im.resize((384,384),Image.Resampling.LANCZOS)
            rgba=np.array(im)
            name=path.stem
            if name.endswith(('Metallic','Roughness')):planes=rgba[:,:,0:1]
            elif maps=='FX':planes=rgba[:,:,[0,3]]
            else:planes=rgba[:,:,:3]
            mats.append(blob(name,struct.pack('<HHB',*im.size,planes.shape[2])+planes.tobytes()))
    for key in ['Boca','East','West','Scrub']:
        im=Image.open(lib/'Coast'/(key+'.png')).convert('RGB')
        if im.width>1024:im=im.resize((1024,1024),Image.Resampling.LANCZOS)
        mats.append(blob(key,struct.pack('<HHB',*im.size,3)+im.tobytes()))
    assets=[folder('Maps',''.join(mats))]
    for k in ['S1','B1','T1','P0','SF','BF','Banks','RF','EF','Scrub']:
        assets.append(collection(k))
    pack=folder('Packed', ''.join(assets))
    print('Portable asset bytes',len(pack))
    (p/'pack.xml').write_text(pack,encoding='ascii')
if __name__=='__main__':pack()

