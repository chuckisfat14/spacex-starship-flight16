"""Build the tiled industrial PBR atlas analytically, without external image assets."""
import numpy as np, zlib
from PIL import Image
from params import *
import sys
DIMS=int(sys.argv[1]) if len(sys.argv)>1 else 4096
UNIT=DIMS//8
ROOT=(OUT/'Textures') if DIMS==4096 else (HERE/'test')
ROOT.mkdir(exist_ok=True)
rng=np.random.default_rng(343016)
pixel=lambda v: (np.clip(v,0,255)+.5).astype('uint8')
def smooth(x):
    y=np.clip(x,0,1)
    return y*y*(3.-2.*y)
def cloud(h,w,ny,nx):
    data=rng.standard_normal((ny+1,nx+1),dtype='f')
    y=np.linspace(0,ny,h,endpoint=False,dtype='f')
    x=np.linspace(0,nx,w,endpoint=False,dtype='f')
    iy=y.astype('int32'); ix=x.astype('int32')
    fy=smooth(y%1)[:,None];fx=smooth(x%1)[None,:]
    rows=data[iy]+(data[iy+1]-data[iy])*fy
    return rows[:,ix]+(rows[:,ix+1]-rows[:,ix])*fx
def line(s,band):
    return np.clip(1.-np.abs(s)/band,0.,1.)
def sheet(k,h,w):
    primary,rough,metal=PALETTE[k]
    y=(np.arange(h,dtype='f')[:,None]+.5)/h
    x=(np.arange(w,dtype='f')[None,:]+.5)/w
    clouds=lambda a,b=1: cloud(h,w,max(1,round(a*b)),max(1,round(a*w/h)))
    coarse=clouds(5)
    large=clouds(10)
    med=clouds(43)
    fine=clouds(126)
    dot=rng.standard_normal((h,w),dtype='f')
    vert=cloud(h,w,12,max(8,w//3))
    streak=cloud(h,w,3,max(8,w//15))
    mill=cloud(h,w,h//2,8)
    salt=np.maximum(0,clouds(58)+.45*dot-2.35)
    stain=np.clip((.40*coarse+.35*large+.15*med+.14*fine+.16*dot)-.50,0.,1.)
    albedo=(coarse*3.6+large*2.4+med*2.3+fine*2.2+dot*2.7+mill*1.8+vert*1.4+streak*2.2)
    wear=(coarse*.017+large*.022+med*.022+fine*.012+dot*.016+mill*.015+streak*.014)
    relief=dot*.013+mill*.011+fine*.016+med*.022+large*.030+coarse*.14+streak*.010+salt*.13
    lumi=np.ones_like(dot)
    metalness=metal+np.clip(.23*wear,-.05,.05)
    oxide=.13*stain
    m=1.
    if k in ('beam','steel','char','dark','plate'):
        scale=.50 if k in ('char','dark') else 1.
        albedo*=scale
        relief*=.6
        oxide=.26*stain+.03*np.clip(salt,0,1)
        chips=np.clip((2.3*med+1.2*small_scale(fine,dot)+2.*large-6.86)*.42,0,1)
        albedo+=chips*14
        metalness+=.19*chips
        wear+=.055*chips
        relief-=.14*chips
        if k=='plate':
            a=(x*24+y*24)%1.-.5; b=(x*24-y*24)%1.-.5
            ridge=smooth((1.-(a/.36)**2-(b/.091)**2)*1.3)
            relief+=ridge*1.1
            albedo+=ridge*18
    if k in ('shield','alloy','polish','brass'):
        oxide*=.33
        albedo=large*1.6+coarse*3.2+mill*4.8+dot*1.7+fine*2.2+streak*1.8+med*2.
        relief=dot*.009+mill*.017+fine*.009+med*.012+large*.18+coarse*.26
        if k=='shield':
            albedo+=vert*3.3+streak*4.1
            relief+=.49*streak
            wear+=.03*streak
            oxide=.10*stain
        if k=='polish':
            relief*=.35
            albedo*=.47
            wear*=.53
    if k=='corr':
        r=np.cos(x*2*np.pi*24.)
        scale=smooth(r*1.32+.46)
        relief+=scale*(w/1024)*3.
        lumi=.72+.27*scale
        wear+=.03*(1.-scale)
    if k=='concrete':
        relief=large*.16+med*.20+fine*.13+dot*.045+salt*1.7
        albedo+=salt*-22.+fine*4.+med*1.93
        oxide=.04*stain
    if k=='grate':
        # Relief tread and dark wells. Open catwalk slots are also modeled.
        a=line((x*27)%1-.5,.135)
        b=line((y*7)%1-.5,.055)
        foot=smooth(np.maximum(a,b)*2.35)
        relief+=foot*2.50
        lumi=.255+.74*foot
        wear+=(1.-foot)*.16
        metalness*=.35+foot*.65
    if k in ('wire','rib','seal'):
        phase=np.sin((x*(18 if k!='seal' else 6)+y*(4 if k=='wire' else 0))*np.pi*2)
        relief+=phase*(.68 if k=='rib' else .28)
        albedo=albedo*.41+phase*(4.5 if k!='seal' else 2.3)
        oxide*=.13
    if k=='weld':
        crest=np.exp(-((y-.5)*3.5)**2)
        fish=np.sin((x*21-.6*((y-.5)*2)**2)*2*np.pi)
        relief+=(fish*.94+4.0)*crest
        albedo+=fish*24*crest
        oxide+=.33*crest
    if k=='vent':
        cycle=(y*18)%1
        foot=smooth((cycle-.12)*3.4)*smooth((.93-cycle)*12.)
        relief+=foot*2.86;lumi=.25+.85*foot
    if k=='hatch':
        border=(np.minimum(np.minimum(x,1.-x),np.minimum(y,1.-y)))
        race=line(border-.105,.018)
        relief-=race*1.4;lumi-=.46*race
        for i in range(4):
            stripe=(abs(y-(.28+i*.067))<.015)&(abs(x-.47)<.23)
            relief-=stripe*.86;lumi-=stripe*.68
        band=(abs(y-.766)<.077)&(abs(x-.5)<.26)
        lumi+=band*.37
    if k=='bolts':
        dx=np.abs((x*10)%1.-.5);dy=np.abs((y*3)%1.-.5)
        r=np.sqrt(dx*dx+10.8*dy*dy)
        edge=line(r-.24,.055)
        rim=smooth((.24-r)*22.0)
        bit=smooth((.14-r)*25.0)
        relief+=rim*1.8+bit*.65
        lumi+=rim*.16-edge*.63
    if k in ('lamp','lens'):
        r=np.cos(x*np.pi*32)*np.cos(y*np.pi*32)
        relief*=.21
        relief+=.28*r
        albedo=albedo*.25+r*6
        oxide*=0.
    if k=='caution':
        bands=smooth((((x*5+y*2.66)%1)-.5)*44.)
        lumi*=1.-.865*bands
        wear+=bands*.11
    if k=='safety': oxide*=.69
    albedo=np.clip(albedo,-30,32)
    color=np.empty((h,w,3),dtype='uint8')
    for ch in range(3):
        color[:,:,ch]=pixel((primary[ch]+albedo)*(1.-oxide)*lumi+oxide*(122.,79.,49.)[ch])
    dy,dx=np.gradient(relief)
    ln=np.sqrt(1.+dx*dx+dy*dy)
    normal=pixel(np.stack((-dx/ln,dy/ln,1./ln),2)*127.5+127.5)
    return color, normal, pixel((rough+wear+oxide*.47)*255.),pixel(metalness*(1.-.6*oxide)*255.)
def small_scale(f,d): return .65*f+.35*d
images=[np.zeros((DIMS,DIMS,3),dtype='uint8') if i<2 else np.zeros((DIMS,DIMS),dtype='uint8') for i in range(4)]
for key,(xx,yy,w,h) in TEX.items():
    print(key,flush=True)
    tex=sheet(key,h*UNIT,w*UNIT)
    for i,z in enumerate(tex): images[i][yy*UNIT:(yy+h)*UNIT,xx*UNIT:(xx+w)*UNIT]=z
for i,a in enumerate(images):
    fn=ROOT/(ATLAS+'_'+SETS[i]+'.png')
    Image.fromarray(a).save(fn,compress_level=6)
    print(fn,len(fn.read_bytes()))
