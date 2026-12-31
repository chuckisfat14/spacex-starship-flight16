"""Bake the launch-area stratocumulus lighting and optical depth.

Only required when changing the weather. Python 3 with numpy, scipy and
zstandard. The game loads the resulting Clouds.packed from ReplicatedStorage.
"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'work/deps'))
import numpy as np
from scipy.ndimage import zoom, gaussian_filter
import zstandard as zstd

N=1024
D=3408 # metres across all six patches
Z=52
seed=np.random.default_rng(16122102)

def smooth(x,lo,hi):
    x=np.clip((x-lo)/(hi-lo),0,1)
    return x*x*(3-2*x)
def field(n):
    return zoom(seed.standard_normal((n,n),dtype=np.float32),N/n,order=3)
def noise():
    # Third dimension of the turbulent density field. Each octave uses
    # different vertical spacing. The input arrays are small lattice samples.
    layers=[]
    for k,m,w in [(11,3,.47),(22,4,.30),(44,6,.22),(84,10,.15),(164,15,.09),(328,26,.056),(656,40,.028)]:
        g=seed.standard_normal((m,k,k),dtype=np.float32)
        layers.append((k,m,w,g))
    old={}
    for ix in range(Z):
        a=np.zeros((N,N),np.float32)
        for k,m,w,g in layers:
            y=(m-1.001)*ix/(Z-1)
            j=int(y)
            if k not in old or old[k][0]!=j:
                p=old[k][2] if k in old else zoom(g[j],N/k,order=3)
                q=zoom(g[j+1],N/k,order=3)
                old[k]=(j,p,q)
            u=smooth(y-j,0,1)
            a+=w*(old[k][1]*(1-u)+old[k][2]*u)
        yield a
def bake():
    x=np.linspace(-D*.5,D*.5,N,dtype=np.float32)
    z=x[:,None]
    core=np.hypot((x-45)*.81,z+70)
    turbulence=field(6)*.26+field(13)*.14+field(26)*.055
    coreFill=1-smooth(core,540,1125)
    coverage=.19+field(8)*.35+field(16)*.24+turbulence
    coverage=np.maximum(coverage,coreFill*.72-.25)
    coverage+=field(18)*.11+field(32)*.052
    coverage+=.12*np.sin(z/257+x/795)
    # Keep the central swath across both flight paths unbroken, with
    # scattered pockets of blue towards the margins.
    swath=np.hypot((x-20-.26*z)*1.04,(z+55)*.78)
    coverage+=.245*(1-smooth(swath,385,765))
    coverage-=.89*smooth(np.hypot(x,z),1100,2050)
    boundary=(1-smooth(np.abs(x),1280,1690))*(1-smooth(np.abs(z),1280,1690))
    warp=field(10)*.14+field(28)*.08
    tau=np.zeros_like(x+z)
    volume=[]
    # Integrate sunlight and the zenith view in one forward traversal.
    zen=tau.copy()
    light=tau.copy()
    for i,detail in enumerate(noise()):
        h=1-2*(i+.5)/Z
        vertical=(h+warp)*(1.20 if h<0 else 1.05)
        rho=smooth(coverage+.53*detail-vertical**2,-.105,.41)
        depth=rho*(.091+.118*rho)*boundary
        # Afternoon sun vector in the scene is close to (-.81, .58, .08).
        light=np.roll(light,2,axis=1)
        if i%5==0: light=np.roll(light,-1,axis=0)
        direct=np.exp(-light*.82)
        scatter=np.exp(-gaussian_filter(light,3)*.38)
        intensity=direct*.64+scatter*.36
        alpha=1-np.exp(-depth)
        zen+=np.exp(-tau)*alpha*intensity
        volume.append((depth.astype(np.float16),intensity.astype(np.float16)))
        tau+=depth
        light+=1.7*depth
    total=1-np.exp(-tau)
    floor=.965*(1-smooth(swath,421,650))
    opacity=np.maximum(total,floor)
    down=np.zeros_like(total)
    # Lit edges and shaded undersides viewed from the ground.
    for depth,intensity in volume:
        a=1-np.exp(-depth.astype(np.float32))
        down+=a*(intensity.astype(np.float32)-down)
    fine=field(145)*.54+field(379)*.30+field(830)*.16
    mid=(tau-gaussian_filter(tau,17))
    # Shade the folded edge of each billow where sunlight enters from
    # the gulf. Retain broad value structure in the shaded underside.
    slopes=gaussian_filter(tau,3.4)
    relief=np.clip((np.roll(slopes,8,axis=1)-np.roll(slopes,-8,axis=1))*.45,-1,1)
    pockets=field(16)*.6+field(39)*.3+field(79)*.17
    above=123+141*zen/np.maximum(.015,total)+fine*3.8+mid*4.5-9*relief+5*pockets
    below=217-10.6*np.clip(tau,0,7)+38*down/np.maximum(.015,total)+fine*3.2-mid*4.8+9*relief+10*pockets
    # Packed channels permit two tinted surfaces with one shared alpha.
    def channel(x):
        return np.rint(np.clip(x,0,255)).astype('u1')
    # The densest part lies over the two flight paths. Thin margins break
    # into individual wisps rather than showing the baked image boundary.
    alpha=channel(smooth(opacity,.018,.972)*255)
    under=channel(below)
    upper=channel(above)
    for q in [under,upper]: q[alpha==0]=0
    y=channel(128-13*np.minimum(7,tau)+30*warp)
    # 97 x 97 shared corner samples ensure exact joins between patches.
    ids=np.round(np.linspace(0,N-1,97)).astype(int)
    relief=gaussian_filter(y.astype('f4'),3.4)[np.ix_(ids,ids)]
    blob=b''.join([q.tobytes() for q in (alpha,under,upper,channel(relief))])
    compressed=zstd.ZstdCompressor(level=16).compress(blob)
    (here/'Clouds.packed').write_bytes(compressed)
    assert zstd.ZstdDecompressor().decompress(compressed)==blob
    print(len(compressed),'bytes on disk. Over-pad average opacity',np.mean(total[core<500]))
if __name__=='__main__':
    bake()
