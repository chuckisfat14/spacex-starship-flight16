"""Build original measured-pitch material fields. All maps are authored in UV space.
Linear data outputs use 8-bit UNORM. Normals are tangent OpenGL +Y.
"""
from spec import *
import numpy as np, sys, time
from PIL import Image
rng=np.random.default_rng(43016)
def rand(nx,ny=None):
    if ny is None:ny=nx
    arr=rng.normal(0,1,(ny,nx)).astype('f')
    return np.asarray(Image.fromarray(arr).resize((N,N),Image.Resampling.BICUBIC),dtype='f')
def smooth(t):return (v:=np.clip(t,0.,1.))*v*(3.-2.*v)
def pulse(t,s):return np.exp(-np.minimum((t/s)**2,30.))
def wrap(u):return (u+.5)%1-.5
def reset(n,seed):
    global N,rng,U,V
    N=n;rng=np.random.default_rng(seed)
    U=(np.arange(N,dtype='f')[None,:]+.5)/N
    V=(np.arange(N,dtype='f')[::-1,None]+.5)/N
def write(name,c,h,r,m,gain=(1.,1.)):
    g,hx=np.gradient(h)
    nx=-hx*gain[0]
    ny=g*gain[1]
    nz=1./np.sqrt(1+nx*nx+ny*ny)
    normal=np.stack([nx*nz,ny*nz,nz],axis=2)*127.5+127.5
    for layer,ar in [('BaseColor',c),('Normal',normal),('Roughness',r),('Metallic',m)]:
        if isinstance(ar,list) or isinstance(ar,tuple):ar=np.stack(ar,axis=2)
        if np.isscalar(ar):ar=np.full((N,N),ar,dtype='f')
        pix=np.rint(np.clip(ar,0,255)).astype('uint8')
        Image.fromarray(pix).save(T/f'{name}_{layer}.png',compress_level=4)
        print(name,layer,pix.shape,round(pix.mean(),1),round(pix.std(),1),flush=True)
def steel():
    reset(2048,431)
    # Four individual rolled sheets, each stretching over a quarter circumference.
    # Physical scale is 7.07 by 1.83 m for each horizontal strip.
    u=U;v=(V*4)%1
    edge=np.minimum(v,1-v)
    fine=rand(N);cloud=rand(19,16);grain=rand(1550,19);stri=rand(1350,250)
    haz=rand(50,32)
    wipe=rand(16,70)
    roll=rand(78,12)
    ripple=rand(15,11)
    wave=rand(370,9)
    w=wrap(u*9+.025*rand(12,9))
    weld=pulse(edge-.014-.00065*haz,.0031)
    border=pulse(edge-.014,.0085)
    staining=pulse(edge-.017,.032)
    dots=pulse(wrap(u*99),.132)*pulse(edge-.030,.004)
    # Spot-weld rows and subtle dimples under the outer skin.
    lines=pulse(wrap(u*11+.188),.019)*smooth((edge-.065)/.025)
    points=lines*pulse(wrap(v*23.0),.168)
    sides=pulse(wrap(u*11+.188-.042),.010)*pulse(wrap(v*23+.5),.117)
    sag=3.55*rand(9,8)+.77*rand(46,12)+.52*ripple+.18*roll+.061*wave
    scratch=(np.maximum(0,rand(880,45)-2.1))*smooth(rand(32,34))
    base=(185+2.3*cloud+1.4*grain+1.5*stri+1.1*wipe+1.5*fine+1.45*haz+1.25*roll
          -11*staining-18*border+18*weld-13*lines-87*points-49*sides-78*dots+15*scratch)
    warmth=staining*4+cloud*1.45+rand(21,15)*1.2
    height=sag+.049*grain+.024*fine+.04*stri+.036*wipe-.21*lines-.62*points-.41*sides-.59*dots+.87*weld-.2*border-.24*scratch
    rough=75+3.0*grain+3.1*cloud+2.1*fine+3.0*haz+1.7*wave+4.6*wipe+6*staining+19*lines+24*border+23*points+10*scratch
    write('Steel',[base+warmth,base+1,base+2.9-warmth],height,np.clip(rough,51,143),245-25*staining-55*points,(.62,.52))
def tps():
    reset(2048,435)
    # [0,1]^2 contains 32 by 36 pitches of point-up ceramic hexagons.
    x=U*32;y=V*36; a=sqrt(3)/2
    r=np.floor(y+.5)
    ax=wrap(x-(r%2)*.5)
    ay=(y-r)*a
    corner=np.abs(ay)>(1.0-np.abs(ax))/sqrt(3)
    r=(r+np.sign(ay)*corner).astype('i')
    j=np.floor(x-.5*(r%2)+.5).astype('i')
    ax=x-(j+.5*(r%2));ay=(y-r)*a
    dist=.5-np.maximum(np.abs(ax),np.abs(ax)*.5+a*np.abs(ay))
    def tr():return rng.normal(0,1,(36,32)).astype('f')[r%36,j%32]
    scatter=tr(); tilt=tr(); tilt2=tr(); cloud=rand(25); medium=rand(145);porous=rand(845); fine=rand(N)
    dist=dist+.0015*porous
    edge=pulse(dist-.017,.010)
    gap=1-smooth((dist-.0035)/.0065)
    bevel=smooth((dist-.005)/.045)
    speck=(np.maximum(fine-2.2,0))*np.maximum(0,medium+.45)
    # A few specular pin witness points toward tile vertices.
    pp=pulse(np.sqrt((np.abs(ax)-.392)**2+(np.abs(ay)-.21)**2),.014)
    grime=rand(16)*2.1+rand(85)*1.2
    burn=pulse(dist-.026,.042)
    c=(32.8+2.52*scatter+1.2*medium+1.6*porous+1.38*fine+1.5*cloud+grime+4*burn+29.1*edge+49*gap+18*speck+91*pp)
    h=bevel*1.2-.45*gap+.04*porous+.034*fine+.15*medium+.55*(tilt*ax+tilt2*ay)*bevel+.18*pp+.16*speck
    rough=111+8*scatter+8*medium+3.7*fine+8.2*cloud+6*porous+46*gap-22*edge-13*pp
    write('Ceramic',[c-3,c+.4,c+5.6+.85*cloud],h,rough,1.7+7*edge+56*pp,(.8,.8))
def trim():
    reset(2048,434)
    # 4 by 4 trim squares from bottom left, 12 px extra border for mips.
    pal=[((172,172,168),90,241),((213,214,211),68,248),((83,86,90),113,205),((30,30,33),126,180),
         ((184,178,166),115,229),((30,31,33),168,15),((215,214,205),126,49),((154,113,69),112,226),
         ((30,29,34),176,6),((14,15,17),183,5),((64,63,61),133,160),((20,27,36),36,91),
         ((160,167,172),143,191),((222,215,198),151,4),((44,42,43),160,60),((151,149,144),102,233)]
    a=U*4;b=V*4
    idx=(np.floor(a)+4*np.floor(b)).astype('i')
    x=a%1;y=b%1
    fine=rand(N); brushed=rand(N,144); cloud=rand(52); patina=rand(18); speck=rand(650)
    weave=(np.cos(tau*45*(x+y))*.5+np.cos(tau*45*(x-y))*.5)
    foil=((idx==4)|(idx==12))*1.
    rubber=((idx==5)|(idx==8)|(idx==9))*1.
    grill=(idx==10)*1.
    gauze=(idx==12)*1.
    grid=(1-smooth((np.sqrt(wrap(x*14)**2+wrap(y*14)**2)-.27)/.055))
    wrinkle=rand(95,340)+rand(400,90)
    g=grid*grill
    d=2.63*cloud+1.8*brushed+1.3*fine+2.6*patina+foil*(5*wrinkle+4*speck)+gauze*weave*19-51*g+rubber*speck
    h=.028*brushed+.016*fine+.113*cloud+.2*patina+foil*(.177*wrinkle+.096*speck)+gauze*.38*weave-.98*g+rubber*.029*speck
    c=np.array([p[0] for p in pal],dtype='f')[idx]+d[:,:,None]
    rough=np.array([p[1] for p in pal],dtype='f')[idx]+4*brushed+4*patina+4.2*cloud+3*fine+32*g
    metal=np.array([p[2] for p in pal],dtype='f')[idx]-120*g
    write('Fittings',c,h,rough,metal,(1.,1.))
def raptor():
    reset(2048,437)
    u=U;y=V*4;v=y%1
    # Bands 0=vacuum exterior, 1=vacuum interior, 2=SL exterior, 3=SL interior.
    f=np.floor(y).astype('i')
    noise=rand(N);cast=rand(920,86); smudge=rand(147,84);cloud=rand(36,19);broad=rand(9,7)
    rings=pulse(wrap((v-.051)*18),.079)
    channels=pulse(wrap(u*108),.058)
    grain=pulse(wrap(u*168),.25)
    oxid=pulse(v-.77,.15)+.28*pulse(v-.39,.089)
    shade=1-smooth((v-.28)/.72)*.50
    common=1.8*noise+1.4*smudge+2*cast+2.1*cloud+2*broad
    def band(p,q,r,s):return np.where(f==0,p,np.where(f==1,q,np.where(f==2,r,s))).astype('f')
    light=band(88+4*cast-29*channels-4*grain,216*shade-3*grain-3*rings,98-10*rings-4*grain,49*shade-3*rings-6*grain)+common
    tint=band(6*oxid,11+3*oxid+1.5*broad,10*oxid+1.8*cloud,3*broad)
    c=[light+tint,light+.5*tint,light-.85*tint+band(6,-2,8,3)]
    h=band(-.85*channels-.065*grain,-.019*grain-.036*rings,-.11*grain+.25*rings,-.032*grain+.125*rings)+.016*noise+.017*cast+.10*smudge+.12*cloud
    rough=band(109+21*channels,164,117,150)+5*cloud+3*noise+3*smudge+6*cast
    met=band(220-19*channels,11+cloud*2,222-24*oxid,140-17*oxid)+1.1*smudge
    write('Nozzles',c,h,rough,met,(1.,1.))
if __name__=='__main__':
    for func in [steel,tps,trim,raptor]:
        if len(sys.argv)==1 or func.__name__ in sys.argv[1:]:func()

