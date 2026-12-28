"""Original, translucent methane exhaust core and atmospheric mixing layer."""
from packing import *
from scipy import ndimage as ndi
def array():
    ny,nx=128,512
    seed=np.random.default_rng(1643)
    y,x=(np.indices((ny,nx))+.5)/np.array([ny,nx])[:,None,None]
    y=y*2-1
    x=np.clip((x-.008)/.94,0,1)
    def smooth(x,l,h):
        q=np.clip((x-l)/(h-l),0,1)
        return q*q*(3-2*q)
    def noise(gain,ys,xs):
        q=seed.normal(0,1,(ys,xs))
        return gain*ndi.map_coordinates(q,[y*(ys-1)*.5+(ys-1)*.5,x*(xs-1)],order=3)
    grain=noise(.13,12,8)+noise(.14,16,17)+noise(.18,38,48)+noise(.12,78,134)
    warp=noise(.071,11,6)+noise(.06,15,17)+noise(.07,31,52)
    pulse=(.5+.5*np.cos(2*np.pi*(x*6+x*x*3)))**4
    width=.174+.56*x+.138*np.sqrt(x)+.027*(pulse-.5)
    r=np.abs(y+warp*(.045+x*.33))/width
    hot=np.exp(-3.7*r*r)
    skirt=np.exp(-2.04*r*r)
    tip=smooth(x,.43,1)
    mix=smooth(x,.015,.64)
    blue=np.array([165,161,250])
    pink=np.array([252,162,142])
    color=blue+(pink-blue)*mix[...,None]
    filament=(1-mix*.42)*np.clip(hot*(1.43+.28*pulse+.32*grain),0,1)
    color+= (np.array([254,252,243])-color)*filament[...,None]
    color*=1+.146*grain[...,None]
    alpha=(.73*skirt+.91*hot+.13*pulse*skirt)*(1+(.29+1.13*x)*grain)*np.exp(-.84*x)*(1-tip)
    alpha*=(1-smooth(abs(y),.77,.967))
    return np.rint(np.dstack([color,255*alpha]).clip(0,255)).astype(np.uint8)
def xml():
    a=array()
    return blob('LandingPlume',struct.pack('<HHB',a.shape[1],a.shape[0],4)+a.tobytes())
if __name__=='__main__':
    a=array()
    from PIL import Image
    Image.fromarray(a).save(p.parent/'convoy/assets/LandingPlume.png')
    print('LandingPlume',len(xml()))
