"""Bake physical texture channels in the UV coordinate system of the booster."""
from params import *
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
rng=np.random.default_rng(230016)
def smooth(x):return x*x*(3-2*x)
def grid(h,w):return ((np.arange(w,dtype='f')+.5)[None,:]/w,(np.arange(h,dtype='f')+.5)[:,None]/h)
def ns(h,w,gw,gh):
    a=rng.standard_normal((gh,gw),dtype=np.float32)
    x,y=grid(h,w)
    xx=x*gw;yy=y*gh;xi=np.floor(xx).astype(int);yi=np.floor(yy).astype(int)
    fx=smooth(xx-xi);fy=smooth(yy-yi)
    return ((a[yi,xi]*(1-fx)+a[yi,(xi+1)%gw]*fx)*(1-fy)+(a[(yi+1)%gh,xi]*(1-fx)+a[(yi+1)%gh,(xi+1)%gw]*fx)*fy).astype('f')
def block(h,w):
    return {n:np.zeros((h,w,3),np.uint8) if n in ('BaseColor','Normal') else np.zeros((h,w),np.uint8) for n in ['BaseColor','Roughness','Metallic','Normal']}
def byte(x):return np.uint8(np.clip(x+.5,0,255))
def pack(data,x,y,base,lum,tint,roughness,metal,height,amp=1):
    h,w=lum.shape
    span=np.s_[y:y+h,x:x+w]
    a=data['BaseColor'][span]
    for j in range(3):a[...,j]=byte(base[j]+lum+tint*[1,.2,-.85][j])
    data['Roughness'][span]=byte(roughness)
    data['Metallic'][span]=byte(metal+np.zeros_like(lum))
    u,v=np.gradient(height)
    # Image rows go down, UV v goes up. Surface normals use OpenGL tangents.
    nx=-v*amp;ny=u*amp;nz=1/np.sqrt(1+nx*nx+ny*ny)
    b=data['Normal'][span]
    for j,c in enumerate([nx*nz,ny*nz,nz]):b[...,j]=byte(127.5+127.5*c)
def save(name,data):
    for channel,a in data.items():
        p=T/('B23_'+name+'_'+channel+'.png')
        Image.fromarray(a).save(p,compress_level=4)
        print(p.name,a.shape,round(float(np.mean(a)),2),flush=True)
def line(t,n=1,p=0.0):
    return np.abs(np.remainder(t*n+p+.5,1)-.5)/n
def gauss(d,s):return np.exp(-(d/s)**2)
def hull():
    w,h=4096,1024
    atlas=block(4096,4096)
    x,y=grid(h,w)
    for i in range(4):
        noise=lambda gw,gh:ns(h,w,gw,gh)
        macro=noise(5,2)
        ripples=.65*noise(18,4)+.35*noise(67,12)
        bands=noise(3,37)
        satin=noise(151,3)
        micro=rng.standard_normal((h,w),dtype='f')
        fine=ns(h,w,90,450)
        yedge=np.minimum(y,1-y)
        seam=gauss(yedge,.0047);wear=gauss(yedge,.019)
        xseam=line(x,1,p=[.27,.61,.79,.45][i]);vert=gauss(xseam,.00094)
        # Staggered spot-weld tracks stop before the circumferential seam.
        gate=np.clip((yedge-.021)/.006,0,1)
        xa=line(x,18,p=.5)
        spots=gauss(line(y,31),.0019)*gauss(np.abs(xa-.00165),.00058)*gate
        lower=gauss(np.abs(yedge-.016),.0019)*gauss(line(x,120,.25),.0008)
        if i==0:spots*=.48
        if i==1:spots*=.32;lower*=.3
        if i==2:spots*=.72;lower*=.65
        dirt=noise(14,14)
        l=2.25*macro+1.5*ripples+.75*bands+.68*satin+micro*1.4+fine*.63-63*spots-39*lower-35*seam-8*wear-24*vert
        tint=1.05*macro+7.5*wear+2.8*dirt*.38
        rough=78+5*macro+2*bands+3.5*ripples+micro*2.2+satin*2+fine*.8+19*wear+21*vert+28*spots+32*lower
        metal=240-(2*macro+12*wear+3*vert+23*spots+19*lower)
        # Low-frequency sheet waviness and small displaced weld tracks.
        height=macro*.48+ripples*.305+bands*.040+satin*.026+micro*.004+fine*.012+.57*seam+.155*vert-.129*spots-.096*lower
        pack(atlas,0,h*i,[189+i,191+i,193+i],l,tint,rough,metal,height)
    save('Shell',atlas)
def trim(atlas,x0,y0,k,w=512,h=512):
    x,y=grid(h,w);noise=lambda gw,gh:ns(h,w,gw,gh)
    palette=[
       ([193,197,200],75,243),([222,225,225],49,249),([53,58,64],116,193),([101,111,120],93,218),
       ([41,45,51],125,136),([32,34,38],145,63),([19,22,25],141,16),([138,122,107],97,221),
       ([27,29,33],175,7),([209,206,204],106,219),([50,54,57],118,180),([18,29,39],38,181),
       ([138,144,148],92,225),([144,151,156],96,223),([200,200,198],79,240),([202,203,201],103,188)]
    c,r,m=palette[k];grain=rng.standard_normal((h,w),dtype='f');cloud=noise(4,3);brush=noise(14,260);var=noise(37,16)
    l=cloud*2.1+grain*1.65+var*1.5+.75*brush
    tint=cloud*1
    r=r+cloud*5+grain*2.3+var*3
    z=grain*.005+var*.025+cloud*.060+brush*.014
    if k==9:
        cr=noise(17,14)+.45*noise(33,31)+.2*noise(65,71)
        crease=np.abs(cr)
        z+=crease*.67
        l+=crease*4
    elif k==10:
        holes=gauss(line(x,31),.009)*gauss(line(y,32),.008)
        l-=39*holes;z-=1.48*holes;r+=30*holes
    elif k==12:
        z+=np.cos(2*pi*24*y)*1.15;l+=np.cos(2*pi*24*y)*14
    elif k==13:
        rib=gauss(line(x,10),.017)
        wld=gauss(line(y,21),.008)*rib
        l+=rib*22-wld*24;z+=rib*2.3-.55*wld
    elif k==14:
        c=[202,204,205]
        mask=Image.new('L',(w,h),0)
        # Physical serial, rendered into a dedicated inset of the trim atlas.
        f=ImageFont.truetype(r'C:\Windows\Fonts\arialbi.ttf',256)
        p=ImageDraw.Draw(mask);bounds=p.textbbox((0,0),'B23',font=f)
        p.text(((w-bounds[2]-bounds[0])/2,(h-bounds[3]-bounds[1])/2),'B23',fill=255,font=f)
        ink=np.array(mask,dtype='f')/255
        l-=179*ink;r+=67*ink;m=m-222*ink
    elif k==15:
        n=gauss(line(x,19),.0035)
        l-=10*n;z+=.18*n
    pack(atlas,x0,y0,c,l,tint,r,m,z)
def hardware():
    atlas=block(2048,2048)
    for k in range(16):trim(atlas,k%4*512,(k//4)*512,k)
    save('Structure',atlas)
def engineset():
    atlas=block(2048,2048)
    w,h=2048,512
    x,y=grid(h,w)
    for k in range(2):
        noise=lambda gw,gh:ns(h,w,gw,gh)
        cloud=noise(12,3);grain=rng.standard_normal((h,w),dtype='f')
        ribs=gauss(line(x,128,.25),.00069)
        striation=noise(440,7);cross=noise(9,160)
        trimband=np.clip((y-.815)*170,0,1)
        weld=gauss(np.abs(y-.825),.006)
        oxid=gauss(y-.85,.19)
        if k==0:
            l=1.8*grain+2*striation+cloud*3.4+cross*.65-6*ribs+4*weld+3*oxid
            z=.13*ribs+.006*grain+.094*weld+.024*striation+.025*cross
            r=94+grain*3+striation*3+cloud*7+oxid*12
            m=200-20*oxid+cloud*7
            base=[52,58,65]
            tint=cloud*1.5+4*oxid-3*gauss(y-.28,.17)
        else:
            l=2.4*grain+2.95*striation+cloud*3+cross*.95-12*ribs+13*weld+34*trimband-19*(1-y)
            z=.19*ribs+.006*grain+.135*weld+.055*striation+.011*cross
            r=128+grain*4+striation*3+cloud*8-15*trimband
            m=206+cloud*6-9*(1-y)
            base=[85,83,81]
            tint=cloud*1.7-5*trimband+6*gauss(y-.62,.21)
        pack(atlas,0,k*h,base,l,tint,r,m,z)
    for k in range(8):trim(atlas,k%4*512,1024+(k//4)*512,k)
    save('Raptor',atlas)
if __name__=='__main__':
    hull()
    hardware()
    engineset()

