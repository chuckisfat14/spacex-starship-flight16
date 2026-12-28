"""Lightweight effects library in a gallery separate from the intact Ship."""
from distance import *
import random
FXROOT='S43_Breakup'
NAMES=['Fold','Ribbon','Peel','RivetEdge','Mosaic','Tile','Chipped','Chine','Collar','Mount','Nozzle','Channel']
SOURCES=['F2 P4','F2 F1','P4 F2','F2','P2','P2','P2','F2','F2 R1','F2','P3 R1 E2','P3 R1 E2']
SIZES=['Large','Medium','Small']
def torn(t,j,rng):
    a=[2.12,.81,.263][t]*[1.10,1.20,.86,1][j]
    b=[1.63,.591,.187][t]*[1,.35,.818,.524][j]
    n=[12,8,5][t]
    m=Mesh(STEEL)
    start=[];end=[];stagger=[]
    for i in range(n+1):
        u=i/n
        start.append(b*(-.45+.33*u+rng.uniform(-.19,.135)))
        end.append(b*(.50-.21*u+.171*sin(u*4+j)+rng.uniform(-.128,.14)))
        stagger.append(rng.uniform(-.016,.016)*b)
    rows=4 if t==0 else 3 if t==1 else 2
    twist=rng.uniform(.125,.42)*(-1 if j%2 else 1)
    def point(i,v,d):
        u=i/n-.5
        x=u*a
        z=lerp(start[i],end[i],v)
        if j==0:y=(x*x)/(2*R)+min(x+.109*a,0)*.64+.012*a*sin(10*u)
        elif j==1:y=.203*a*sin(6*u)
        elif j==2:y=(.59*u*u-.27*abs(v-.33))*a+.038*a*sin(20*u)
        else:y=(.71*u*u+.071*sin(u*7))*a
        return (x,y+d+z*u*twist+stagger[i],z)
    def tex(i,v):return (.33+point(i,v,0)[0]/7.06,.372+point(i,v,0)[2]/7.31)
    ribbon(m,point,list(range(n+1)),arc(0,1,rows),[-.007,.007] if t!=2 else [-.003,.004],uv=tex,smooth=False)
    if j==3:
        for i in range(n+1):
            p=Vec(point(i,.808,0));r=[.022,.015,.007][t]
            m.rod(p-Y*r*.95,p+Y*.011,r,0,6,smooth=False)
    return m
def cluster(t,j,rng):
    m=Mesh(TILE)
    a,b=([(6,5),(6,3),(4,5)],[(3,2),(2,2),(1,3)],[(1,1),(1,1),(1,1)])[t][j-4]
    cnt=0
    for y in range(b):
        for x in range(a):
            if a>3 and (x==0 or x==a-1) and rng.random()<.31:continue
            cx=x+.5*(y%2)-(a-1)*.5
            cy=y-(b-1)*.5
            h=[(u*.993,v*.993) for u,v in c.hexuv]
            if (t==2 and j>4) or (j==6 and y==b-1) or (x==0 and a>4):
                q=rng.uniform(-.235,.04)
                h=c.clip(h,[(-.8,-.92),(.89,-.92),(.89,.3+q),(-.8,q)])
                if t==2 and j==6:h=c.clip(h,[(-.16,-1),(.9,-1),(.9,.9),(.12,.9)])
            def at(u,v,d):
                x=(cx+u)*W0
                z=(cy+v)*P
                return (x,-d+.5*x*x/R+.122*x*z,z)
            uv=[c.atlas(u,v,x+2*j,y+9) for u,v in h]
            m.loft([[at(u,v,d) for u,v in h] for d in [0,.031+rng.uniform(-.002,.002)]],0,False,uv,uv)
            cnt+=1
    assert cnt
    return m
def brace(t,j,rng):
    m=Mesh()
    if j==7:
        a=[2.44,.92,.24][t];w=[.126,.081,.036][t]
        def p(v):
            return Vec(((v-.5)*a,abs(.31-v)*a*.19,a*(.085*cos((v+.05)*4)-.091*v)))
        for j in range(5):
            v=p(j/5);h=p((j+1)/5)
            m.beam(v,h,w*.75,w*.69,PANEL)
            m.beam(v-Z*w*.42,h-Z*w*.42,w*.93,w*.18,SATIN)
            m.beam(v+Z*w*.42,h+Z*w*.42,w*.93,w*.18,GRAPHITE)
            if t<2:m.rod(v-Y*w*.48,v,w*.121,BRIGHT,6,smooth=False)
    elif j==8:
        rad=[.935,.415,.115][t]
        w=[.139,.086,.034][t]
        arc0=rng.uniform(-2.49,-1.83);arc1=rng.uniform(1.68,3.732)
        n=[29,16,11][t];v=Vec((0,-1,.45)).normalized();u=X;k=-v.cross(u)
        def pt(a,dr,d):return (u*sin(a)+k*cos(a))*(rad+dr)+v*d
        m.loft([[pt(a,dr,d) for dr,d in [(-w*.72,-w*.43),(-w*.72,w*.43),(0,w*.43),(0,-w*.43)]] for a in arc(arc0,arc1,n)],GRAPHITE,True)
        for a in arc(arc0+.079,arc1-.077,[16,10,5][t]):
            m.rod(pt(a,-w*.4,w*.26),pt(a,-w*.4,w*.60),w*.143,BRIGHT,6,smooth=False)
    else:
        a=[1.48,.68,.224][t]
        ax=(X,Z,-Y)
        m.plate((0,0,0),a*.77,a*.82,a*.054,SATIN,.107*a,ax,2)
        for x in [-.25,.25]:
            p=X*(a*x)
            m.loft([[p+X*(a*dx)+Z*(a*z)-Y*(a*y) for z,y in [(-.33,0),(.26,0),(.026,.35),(-.166,.3)]] for dx in [-.041,.041]],PANEL)
            for z in [-.33,.346]:
                q=X*copysign(.31*a,x)+Z*(z*a)
                m.rod(q-Y*(.06*a),q,.044*a,GRAPHITE,6,smooth=False)
        q=-Z*.088*a-Y*.224*a
        m.rod(q-X*(a*.338),q+X*(a*.338),a*.063,BLACK,12)
    return m
def vane(t,j,rng):
    m=Mesh(BELL)
    inside=j==10
    a,b=[(1.63,1.34),(.79,.59),(.208,.139)][t]
    if not inside:b*=.43
    r=[1.15,.644,.545][t]
    steps=14-4*t
    noise=[rng.uniform(.50,.95) for _ in range(steps+1)]
    def point(i,v,d):
        ang=(i/steps-.5)*a/r
        zz=b*(v*noise[i]-.44)
        rr=r-zz*.38+d
        return (rr*sin(ang),-rr*cos(ang)+r,zz)
    def uv(x,y):return (.4+(x/steps-.5)*a/(tau*r),(.04+.73*y*noise[x])/4+(.25 if inside else 0.))
    ribbon(m,point,list(range(steps+1)),[0,.33,1],(-.012,.012),uv=uv,smooth=True)
    if not inside:
        for i in range(0,steps+1,2):
            m.rod(point(i,0,.01),point(i,.985,.01),.009 if t<2 else .004,0,5)
    return m
def gallery(j,t):
    dx=[3.40,1.49,.535][t]
    dz=[2.56,1.21,.494][t]
    return Vec(((j%6-2.5)*dx,0,[7.5,2.577,.11][t]-dz*(j//6)))
def library():
    root=empty(FXROOT,(0,0,0),group('S43_Fragments'))
    rng=random.Random(431644)
    result=[]
    for t in range(3):
        for j in range(12):
            key=SIZES[t][0]
            tag=f'S43_Frag_{key}{j+1:02}_{NAMES[j]}'
            m=(torn if j<4 else cluster if j<7 else brace if j<10 else vane)(t,j,rng)
            co=np.array(m.v)
            cent=(co.min(0)+co.max(0))*.5
            p=gallery(j,t)
            m.v=(co-cent+np.array(p)).tolist()
            c=Mesh(COL)
            size=np.maximum(co.max(0)-co.min(0),.015)
            c.box(p,size*.95)
            o=m.emit(tag,sub('FX_'+SIZES[t]),p,root,'fragment',SOURCES[j])
            o['tier']=key;o['variant']=NAMES[j];o['art_note']='Fictional damage based on exterior detail. No structural failure prediction.'
            col=c.emit('COL_'+tag,sub('FX_Proxies'),p,o,'fx_proxy',SOURCES[j]);o['collision']=col.name
            result.append(dict(name=tag,tier=key,shape=NAMES[j],triangles=m.count,size_m=size.tolist(),gallery_pivot_m=list(p),material=m.key,proxy=col.name))
    for n in ('S43_Fragments','FX_Proxies'):
        q=D.collections[n];q.hide_render=True;q.hide_viewport=True
    return result
def samples(parts):
    r=random.Random(160043);events=[]
    for i in range(360):
        t='L' if i<44 else 'M' if i<158 else 'S'
        a=r.random()*tau
        j=r.randrange(12)
        z=r.uniform(.06,H-.18)
        if j>9:z=r.uniform(.155,2.1)
        if 4<=j<=6:a=r.uniform(-1.52,1.52)
        elif j<4:a=pi+r.uniform(-1.32,1.32)
        p=list(pos(a,z))
        key=parts['LMS'.index(t)*12+j]['name']
        main=hull_id(max(1,ceil(z/PITCH))) if z<START else nose_id(max(k for k in range(8) if NOSE[k]<=z))
        if j>9:
            vals=list(sockets())
            k=r.randrange(6)
            exitp=vals[k][3]
            p=list(Vec((exitp.x,exitp.y,z))+az(a)*(.873 if k<3 else .40))
            main=engine_name(k+1)
        events.append(dict(id=i+1,mesh=key,source=main,position_m=[round(v,5) for v in p],normal=[round(v,6) for v in az(a)],scale=round(r.uniform(.8,1.13),3),spin=[round(r.uniform(-6,6),4) for j in range(3)]))
    (W/'fx.json').write_text(json.dumps(dict(library=parts,example=events),indent=2))
    return events

