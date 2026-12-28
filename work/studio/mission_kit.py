"""S43 orbital insert. Authored metres, Y up, aft-skirt pivot. Never mutates the local Studio asset pack."""
from place import *
import packing
from PIL import Image
from math import pi, sin, cos, sqrt
from scipy.ndimage import gaussian_filter
stage=p/'mission_parts'
stage.mkdir(exist_ok=True)
X,Y,Z=np.eye(3)
V=lambda *a:np.asarray(a,float)
UV=((0,0),(1,0),(1,1),(0,1))
# 16 materials share an atlas, including the back of each flexible blanket.
PV,FRAME,SPAR,MLI,SKIN,GRID,ANT,OPT,CABLE,BRONZE,STEEL,GAP,BOARD,CER,FOIL,BLACK=range(16)
specs=[
 ((25,54,112),.36,.31),((163,177,187),.36,.65),((43,51,63),.44,.63),((206,154,79),.39,.68),
 ((203,208,212),.45,.48),((91,101,112),.56,.28),((172,175,171),.66,.26),((31,110,148),.2,.67),
 ((178,79,34),.51,.27),((193,127,71),.4,.62),((140,150,155),.31,.78),((36,40,46),.64,.28),
 ((47,80,76),.56,.17),((236,232,210),.59,.16),((130,136,145),.32,.71),((23,26,32),.68,.19)]
maps=('BaseColor','Normal','Roughness','Metallic')
def atlas():
    n=512
    rng=np.random.default_rng(16043)
    y,x=np.mgrid[:n,:n]/n
    def frac(q):return np.abs((q+.5)%1-.5)
    def gr(a,b,width):return (frac(x*a)<width)|(frac(y*b)<width)
    def field(size):
        f=gaussian_filter(rng.normal(size=x.shape),size,mode='wrap')
        return f/(f.std()+1e-7)
    result=[np.zeros((n*4,n*4,k),'u1') for k in (3,3,1,1)]
    for i,(rgb,rou,met) in enumerate(specs):
        fine=field(.52); noise=field(5)
        col=np.zeros((*x.shape,3))+rgb
        height=fine*.023+noise*.06
        rough=np.full_like(x,rou)+fine*.025
        metal=np.full_like(x,met)
        variance=2*fine+noise
        if i==PV:
            cell=np.floor(x*16)+16*np.floor(y*7)
            col+=np.sin(cell[...,None]*325.11)*[4,7,13]
            col+=np.sin(y[...,None]*1700)*[5,5,5]
            track=(frac(y*28)<.042)
            col[track]=[77,109,163]
            rim=gr(16,7,.038)
            col[rim]=[119,149,193]
            seam=gr(16,7,.019)
            col[seam]=[17,26,50]
            height[seam]-=.77
            for b in (.006,.994):
                sel=np.abs(y-b)<.004
                col[sel]=[179,180,169];metal[sel]=.7
            height*=.55
        elif i in (GRID,ANT,BOARD):
            a,b=(24,24) if i==ANT else ((8,16) if i==GRID else (8,6))
            channel=gr(a,b,.046)
            col[channel]*=.69;height[channel]-=.4
            col[gr(a//4,b//2,.014)]*=.71
            channel=(frac(x*4)<.021)|(frac(y*4)<.024)
            if i!=BOARD:
                col[channel]=np.array(rgb)*1.11
                rivet=(frac(x*8)**2+frac(y*8)**2)<.075**2
                col[rivet]*=.48;height[rivet]*=.04
            else:
                copper=(frac(y*42)<.082)&(frac(x*9)<.37)
                col[copper]=[179,139,71];metal[copper]=.8
        elif i in (MLI,FOIL):
            k=np.abs(field(8))*.64+np.abs(field(27))*.46+fine*.035
            height+=k*2.4
            variance+=k*29-21
            rough+=k*.06
        elif i==OPT:
            r=np.hypot(x-.5,y-.5)
            col*=np.clip(.5+1.9*r,.3,1.2)[...,None]
            col[(r>.38)&(r<.42)]=[128,204,226]
            col+=np.exp(-((x-.36)**2+(y-.28)**2)*172)[...,None]*[90,100,96]
        else:
            variance+=rng.normal(0,2,(n,1))
            if i in (SKIN,FRAME,STEEL):
                div=gr(2,4,.004);height[div]-=.32;col[div]*=.84
            if i==GAP:
                col[(frac(x*18)<.1)]*=.64;height+=np.cos(x*36*pi)*.16
            if i in (SPAR,BLACK):
                col[(frac((x+y)*46)<.28)]+=4
        dy,dx=np.gradient(height)
        normals=np.stack((-dx,dy,np.ones_like(x)),axis=2)
        normals=normals/np.linalg.norm(normals,axis=2)[...,None]
        row,colidx=divmod(i,4)
        for dst,src in zip(result,[col+variance[...,None],(normals+1)*127.5,rough[...,None]*255,metal[...,None]*255]):
            dst[row*n:(row+1)*n,colidx*n:(colidx+1)*n]=np.clip(np.rint(src),0,255).astype('u1')
    for suffix,data in zip(maps,result):
        Image.fromarray(data.squeeze()).save(stage/('V3_'+suffix+'.png'))
def orient(z):
    z=unit(z)
    x=unit(np.cross(Y if abs(z[1])<.97 else Z,z))
    y=np.cross(z,x)
    return np.array([x,y,z])
class Geo:
    def __init__(self):
        self.vertices=[]
        self.faces=[]
        self.solids=[]
    def face(self,pt,k,normals=None,tex=None):
        pt=np.array(pt)
        n=np.cross(pt[1]-pt[0],pt[2]-pt[0])
        assert np.linalg.norm(n)>1e-10
        idx=len(self.vertices)
        n=unit(n)
        if normals is None:normals=[n]*len(pt)
        assert np.dot(n,normals[0])>-.0001,(pt,n,normals[0])
        if tex is None:tex=UV
        for q,m,(u,v) in zip(pt,normals,tex):
            if k is not None:u,v=(k%4+.009+.982*u)*.25,(k//4+.009+.982*v)*.25
            self.vertices.append((*q,*m,u,v))
        for i in range(1,len(pt)-1):
            self.faces.append((idx,idx+i,idx+i+1))
    def box(self,c,s,k,basis=I,top=None):
        self.solids.append(len(self.vertices))
        x,y,z=np.asarray(basis)*(np.asarray(s)[:,None]/2)
        c=np.asarray(c)
        for a,b,n in ((x,y,z),(y,z,x),(z,x,y)):
            for t in (-1,1):
                d=c+n*t
                cap=top is not None and n is y and t==1
                self.face([d-t*a-b,d+t*a-b,d+t*a+b,d-t*a+b],top if cap else k,tex=((0,0),(0,1),(1,1),(1,0)) if cap else UV)
    def beam(self,a,b,w,k,h=None):
        a,b=np.array(a),np.array(b)
        self.box((a+b)/2,(w,h if h else w,np.linalg.norm(b-a)),k,orient(b-a))
    def rod(self,a,b,r,k,n=10,tip=None,rt=None):
        self.solids.append(len(self.vertices))
        a,b=np.array(a),np.array(b)
        u,v,w=orient(b-a)
        rt=r if rt==None else rt
        for i in range(n):
            e,g=2*pi*i/n,2*pi*(i+1)/n
            x=cos(e)*u+sin(e)*v
            y=cos(g)*u+sin(g)*v
            nx,ny=[unit(z+(r-rt)/np.linalg.norm(b-a)*w) for z in (x,y)]
            self.face([a+r*x,a+r*y,b+rt*y,b+rt*x],k,[nx,ny,ny,nx])
            t=[(.5,.5),(.5+.5*cos(e),.5+.5*sin(e)),(.5+.5*cos(g),.5+.5*sin(g))]
            self.face([b,b+rt*x,b+rt*y],tip if tip!=None else k,tex=t)
            self.face([a,a+r*y,a+r*x],k,tex=t)
    def save(self,name,mat='V3',pivot=(0,0,0),group='OrbitParts',studs=3.5):
        assert len(self.faces)<20000,(name,len(self.faces))
        path=stage/group/(name+'.mesh')
        path.parent.mkdir(exist_ok=True)
        if self.solids:path.with_suffix('.solids').write_text(json.dumps([*self.solids,len(self.vertices)]))
        data=np.array(self.vertices,'<f4')
        data[:,:3]*=studs
        mn=data[:,:3].min(axis=0);mx=data[:,:3].max(axis=0)
        center=(mn+mx)*.5
        data[:,:3]-=center
        assert np.all(np.isfinite(data))
        idx=np.array(self.faces,'<u4')
        tris=data[idx,:3]
        areas=np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)
        assert areas.min()>1e-9,(name,areas.min())
        assert np.allclose(np.linalg.norm(data[:,3:6],axis=1),1,atol=.00015)
        a=np.full((len(data),40),255,'u1');a[:,:32]=data.view('u1');a[:,32:36]=[127,0,0,127]
        path.write_bytes(b'version 2.00\n'+struct.pack('<HBBII',12,40,12,len(data),len(idx))+a.tobytes()+idx.tobytes())
        return dict(name=name,mat=mat,ctr=center.tolist(),pivot=(np.array(pivot)*studs).tolist(),size=(mx-mn).tolist(),tri=len(idx))
def bus():
    o=Geo();b=o.box
    b((0,0,0),(5.22,.144,3.56),GAP)
    b((0,-.092,0),(5.28,.048,3.60),FRAME)
    b((0,.086,0),(5.25,.048,3.52),FOIL)
    # Four flat backhaul apertures and the main, tiled phased-array deck.
    for i in (-1,1):
        for j in (-1,1):
            b((i*1.824,-.129,j*.826),(1.204,.026,1.336),CER)
            b((i*1.824,-.145,j*.826),(1.126,.012,1.254),ANT)
        b((i*.556,-.129,0),(1.082,.028,3.27),ANT)
        for j in range(4):
            b((i*1.18,.118,(j-1.5)*.81),(2.245,.026,.759),SKIN)
            b((i*1.18,.134,(j-1.5)*.81),(2.16,.012,.686),GRID)
        b((i*2.594,0,0),(.096,.24,3.64),SPAR)
        o.rod((i*2.735,0,-1.8),(i*2.735,0,1.8),.107,FRAME,12,tip=BRONZE)
        for j in range(9):
            z=(j-4)*.429
            b((i*2.49,.092,z),(.24,.085,.315),FRAME if j%3 else MLI)
            o.rod((i*2.735,0,z-.04),(i*2.735,0,z+.04),.13,SPAR,10)
            b((i*2.61,0,z),(.27,.19,.095),STEEL)
        b((0,0,1.786*i),(5.23,.263,.057),SKIN)
        b((0,0,1.827*i),(5.15,.116,.042),GAP)
        for j in (-1,0,1):
            # Six hooded optical inter-satellite terminals.
            x=j*1.881
            b((x,.003,1.743*i),(.412,.264,.184),MLI)
            o.rod((x,0,1.78*i),(x,0,1.878*i),.146,FRAME,18,rt=.132)
            o.rod((x,0,1.873*i),(x,0,1.959*i),.105,BLACK,18,OPT)
            o.rod((x,0,1.954*i),(x,0,1.964*i),.078,SPAR,18,OPT)
        for j in (-1,1):
            b((j*2.437,0,i*1.852),(.285,.236,.134),SPAR)
            b((j*2.437,0,i*1.922),(.201,.173,.027),BRONZE)
            for a in range(6):
                x=j*(.323+a*.248)
                b((x,0,i*1.84),(.051,.217,.038),FRAME)
                b((x,.119,i*1.667),(.128,.026,.174),BLACK if a%3 else BRONZE)
            b((j*.89,-.004,i*1.847),(.514,.159,.018),BOARD)
            for a in range(3):
                b((j*(.779+.124*a),.004,i*1.86),(.064,.093,.02),CER)
    for z in [-1.53,-.63,.63,1.53]:
        b((0,.131,z),(.102,.041,.18),MLI)
    return o.save('V3Bus')
def wing():
    o=Geo()
    # Four strips, lengthwise seams and full-width end batten.
    for i in range(4):
        z=(i-1.5)*.898
        for j in range(6):
            x=19*(j+.5)/6
            o.box((x,0,z),(19/6-.007,.024,.891),SPAR,top=PV)
            o.box((x,-.014,z),(19/6-.028,.01,.876),GRID)
        o.box((9.5,.002,z-.447),(19,.033,.014),STEEL)
    o.box((9.5,.002,1.795),(19,.033,.014),STEEL)
    for i in range(1,6):o.box((19*i/6,.003,0),(.038,.039,3.59),FRAME)
    for j in (-1,1):o.box((9.5,-.01,j*1.802),(19,.065,.055),SPAR)
    for x in (.033,18.967):
        o.box((x,-.012,0),(.066,.081,3.64),FRAME)
        for j in (-1,0,1):o.box((x,.031,j*1.745),(.062,.04,.126),MLI)
    return o.save('V3Blanket')
def inspector():
    o=Geo()
    o.box((-.66,.065,1.887),(.294,.161,.114),STEEL)
    o.rod((-.66,.066,1.91),(-.66,.066,1.981),.075,SPAR,16,OPT)
    for i in (-1,1):
        o.box((-.66+i*.279,.063,1.888),(.161,.129,.1),FRAME)
        for j in (-1,1):
            o.rod((-.66+i*.279+j*.03,.063,1.93),(-.66+i*.279+j*.03,.063,1.945),.025,BRONZE,10,CER)
    return o.save('V3Imager')

def imgblob(name,path,size=None):
    im=Image.open(path)
    if size and im.width>size:im=im.resize((size,size),Image.Resampling.LANCZOS)
    return packing.blob(name,struct.pack('<HHB',*im.size,len(im.getbands()))+im.tobytes())
def meshes(key):
    previous=packing.lib
    try:
        packing.lib=stage
        return packing.collection(key)
    finally:packing.lib=previous
def bundle(portable):
    from ground_kit import ground_bundle
    atlas=''.join(imgblob('V3_'+suffix,stage/('V3_'+suffix+'.png'),512 if suffix==maps[0] else 384 if suffix==maps[1] else 256) for suffix in maps)
    return folder('MissionDetails',meshes('OrbitParts')+atlas+ground_bundle(portable))

