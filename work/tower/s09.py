"""Separate lower detail tiers and oriented box collision substitutes."""
from geom import *
from collections import defaultdict
from arms import PIVOT_X,PIVOT_Y,DS,LOWER,HI,SHOE_Z
from s04 import TOP,BOTTOM
from s07 import RACK,TOP_Z,at,top
def ramps(level):
    b=Book(9)
    g=b.part('Ramp_Surrogate','access','Static',role='Grate cap for the stair tread at medium distance')
    for k in range(N_BAYS):
        for lane in (0,1):
            sign=1 if lane==0 else -1
            z0=BASE+.35+PITCH*(k+lane*.5)
            y=.62+1.23*lane
            a=V((-2.21*sign,y,z0));q=V((2.21*sign,y,z0+PITCH*.5))
            g.member(a,q,1.021,.125,'grate',2)
            if level!=1:continue
            g.member(a+Y*(lane*2-1)*.52+Z,q+Y*(lane*2-1)*.52+Z,.059,.051,'steel',1)
            for p in (a,q):g.member(p+Y*(lane*2-1)*.52,p+Y*(lane*2-1)*.52+Z,.043,.042,'steel',1)
    return g.asdict()
def expand(d,l):
    name=d['name'];source=d['primitives']
    for i,p in enumerate(source):
        mode,lim,mat,data=p
        if l and name.endswith('Lower_Pad') and lim>=1:
            yield (mode,2,mat,data);continue
        if l>lim:continue
        if l==2 and name=='Sheave_House' and mode=='prism' and data[0][2]>146.20:
            a,b,w,h,bv,u=data
            yield ('prism',2,mat,(a,b,w,.17,bv,u));continue
        if l==0:
            yield p;continue
        if name in ('Stair_Handrails','Switchback_Treads','Riser_Clamps','SQD_Trunnion_Rings','SQD_Trunk_Fittings','Well_Cladding'):continue
        if name in ('Deck_Beams','Landing_Pairs','Stair_Stringers') and lim<2:continue
        if name in ('Gallery_Guards',):
            if mode!='prism' or (V(data[0])-V(data[1])).length<2.:continue
            # Keep the exposed top rail only.
            if abs(data[2]-.041)>.001 or (data[0][2]-BASE-.35)%PITCH<.97:continue
        if name.endswith('_Journal_Flanges'):continue
        if name.endswith('_Gussets') and d['owner']=='Static':
            if mode!='form':continue
            c=V(data[0]);n=V(data[1])-c
            if c.x*n.x+c.y*n.y<0:continue
        if name.endswith('_SixSheave') and l:
            if mode!='shell' or lim!=2:continue
            # Use the sheave silhouette with no spokes or rope wrap.
            a,b,outer,inner,seg=data
            yield ('rod',2,'dark',(a,b,outer+.036,19,0,None));continue
        if name.endswith('_RollingStock') and (mode!='rod' or data[2]<.341):continue
        if l==1 and d['coll']=='power':
            if mode!='prism' or min(data[2],data[3])<.15:continue
        if l==2 and name in ('Deck_Beams','Stair_Stringers'):continue
        if l==2 and name=='Gallery_Treads':
            # Single strip replaces the twin inset panels.
            if i%2==1:continue
            a,b,w,h,bv,u=data
            centre=(V(a)+V(b))*.5
            n=-perp(normal(u));shift=.325*n
            yield ('prism',2,mat,(vec(V(a)+shift),vec(V(b)+shift),w+.6,h*2.025,bv,u));continue
        yield p
def compressed(level,materialize=True):
    grouping=defaultdict(list)
    all_=descriptors()
    if level:all_.append(ramps(level))
    for d in all_:grouping[d['owner']].extend(expand(d,level))
    obs=[]
    for key,prims in grouping.items():
        desc=dict(name=key,owner=key,coll='base',primitives=prims,role='Consolidated rigid group. Retains its controlling transform.',source='Tower 2 visual model and rig.')
        if not materialize:continue
        obs.extend(store_mesh(desc,level=level,prefix=f'MZ2_L{level}_',limit=16700))
    assert set(grouping)==set(CONTROLS)
    return obs
def proxies():
    b=Book(9)
    data=[]
    def member(label,a,q,w,h,owner='Static',ux=None,kind='exterior'):
        g=b.part(label,'col',owner,role='Simple oriented collision box',source='Game proxy only')
        g.member(a,q,w,h,'safety',2,0.,ux)
        ax=normal(V(q)-V(a));u,v=basis(ax,ux)
        data.append(dict(label=label,owner=owner,kind=kind,center=vec((V(a)+V(q))*.5),
            size=(w,h,(V(a)-V(q)).length),x=vec(u),y=vec(v),z=vec(ax)))
    def box(name,centre,size,owner='Static',x=X,kind='exterior'):
        p=V(centre);d=Z*size[2]*.5
        member(name,p-d,p+d,size[0],size[1],owner,x,kind)
    diag=normal((1,1,0))
    box('Plinth',(0,0,BASE*.5),(14.08,14.08,BASE),x=diag)
    for i in (1,2):
        c,u,n,h=wall(i)
        box(f'Plant_{i}',c+n*1.66+Z*4.98,(12.33,3.79,9.96),x=u)
    box('FrameHull',(0,0,(BASE+ROOF)*.5),(13.03,13.03,ROOF-BASE),x=diag,kind='outer_only')
    box('HeadHouse',(0,0,(ROOF+CROWN)*.5),(13.47,13.47,ROOF-CROWN),x=diag,kind='access')
    for k,(x,y) in enumerate(FACEPTS):
        box(f'Leg_{k}',(x,y,(CROWN+BASE)*.5),(1.39,1.39,CROWN-BASE),x=diag,kind='access')
    for i in (0,3):
        c,u,n,h=wall(i)
        box(f'Screen_{i}',c+n*.36+Z*(BASE+6*PITCH),(10.94,.31,12*PITCH),x=u,kind='access')
    for j in (20,16):
        c,u,n,h=wall(2);z=BASE+.35+j*PITCH
        box(f'Outrigger_{j}',c+n*1.7+Z*(z-.126),(2.93,4.38,.25),x=u)
    # Access-mode planar proxies use full-span landings and smooth ramps without per-tread collision.
    for k in range(N_BAYS+1):
        z=BASE+.35+PITCH*k
        for i in range(4):
            c,u,n,h=wall(i)
            box(f'Deck_{i}_{k:02}',c-n*1.19+Z*(z-.105),(9.96,1.33,.21),x=u,kind='access')
        box(f'Link_{k:02}',(-4.175,1.085,z-.103),(3.38,1.30,.21),kind='access')
        for lane in (0,1):
            sign=1 if lane==0 else -1
            y=.62+1.23*lane;z0=z+PITCH*lane*.5
            if lane and k==N_BAYS:continue
            box(f'Landing_{lane}_{k:02}',(-2.933*sign,1.24,z0-.105),(1.46,2.59,.21),kind='access')
            if k==N_BAYS:continue
            a=V((-2.235*sign,y,z0-.023));q=V((2.235*sign,y,z0+PITCH*.5-.023))
            member(f'Ramp_{lane}_{k:02}',a,q,1.15,.159,kind='access')
    for s,tag in ((-1,'L'),(1,'R')):
        for iy,z in enumerate((TOP,BOTTOM)):
            member(f'Cross_{tag}_{iy}',(0,-11.13,z),(s*11.18,0,z),2.19,2.16,'Car')
        box(f'Journal_{tag}',(s*PIVOT_X,PIVOT_Y,121.47),(1.64,1.7,17.93),'Hinge'+tag)
        box(f'Pad_{tag}',(s*4.965,-29.29,131.478),(.692,18.48,1.044),'Arm'+tag)
        box(f'Longeron_{tag}',(s*5.85,-25.42,130.69),(1.59,25.84,.68),'Arm'+tag)
        member(f'Lower_{tag}',(s*5.80,PIVOT_Y-DS[0],LOWER[0]),(s*5.80,PIVOT_Y-DS[3],LOWER[3]),1.58,1.,'Arm'+tag)
        member(f'Tip_{tag}',(s*5.80,PIVOT_Y-DS[3],LOWER[3]),(s*5.80,PIVOT_Y-DS[-1],LOWER[-1]),1.58,.56,'Arm'+tag)
        box(f'Post_{tag}',(s*5.86,SHIP_Y,123.28),(.65,.34,5.72),'Arm'+tag)
        box(f'Shoe_{tag}',(s*4.79,SHIP_Y,SHOE_Z),(.314,.775,.48),'Shoe'+tag)
    for i in range(len(RACK)-1):
        p=at(i).lerp(top(i),.58)
        q=at(i+1).lerp(top(i+1),.58)
        member(f'QD_{i}',p,q,3.12,TOP_Z-at(i).z+.52,'SQD')
    box('Connector',(0,-27.93,79.715),(2.33,1.73,2.06),'Head')
    assert len(data)==len(b.parts)
    (AUDIT/'boxes.json').write_text(json.dumps(data,indent=1),encoding='utf8')
    # Separate collision objects retain one convex box each for automatic hull collision.
    for desc in b.parts:
        obs=store_mesh(desc.asdict(),level=2,prefix='MZ2_COL_',collision=True)
        assert len(obs)==1 and obs[0]['triangles']==12
    return data
def build():
    for level in (1,2):
        obs=compressed(level)
        n=sum(o['triangles'] for o in obs)
        print(f'LOD{level}',len(obs),n)
        assert n<100000 if level==1 else n<23000
    proxies_=proxies()
    print('Collision alternatives',len(proxies_),'boxes,',sum(x['kind']!='access' for x in proxies_),'on default exterior')
    bpy.context.view_layer.update()
