"""Procedural PBR atlas for the Pad 2 civil works, 4 x 4 tiles."""
from pathlib import Path
import numpy as np
from PIL import Image
p=Path(__file__).resolve().parent
tp=p.parents[1]/'outputs/Pad2/Textures'
tp.mkdir(exist_ok=True)
rng=np.random.default_rng(167)
def noise(n):
    a=rng.standard_normal((n,n)).astype('f')
    return np.asarray(Image.fromarray(a).resize((512,512),Image.Resampling.BICUBIC))
tints=[(156,151,141),(104,100,95),(73,68,66),(48,46,46),(74,76,78),(108,106,102),(146,147,143),(189,184,169),(42,44,47),(24,23,21),(216,163,72),(162,158,151),(124,116,106),(191,192,189),(79,71,62),(205,207,197)]
maps=[np.zeros((2048,2048,3),np.uint8) for i in range(4)]
y,x=np.indices((512,512))
for i,c in enumerate(tints):
    m=(0,0,3,140,210,225,240,180,177,123,90,147,10,115,112,20)[i]
    g=noise(512);h=noise(180);a=noise(17);b=noise(5)
    e=np.minimum(np.minimum(x,511-x),np.minimum(y,511-y))
    edge=np.exp(-abs(e-10)*.08)
    texture=2.4*b+3*a+1.8*h+g*3-edge*22
    height=h*.048+g*.028+a*.18-edge*2.7
    if not m or i in [2,12]:
        texture+=3*g+3*h+2.*a
        height+=g*.05+h*.06
    if i in (4,5,6,7,11):
        texture+=rng.normal(0,1.8,(512,1))
        for sx in (21,490):
            for sy in (21,490):
                d=np.sqrt((x-sx)**2+(y-sy)**2)
                texture+=np.where(d<4,22,np.where(d<7,-33,0))
                height+=(d<5)*.6
    if i==14:
        grooves=(x%16<4)
        texture-=grooves*23
        height-=grooves*.65
    dy,dx=np.gradient(height)
    n=np.stack((-dx,dy,np.ones_like(dx)),axis=-1)
    n=127.5*(1+n/np.linalg.norm(n,axis=-1,keepdims=True))
    for target,v in zip(maps,[np.array(c)+texture[:,:,None],n,(201-m*.44+texture*.7)[:,:,None],(m+.3*texture)[:,:,None]]):
        u=i%4*512;v0=i//4*512
        target[v0:v0+512,u:u+512]=np.clip(v,0,255).astype('u1')
for a,name in zip(maps,['BaseColor','Normal','Roughness','Metallic']):
    Image.fromarray(a).save(tp/('Pad2_'+name+'.png'))

