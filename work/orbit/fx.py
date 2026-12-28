"""Produce packed orbital camera lookups. These functions are also used by the offline rig check."""
from geo import *
from terrain import ramp,col,mix,up,cache
import scipy.ndimage as nd
import zstandard as zstd

def air():
    # A tangent altitude model. First 96 rows run from 170 to 0 km above
    # the limb, the remaining rows run from tangent to a steep descent ray.
    # U (fastest axis of buffer) measures height, V is solar elevation.
    s=np.linspace(-.38,.38,256)[:,None]
    h=np.hstack([np.linspace(170,0,144,endpoint=False),np.linspace(0,-292,112)])[None,:]
    day=ramp(s,-.135,.164)
    hot=np.exp(-((s+.005)/.074)**2)
    x=h+np.zeros_like(s)
    def gauss(c,w):return np.exp(-((x-c)/w)**2)
    def sample(stops,cols):
        return np.stack([np.interp(x,stops,a) for a in zip(*cols)],axis=2)
    ticks=[-300,-119,-43,-8,0,5,12,21,36,60,90,170]
    noon=sample(ticks,[
        [86,153,221,0],[85,162,231,47],[96,171,240,127],[128,198,250,190],
        [160,223,255,255],[152,218,255,255],[88,182,255,255],[37,136,250,244],
        [15,81,202,219],[11,46,129,160],[10,31,82,85],[6,20,52,0]])
    setting=sample(ticks,[
        [90,97,149,0],[120,112,165,42],[161,133,171,105],[243,151,91,200],
        [255,209,128,255],[255,195,96,255],[241,133,71,245],[181,86,96,215],
        [84,70,138,178],[31,57,137,149],[9,30,79,85],[5,20,50,0]])
    midnight=sample(ticks,[
        [15,41,90,0],[15,51,97,24],[17,60,108,71],[32,90,144,92],
        [43,98,160,142],[51,98,169,150],[24,84,145,127],[10,53,95,100],
        [12,32,67,89],[10,23,56,53],[10,27,64,35],[4,13,28,0]])
    # Faint airglow near 90 km is apparent only on the dark side.
    glow=gauss(91,8)
    midnight+=(up(glow)*col([16,81,38,81]))
    return mix(mix(midnight,noon,day),setting,hot)
def stars():
    # Upper-left black patch for star dome + three rows of star colors and sizes.
    s=256
    y,x=np.indices((s,s))
    rx,ry=(x%64-31.5)/32,(y%64-31.5)/32
    r=rx**2+ry**2
    a=np.zeros((s,s,4),dtype='f4')
    a[:]=[2.6,3.7,7,255]
    for j,base in enumerate([[211,228,255],[255,221,181],[192,212,255],[249,249,255]]):
        for i,factor in enumerate([0,.55,.77,1.]):
            gain=up((np.exp(-r*16)+.108*np.exp(-r*4))*factor*((x//64==i)&(y//64==j)))
            a[:,:,:3]+=gain*col(base)
    return a
def sun():
    n=512
    y,x=(np.indices((n,n))-n/2+.5)/(n*.5)
    r=np.sqrt(x*x+y*y)
    q=np.arctan2(y,x)
    core=1-ramp(r,.035,.045)
    radial=np.abs(np.sin(q*5+.6))**68*.08+np.abs(np.sin(q*18))**136*.048
    glow=np.exp(-r*14)*.75+.19*np.exp(-r*3)+radial*np.exp(-r*4)
    alpha=core+(1-core)*glow*(1-ramp(r,.62,.95))
    a=mix(col([245,127,42]),col([255,254,234]),np.exp(-r*2))
    return np.concatenate((a,up(alpha*255)),axis=2)
def jet():
    # U starts at the chamber. V spans the plume diameter. Double bell.
    n=256
    y,x=(np.indices((n,n))+.5)/n
    v=y*2-1
    f=np.random.default_rng(43016)
    grain=np.zeros_like(x)
    for r in [4,9,20,37]:
        pts=f.normal(size=(r*2,r))
        grain+=nd.map_coordinates(pts,[y*(2*r-1),x*(r-1)],order=3)*(.12 if r<10 else .085)
    width=.18+.38*np.sqrt(x)+.31*x
    q=(v/width)**2
    hot=np.exp(-q*5)*np.exp(-8*x)
    rim=np.exp(-((q-.52)/.29)**2)*.24
    a=(np.exp(-q*3.2)+rim)*np.exp(-2.65*x)*(1-ramp(x,.56,.985))*(1+grain*.65)
    a+=hot*.71
    c=mix(col([121,112,248]),col([48,163,255]),np.exp(-q*4.8))
    c=mix(c,col([232,253,255]),np.minimum(1,hot*1.4))
    return np.concatenate((c,up(255*a)),axis=2)
def save():
    for name,fn in [('Air',air),('Sky',stars),('Sun',sun),('Jet',jet)]:
        q=np.clip(np.rint(fn()),0,255).astype('u1')
        fnm=cache/f'{name}.zst'
        fnm.write_bytes(zstd.ZstdCompressor(level=12).compress(q.tobytes()))
        print(name,q.shape,fnm.stat().st_size)
if __name__=='__main__':save()
