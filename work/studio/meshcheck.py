from place import *
def asset(r,fp):
    d=fp.read_bytes()
    n,nf=struct.unpack_from('<II',d,17)
    v=np.ndarray((n,8),dtype='<f4',buffer=d,offset=25,strides=(40,4))
    f=np.frombuffer(d,dtype='<u4',offset=25+40*n).reshape(-1,3)
    return v[:,:3]+np.array(r['ctr']),f
def hits(v,f,x,z):
    a,b,c=v[f].transpose(1,0,2)
    i,j=b-a,c-a
    det=i[:,0]*j[:,2]-i[:,2]*j[:,0]
    k=abs(det)>1e-6
    norm=np.where(k,det,1)
    t=(j[:,2]*(x-a[:,0])-j[:,0]*(z-a[:,2]))/norm
    u=(i[:,0]*(z-a[:,2])-i[:,2]*(x-a[:,0]))/norm
    ok=k & (t>=0) & (u>=0) & (t+u<=1)
    h=a[:,1]+i[:,1]*t+j[:,1]*u
    return np.round(h[ok],4)
if __name__=='__main__':
    for i in (0,1):
        for r in json.load(open(f'../starbase/checks/City/L{i}.json')):
            if 'PadTwo' not in r['name']:continue
            v,f=asset(r,lib/f'City/L{i}'/(r['name']+'.mesh'))
            print(r['name'],np.round((v.min(0)+v.max(0))*.5-r['ctr'],2),len(v),len(f),[(z,hits(v,f,0,z))for z in (190,199,210,216)])
