"""Folded shell panels derived from the flight LOD1 radii, axial welds and material atlases.
Independent closed volumes. The center of each part is its simulation origin.
"""
from place import *
import random
from math import tau,pi,sin,cos
d=lib/'RF'
d.mkdir(exist_ok=True)
panels=[]
def panel(series,material,radius,width,height,seed):
    rng=random.Random(seed)
    nu,nv=26,14
    wrinkle=rng.random()*6.28
    length=width*radius
    def noise(n,k=1.):
        return (np.array([rng.gauss(0,1) for _ in range(n)])+.5*np.sin(np.arange(n)*1.4))*k
    e0=noise(nv+1,.43);e1=noise(nv+1,.56)
    q0=noise(nu+1,.32);q1=noise(nu+1,.41)
    v,u=np.indices((nv+1,nu+1),dtype='d')
    u=u/nu;v=v/nv
    # Flare at the parted seams. The second skin follows the same deformation.
    u1=u+(e0[:,None]*(1-u)**4+e1[:,None]*u**4)/length
    v1=v+(q0[None,:]*(1-v)**4+q1[None,:]*v**4)/height
    phi=(u1-.5)*width
    bend=phi+.073*np.sin(2.2*phi+wrinkle)*(v1-.5)
    fold=.29*(np.sin(5*phi+wrinkle+v)+.41*np.sin(15*phi+v*3))
    dent=-1.7*np.exp(-20*((u-.62)**2+.34*(v-.65)**2))+.47*v1*np.cos(u1*13+wrinkle)
    curl=(np.exp(-u*8)*np.sin(1.5*v+wrinkle)+np.exp((u-1)*9)*np.cos(3*v-wrinkle))*1.84
    z0=radius+fold+dent+curl
    pos=np.stack((z0*np.sin(bend),height*(v1-.5)+.61*np.sin(6*u+wrinkle)+(v-.5)*.72*np.cos(5*u),z0*np.cos(bend)),axis=-1)
    pos-=np.array([0,0,radius])
    unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
    dv,du=np.gradient(pos,axis=(0,1))
    norm=unit(np.cross(du,dv))
    assert np.isfinite(pos).all()
    t=.17 if 'Ceramic' in material else .082
    coords=[pos+norm*(t*.5),pos-norm*(t*.5)]
    vertices=np.concatenate([a.reshape(-1,3) for a in coords])
    nn=(nu+1)*(nv+1)
    faces=[]
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i
            b,c,e=a+1,a+nu+2,a+nu+1
            faces.extend([[a,b,c],[a,c,e],[nn+c,nn+b,nn+a],[nn+e,nn+c,nn+a]])
    edge=[*range(nu),*range(nu,nn-1,nu+1),*range(nn-1,nn-1-nu,-1),*range(nn-1-nu,0,-nu-1)]
    for i,k in enumerate(edge):
        j=edge[(i+1)%len(edge)]
        faces.extend([[j,k,k+nn],[j,k+nn,j+nn]])
    faces=np.array(faces,dtype='<u4')
    assert len(set(tuple(x) for x in np.sort(np.stack([faces,np.roll(faces,-1,axis=1)],-1).reshape(-1,2),1)))*2==len(faces)*3
    uvbox=(.045,.16,.89,.384) if 'Ceramic' in material else (.02,.018,.335,.226)
    if 'Ceramic' in material:uvbox=(.033,.74,.325,.24)
    x,y,w,h=uvbox
    if 'Shell' in material:h=.238*max(1,round(height/6.42))
    uv=np.stack((x+u*w,y+(1-v)*h),axis=-1).reshape(-1,2)
    uv=np.concatenate((uv,uv))
    vi=faces.ravel()
    tri=vertices[faces]
    normals=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    assert np.min(np.linalg.norm(normals,axis=-1))>.9
    tn=unit(tri[:,1]-tri[:,0])
    na=norm.reshape(-1,3)
    norms=np.repeat(normals,3,axis=0)
    flat=12*nu*nv
    norms[:flat]=np.concatenate([na,-na])[vi[:flat]]
    a,b=vertices.min(0),vertices.max(0)
    mid=.5*(a+b)
    arr=np.concatenate(((vertices-mid)[vi],norms,uv[vi]),axis=1).astype('<f4')
    packed=np.full((len(vi),40),255,'u1')
    packed[:,:32]=arr.view('u1')
    packed[:,32:35]=np.round(np.repeat(tn,3,axis=0)*127).astype('i1').view('u1')
    packed[:,35]=127
    block,im=np.unique(packed.view('V40').ravel(),return_inverse=True)
    name=f'{series}_{seed%10}'
    (d/(name+'.mesh')).write_bytes(b'version 2.00\n'+struct.pack('<HBBII',12,40,12,len(block),len(faces))+block.tobytes()+im.astype('<u4').tobytes())
    panels.append(dict(name=name,mat=material,ctr=mid.tolist(),size=(b-a).tolist(),pivot=mid.tolist(),tri=len(faces),vert=len(block)))
for tag,mat,h in [('L','B23_Shell',12.78),('U','B23_Shell',19.21),('H','B23_Shell',6.39),('S','S43_Steel',6.36),('C','S43_Ceramic',6.36)]:
    for i in range(4):panel('Skin_'+tag,mat,15.75,pi/2,h,1570+10*len(panels)+i)
assert len(panels)==len(set(r['name'] for r in panels))
(p/'RF.json').write_text(json.dumps(panels,indent=1))
print('Folded hull',len(panels),sum(r['tri'] for r in panels))

