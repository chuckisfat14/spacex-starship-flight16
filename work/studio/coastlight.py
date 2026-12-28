"""Procedural daylight for the assembled scene, linear RGB."""
from place import *
from scipy import ndimage as ndi
def sky():
    H=1536;W=2*H
    r=np.random.default_rng(9387)
    lat=np.pi*((np.arange(H,dtype='f')[:,None]+.5)/H-.5)
    lon=(.5-(np.arange(W,dtype='f')[None,:]+.5)/W)*2*np.pi
    c=np.cos(lat)
    x=np.cos(lon)*c;y=np.sin(lon)*c
    z=np.sin(lat)+np.zeros_like(x)
    sat=lambda a: np.clip(a,0,1)
    def mix(a,b,t):
        a=np.asarray(a,dtype='f');b=np.asarray(b,dtype='f')
        return a+(b-a)*t[:,:,None]
    def noise(x,y):
        a=r.standard_normal((512,512),dtype='f')
        return ndi.map_coordinates(a,[y,x],order=1,mode='grid-wrap',prefilter=False)
    source=unit(np.array([-.65,-.635,.52]))
    dot=np.minimum(.999998,(source[0]*x+source[1]*y+source[2]*z)).astype('f')
    base=mix([1.41,1.68,1.97],[.064,.328,.998],sat(z*1.45)**.373)
    lower=mix([1.41,1.68,1.97],[.19,.23,.25],sat(-z*3.24)**1.21)
    cross=sat(z*44+.47)
    col=mix(lower,base,cross*cross*(3-2*cross))
    col+=np.array([1,.84,.69],'f')[None,None,:]*(np.maximum(0,dot)**3.2*.581+.003/(1-dot+.001))[:,:,None]
    # Curvature keeps the cloud field continuous across the horizon.
    den=np.sqrt(.004+np.maximum(z,.001)**2)
    u=2.3*x/den+1.3;v=2.7*y/den-5.4
    warp=noise(u*1.1,v*1.3)
    p=u+warp*.093;q=v+.051*noise(u,v)
    height=warp*.77+noise(p*.5,q*.52)*.81-.72*z+.347
    for i,w in enumerate([.61,.39,.24,.174,.095,.06,.029,.023]):
        height+=w*noise(p*2**(i+1),q*2**(i+1))
    cirrus=sat(noise(u*2,v*7)*.36+noise(u*3,v*33)*.171-.087)**1.6
    alpha=sat((height-.49)*1.72)*.86
    light=sat(.41+np.clip(dot,-1,1)*.48+height*.07+(.46*np.roll(height,3,axis=0)-.46*np.roll(height,-3,axis=0)))
    edge=1-sat((height-.69)*1.47)
    bloom=(np.maximum(dot,0)**5)*2.66*edge
    cumulus=mix([.783,.948,1.15],[2.68,2.65,2.53],light)+bloom[:,:,None]*np.array([1,.92,.76],'f')
    col=mix(col,cumulus,(.947*alpha+.178*cirrus)*sat(z*11.4))
    col+=(np.maximum(dot,0)**1590*53)[:,:,None]*np.array([1.,.83,.63],'f')
    sky=np.ones((H,W,4),dtype='f')
    sky[:,:,:3]=col
    np.save('daylight.npy',sky)
    print('Daylight',sky.shape,'sun',source)
if __name__=='__main__':sky()

