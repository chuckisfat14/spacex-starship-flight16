from pathlib import Path
import sys
from PIL import Image
import numpy as np
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'deps'))
from scipy.ndimage import gaussian_filter,map_coordinates
dst=p/'Flight16_Stack'/'FX'
dst.mkdir(exist_ok=True)
def write(n,color,alpha):
    rgba=np.dstack((np.broadcast_to(color,(*alpha.shape,3)),255*np.clip(alpha,0,1)))
    Image.fromarray(np.clip(rgba,0,255).astype('uint8')).save(dst/(n+'.png'))
def grid(w):
    y,x=np.indices((w,w))
    return x*2/w-1,y*2/w-1
def noise(w,grid):
    im=rng.normal(0,1,(grid,grid))
    return np.array(Image.fromarray(im.astype('float32')).resize((w,w),Image.Resampling.BICUBIC))
def sat(x):return np.clip(x,0,1)
rng=np.random.default_rng(1616)
w=512
x,y=grid(w);r=np.hypot(x,y)
for n,cut in [('steam',.165),('dust',.244),('fire',.33)]:
    v=sum(noise(w,2**k)*.5**(.62*(k-2)) for k in range(2,9))
    clouds=np.zeros_like(v)
    for k in range(78):
        ang=rng.uniform(0,2*np.pi)
        radius=rng.uniform(0,.65)
        d=np.hypot(x-np.cos(ang)*radius,y-np.sin(ang)*radius)
        scale=rng.uniform(.10,.35)
        clouds+=sat(1-(d/scale)**2)**1.2
    g=clouds*.18+v*cut+(1-r)*1.1-.18
    a=sat(g)*sat((1-r)*4)**2
    lum=sat(.77-y*.25+.085*v+.08*np.gradient(gaussian_filter(g,2),axis=0)*55)
    write(n,(lum[...,None]*120+135),a*.88)
write('shock',255,sat(np.exp(-((r-.85)/.045)**2)*.9+np.exp(-((r-.78)/.11)**2)*.34))
write('flare',255,sat(.95*np.exp(-r*r*9)+.17*np.exp(-r*r*3)+.095*np.exp(-abs(y)*50))*(1-r*r))
write('ember',255,sat(1-np.hypot(6*x,y))**1.3)
# Beam UV X runs along exhaust. Keep the opening soft at the bell edge.
u=(x+1)/2
for name,spread in [('jet',.42),('core',.27)]:
    rad=.34+spread*u+.065*np.sin(29*u+.3)*np.exp(-1.35*u)
    turbulence=(noise(w,12)*.18+noise(w,32)*.093+noise(w,98)*.06)*u**1.5
    yy=abs(y+turbulence*.52)/(rad+.12*turbulence)
    glow=sat(1-yy**2)**1.22
    glint=.79+.19*np.cos(29*u+.3)*np.exp(-1.35*u)
    alpha=glow*sat((1-u)*1.25)**1.1*sat(glint+turbulence*.3)
    write(name,255,alpha)
# Ground scorch and radial blast streaks.
ang=np.arctan2(x,y)
pits=.13*noise(w,18)+.062*noise(w,75)+.05*noise(w,168)
spokes=sum(.21/(k+1)*np.sin((29+43*k)*ang+.28*k+2*r) for k in range(5))
fall=sat((.82-r+spokes*r*.78+pits*.58)*1.62)
write('char',170+50*sat(pits+.15)[...,None],fall*.93*sat((1-r)*7))

