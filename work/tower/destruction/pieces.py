"""Compile tower fracture cells from the original structural members, in the released launch pose.
Inputs are read-only validated tower checkpoints and primitive records. No scene is saved.
"""
import os,sys,struct,math,json,time
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
W=Path(__file__).resolve().parent
T=W.parent
P=T.parent/'studio'
sys.path.insert(0,str(T))
from s09 import *
from arms import DS
from s04 import HEAD_Z,TRAVEL_Z
import numpy as np
K=3.5
def rbx(v):
    x,y,z=v
    return V((x,z,-y))
def arr(x):return np.array(tuple(x),dtype='d')
def pt(v):return np.array((v[0],v[2],-v[1]),dtype='d')
def pose():
    bpy.ops.wm.open_mainfile(filepath=str(TRACK/'08.blend'))
    s=scene();s.frame_set(1)
    bpy.context.view_layer.update()
    identity={a:get(k).matrix_world.copy().inverted() for a,k in CONTROLS.items()}
    get('MZ_Carriage').location.z=114.55
    get('MZ_SQD').rotation_euler.z=radians(-103)
    get('MZ_SQD_Tip').location.y=-27.6
    for tag,sign in (('L',-1),('R',1)):
        get('MZ_Stabilizer_'+tag).location.x=-sign*.23
        get('MZ_Pivot_'+tag).rotation_euler.z=radians(sign*34)
    bpy.context.view_layer.update()
    return {a:get(k).matrix_world.copy()@identity[a] for a,k in CONTROLS.items()}
M=pose()
cells=defaultdict(list)
proxies=[]
objnames=Counter()
src=Counter()
def clamp(x,l,h):return min(max(x,l),h)
def sector(v):
    x,y,z=v
    return int(math.floor(atan2(x,-y)/(pi/4)+.5))%8
def label(owner,name,mid):
    x,y,z=mid
    side=owner[-1]
    if owner=='Static':
        if name=='Foundations' and z<.93:return 'Foot'
        if name=='SQD_Mount':return 'QMount'+str(int(z>77))
        if name in ('Crown_SixSheave','Crown_Clevis','Crown_Axles'):return 'HoistHead'
        if name.startswith('Outrigger'):return 'Walkway'+name[-2:]
        if z<9.75 or name in ('Foundations','Access_Portals','Portal_Switchgear','Skirt_Panels','Portal_Trim'):
            return 'Base'+str(sector(mid))
        if z>CROWN-.1:
            return 'Roof'+str(sector(mid))
        band=clamp(1+int(math.floor((z-BASE+.08)/PITCH)),1,N_BAYS)
        cell=8 if x*x+y*y<3.43**2 else sector(mid)
        return f'Mast{band:02}_{cell}'
    if owner=='Hoist':
        return 'Cable'+str(clamp(int((z-TRAVEL_Z)*5/(HEAD_Z-TRAVEL_Z)),0,4))
    if owner=='Car':
        if name.startswith('Moving'):return 'Block'
        ix=0 if x<-5.45 else 1 if x<-1.1 else 2 if x<1.1 else 3 if x<5.45 else 4
        tier=clamp(int((z-111.6)/6.7),0,2)
        return f'Guide{tier}_{ix}'
    if owner=='SQD':
        dist=math.hypot(x+12.,y-2.8)
        return 'Service'+str(clamp(int((dist+1)/4.49),0,7))
    if owner=='Head':
        return 'Coupler'+str(int(y<-26.0))
    if owner.startswith(('Ram','Rod')):return 'Drive'+side
    if owner.startswith('Hinge'):return 'Journal'+side+str(clamp(int((z-112.)/6.49),0,2))
    if 'Lower_Stays' in name or 'Lower_Pad' in name:return 'Pad'+side
    assert owner.startswith(('Slide','Push','Arm','Shoe')),owner
    station=clamp(int((-y-10.8-.4)/4.53),0,5)
    layer='Top' if z>127.95 else 'Web' if z>122.8 else 'Keel'
    return f'Arm{side}{station}{layer}'
def yaw_for(tag):
    if tag.startswith(('Mast','Base','Roof')):
        return int(tag[-1])%8*45
    if tag.startswith(('Arm','Pad','Drive','Journal')):return 34 if 'R' in tag else -34
    if tag.startswith(('Coupler','Service')):return -103
    if tag.startswith('Guide'):return [45,45,0,-45,-45][int(tag[-1])]
    return 0
def yaw(angle):
    q=radians(angle);c=cos(q);s=sin(q)
    return np.array(((c,0,s),(0,1,0),(-s,0,c)),dtype='d')
def names(d):return d['owner'],d['name']
def proxy(tag,o,n,p,mid):
    mode,lim,mat,data=p
    if mode not in ('rod','prism'):return
    a,b,w,h,bv,ux=data
    a,b=V(a),V(b)
    if mode=='rod':w=h=2*w
    length=(a-b).length
    if length<.24 and max(w,h)<.55:return
    name=''
    pad=(0.,0.,0.)
    if o=='Static':
        if n.endswith('_Column'):
            name='upright'
        elif n.endswith('_Guideways'):
            # Two channels with one guide wear surface on each side.
            if w<.36:return
            name='track'
            pad=(.03,.127,0)
        elif n.endswith('_Chevrons'):name='brace'
        elif n.endswith('_Transoms'):
            if h<.31 or length<3.:return
            name='deck'
        elif n.endswith('_Protection'):
            if mat!='shield':return
            name='apron'
        elif n=='Foundations':name='foundation'
        elif n=='Access_Portals' and max(w,h)>.8 and length>.3:name='portal'
        elif n=='Skirt_Panels' and w>5:name='apron'
        elif n.startswith('Outrigger') and min(w,h)>.12:name='walkway'
        elif n=='Sheave_House':name='roof'
        elif n=='SQD_Mount' and min(w,h)>.29:name='mount'
        elif n=='Crown_Clevis' and max(w,h)>.4:name='crown'
        elif n=='Main_Service_Risers' and length>3. and w>.36:name='conduit'
        else:return
    elif o=='Car':
        if n.endswith('_Trucks') and w>2.:name='carriage'
        elif n=='Carriage_Wrap' and length>4.2 and h>.4:name='carriage'
        elif n=='Carriage_Chords' and length>4. and w>.4:name='carriage'
        elif n=='Moving_Clevis' and max(w,h)>.32:name='carriage'
        else:return
    elif o.startswith(('Arm','Slide','Push','Shoe')):
        if n.endswith(('_Inner_TopChord','_Outer_TopChord')):name='arm'
        elif '_Post_' in n or '_Diagonal_' in n or '_Lower_' in n or 'Tip_Pusher' in n:
            if max(w,h)<.29 or length<.52:return
            name='arm'
        elif n.endswith('_Contact_Tread'):name='rail'
        elif n.endswith('_Catch_Beam') and w>=1.:name='rail'
        else:return
    elif o.startswith('Hinge') and n.endswith('_Spindle') and length>2.:name='bearing'
    elif o.startswith(('Ram','Rod')) and length>3. and w>.30:name='drive'
    elif o in ('SQD','Head') and n in ('SQD_Journal','SQD_Longerons','SQD_Moving_Feed','SQD_Lattice','SQD_Moving_Couplings'):
        if min(w,h)<.23 and max(w,h)<.6:return
        if length<1.1 and max(w,h)<.79:return
        name='umbilical'
    elif o=='Hoist' and abs(a.x-1.0525)<.1:name='suspension'
    else:return
    axis=normal(b-a);u,v=basis(axis,ux)
    m=M[o]
    U,VV,A=[rbx(m.to_3x3()@q) for q in (u,v,axis)]
    half=np.array([U.length*(w+pad[0]),VV.length*(h+pad[1]),A.length*length])*K*.5
    if name=='track':
        # Guide extends 127 mm beyond the section web.
        radial=normal((mid.x,mid.y,0))
        mid=mid+.0635*radial
    ctr=pt(m@mid)*K
    proxies.append((tag,name,ctr.tolist(),half.tolist(),list(normal(U)),list(normal(VV))))
def parts(o,n,p):
    mode,lim,mat,data=p
    if mode=='hose':
        path=[V(v) for v in data[0]]
        length=sum((b-a).length for a,b in zip(path,path[1:]))
        if length<7.65:
            yield p,sum(path,V((0,0,0)))/len(path),0,1
            return
        out=[path[0]];sofar=0.;total=0.
        for a,b in zip(path,path[1:]):
            span=(b-a).length
            count=max(1,math.ceil(span/5.65))
            for j in range(count):
                x=a.lerp(b,(j+1)/count)
                out.append(x);sofar+=span/count
                if sofar>=4.5 and length-(total+sofar)>.55:
                    pp=(mode,lim,mat,([tuple(s) for s in out],data[1],data[2]))
                    yield pp,sum(out,V((0,0,0)))/len(out),total/length,(total+sofar)/length
                    total+=sofar;sofar=0.;out=[x]
        if len(out)>1:
            pp=(mode,lim,mat,([tuple(s) for s in out],data[1],data[2]))
            yield pp,sum(out,V((0,0,0)))/len(out),total/length,1.
        return
    a=V(data[0]);b=V(data[1]);axis=b-a
    cuts=[0.,1.]
    if mode in ('prism','rod','form'):
        def stations(vals,idx):
            if abs(axis[idx])<.01:return
            for z in vals:
                f=(z-a[idx])/axis[idx]
                if 0<f<1 and min(f,1-f)*axis.length>.07:cuts.append(f)
        if o=='Static':
            if abs(axis.z)>6.3 and n not in ('Foundations','Access_Portals','Skirt_Panels'):
                stations((BASE+j*PITCH for j in range(N_BAYS+1)),2)
            elif axis.length>7.4 and abs(axis.z)<.6:
                cuts.append(.5)
        elif o=='Hoist':
            cuts.extend([.2,.4,.6,.8])
        elif o.startswith('Arm'):
            if abs(axis.y)>5.9:stations((PIVOT_Y-d for d in DS[1:-1]),1)
            elif abs(axis.z)>7.3:stations((122.8,127.95),2)
        elif o.startswith('Hinge') and abs(axis.z)>7.0:stations((118.49,124.98),2)
        elif o=='Car' and axis.length>7.:
            if abs(axis.z)>9.:stations((118.30,125.),2)
            else:cuts.append(.5)
        elif o in ('SQD','Head') and axis.length>6.9:cuts.append(.5)
    cuts=sorted(set(cuts))
    for f,g in zip(cuts,cuts[1:]):
        start=a+axis*f;end=a+axis*g;mid=(start+end)*.5
        if mode=='prism' and data[2]>8. and (n.endswith('_Protection') or n in ('Gallery_Treads','Skirt_Panels','Sheave_House','Foundations','Access_Portals')):
            u,v=basis(normal(axis),data[5])
            nx=2;ny=2 if data[3]>8. else 1
            if n=='Foundations' and mid.z<1:nx=ny=1
            for i,j in product(range(nx),range(ny)):
                w,h=data[2]/nx,data[3]/ny
                shift=u*(i-(nx-1)*.5)*w+v*(j-(ny-1)*.5)*h
                pp=(mode,lim,mat,(tuple(start+shift),tuple(end+shift),w,h,*data[4:]))
                yield pp,mid+shift,f,g
        else:yield (mode,lim,mat,(tuple(start),tuple(end),*data[2:])),mid,f,g
def addgroup(name,b,m):
    group=cells[name]
    if not group or group[-1].tri+b.tri>18600:group.append(Batch())
    c=group[-1];offset=len(c.v)
    if m:c.v.extend(m@q for q in b.v)
    else:c.v.extend(b.v)
    c.f.extend(tuple(v+offset for v in f) for f in b.f)
    c.smo.extend(b.smo);c.uv.extend(b.uv)
    c.n+=1;c.tri+=b.tri
def populate(level):
    counts=Counter();budget=Counter()
    ds=descriptors()
    if level:ds.append(ramps(level))
    for d in ds:
        o,n=names(d)
        key=o if level else n
        for p in expand(d,level):
            if p[1]<level:continue
            if budget[key]>=(16700 if level else 17700):counts[key]=budget[key]=0
            seed=counts[key]
            proxyghost=Batch();proxyghost.n=seed
            proxyghost.add(p,level)
            budget[key]+=proxyghost.tri;counts[key]+=1;src['triangles']+=proxyghost.tri
            for pp,mid,f,g in parts(o,n,p):
                k=label(o,n,mid)
                if level==0:proxy(k,o,n,pp,mid)
                t=Batch();t.n=seed;t.add(pp,level)
                # Keep long-member UVs continuous across fracture cuts.
                if (f>0 or g<1) and pp[0] in ('prism','rod','form'):
                    idx=len(t.f[0])+len(t.f[1])
                    for j in range(idx,len(t.uv),4):
                        a,b,c,d=t.uv[j:j+4]
                        t.uv[j:j+4]=[tuple(np.array(x)*(1-h)+np.array(y)*h) for x,y,h in ((a,d,f),(b,c,f),(b,c,g),(a,d,g))]
                addgroup(k,t,M[o])
    assert src['triangles']==(580964 if not level else 73372),src
def scatter(level):
    # Small, separately reusable industrial fragments. Bent metal, guide hardware and grating.
    book=Book(0)
    for i in range(20):
        g=book.part('Shard%02d'%i,'base')
        mat=('char','beam','alloy','steel','shield')[i%5]
        if i<4:
            L=1.54+i*.39
            g.i_beam((-L*.5,0,0),(L*.5,0,0),.24+i*.031,.31+i*.045,mat,2,.045)
            g.box((L*.32,0,.24+i*.017),(.32,.275,.112),'dark',2,.021)
            for k in (-.093,.093):g.disk((L*.32,k,.30+i*.017),Z,.037,.048,'alloy',2,6)
        elif i<8:
            L=1.07+(i-4)*.35
            corners=[(-.64*L,-.19*L),(-.21*L,-.32*L),(.36*L,-.21*L),(.54*L,-.13*L),(.32*L,.14*L),(.15*L,.35*L),(-.38*L,.22*L)]
            g.profile((0,0,0),Z,X,corners,.061,'grate' if i==7 else mat,2)
            g.member((-.64*L,-.19*L,.018),(-.21*L,-.32*L,.018),.066,.104,'beam',2)
            g.member((-.21*L,-.32*L,.018),(.36*L,-.21*L,.018),.066,.104,'beam',2)
        elif i<12:
            r=.056+.021*(i-8)
            g.hose([(-.93,0,0),(-.47,0,0),(-.22,.08,.14),(.04,.12,.21),(.98,.12,.22)],r,'wire' if i==8 else mat,2,10)
            g.disk((.63,.12,.22),X,r+.046,.113,'dark',2,12)
            g.disk((.71,.12,.22),X,r+.023,.054,'alloy',2,12)
        elif i<15:
            r=.21+.067*(i-12)
            g.shell((0,0,0),Z,r,r*.55,.18,'alloy',2,12)
            g.shell((0,0,0),Z,r*.89,r*.62,.27,mat,2,12)
        elif i<18:
            L=.29+.17*(i-15)
            g.profile((0,0,0),Z,X,[(-L*.59,-L*.39),(L*.35,-L*.48),(L*.67,-L*.21),(L*.33,L*.31),(-L*.48,L*.52)],L*.13,mat,2)
            g.disk((.03,0,.13*L),Z,.115*L,.19*L,'dark',2,6)
        else:
            g.member((-.16,.01,.0),(.19,.01,.0),.115,.078,mat,2,.014)
            g.member((-.16,.01,.0),(-.22,.24,.13),.114,.081,'beam',2,.014)
            g.disk((.112,.01,.04),Z,.037,.042,'alloy',2,6)
        for p in g.prim:
            t=Batch();t.add(p,level);addgroup(g.name,t,None)
def pack(key,tag,b,sub):
    n='T2F_'+tag+('_p%02d'%sub if sub>0 else '')
    angle=yaw_for(tag)
    pts=np.array([pt(v) for v in b.v])*K
    rot=yaw(angle)
    local=pts@rot
    hi=local.max(axis=0);lo=local.min(axis=0)
    ctr=.5*(lo+hi)
    world=rot@ctr
    size=hi-lo
    origin=world if not tag.startswith('Shard') else np.zeros(3)
    me=bpy.data.meshes.new(n)
    me.from_pydata((local-ctr).tolist(),[],b.f)
    layer=me.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',np.asarray(b.uv,dtype='f').ravel())
    me.polygons.foreach_set('use_smooth',np.asarray(b.smo,dtype='bool'));me.update()
    assert not me.validate(verbose=False),(key,n)
    bm=bmesh.new();bm.from_mesh(me)
    assert not any(not e.is_manifold or not e.is_contiguous for e in bm.edges),(key,n,'edges')
    assert bm.calc_volume(signed=True)>0,(key,n,'volume')
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    layer=me.uv_layers.active
    me.calc_loop_triangles();me.calc_tangents(uvmap='UVMap')
    def attr(src,name,width=3,d='f'):
        a=np.empty(len(src)*width,dtype=d);src.foreach_get(name,a)
        return a.reshape((-1,width))
    positions=attr(me.vertices,'co')
    idx=attr(me.loops,'vertex_index',1,'i').ravel()
    uv=attr(layer.data,'uv',2);uv[:,1]=1-uv[:,1]
    assert uv.max()<=1 and uv.min()>=0
    normal=attr(me.corner_normals,'vector')
    tangent=attr(me.loops,'tangent')
    sig=attr(me.loops,'bitangent_sign',1)
    tan=np.clip(np.round(127.*np.hstack((tangent,sig))),-127,127).astype('i1')
    coords=np.hstack((positions[idx],normal,uv)).astype('<f4')
    assert np.isfinite(coords).all()
    raw=np.hstack((coords.view('u1'),tan.view('u1'),np.full((len(coords),4),255,'u1')))
    u,inds=np.unique(raw.view('V40').ravel(),return_inverse=True)
    tri=inds.ravel()[attr(me.loop_triangles,'loops',3,'i')].astype('<u4')
    assert 0<len(tri)<=19000 and len(u)<65536 and len(tri)==b.tri,(key,n)
    vertices=np.ndarray((len(u),3),dtype='<f4',buffer=u.tobytes(),strides=(40,4))
    v=vertices[tri]
    areas=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
    assert areas.min()>1.e-10,(key,n,areas.min())
    data=b'version 2.00\n'+struct.pack('<HBBII',12,40,12,len(u),len(tri))+u.tobytes()+tri.tobytes()
    (P/'Flight16_Stack'/key/(n+'.mesh')).write_bytes(data)
    bpy.data.meshes.remove(me)
    return dict(name=n,mat='MZ2_Surface',textures=['MZ2_Surface_'+m+'.png' for m in SETS],ctr=origin.tolist(),size=size.tolist(),pivot=origin.tolist(),tri=len(tri),vert=len(u),parent='',zone=tag,yaw=angle,members=b.n,source_bounds=[pts.min(0).tolist(),pts.max(0).tolist()])
def compile_level(key,l):
    cells.clear();src.clear()
    (P/'Flight16_Stack'/key).mkdir(exist_ok=True)
    populate(l);scatter(l)
    records=[]
    for tag,items in sorted(cells.items()):
        for i,b in enumerate(items):records.append(pack(key,tag,b,i))
    shards=[r for r in records if r['zone'].startswith('Shard')]
    parts=[r for r in records if not r['zone'].startswith('Shard')]
    print('FRACTURE',key,len(parts),'structural chunks',len(shards),'secondary pieces. Source',src['triangles'],'cut',sum(r['tri'] for r in parts),'peak',max(r['tri'] for r in parts),'zones',len(cells),'vector',max(max(r['size']) for r in parts),flush=True)
    (P/(key+'.json')).write_text(json.dumps(records,indent=1),encoding='utf8')
    return records
if __name__=='__main__':
    a=compile_level('DF',0)
    b=compile_level('EF',1)
    (W/'proxies.json').write_text(json.dumps(proxies,separators=(',',':')),encoding='utf8')
    print('PROXIES',len(proxies),Counter(x[1] for x in proxies))
    n1={i['zone'] for i in a};n2={i['zone'] for i in b}
    print('MISSING',n1-n2,n2-n1)
    print('UNSUPPORTED',{q[0] for q in proxies}-n2)
