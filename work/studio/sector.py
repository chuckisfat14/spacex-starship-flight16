"""Higher spatial frequency ground colour for gameplay views in two geographic sectors."""
from place import *
from PIL import Image
from scipy import ndimage as ndi
from math import sin,cos
img=Image.open(lib/'Coast/Boca.png')
rng=np.random.default_rng(161396)
def shade(key,x0,n=3072):
    # Y north, local field 2500 x 2500 m, NW corner (x0,500).
    x1=x0+2500
    u=lambda x:4096/15000*(x+11000)
    v=lambda y:4096/12000*(5000-y)
    field=np.array(img.resize((n,n),Image.Resampling.BICUBIC,box=(u(x0),v(500),u(x1),v(-2000))),dtype='f')
    def field_n(j):
        return np.array(Image.fromarray(rng.standard_normal((j,j),dtype='f')).resize((n,n),Image.Resampling.BICUBIC))
    def sat(x):return np.clip(x,0,1)
    w=field[:,:,1]-field[:,:,0]
    mask=sat((5-w)*.09)*sat((field[:,:,0]-56)*.033)
    alpine=sat((175-field[:,:,0])*.033)*mask
    gaps=field_n(309)*.8+field_n(836)*.42
    stems=field_n(1322)
    grains=rng.standard_normal((n,n),dtype='f')
    leaves=sat(.62*stems+.63*gaps+.39*grains)
    leaf=sat((alpine*.93-.41)*2+gaps*.38)
    inland=(.76+leaf*.66)*mask
    light=(.56*grains+.51*stems+.73*gaps)*13.42*inland
    curled=ndi.gaussian_filter(leaves*leaf,.71)
    light+=6*(np.roll(curled,-1,axis=1)-np.roll(curled,1,axis=0))
    light-=33*leaves*leaf*inland
    for j,m in enumerate([1,.974,.82]):
        field[:,:,j]+=light*m+(-6.2 if j==0 else .41 if j==1 else -3.41)*alpine
    # Dune ripple and foam texture along the water's edge.
    waves=field_n(778)
    for i in range(0,n,256):
        ws=slice(i,min(i+256,n))
        y,x=np.indices(w[ws].shape,dtype='f');y+=i
        water=sat((w[ws]-7)*.11)
        sea=5*np.sin(x*2+.17*y+waves[ws])+.75*grains[ws]*6
        shade=sea*water+sat(1-water)*2.8*np.sin(.98*x+.13*y+gaps[ws])
        field[ws]+=shade[:,:,None]
    Image.fromarray(np.uint8(np.clip(field,0,255))).save(lib/'Coast'/(key+'.png'),compress_level=2)
    for asset in ('Coast','Banks'):
        records=rows(asset)
        count=0
        for row in records:
            x,h,z=row['ctr']
            if not (x0<x/3.5<x1 and -2000<-z/3.5<500):continue
            row['mat']=key
            fn=lib/asset/(row['name']+'.mesh')
            mesh=bytearray(fn.read_bytes())
            nv,nf=struct.unpack_from('<II',mesh,17)
            a=np.ndarray((nv,8),dtype='<f4',buffer=mesh,offset=25,strides=(40,4))
            a[:,6]=((a[:,0]+x)/3.5-x0)/2500
            a[:,7]=(500+(a[:,2]+z)/3.5)/2500
            assert -.00005<a[:,6:].min() and a[:,6:].max()<1.00005
            a[:,6:]=np.clip(a[:,6:],.000075,.999925)
            fn.write_bytes(mesh);count+=1
        (p/(asset+'.json')).write_text(json.dumps(records))
        print(key,asset,count,flush=True)
if __name__=='__main__':
    shade('East',-1000,4096)
    shade('West',-4000)

