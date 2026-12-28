"""Closed surface primitives. All build coordinates are metres in vehicle space."""
from params import *
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
import random
V=Vector
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));OR=V((0,0,0))
def rad(a):return V(az(a,1,0))
def tan(a):return V(az(a+90,1,0))
def polyround(w,h,d,steps=2):
    if d<=0:return [(-w*.5,-h*.5),(w*.5,-h*.5),(w*.5,h*.5),(-w*.5,h*.5)]
    d=min(d,w*.48,h*.48)
    return [(sx*(w*.5-d)+d*cos(pi*.5*(i+j/steps)),sy*(h*.5-d)+d*sin(pi*.5*(i+j/steps))) for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for j in range(steps+1)]
def geo_basis(z,hint=None):
    z=V(z).normalized()
    x=V(hint) if hint is not None else (X if abs(z.x)<.8 else Y)
    x=x-z*z.dot(x)
    if x.length<.0001:x=Z if abs(z.z)<.8 else X;x-=z*z.dot(x)
    x.normalize()
    return x,z.cross(x).normalized(),z
def bez(start,corner,end,steps=5):
    a,b,c=(V(pt) for pt in [start,corner,end])
    return [a*(1-t)**2+2*b*(1-t)*t+c*t*t for t in [j/steps for j in range(steps+1)]]
def soften(pts,d,n=4):
    pts=list(map(V,pts));q=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        l=b-a;r=c-b;u=min(l.length*.44,r.length*.44,d)
        q.extend(bez(b-u*l.normalized(),b,b+u*r.normalized(),n))
    return q+[pts[-1]]
def make_mat(kind):
    n='B23_'+kind
    if (mat:=bpy.data.materials.get(n)) is not None:return mat
    mat=bpy.data.materials.new(n)
    if kind=='Collider':
        mat.diffuse_color=(.02,.62,.91,1.)
        return mat
    mat.diffuse_color={'Structure':(.12,.155,.20,1),'Shell':(.52,.56,.62,1),'Raptor':(.075,.088,.11,1)}[kind]
    nd=mat.node_tree.nodes
    nt=mat.node_tree
    p=next(x for x in nd if x.type=='BSDF_PRINCIPLED')
    p.location=(0,140)
    for j,src in enumerate(['BaseColor','Metallic','Roughness','Normal']):
        f=str(T/f'{n}_{src}.png');assert Path(f).exists()
        tex=nd.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(f,check_existing=True);tex.name=n+'_'+src
        tex.location=(-630,420-302*j)
        tex.image.colorspace_settings.name='sRGB' if src=='BaseColor' else 'Non-Color'
        if src=='Normal':
            normal=nd.new('ShaderNodeNormalMap');normal.location=(-308,-365)
            nt.links.new(tex.outputs[0],normal.inputs['Color']);nt.links.new(normal.outputs[0],p.inputs['Normal'])
        else:nt.links.new(tex.outputs[0],p.inputs['Base Color' if not j else src])
    return mat
def atlas(kind,slot,u,v):
    # UV coordinates in each atlas region. Every MeshPart uses exactly one material.
    if kind=='Shell':
        return .0015+.997*u,1-(int(slot)%4+.002+.996*(1-v))/4
    if kind=='Collider':return u,v
    if kind=='Raptor':
        if slot in (16,17):
            return .002+.996*u,1-(slot-16+.012+.976*(1-v))/4
        slot=(slot%8)+8
    return (slot%4+.019+.962*u)*.25,1-(slot//4+.019+.962*(1-v))*.25
class G:
    def __init__(self,kind='Structure'):
        self.kind=kind;self.v=[];self.f=[];self.uv=[];self.smooth=[];self.ntri=0
    def add(self,p):
        i=len(self.v);self.v.append(V(p));return i
    def row(self,pts):
        return [self.add(a) for a in pts]
    def face(self,f,slot=0,uv=None,s=False):
        if uv is None:
            a=self.v[f[0]];u=(self.v[f[1]]-a).normalized()
            n=(self.v[f[1]]-a).cross(self.v[f[-1]]-a).normalized()
            v=n.cross(u)
            coords=[((self.v[i]-a).dot(u),(self.v[i]-a).dot(v)) for i in f]
            xs,ys=zip(*coords);x0=min(xs);y0=min(ys)
            X1=max(max(xs)-x0,.000001);Y1=max(max(ys)-y0,.000001)
            uv=[((x-x0)/X1,(y-y0)/Y1) for x,y in coords]
        self.f.append(tuple(f));self.smooth.append(s)
        self.uv.extend(atlas(self.kind,slot,u,v) for u,v in uv)
        self.ntri+=len(f)-2
    def link(self,a,b,slot=0,s=False,v0=0,v1=1,nrep=1,closed=True):
        n=len(a) if closed else len(a)-1
        assert len(a)==len(b) and n%nrep==0
        segs=n//nrep
        for i in range(n):
            j=(i+1)%len(a)
            u=(i%segs)/segs;w=u+1/segs
            self.face([a[i],a[j],b[j],b[i]],slot,[(u,v0),(w,v0),(w,v1),(u,v1)],s)
    def cap(self,a,slot=0,reverse=False,centre=None):
        pts=list(reversed(a)) if reverse else a
        if len(a)<10 and centre is None:
            self.face(pts,slot);return
        p=self.add(sum([self.v[i] for i in a],V())/len(a) if centre is None else centre)
        for i,j in zip(pts,pts[1:]+pts[:1]):self.face((p,i,j),slot)
    def prism(self,points,delta,slot=0):
        a=self.row(points);d=V(delta)
        b=self.row([self.v[i]+d for i in a])
        self.link(a,b,slot,False,nrep=len(a))
        self.cap(a,slot,True);self.cap(b,slot)
    def box(self,c,size,slot=0,axes=(X,Y,Z),bevel=0,steps=1):
        c=V(c);x,y,z=map(V,axes);w,h,d=size
        xy=polyround(w,h,bevel,steps)
        self.prism([c+x*a+y*b-z*(d*.5) for a,b in xy],z*d,slot)
    def wheel(self,c,r,dep,axis=Z,n=24,slot=0,hint=None):
        c=V(c);ax=V(axis).normalized()
        self.lathe(c,[(r,-dep/2),(r,dep/2)],n,slot,False,ax,hint)
    def rod(self,p,q,r,slot=0,n=12):
        p,q=V(p),V(q)
        self.wheel((p+q)/2,r,(p-q).length,(q-p).normalized(),n,slot)
    def beam(self,p,q,w,h,slot=0,hint=None,bevel=0):
        a,b=V(p),V(q);x,y,z=geo_basis(b-a,hint)
        self.box((a+b)/2,(w,h,(b-a).length),slot,(x,y,z),bevel)
    def lathe(self,c,profile,n,slot=0,closed=True,axis=Z,hint=None,mapping=None):
        x,y,z=geo_basis(axis,hint);c=V(c)
        p=[x*cos(tau*i/n)+y*sin(tau*i/n) for i in range(n)]
        rows=[self.row([c+d*r+z*k for d in p]) for r,k in profile]
        for i in range(len(profile) if closed else len(profile)-1):
            k,smooth,v0,v1,rep=mapping[i] if mapping is not None else (slot,True,0,1,1)
            self.link(rows[i],rows[(i+1)%len(rows)],k,smooth,v0,v1,rep)
        if not closed:
            self.cap(rows[0],slot,True);self.cap(rows[-1],slot)
    def torus(self,c,r,d,slot=0,axis=Z,n=32,m=8):
        self.lathe(c,[(r+d*cos(tau*i/m),d*sin(tau*i/m)) for i in range(m)],n,slot,True,axis)
    def ring(self,c,r,thick,h,slot=0,axis=Z,n=32):
        self.lathe(c,[(r,-h/2),(r,h/2),(r-thick,h/2),(r-thick,-h/2)],n,slot,True,axis)
    def arc(self,c,a0,a1,r,z0,z1,t,slot=0,n=16):
        low,high=[],[];c=V(c)
        for i in range(n+1):
            axis=rad(a0+(a1-a0)*i/n)
            low.append(self.row([c+axis*r+z0*Z,c+axis*r+z1*Z,c+axis*(r-t)+z1*Z,c+axis*(r-t)+z0*Z]))
        for i in range(n):
            for k in range(4):
                j=(k+1)%4
                self.face([low[i][k],low[i+1][k],low[i+1][j],low[i][j]],slot,[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)],True)
        self.cap(low[0],slot);self.cap(low[-1],slot,True)
    def pipe(self,pts,r,slot=0,n=10):
        pts=list(map(V,pts));x=None;loop=None
        for i,p in enumerate(pts):
            a=(p-pts[i-1]).normalized() if i>0 else V()
            b=(pts[i+1]-p).normalized() if i+1<len(pts) else V()
            x,y,t=geo_basis((a+b).normalized(),x)
            k=r[i] if isinstance(r,(tuple,list)) else r
            new=self.row([p+x*(k*cos(tau*j/n))+y*(k*sin(tau*j/n)) for j in range(n)])
            if loop is None:self.cap(new,slot,True)
            else:self.link(loop,new,slot,True,(i-1)/(len(pts)-1),i/(len(pts)-1))
            loop=new
        self.cap(loop,slot)
    def output(self,n,coll,parent,origin,role,source,owner='',level=0):
        assert len(self.v) and self.f and len(n)<=63
        assert n not in bpy.data.objects,n
        center=V(origin);m=bpy.data.meshes.new(n+'_geo')
        m.from_pydata([p-center for p in self.v],[],self.f)
        assert not m.validate(verbose=True),n
        uv=m.uv_layers.new(name='UVMap',do_init=False)
        arr=np.array(self.uv,dtype=np.float32).ravel()
        assert len(arr)==2*len(uv.data) and arr.min()>=-.000001 and arr.max()<=1.000001 and np.isfinite(arr).all(),n
        uv.uv.foreach_set('vector',arr)
        m.polygons.foreach_set('use_smooth',np.array(self.smooth,dtype=bool))
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges),'open mesh '+n
        bad=[(f.index,f.calc_area()) for f in bm.faces if f.calc_area()<1e-11]
        assert not bad,(n,bad[:10])
        assert bm.calc_volume()>1e-10,n
        bm.to_mesh(m);bm.free()
        m.update()
        m.set_sharp_from_angle(angle=radians((5.0 if level==1 else 7.0) if self.kind=='Shell' and level<3 else 39.0))
        m.materials.append(make_mat(self.kind))
        o=bpy.data.objects.new(n,m);coll.objects.link(o)
        o.parent=parent;o.location=center-V(parent.get('origin_m',(0,0,0))) if parent else center
        o['origin_m']=list(center)
        o['role']=role;o['source']=source;o['owner']=owner or n;o['lod']=level;o['tris']=self.ntri
        if role=='proxy':
            o.display_type='WIRE';o.hide_render=True
        if role!='study':assert self.ntri<=20000,(n,self.ntri)
        return o
class Build:
    def __init__(self,lod=0):
        self.lod=lod;self.prefix='' if not lod else 'L'+str(lod)+'_'
        self.sc=bpy.context.scene
        if not lod:
            self.vehicle=bpy.data.collections['B23_SuperHeavy'];self.root=bpy.data.objects['B23_Booster']
        else:
            self.vehicle=self.group('B23_LOD'+str(lod),self.sc.collection)
            self.root=self.empty('B23_Booster',(0,0,0),self.vehicle,None,role='root')
            self.vehicle.hide_render=True;self.vehicle.hide_viewport=True
        if not lod:
            self.proxy=self.group('B23_Collision',self.sc.collection)
            self.proxy.hide_render=True;self.proxy.hide_viewport=True
    def group(self,n,base=None):
        if base is None:base=self.vehicle
        if n in bpy.data.collections:return bpy.data.collections[n]
        c=bpy.data.collections.new(n);base.children.link(c);return c
    def subgroup(self,n):return self.group(self.prefix+'B23_'+n)
    def obj(self,n):return bpy.data.objects[self.prefix+n]
    def empty(self,n,p,coll,parent,role='datum'):
        assert self.prefix+n not in bpy.data.objects
        ob=bpy.data.objects.new(self.prefix+n,None);coll.objects.link(ob);ob.parent=parent
        ob.location=V(p)-V(parent.get('origin_m',(0,0,0))) if parent else p;ob['origin_m']=list(p)
        ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.15;ob['role']=role;ob['lod']=self.lod;return ob
    def primary(self,g,n,group,p,ref,proxy=None):
        ob=g.output(self.prefix+n,self.subgroup(group),self.root,p,'primary',ref,n,self.lod)
        if self.lod==0:
            assert proxy is not None,n
            ob['proxy']='COL_'+n
            proxy.output('COL_'+n,self.proxy,ob,p,'proxy',ref,n,0)
        return ob
    def detail(self,g,n,primary,ref,p=None,group=None):
        if isinstance(primary,str):primary=self.obj(primary)
        ob=g.output(self.prefix+n,self.subgroup(group) if group else primary.users_collection[0],primary,p if p is not None else primary['origin_m'],'detail',ref,primary['owner'],self.lod)
        return ob
    def L(self,*vals):return vals[self.lod]
def prox():return G('Collider')

