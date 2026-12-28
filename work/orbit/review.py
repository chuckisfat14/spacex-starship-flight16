"""QA only. CPU rasterization of the existing Ship geometry and our orbital placement."""
from terrain import *
import json,subprocess
Q=HERE/'QA'
Q.mkdir(exist_ok=True)
R=3120
w,h=832,450
def norm(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def rx(t):return np.array([[1,0,0],[0,cos(t),-sin(t)],[0,sin(t),cos(t)]])
def ry(t):return np.array([[cos(t),0,sin(t)],[0,1,0],[-sin(t),0,cos(t)]])
def rz(t):return np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])
upvec=np.array([0,1,0])
zero=upvec*0.
def sat(p):
    t=math.tau*p
    coast=1-ramp(p,.813,.856)
    entry=ramp(p,.9,.96)
    yaw=math.pi*(ramp(p,.82,.87)+ramp(p,.895,.959))
    pitch=rad(coast*(6.8+2.8*sin(2*t+.3))+entry*40)
    bank=rad(coast*(6+10*sin(t*2+.43))+entry*(-14+21*ramp(p,.956,.99)))
    level=np.array([[0,1,0],[0,0,-1],[-1,0,0]])
    return ry(yaw)@rz(pitch)@rx(bank)@level
def pose(p,ex=True,altitude=275,mount=(-24.05,144.6,-6.65),target=(-22,-101,26),vf=67,aext=None,iy=105,shift=-4):
    t=math.tau*p
    orient=sat(p)
    sun=rz(t)@solar
    center=np.array([0,91.175,0])
    if ex:
        a=-.45+.18*sin(2*t-.8)+1.26*ramp(p,.72,.86)-.62*ramp(p,.895,.96)
        if aext is not None:a=aext
        d=238+13*cos(2*t)
        eye=np.array([sin(a)*d,111+11*sin(t),cos(a)*d])
        at=np.array([19*ramp(p,.854,.868)*(1-ramp(p,.895,.912)),-5,0])
        up=upvec
    else:
        eye=orient@(np.array(mount)-center)
        at=eye+orient@np.array(target)
        up=-orient[:,2]
        fov=vf
    F=norm(at-eye)
    U=norm(up)
    X=norm(np.cross(F,U))
    Y=norm(np.cross(X,F))
    cam=np.array([X,Y,F])
    if ex:
        framing=np.array([[0,182.35,0],[0,0,16],[0,0,-16],[29,0,0],[-29,0,0],
                           [29,25,0],[-29,25,0],[25,151,-6],[-25,151,-6]])
        x,y,z=cam@(orient@(framing-center).T-eye[:,None])
        slope=max(np.tan(rad(19.5)),np.max(abs(x)/(z*np.clip(w/h,.5,2.15)*.8)),np.max(y/(z*.77)),np.max(-y/(z*.69)))
        fov=np.clip(np.degrees(2*np.arctan(slope)),39,100)
    visual=altitude*(1+2.3*ramp(altitude,45,240))
    worldEye=upvec*R*(1+visual/6371)
    return dict(eye=(orient.T@eye+center).tolist(),localEye=eye.tolist(),visual=visual,view=float(fov),C=(cam@orient).tolist(),world=worldEye.tolist(),cam=cam.tolist(),p=p,sun=sun.tolist(),light=(orient.T@sun).tolist(),spec=float(ramp(sun[1],-.328,-.19)),rgbLight=[.92,1,1.1])
def tex():
    for f in (HERE.parent/'studio/Flight16_Stack/Realtime').glob('*BaseColor.png'):
        dest=Q/(f.stem.replace('_BaseColor','')+'.raw')
        if not dest.exists():
            dest.write_bytes(Image.open(f).convert('RGB').resize((512,512)).tobytes())
@lru_cache(64)
def planet(i,k):return read(i,k)
def earth(frame):
    eye=np.array(frame['world'])
    sky=np.array(frame['cam'])
    sun=np.array(frame['sun'])
    t=math.tau*frame['p']
    yy,xx=np.indices((h,w))
    f=h/2/np.tan(np.deg2rad(frame['view']*.5))
    d=norm(sky[2]+sky[0]*((xx-w/2)/f)[...,None]+sky[1]*((h/2-yy)/f)[...,None])
    D=np.linalg.norm(eye)
    up=norm(eye)
    dip=np.arccos(R/D)
    half=-d@eye
    out=np.zeros((h,w,3),dtype='f8')+np.array([2,3,6])
    for k,r in [('T',R),('C',R*(1+5.25/6371))]:
        sq=half**2-D**2+r*r
        good=(sq>0)&(half>0)
        pos=(eye+(half-np.sqrt(np.clip(sq,0,None)))[...,None]*d)/r
        alpha=(np.arctan2(pos[...,0],pos[...,1])+t)*N/math.tau
        beta=np.arcsin(np.clip(-pos[...,2],-1,1))/latLimit
        idx=np.floor(alpha+.5)
        left=alpha-idx+.5
        j=np.linspace(-1,1,8192)
        z=np.interp(beta,.335*j+.665*j**3,j)
        for i in np.unique(idx[good]):
            test=(idx==i)&good
            scale=1 if k=='T' else .5
            v=((1-z[test])*508+4)*scale-.5
            u=(left[test]*1016+4)*scale-.5
            q=planet(int(i)%N,k)
            layer=np.stack([map_coordinates(q[...,c],[v,u],order=1) for c in range(4)],axis=1)
            out[test]=mix(out[test],layer[:,:3],layer[:,3]/255)
    # approximate GPU rendering of the dynamic limb
    span=365
    step=R/6371
    horizon=-span*np.tan(dip)
    gradient=D*np.sin(dip)*np.cos(dip)**2/(span*step)
    thickness=min(170/gradient,-.92*horizon,(horizon-np.sqrt(R*R-span*span)+D-7)*144/111)
    ymax=horizon+thickness
    ymin=horizon-thickness*111/144
    projected=d@up
    tangent=norm(d-projected[...,None]*up)
    y=span*projected/np.sqrt(1-projected*projected)
    normsolar=(up@sun)*cos(dip)+(tangent@sun)*sin(dip)
    a=np.clip((ymax-y)/(ymax-ymin),0,1)
    idx=np.clip(np.rint((normsolar+.38)*255/.76),0,255).astype('i')
    import fx
    data=fx.air()
    profile=data[idx,np.rint(a*255).astype('i')]
    out=mix(out,profile[...,:3],profile[...,3]*.97/255)
    return np.uint8(np.clip(out,0,255))
def draw(jobs,key='S1',name='sample',cols=2):
    tex()
    for i,data in enumerate(jobs):
        data['name']=name+str(i)
    (Q/'review.json').write_text(json.dumps(dict(w=w,h=h,frames=jobs)),encoding='utf-8')
    subprocess.run(['node',str(HERE/'ship.cjs'),key],check=True)
    im=Image.new('RGB',(cols*w,math.ceil(len(jobs)/cols)*h))
    for i,data in enumerate(jobs):
        ship=np.frombuffer((Q/(data['name']+'.raw')).read_bytes(),dtype='u1').reshape(h,w,4)
        land=earth(data)
        comp=np.where(ship[:,:,3:]>0,ship[:,:,:3],land)
        im.paste(Image.fromarray(comp),((i%cols)*w,(i//cols)*h))
    im.save(Q/(name+'.png'))
if __name__=='__main__':
    draw([pose(p,ex,275-29*p) for p in [.04,.25,.376,.79,.881,.96] for ex in [False,True]])
