"""Modular geometry primitives. World-space construction, object-local storage."""
from spec import *
import bpy,bmesh
import numpy as np
from mathutils import Vector as Vec, Matrix,Quaternion
import os,sys,json,time
from status import note
scene=bpy.context.scene
D=bpy.data
bpy.context.preferences.filepaths.save_version=0
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
# Material keys & trim indices
STEEL='Steel';TILE='Ceramic';TRIM='Fittings';BELL='Nozzles';COL='Collision'
SATIN,BRIGHT,GRAPHITE,BLACK,FOIL,CABLE,WHITE,BRONZE,ABLATIVE,RUBBER,GRILLE,LENS,MESH,LINER,CHAR,PANEL=range(16)
def mat(k):
    label='S43_'+k
    if D.materials.get(label):return D.materials[label]
    m=D.materials.new(label)
    col={STEEL:(.508,.535,.55),TILE:(.014,.018,.026),BELL:(.088,.081,.082),TRIM:(.29,.30,.31),COL:(.22,.59,.57)}[k]
    m.diffuse_color=(*col,1.)
    if k==COL:return m
    m.use_nodes=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    bs=nodes.get('Principled BSDF');bs.location=(90,240);nodes.get('Material Output').location=(480,240)
    for j,(name,socket) in enumerate([('BaseColor','Base Color'),('Metallic','Metallic'),('Roughness','Roughness'),('Normal','Normal')]):
        p=T/f'{k}_{name}.png'
        im=D.images.load(str(p),check_existing=True)
        im.colorspace_settings.name='sRGB' if j==0 else 'Non-Color'
        tx=nodes.new('ShaderNodeTexImage');tx.image=im;tx.label=f'{k} | {name}';tx.location=(-650,420-305*j);tx.extension='EXTEND'
        out=tx.outputs['Color']
        if name=='Normal':
            nm=nodes.new('ShaderNodeNormalMap');nm.location=(-255,-380);nm.space='TANGENT'
            nm.inputs['Strength'].default_value={STEEL:.66,TRIM:.68,TILE:.82,BELL:.85}[k]
            link(out,nm.inputs['Color']);out=nm.outputs['Normal']
        link(out,bs.inputs[socket])
    return m
def group(name,parent=None):
    c=D.collections.get(name)
    if c:return c
    c=D.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c
def sub(name):
    if name.startswith('LOD'):return group(name,group('S43_Distance'))
    if name.startswith('FX_'):return group(name,group('S43_Fragments'))
    if name=='Collision':return group('S43_Proxies')
    return group(name,group('S43_Flight'))
def get(n):return D.objects[n] if isinstance(n,str) else n
def empty(n,p,ct,pa=None,disp='PLAIN_AXES',radius=.32):
    ob=D.objects.new(n,None);ct.objects.link(ob);ob.empty_display_type=disp;ob.empty_display_size=radius
    if pa:ob.parent=get(pa);p=Vec(p)-origin(pa)
    ob.location=p;return ob
def origin(ob):
    ob=get(ob);q=ob.location.copy()
    while ob.parent:
        ob=ob.parent;q+=ob.location
    return q
def az(a):return Vec((sin(a),-cos(a),0))
def tang(a):return Vec((cos(a),sin(a),0))
Z=Vec((0,0,1));X=Vec((1,0,0));Y=Vec((0,1,0))
def axes(a):return (tang(a),Z,az(a))
def truv(key,u,v):
    # Overlapping UVs use the corresponding padded trim atlas region.
    return ((key%4+.026+.948*u)*.25,(key//4+.026+.948*v)*.25)
def map4(key):return [truv(key,x,y) for x,y in [(0,0),(1,0),(1,1),(0,1)]]
def auto_uv(points,key):
    p0=Vec(points[0]);nv=(Vec(points[1])-p0).cross(Vec(points[-1])-p0);a=max(range(3),key=lambda i:abs(nv[i]))
    b=(a+1)%3;c=(b+1)%3
    if nv[a]<0:b,c=c,b
    u=[v[b] for v in points];v=[v[c] for v in points]
    x0=min(u);y0=min(v);w=max(max(u)-x0,1.e-8);h=max(max(v)-y0,1.e-8)
    return [truv(key,(x-x0)/w,(y-y0)/h) for x,y in zip(u,v)]
def normal_dr(z):
    return min(1.,max(0.,(z-START)/RAD if z<=JOIN else (z-H+TIP)/TIP))
def skinrz(z,d=0):
    k=normal_dr(z)
    return radius(z)+d*sqrt(max(0.,1-k*k)),z+(d-.044)*k
def skin(a,z,d=0):
    r,h=skinrz(z,d)
    return (sin(a)*r,-cos(a)*r,h)
def circle(n,start=0.):return [(cos(tau*i/n+start),sin(tau*i/n+start)) for i in range(n)]
def roundrect(w,h,b,n=3):
    b=min(w*.499,h*.499,b)
    if b<1e-6:return [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    return [(a*(w/2-b)+b*cos(t),s*(h/2-b)+b*sin(t)) for j,(a,s) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in arc(j*pi*.5,(j+1)*pi*.5,n)]
def unit_track(n):
    a=Vec(n).normalized();b=Z if abs(a.z)<.9 else Y
    u=b.cross(a).normalized();v=a.cross(u)
    return (u,v,a)
def flatmap(points,uv):
    return [uv(v) for v in points]
class Mesh:
    def __init__(self,key=TRIM):
        self.key=key;self.v=[];self.f=[];self.uv=[];self.s=[];self.count=0
    def vert(self,pts):
        st=len(self.v);self.v.extend([tuple(x) for x in pts]);return list(range(st,len(self.v)))
    def face(self,ii,k=0,smooth=False,uv=None):
        if len(ii)<3:raise ValueError('face size')
        self.f.append(tuple(ii));self.s.append(smooth);self.count+=len(ii)-2
        if uv is None:
            uv=map4(k) if len(ii)==4 else auto_uv([self.v[i] for i in ii],k)
        if len(uv)!=len(ii):raise RuntimeError('uv length')
        self.uv.extend(uv)
    def band(self,row1,row2,k=0,smooth=False,closed=True,uvfn=None):
        assert len(row1)==len(row2)
        n=len(row1)
        for i in range(n if closed else n-1):
            j=(i+1)%n;ii=[row1[i],row1[j],row2[j],row2[i]]
            self.face(ii,k,smooth,uvfn(i) if uvfn else None)
    def loft(self,rings,k=0,smooth=False,uv0=None,uv1=None,cap=True):
        rows=[self.vert(p) for p in rings]
        for i in range(len(rows)-1):self.band(rows[i],rows[i+1],k,smooth)
        if cap:
            self.face(rows[0][::-1],k,False,uv0[::-1] if uv0 else None)
            self.face(rows[-1],k,False,uv1)
        return rows
    def box(self,center,size,k=0,ax=None,bevel=0):
        a,b,c=ax or (X,Y,Z)
        p=Vec(center);x,y,z=size
        if bevel:
            d=min(bevel,x*.24,y*.24,z*.24)
            cross=roundrect(x,y,d,1)
            rows=[]
            for dist,f in [(-z*.5,d),(-z*.5+d,0),(z*.5-d,0),(z*.5,d)]:
                rows.append([p+a*(u*(x-2*f)/x)+b*(v*(y-2*f)/y)+c*dist for u,v in cross])
            return self.loft(rows,k)
        return self.loft([[p+a*u+b*v+c*dz for u,v in roundrect(x,y,0)] for dz in [-z*.5,z*.5]],k)
    def plate(self,p,w,h,t,k=0,b=.04,ax=None,n=3):
        a,v,nm=ax or (X,Y,Z);p=Vec(p)
        return self.loft([[p+a*x+v*y+nm*d for x,y in roundrect(w,h,b,n)] for d in [-t/2,t/2]],k)
    def beam(self,p,q,w,h,k=0):
        p=Vec(p);q=Vec(q)
        if (p-q).length<1e-5:raise ValueError('beam')
        self.box((p+q)/2,(w,h,(q-p).length),k,unit_track(q-p))
    def rod(self,p,q,r,k=0,n=10,r1=None,smooth=True):
        p=Vec(p);q=Vec(q)
        if (p-q).length<1e-6:raise ValueError('short rod')
        a,b,nm=unit_track(q-p);cs=circle(n)
        return self.loft([[o+(a*x+b*y)*sz for x,y in cs] for o,sz in [(p,r),(q,r1 if r1 else r)]],k,smooth)
    def tube(self,path,r,k=0,n=8):
        path=list(map(Vec,path));loops=[];old=None
        for i,p in enumerate(path):
            di=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            if old is None:a,b,_=unit_track(di)
            else:
                a=(old-di*old.dot(di)).normalized()
                b=di.cross(a).normalized()
            old=a;loops.append([p+r*(a*u+b*v) for u,v in circle(n)])
        self.loft(loops,k,True)
    def lathe(self,prof,k=0,n=48,center=(0,0,0),ax=None,smooth=True,mapper=None):
        # A closed cross section, [(radius, station)..], revolved around an arbitrary line.
        u,v,w=ax or (X,Y,Z);p=Vec(center);cs=circle(n)
        rows=[self.vert([p+(u*x+v*y)*r+w*z for x,y in cs]) for r,z in prof]
        for j,ri in enumerate(rows):
            j1=(j+1)%len(rows)
            uvfn=None if not mapper else lambda i:mapper(i,j)
            self.band(ri,rows[j1],k if isinstance(k,int) else k[j],smooth if isinstance(smooth,bool) else smooth[j],uvfn=uvfn)
        return rows
    def bandring(self,p,r,th,dep,k=0,n=48,ax=None):
        return self.lathe([(r,-dep/2),(r,dep/2),(r-th,dep/2),(r-th,-dep/2)],k,n,p,ax,[True,False,True,False])
    def bolt_ring(self,p,r,rad,depth,k=BRIGHT,n=12,ax=None,seg=6,phase=0):
        u,v,w=ax or (X,Y,Z);p=Vec(p)
        for x,y in circle(n,phase):
            c=p+(u*x+v*y)*r
            self.rod(c-w*.5*depth,c+w*.5*depth,rad,k,seg,smooth=False)
    def emit(self,label,ct,pivot=None,pa=None,role='detail',deps='P4',fix=True,index=None):
        assert self.count and self.count<=20000,(label,self.count)
        if label in D.objects:raise ValueError('duplicate '+label)
        if len(label)>61:raise ValueError(label)
        if isinstance(ct,str):ct=sub(ct)
        if pa is not None:pa=get(pa)
        if pivot is None:pivot=origin(pa) if pa else (0,0,0)
        m=D.meshes.new(label)
        V=np.asarray(self.v,dtype='f')-np.array(pivot,dtype='f')
        m.from_pydata(V.tolist(),[],self.f,shade_flat=False)
        if m.validate(verbose=False,clean_customdata=False):raise ValueError('invalid mesh '+label)
        m.polygons.foreach_set('use_smooth',np.asarray(self.s,dtype=bool))
        uv=m.uv_layers.new(name='UVMap')
        u=np.array(self.uv,dtype='f').reshape(-1)
        if u.min()<-.00001 or u.max()>1.00001 or not np.isfinite(u).all():raise ValueError((label,u.min(),u.max()))
        uv.data.foreach_set('uv',np.clip(u,0,1))
        if fix:
            bm=bmesh.new();bm.from_mesh(m)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(m);bm.free()
        m.update()
        if True in self.s:m.set_sharp_from_angle(angle=.66)
        ob=D.objects.new(label,m);ct.objects.link(ob)
        m.materials.append(mat(self.key))
        if pa:ob.parent=pa;ob.location=Vec(pivot)-origin(pa)
        else:ob.location=Vec(pivot)
        ob['role']=role;ob['references']=deps;ob['triangles']=self.count
        ob['component']=index if index else (label if role in ['primary','fragment'] else (pa.get('component',pa.name) if pa else label))
        if role in ['collision','fx_proxy']:
            ob.hide_render=True;ob.display_type='WIRE';ob.hide_set(True)
        return ob
def primary(m,n,ct,p,deps,proxy,pa='S43_Ship'):
    ob=m.emit(n,ct,p,pa,'primary',deps)
    if proxy:
        q=proxy.emit('COL_'+n,'Collision',p,ob,'collision',deps)
        ob['collision']=q.name
    return ob
def detail(m,n,ct,pa,deps):return m.emit(n,ct,None,pa,'detail',deps)
def newpart(parent,name,m,refs,pivot=None):
    ob=get(parent);return m.emit(ob.name+'_'+name,ob.users_collection[0],pivot,ob,'detail',refs)
def refresh():
    bpy.context.view_layer.update()
def weld(a,b,eps=.0001):return (Vec(a)-Vec(b)).length<eps
def quality(o,deep=True):
    m=o.data;issues=[]
    def chk(test,what):
        if not test:issues.append(what)
    chk(o.get('role') in ('detail','primary','collision','fx_proxy','fragment','lod','rig'),'known role')
    chk(len(o.users_collection)==1,'collection')
    chk(m.users==1,'independence')
    chk(len(m.materials)==1 and m.materials[0],'material')
    chk(len(m.uv_layers)==1,'UV count')
    chk(weld(o.scale,(1,1,1)) and o.matrix_world.determinant()>0,'transforms')
    chk(o.get('references','')!='','sources')
    count=len(m.loops)-2*len(m.polygons)
    chk(count==o.get('triangles') and 0<count<=20000,'budget')
    if o['role'] in ['primary','fragment']:
        chk(o.get('collision','') in D.objects and D.objects[o['collision']].parent==o,'proxy ownership')
        if o.get('collision','') in D.objects:chk(weld(D.objects[o['collision']].location,(0,0,0)),'proxy pivot')
    if o['role']=='detail':chk(o.parent and o['component'] in D.objects,'detail owner')
    if deep:
        u=np.empty(2*len(m.loops),dtype='f');m.uv_layers[0].data.foreach_get('uv',u)
        chk(np.isfinite(u).all() and u.min()>=0 and u.max()<=1,'uv bounds')
        bm=bmesh.new();bm.from_mesh(m)
        chk(all(e.is_manifold and e.is_contiguous for e in bm.edges),'closed edge winding')
        chk(all(v.is_manifold for v in bm.verts),'closed vertices')
        chk(all(f.calc_area()>1e-11 for f in bm.faces),'degenerate face')
        chk(bm.calc_volume(signed=True)>0,'outward volume')
        bm.free()
    if issues:raise AssertionError((o.name,issues))
    return count
def save_stage(k,comment,meta=None):
    refresh()
    meshes=[o for o in scene.objects if o.type=='MESH']
    totals={};max_c=0
    for ob in meshes:
        tris=quality(ob,ob.get('checked',0)==0 or k==11)
        ob['checked']=k
        t=totals.setdefault(ob['role'],[0,0])
        t[0]+=1;t[1]+=tris;max_c=max(max_c,tris)
    for matl in D.materials:
        if matl.users and matl.name.startswith('S43_') and matl.name!='S43_Collision':
            assert len([n for n in matl.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and (n.image.packed_file or os.path.isfile(bpy.path.abspath(n.image.filepath)))])==4,matl.name
    for name,loc in [('S43_Base',(0,0,0)),('S43_Apex',(0,0,H)),('S43_Contact_L',(-4.82,0,SEAT)),('S43_Contact_R',(4.82,0,SEAT)),('S43_SQD',(0,4.70,4.1))]:
        assert weld(D.objects[name].matrix_world.translation,loc)
    scene['verified_stage']=k
    scene.name='S43 | Flight 16'
    stats=dict(roles=totals,max_tris=max_c,details=meta or {},checks=['UV bounds','single material with four maps or proxy','manifold','outward volume','independent mesh','pivot & proxy pairing','scale','collection','named source key'])
    bpy.ops.wm.save_as_mainfile(filepath=str(vers(k)),compress=True)
    note(k,stats,comment)
    print(totals,'peak',max_c)

