"""Convoy high-detail geometry. Metres in right-handed east/up/south axes.
Exports one instancing library shared by Studio, the inspection file and FBX."""
from packing import *
from math import pi,cos,sin
from collections import OrderedDict
from PIL import Image, ImageDraw
storage=p.parent/'convoy'
storage.mkdir(exist_ok=True)
assets=storage/'assets'
assets.mkdir(exist_ok=True)
swatches=[
    ('coal','161c24',.51,.48),('soot','212127',.87,.02),('tread','35373c',.86,.01),('dark','34404d',.49,.72),
    ('grey','677280',.46,.69),('alloy','aab6c2',.37,.79),('chrome','d9e1e6',.24,.9),('chalk','f3f6ee',.4,.21),
    ('blue','34485c',.48,.46),('platform','c4c6bc',.55,.45),('trim','838d99',.48,.7),('yellow','f6b345',.49,.33),
    ('red','a42020',.41,.13),('glass','213343',.15,.34),('silver','c8c9cb',.46,.75),('brass','dda869',.32,.68),
    ('white','edf3f4',.32,.28),('liner','101622',.48,.26),('gasket','1a1c1c',.68,.02),('floor','484d57',.59,.63),
    ('chassis','626f7f',.46,.53),('vent','303639',.55,.38),('ox','997769',.63,.46),('amber','eca52b',.38,.21),
    ('ring','444c57',.41,.65),('black','101722',.26,.41),('green','51968b',.47,.34),('bolt','b0b6bb',.38,.73),
    ('stripe','f0ce50',.55,.22),('safe','f3f3f2',.38,.25),('mesh','696a68',.52,.69),('grate','686b73',.55,.75)
]
pal={s[0]:i for i,s in enumerate(swatches)}
def texture():
    n=64
    color=np.empty((n*4,n*8,3),np.uint8)
    rough=np.zeros(color.shape[:2],np.uint8)
    metal=rough.copy()
    normal=color.copy()
    rng=np.random.default_rng(83)
    y,x=np.mgrid[:n,:n]
    for i,(name,code,r,m) in enumerate(swatches):
        row=i//8;col=i%8
        q=np.s_[row*n:(row+1)*n,col*n:(col+1)*n]
        base=np.array(list(bytes.fromhex(code)),dtype=float)*np.ones((n,n,3))
        nick=rng.normal(0,2.7,(n,n))
        band=rng.normal(0,1.5,(n,1))+np.sin(x*.193)*1.4
        dx,dy=rng.normal(0,1.2,(2,n,n))
        if name in ('stripe','safe'):
            base[(((x+y//2)//11)%2)==0]=[43,44,46] if name=='stripe' else [185,36,37]
        if name in ('grate','mesh','vent'):
            h=(((x+y)%8<3)|((y-x)%8<3)) if name=='grate' else ((y%6<=1)|(x%6<=1)) if name=='mesh' else (y%6<3)
            base[~h]*=.28
            a,b=np.gradient(h.astype(float))
            dx+=b*45;dy+=a*45
        if name in ('ring','alloy','platform','chassis','dark'):
            streak=np.sin(x/5)*2+np.sin(y/15)*2+np.cos(y/8)*1.8
            band+=streak.mean(axis=1)[:,None];dx+=streak
        color[q]=np.clip(base+(nick+band)[...,None],0,255)
        normal[q]=np.clip(np.stack([128+dx,128+dy,255-(dx*dx+dy*dy)/256],axis=2),0,255)
        metal[q]=np.clip(m*255+nick*.35,0,255)
        rough[q]=np.clip(r*255+nick*1.75+band,0,255)
    for name,im in zip(('BaseColor','Normal','Roughness','Metallic'),(color,normal,rough,metal)):
        Image.fromarray(im).save(assets/f'GroundSupport_{name}.png',compress_level=9)

X,Y,Z=np.eye(3)
O=np.zeros(3)
def arr(v):return np.array(v,float)
def norm(v):
    l=np.linalg.norm(v)
    assert l>1e-8
    return v/l
def radial(phi):
    return X*cos(phi)-Z*sin(phi),Y,X*sin(phi)+Z*cos(phi)
def axes(d):
    a=norm(arr(d))
    b=norm(np.cross(a,Y if abs(a[1])<.88 else X))
    return b,np.cross(a,b),a
class Mesh:
    def __init__(self,name,group='Carrier'):
        self.name=name;self.group=group;self.data=[]
    def face(self,verts,mat,want,normals=None,uv=None):
        verts=arr(verts)
        if uv is None:uv=([(0,0),(1,0),(1,1),(0,1)] if len(verts)==4 else [(0,0),(1,0),(.5,1)])
        if normals is None:normals=[want]*len(verts)
        i=pal[mat]
        uv=((arr(uv)*.87+.065)+[i%8,i//8])/[8,4]
        pts=np.column_stack([verts,normals,uv])
        if np.dot(np.cross(verts[1]-verts[0],verts[2]-verts[0]),want)<0:
            pts=pts[::-1]
        for i in range(1,len(pts)-1):self.data.append(pts[[0,i,i+1]])
    def box(self,p0,size,mat,basis=(X,Y,Z)):
        loc=arr(p0)
        for j in range(3):
            k=(j+1)%3;h=(j+2)%3
            sx=basis[k]*size[k]*.5;sy=basis[h]*size[h]*.5
            for sign in [-1,1]:
                n=basis[j]*sign
                q=loc+n*size[j]*.5
                self.face([q-sx-sy,q+sx-sy,q+sx+sy,q-sx+sy],mat,n)
    def beam(self,a,b,w,h,mat):
        d=arr(b)-a
        self.box((arr(b)+a)*.5,(w,h,np.linalg.norm(d)),mat,axes(d))
    def rod(self,a,b,r,mat,n=10,caps=True):
        d=arr(b)-a
        u,v,w=axes(d)
        loop=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n+1)]
        for e,f in zip(loop,loop[1:]):
            self.face([a+e*r,a+f*r,b+f*r,b+e*r],mat,norm(e+f),[e,f,f,e])
            if caps:
                self.face([a,a+f*r,a+e*r],mat,-w)
                self.face([b,b+e*r,b+f*r],mat,w)
    def disk(self,center,axis,r,width,mat,n=12):
        self.rod(center-axis*width*.5,center+axis*width*.5,r,mat,n)
    def hoop(self,c,ro,ri,y1,y2,mat,n=60):
        def p(a,r,h):return c+radial(a)[2]*r+Y*h
        for i in range(n):
            a,b=2*pi*i/n,2*pi*(i+1)/n
            v=radial((a+b)/2)[2]
            for r,s in [(ro,1),(ri,-1)]:
                self.face([p(a,r,y1),p(b,r,y1),p(b,r,y2),p(a,r,y2)],mat,v*s)
            for h,s in [(y2,1),(y1,-1)]:
                self.face([p(a,ri,h),p(b,ri,h),p(b,ro,h),p(a,ro,h)],mat,Y*s)
    def export(self):
        z=np.array(self.data)
        assert z.ndim==3 and z.shape[1:]==(3,8) and z.shape[0]<=20000,(self.name,z.shape)
        tri=z[:,:,:3]
        normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        assert np.all(np.sum(normals*z[:,:,3:6].mean(axis=1),axis=1)>1e-10)
        block=tri.reshape(-1,3)
        _,ix=np.unique(block.round(6),axis=0,return_inverse=True)
        assert len(np.unique(np.sort(ix.reshape(-1,3)),axis=0))==len(tri),self.name
        center=(block.max(0)+block.min(0))*.5
        size=np.ptp(block,axis=0)
        np.savez_compressed(assets/(self.name+'.npz'),tri=z.astype('<f4'),center=center)
        z[:,:,:3]=(z[:,:,:3]-center)*3.5
        buf=[];counts=[];indexes=[]
        for arr0 in (z[:,:,:3],z[:,:,3:6],z[:,:,6:]):
            flat=np.ascontiguousarray(arr0.reshape(-1,arr0.shape[-1]).round(6),dtype='<f4')
            vals,inv=np.unique(flat.view('V'+str(flat.strides[0])).ravel(),return_inverse=True)
            buf.append(vals.tobytes())
            indexes.append(inv)
            counts.append(len(vals))
        assert max(counts)<65535
        out=struct.pack('<4H',*counts,len(z))+b''.join(buf)+np.column_stack(indexes).astype('<u2').tobytes()
        (assets/(self.name+'.bin')).write_bytes(out)
        meta=[self.name,'GroundSupport',self.group,*rnd(center*3.5),*rnd(size*3.5),*rnd(-center*3.5)]
        print(self.name,len(z),counts[0],len(out))
        return meta
def packvehicles():
    idx=json.loads((assets/'library.json').read_text())
    maps=[]
    for path in sorted(assets.glob('GroundSupport_*.png')):
        im=np.array(Image.open(path))
        c=3 if im.ndim==3 else 1
        maps.append(blob(path.stem,struct.pack('<HHB',im.shape[1],im.shape[0],c)+im.tobytes()))
    return folder('GroundStock',folder('Maps',''.join(maps))+folder('Fleet',item('StringValue','Manifest',
        txt('Value',json.dumps(idx,separators=(',',':'))))+''.join(blob(i[0],(assets/(i[0]+'.bin')).read_bytes()) for i in idx)))

SEAT=6.21
TRACK=3.42
ROW=[1.26*(i-5.5) for i in range(12)]
def make_collar():
    m=Mesh('BTR_Cradle')
    m.hoop(O,6.093,5.235,1.95,2.14,'coal',80)
    m.hoop(O,6.02,5.30,2.13,5.69,'ring',80)
    for y in (2.17,2.40,5.32,5.67):
        m.hoop(O,6.105,5.885,y-.057,y+.057,'dark',80)
    m.hoop(O,6.14,5.17,5.70,5.855,'alloy',80)
    m.hoop(O,5.36,5.14,5.84,5.94,'dark',80)
    # Twenty supports land on the exposed skirt rim between the outer bells.
    for i in range(20):
        u,v,w=base=radial(pi*i/10)
        m.box(w*5.087+Y*5.96,(.485,.409,1.545),'dark',base)
        m.box(w*4.75+Y*6.169,(.454,.082,1.175),'alloy',base)
        m.box(w*4.55+Y*6.203,(.422,.014,.42),'soot',base)
        m.box(w*5.78+Y*4.04,(.162,3.41,.675),'grey',base)
        m.box(w*6.112+Y*3.988,(.188,3.25,.09),'grey',base)
        for h in [2.61,3.83,5.12]:
            m.disk(w*6.164+Y*h,w,.043,.035,'bolt',8)
        a=pi*(i+.5)/10
        u,v,w=base=radial(a)
        if i%4==1:
            m.box(w*6.025+Y*3.8,(1.135,2.43,.077),'coal',base)
            m.box(w*6.07+Y*3.8,(1.02,2.21,.056),'chassis',base)
            m.box(w*6.106+Y*4.33,(.78,.79,.038),'vent',base)
            m.box(w*6.115+Y*3.28,(.735,.165,.042),'stripe',base)
        else:
            m.box(w*6.032+Y*3.79,(1.225,2.537,.046),'ring' if i%2 else 'dark',base)
        m.box(w*6.112+Y*2.175,(.549,.103,.038),'safe',base)
    return m
def make_catwalk():
    m=Mesh('BTR_Catwalk')
    for i in range(40):
        a=pi*i/20
        u,v,w=base=radial(a)
        q=w*6.064
        b=radial(a+pi/20)[2]*6.064
        m.rod(q+Y*5.807,q+Y*6.937,.036,'chalk',8)
        m.box(q+Y*5.94,(.105,.234,.127),'platform',base)
        for h in [6.365,6.891]:m.rod(q+Y*h,b+Y*h,.032,'chalk',8)
        if i%4==0:
            m.box(q+Y*5.35,(.24,.18,.17),'alloy',base)
            m.box(q+Y*5.35+w*.093,(.163,.125,.036),'amber',base)
            m.rod(w*5.21+Y*5.88,w*5.21+Y*6.24,.086,'black',10)
            m.rod(w*5.11+Y*6.24,w*5.35+Y*6.24,.096,'coal',10)
        if i%10==0:
            m.rod(w*5.805+Y*5.79,w*5.805+Y*7.87,.041,'alloy',8)
            m.box(w*5.805+Y*7.85,(.526,.326,.205),'coal',base)
            m.box(w*5.689+Y*7.85,(.455,.263,.063),'white',base)
    for k in [-1,1]:
        for h in [-.303,.303]:
            pt=X*h+Z*k*6.14
            m.rod(pt+Y*1.75,pt+Y*6.9,.035,'chalk',8)
        for i in range(15):
            c=Z*k*6.14+Y*(1.84+i*.284)
            m.rod(c-X*.303,c+X*.303,.024,'alloy',8)
        for i in range(4):
            c=Z*k*6.12+Y*(2.1+i*.937)
            m.rod(c,c+Z*k*.13,.059,'grey',8)
    return m
def make_module(k):
    m=Mesh('SPMT_West' if k<0 else 'SPMT_East','Platform')
    c=X*(k*TRACK)
    m.box(c+Y*1.233,(2.887,.495,15.305),'chassis')
    m.box(c+Y*1.502,(2.99,.102,15.61),'floor')
    for s in [-1,1]:
        side=c+X*(s*1.436)
        m.box(side+Y*1.151,(.12,.31,15.603),'platform')
        m.box(side+Y*1.427,(.08,.056,15.624),'coal')
        for z in ROW:
            q=side+Z*z
            m.box(q+X*s*.07+Y*1.189,(.028,.18,.798),'dark')
            m.box(q+X*s*.077+Y*1.35,(.03,.076,.654),'safe')
            for h in [-.475,.475]:
                m.disk(q+X*s*.09+Y*1.18+Z*h,X,.055,.065,'silver',8)
    for z in ROW:
        m.box(c+Y*1.566+Z*z,(2.69,.046,.068),'trim')
        m.disk(c+Y*.976+Z*z,Y,.459,.24,'coal',12)
        m.beam(c+X*1.38+Z*z+Y*.971,c-X*1.38+Z*z+Y*.971,.181,.159,'grey')
    for s in [-1,1]:
        end=c+Z*(s*7.89)
        m.box(end+Y*1.251,(2.88,.535,.508),'alloy')
        m.box(end+Y*1.24+Z*(s*.263),(2.773,.26,.04),'stripe')
        m.box(end+Y*1.02+Z*(s*.273),(2.962,.132,.27),'dark')
        m.box(c+Z*(s*7.02)+Y*1.869,(2.16,.66,1.268),'chassis')
        m.box(c+Z*(s*7.02)+Y*2.228,(2.237,.083,1.324),'platform')
        m.box(c+Z*(s*7.684)+Y*1.916,(1.984,.404,.075),'vent')
        for w in [-1,1]:
            loc=end+X*(w*1.19)
            m.box(loc+Y*1.372+Z*(s*.294),(.3,.105,.11),'amber')
            m.disk(loc+Y*1.017+Z*(s*.435),Z,.113,.138,'coal',14)
            m.disk(loc+Y*1.017+Z*(s*.517),Z,.055,.12,'brass',12)
            m.rod(loc+Y*1.506,loc+Y*2.375,.037,'alloy',10)
            m.disk(loc+Y*2.385,Y,.08,.106,'amber',10)
        for j in [-.66,0,.66]:
            q=c+X*j+Z*(s*7.69)
            m.box(q+Y*1.901,(.065,.458,.11),'platform')
    return m
def wheelset():
    m=Mesh('SPMT_Axle','Wheel sets')
    m.disk(O,X,.127,2.57,'dark',12)
    for k in [-1,1]:
        m.disk(X*.439*k,X,.175,.243,'grey',12)
        for x in [.749,1.145]:
            q=X*x*k
            m.disk(q,X,.451,.341,'soot',18)
            m.disk(q,X,.47,.255,'tread',20)
            for h in [-.054,.054]:m.disk(q+X*h,X,.473,.026,'gasket',20)
            m.disk(q,X,.284,.357,'alloy',18)
            m.disk(q,X,.222,.393,'chassis',16)
            m.disk(q,X,.12,.425,'alloy',12)
        for n in range(6):
            q=X*(1.348*k)+VEC(n,.168)
            m.disk(q,X,.027,.046,'bolt',6)
    return m
def VEC(i,r):
    return (Y*cos(i*pi/3)+Z*sin(i*pi/3))*r

def pickup(patrol=False):
    m=Mesh('Patrol' if patrol else 'Pilot','Escorts')
    coat='black' if patrol else 'white'
    m.box(Y*.50,(1.60,.29,5.43),'gasket')
    m.box(Y*.75,(1.958,.322,5.60),coat)
    m.box(Y*.999+Z*.197,(1.977,.347,5.18),coat)
    m.box(Y*1.206+Z*2.09,(1.936,.113,1.33),coat)
    m.box(Y*1.271+Z*2.044,(1.133,.064,.81),coat)
    m.box(Y*1.165-Z*1.903,(1.754,.037,1.58),'liner')
    m.box(Y*1.05-Z*2.74,(1.98,.37,.142),coat)
    m.box(Y*1.16-Z*2.814,(.656,.076,.042),'coal')
    m.box(Y*.56-Z*2.868,(2.05,.181,.263),'chrome')
    m.box(Y*.56+Z*2.828,(2.064,.202,.198),'alloy')
    m.box(Y*.923+Z*2.788,(1.226,.465,.081),'black')
    for i in range(4):
        m.box(Y*(.748+i*.105)+Z*2.842,(1.157,.032,.027),'chrome')
    m.box(Y*.942+Z*2.888,(.275,.119,.069),'blue')
    for k in [-1,1]:
        m.box(X*(k*.815)+Y*1.065+Z*2.818,(.341,.226,.082),'chrome')
        m.box(X*(k*.832)+Y*.855+Z*2.822,(.313,.069,.077),'amber')
        m.box(X*(k*.766)+Y*.538+Z*2.939,(.226,.066,.042),'glass')
        m.box(X*(k*.907)+Y*.981-Z*2.818,(.136,.395,.08),'red')
        m.box(X*(k*.906)+Y*.989-Z*2.867,(.129,.075,.028),'white')
        m.box(X*(k*.946)+Y*1.180-Z*1.91,(.102,.131,1.614),coat)
        m.box(X*(k*.947)+Y*1.263-Z*1.91,(.132,.041,1.617),'gasket')
        m.box(X*(k*.989)+Y*.539+Z*.068,(.172,.097,2.917),'coal')
        m.box(X*(k*.992)+Y*.607+Z*.068,(.171,.026,2.938),'chrome')
        m.box(X*(k*.996)+Y*.878+Z*.139,(.035,.567,2.38),'white')
        if patrol:m.box(X*(k*1.016)+Y*.918+Z*.14,(.014,.075,2.34),'dark')
        for z0 in [-.457,.714]:
            m.box(X*(k*1.015)+Y*1.037+Z*(z0-.379),(.049,.04,.174),'dark')
        m.box(X*(k*1.018)+Y*.891+Z*.164,(.011,.522,.024),'grey')
        m.box(X*(k*.946)+Y*.87+Z*1.84,(.104,.259,.716),coat)
        m.beam(X*(k*.934)+Y*1.231+Z*1.213,X*(k*1.16)+Y*1.338+Z*1.23,.069,.067,'black')
        m.box(X*(k*1.174)+Y*1.399+Z*1.225,(.197,.148,.151),'black')
        m.box(X*(k*1.174)+Y*1.399+Z*1.148,(.172,.115,.02),'alloy')
        for z0 in [-1.792,1.902]:
            center=X*k*.898+Y*.425+Z*z0
            m.box(center+Y*.09,(.23,.528,.93),'gasket')
            for j in range(8):
                a=j*pi/8;b=(j+1)*pi/8
                arc=lambda th:center+X*(k*.111)+Y*(.488*sin(th))+Z*(.488*cos(th))
                m.beam(arc(a),arc(b),.102,.096,coat)
        a,b,c,d=[X*k*x+Y*y+Z*z0 for x,y,z0 in [(.962,1.173,-1.002),(.962,1.173,1.511),(.793,1.903,.965),(.793,1.903,-.876)]]
        m.face([a,b,c,d],'glass',X*k)
        m.beam(a,d,.122,.095,coat)
        m.beam(b,c,.108,.098,coat)
        m.beam(d,c,.095,.089,coat)
        m.beam(a+(b-a)*.452,d+(c-d)*.521,.078,.131,'black')
    for rear in [False,True]:
        zbot,ztop=(-1.00,-.875) if rear else (1.515,.961)
        v=[X*x+Y*y+Z*z0 for x,y,z0 in [(-.96,1.17,zbot),(.96,1.17,zbot),(.79,1.9,ztop),(-.79,1.9,ztop)]]
        m.face(v,'glass',norm((Y*abs(zbot-ztop)+Z*(.73 if not rear else -.73))))
    m.box(Y*1.898+Z*.04,(1.66,.098,1.886),coat)
    m.box(Y*1.947+Z*.04,(1.545,.056,1.761),coat)
    m.box(Y*2.019,(1.456,.091,.29),'coal')
    m.rod(X*.61+Y*1.931-Z*.641,X*.606+Y*2.73-Z*.772,.016,'dark',7)
    for k in [-1,1]:
        m.box(Y*2.102+X*k*.475,(.472,.103,.275),'red' if k==1 and patrol else 'blue' if patrol else 'amber')
    return m
def tire():
    m=Mesh("Pickup_Axle","Wheel sets")
    m.disk(O,X,.091,1.77,'black',10)
    for k in [-1,1]:
        c=X*.921*k
        m.disk(c,X,.398,.309,'soot',20)
        m.disk(c,X,.427,.263,'tread',20)
        m.disk(c,X,.229,.325,'alloy',20)
        m.disk(c,X,.182,.333,'dark',18)
        m.disk(c,X,.071,.377,'silver',12)
        for i in range(6):
            m.beam(c+X*.169*k+VEC(i,.052),c+X*.17*k+VEC(i,.204),.053,.045,'alloy')
    return m
def build():
    texture()
    meshes=[make_collar(),make_catwalk(),make_module(-1),make_module(1),wheelset(),pickup(),pickup(True),tire()]
    spec=[m.export() for m in meshes]
    (assets/'library.json').write_text(json.dumps(spec,indent=1))
    (assets/'instances.json').write_text(json.dumps({'axles':ROW,'trackOffset':TRACK,'seat':SEAT,'bell':SEAT-3.25},indent=1))
    print('Library size',len(packvehicles()))
if __name__=='__main__':build()



