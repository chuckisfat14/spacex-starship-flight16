from forge import *
from flaps import panelpoint,thick,inset,cross2,aero_points
import random
W0=R*tau/114
P=W0*sqrt(3)*.5
refs='P1 P2 P5 F1 F2 F3 E1'
rng=random.Random(430049)
# Coordinates across a full heat shield tile and down one staggered row.
hexuv=[(0,2/3),(-.5,1/3),(-.5,-1/3),(0,-2/3),(.5,-1/3),(.5,1/3)]
def rect(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def clean(p):
    q=[]
    for w in p:
        if not q or (w[0]-q[-1][0])**2+(w[1]-q[-1][1])**2>1.e-5:q.append(w)
    if len(q)>1 and (q[0][0]-q[-1][0])**2+(q[0][1]-q[-1][1])**2<=1.e-5:q=q[:-1]
    return q if len(q)>2 and area(q)>.0005 else []
def clip(p,poly):
    # Intersect the hexagon with each convex panel boundary. Narrow cut ends
    # are trimmed to avoid zero-length edges after export to single precision.
    for j,(x,y) in enumerate(poly):
        X,Y=poly[j-1]
        def sig(a):return (x-X)*(a[1]-Y)-(y-Y)*(a[0]-X)
        if not p:break
        out=[];a=p[-1];prev=sig(a)
        for b in p:
            v=sig(b)
            if (prev>=0)!=(v>=0):
                t=prev/(prev-v)
                out.append((lerp(a[0],b[0],t),lerp(a[1],b[1],t)))
            if v>=0:out.append(b)
            prev=v;a=b
        p=out
    return clean(p)
def atlas(px,py,j,row):
    v=1+((row+1329)%33)
    cx=1.0+(j+1197)%29+(v%2)*.5
    return ((cx+px)/32,(v+py)/36)
class Batch:
    def __init__(self,owner,label,ct='05_Heatshield'):
        self.pa=get(owner);self.ct=ct;self.start=self.pa.name+'_'+label;self.tiles=0;self.cut=0;self.parts=0;self.chunk=0
        self.m=Mesh(TILE)
    def flush(self):
        if not self.m.count:return
        self.parts+=1
        ob=self.m.emit(self.start+'_%02d'%self.parts,self.ct,None,self.pa,'detail',refs)
        ob['tile_islands']=self.chunk
        self.m=Mesh(TILE);self.chunk=0
    def fill(self,poly,mapper,bottom=.010,top=.044,scale=.988,jitter=.0016):
        if area(poly)<0:poly=poly[::-1]
        x,y=zip(*poly)
        for r in range(floor(min(y)) - 1,ceil(max(y))+2):
            for i in range(floor(min(x))-1,ceil(max(x))+1):
                xx=i+(r%2)*.5
                h=[(xx+u*scale,r+v*scale) for u,v in hexuv]
                p=clip(h,poly)
                if not p:continue
                if self.m.count+4*len(p)>17950:self.flush()
                high=top+rng.uniform(-jitter,jitter)
                rr=rng.randint(0,30);jj=rng.randint(0,29)
                roof=[atlas(u-xx,v-r,jj,rr) for u,v in p]
                hull=[[mapper(u,v,d) for u,v in p] for d in (bottom,high)]
                self.m.loft(hull,0,False,roof,roof)
                if len(p)!=6 or abs(area(p)-scale*scale)>.001:self.cut+=1
                self.tiles+=1;self.chunk+=1
    def stats(self):
        self.flush()
        return dict(cells=self.tiles,cut=self.cut,batches=self.parts)
def ribbon(m,fn,us,vs,depths,key=0,uv=None,smooth=True):
    # Parameters (u,v,d). Create a genuinely closed thin shell with a single UV set.
    rows=[]
    for t,d in enumerate(depths):
        grid=[m.vert([fn(u,v,d) for u in us]) for v in vs]
        for j in range(len(vs)-1):
            def uvf(i):return [uv(us[x],vs[y]) for x,y in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            m.band(grid[j],grid[j+1],key,smooth,False,uvf if uv else None)
        rows.append(grid)
    for side in [0,-1]:
        m.band(rows[0][side],rows[1][side],key,False,False)
        m.band([w[side] for w in rows[0]],[w[side] for w in rows[1]],key,False,False)
    return m
def mer(z):
    if z<START:return z-START
    if z<JOIN:return RAD*asin((z-START)/RAD)
    return mer_join+TIP*(asin(min(1,(z-H+TIP)/TIP))-theta)
theta=asin((JOIN-START)/RAD)
mer_join=theta*RAD
def invm(s):
    if s<0:return s+START
    if s<mer_join:return START+RAD*sin(s/RAD)
    return H-TIP+TIP*sin(theta+(s-mer_join)/TIP)
def sides(i):
    # The TPS cap goes around the entire tip, level on the lee side just above the hinge.
    # Outboard strips represent the different texture of the ablator visible in F2.
    if i<0:return [(PITCH*(-i-1),-i*PITCH,90)]
    A=NOSE[i];B=NOSE[i+1]
    if i<2:return [(A,B,102 if i==0 else 122)]
    if i<5:return [(A,B,101)]
    if i==5:return [(A,48.42,180),(48.42,B,180)]
    if i==6:return [(A,50.03,180),(50.03,B,180)]
    return [(A,51.20,180),(51.20,51.57,180),(51.57,51.83,180),(51.83,52.01,180),(52.01,52.078,180)]
def panel_data(lo,hi,extent):
    s0=mer(lo);s1=mer(hi)
    ny=(s1-s0)/P
    ncols=114 if hi<=START else max(6,2*round((pi*radius(invm((s0+s1)*.5)))/W0))
    dx=tau/ncols
    du=radians(extent)/dx
    def f(x,y,d):return skin(x*dx,invm(s0+y*P),d)
    return f,du,ny,dx
def limits(z,extent):
    # Outer black border steps in around aft hinge and at the base of the nose.
    if z<8.55:lim=106
    elif z<9.4:lim=106+6*(z-8.55)/.85
    elif z<12.35:lim=112
    elif z<14.50:lim=112-5*(z-12.35)/2.15
    elif z<=37.42:lim=107.
    elif z<38.95:lim=107+21*(z-37.42)/1.53
    elif z<41.96:lim=128
    elif z<46.66:lim=103
    else:lim=180
    return radians(max(extent,lim))
def backing(idx,level=0):
    m=Mesh(TRIM)
    for lo,hi,extent in sides(idx):
        def fn(u,z,d):
            # keep the black border square under the tips, with a controlled diagonal at base
            b=limits(z,extent) if idx<0 or idx<=1 else radians(103 if idx<5 else 180)
            return skin(u*b,z,d)
        zvals=sorted(set(arc(lo+.0018,hi-.0018,(4 if idx>=0 else 1) if level==0 else 2)+[w for w in [8.55,9.40,12.35,14.5,37.42,38.95] if lo+.0018<w<hi-.0018]))
        if 8<lo<15 or 7<hi<15 or 37<hi<40.5:
            zvals=sorted(set(zvals+arc(zvals[0],zvals[-1],12)[1:-1]))
            zvals=[a for j,a in enumerate(zvals) if j==0 or a-zvals[j-1]>.0001]
        ribbon(m,fn,arc(-1,1,(108 if extent<180 else 156) if not level else (54 if extent<180 else 80)),zvals,(-.003,.013),ABLATIVE)
        if idx==4:
            ribbon(m,lambda a,z,d:skin(a,z,d),arc(radians(100),radians(260),48 if not level else 32),[46.67,47.00,47.519],(-.004,.018),ABLATIVE)
    return m
def crown(level=0):
    m=Mesh(TILE)
    n=[32,24,16,12][level]
    rows=[]
    for z,d in [(52.075,.003),(52.075,.044),(52.092,.044),(52.0996,.044)]:
        rows.append(m.vert([skin(a,z,d) for a in arc(0,tau,n)[:-1]]))
    for i in range(len(rows)-1):m.band(rows[i],rows[i+1],smooth=True)
    m.face(rows[0][::-1]);m.face(rows[-1])
    return m
def sectionname(i):return hull_id(-i) if i<0 else nose_id(i)
def heat_section(i):
    owner=sectionname(i)
    lining=backing(i)
    lining.emit(owner+'_Underlay','05_Heatshield',None,owner,'detail','F2 F3 E1 P2')
    batch=Batch(owner,'TPS')
    for lo,hi,extent in sides(i):
        f,du,ny,dx=panel_data(lo,hi,extent)
        pad=.002 if extent<180 else .003
        # Pointed tiles with vertical edges, staggered half a tile every row.
        batch.fill(rect(-du+pad,.009,du-pad,ny-.009),f,jitter=.0011 if i<6 else .00045)
    if i==7:crown().emit(owner+'_Keystone','05_Heatshield',None,owner,'detail','P2 F1 F2')
    return batch.stats()
def flapmap(fw,s):
    x0=2.4 if fw else 5.
    z0=41.3 if fw else 0.
    p=[((x-x0)/W0,(z-z0)/P) for x,z in inset(blade(fw),.003)]
    def f(u,v,d):return panelpoint(fw,s,x0+W0*u,z0+P*v,-thick(fw)-d)
    return p,f
def armorskin(fw,s,level=0):
    m=Mesh(TILE)
    n=2 if fw else 3
    q=blade(fw);th=thick(fw)
    # Tiled leading- and outer-edge returns, a visible bright grid on the lee side.
    for j in (1,2):
        a,b=map(Vec,q[j:j+2]);edge=b-a
        outward=Vec((edge.y,-edge.x)).normalized()
        def fn(u,v,d):
            x,z=a+edge*u+outward*d
            return panelpoint(fw,s,x,z,lerp(-th-.037,th+.004,v))
        cnt=ceil(edge.length/W0)
        ribbon(m,fn,[.002,.998],[0,1],(-.015,.014),uv=lambda u,v:((1+u*cnt)/32,(2+v*1.28)/36),smooth=False)
    return m
def aero_tps(fw,s,level=0):
    # narrow wrap at the two hinge lines
    a=aero_points(fw,s,0);b=aero_points(fw,s,1)
    m=Mesh(TILE)
    for t0,t1 in [(0,.5),(.5,1)]:
        n=1 if fw else 3
        def fn(u,v,d):
            j=min(n-1,int(u))
            def fl(t):return Vec(a[t]).lerp(Vec(b[t]),v)
            return fl(j).lerp(fl(j+1),u-j)+Vec((.27*s,-1.,0))*d
        h=(b[0][2]-a[0][2])*(t1-t0)/P
        ribbon(m,fn,list(range(n+1)),[t0+.0001,t1-.0001],(-.003,.022),
               uv=lambda u,v:((2+u*1.17)/32,(1+h*(v-t0)/(t1-t0))/36),smooth=True)
    if not fw:
        def f(u,v,d):
            z=12.64+v*1.554
            x=4.423+(.56-.498*v)*u
            y=(-.55+.248*v)+(.46-.225*v)*u*u-d
            return (s*x,y,z)
        ribbon(m,f,[0,.333,.667,1],[0,.3,.6,1],(-.056,.008),uv=lambda u,v:((3+u*2.7)/32,(1+v*7.5)/36))
    return m
def flap_tps(fw,s):
    ob=flap_id(fw,s)
    f0,f=flapmap(fw,s)
    a=Batch(ob,'Tiles')
    # Black heat-resistant substrate prevents the steel core shining through gaps.
    m=Mesh(TRIM)
    m.loft([[f(x,y,d) for x,y in f0] for d in [-.005,.012]],ABLATIVE)
    m.emit(ob+'_Blanket','05_Heatshield',None,ob,'detail','P2 P5 F1 F2')
    a.fill(f0,f,.009,.044)
    armorskin(fw,s).emit(ob+'_LeadingEdge','05_Heatshield',None,ob,'detail',refs)
    sid='S43_'+('Fore' if fw else 'Aft')+'Aero_'+getside(s)
    aero_tps(fw,s).emit(sid+'_Seal','05_Heatshield',None,sid,'detail',refs)
    return a.stats()
def heat_all():
    result={}
    for i in list(range(-21,-2))+list(range(8)):
        result[sectionname(i)]=heat_section(i)
    for fw in (True,False):
        for s in (-1,1):
            result[flap_id(fw,s)]=flap_tps(fw,s)
    return result

