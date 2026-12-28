from stage import *
from math import sin, cos, radians, pi, atan2, sqrt
import gzip
from collections import Counter
Z=Vector((0,0,1)); X=Vector((1,0,0)); Y=Vector((0,1,0))
V=Vector
def vec(v): return tuple(float(u) for u in v)
def line(a,b,f): return V(a).lerp(V(b),f)
def normal(v): return V(v).normalized()
def perp(a): return V((-a[1],a[0],0))
def pair(a,b): return V(a),V(b)
def safe_name(s): return s.replace(' ','_').replace('.','_').replace('/','_')
def uv_box(mat):
    x,y,w,h=TEX[mat]
    inset=.017
    return ((x+inset)/8,(8-y-h+inset)/8,(w-2*inset)/8,(h-2*inset)/8)
CH={k:uv_box(k) for k in TEX}
def material(full):
    mat=bpy.data.materials.get(ATLAS) or bpy.data.materials.new(ATLAS)
    mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    p=nt.nodes.new('ShaderNodeBsdfPrincipled');p.location=(180,20)
    p.inputs['Roughness'].default_value=.48;p.inputs['Metallic'].default_value=.50
    dst=nt.nodes.new('ShaderNodeOutputMaterial');dst.location=(540,20)
    nt.links.new(p.outputs['BSDF'],dst.inputs['Surface'])
    base=None
    for i,name in enumerate(SETS):
        if i and not full:continue
        tex=nt.nodes.new('ShaderNodeTexImage');tex.name=ATLAS+'_'+name
        image=bpy.data.images.load(str(OUT/'Textures'/f'{ATLAS}_{name}.png'),check_existing=True)
        image.colorspace_settings.name='sRGB' if i==0 else 'Non-Color'
        tex.image=image;tex.location=(-595,420-300*i);tex.label=['Base color  •  sRGB','Normal  •  OpenGL','Roughness','Metallic'][i]
        if i==0:base=tex
        if i==1:
            norm=nt.nodes.new('ShaderNodeNormalMap');norm.location=(-200,-180);norm.space='TANGENT';norm.inputs['Strength'].default_value=.88
            nt.links.new(tex.outputs['Color'],norm.inputs['Color'])
            nt.links.new(norm.outputs['Normal'],p.inputs['Normal'])
        else:
            nt.links.new(tex.outputs['Color'],p.inputs['Base Color' if i==0 else name])
    nt.nodes.active=base
    for n in nt.nodes:n.select=(n==base)
    return mat
def profile(w,h,b):
    w*=.5;h*=.5
    if b<1.e-5:return [(-w,-h),(w,-h),(w,h),(-w,h)]
    b=min(b,w*.85,h*.85)
    return [(-w+b,-h),(w-b,-h),(w,-h+b),(w,h-b),(w-b,h),(-w+b,h),(-w,h-b),(-w,-h+b)]
def circle(r,n):
    return [(cos(i*2*pi/n)*r,sin(i*2*pi/n)*r) for i in range(n)]
def basis(axis,ux=None):
    if ux is None: ux=(Z.cross(axis) if abs(axis.z)<.99999 else X)
    u=V(ux)
    u=(u-axis.dot(u)*axis).normalized()
    if u.length<.05:
        u=normal(Y.cross(axis)) if abs(axis.dot(Y))<.95 else normal(X.cross(axis))
    return u,axis.cross(u).normalized()
class Batch:
    def __init__(self):
        self.v=[];self.f=[];self.uv=[];self.smo=[];self.tri=0;self.n=0;self.mats=Counter()
    def add(self,p,level):
        mode,detail,mat,data=p
        if level>detail:return
        self.n+=1;self.mats[mat]+=1
        # Rotate and trim the atlas crop deterministically for repeated metal members.
        u,v,s,t=CH[mat]
        if mat in ('steel','beam','char','dark','alloy','concrete','polish','seal','wire','safety','white'):
            jitter=((self.n*991) % 173)/173
            u+=s*.17*jitter;v+=t*.15*(1-jitter);s*=.82;t*=.84
        if mode in ('prism','rod'):
            a,b,w,h,bv,ux=data[:6]
            a,b=pair(a,b)
            nrm=(b-a).normalized()
            e,f=basis(nrm,ux)
            if mode=='rod':
                seg=int(h)
                if level==1:seg=max(5,min(seg,round(seg*.58)))
                if level>=2:seg=max(4,min(seg,round(seg*.34)))
                pts=circle(w,seg)
            else:
                pts=profile(w,h,bv if level==0 else 0.)
            verts=[e*dx+f*dy for dx,dy in pts]
            rings=[[a+d for d in verts],[b+d for d in verts]]
            smooth=mode=='rod' and len(pts)>=7
        elif mode=='form':
            a,b,ux,pts=data
            a,b=pair(a,b)
            nrm=(b-a).normalized();e,f=basis(nrm,ux)
            rings=[[pos+e*dx+f*dy for dx,dy in pts] for pos in [a,b]]
            smooth=False
        elif mode=='hose':
            path,r,seg=data
            path=[V(x) for x in path]
            seg=int(seg)
            if level==1:seg=max(5,seg//2+1)
            if level>=2: seg=4
            pts=circle(r,seg);rings=[];hx=None
            for j,pos in enumerate(path):
                axis=normal(path[min(j+1,len(path)-1)]-path[max(j-1,0)])
                e,f=basis(axis,hx)
                hx=e
                rings.append([pos+e*dx+f*dy for dx,dy in pts])
            smooth=True
        elif mode=='shell':
            # Cylindrical ring with matched external and internal wall segments.
            a,b,outer,inner,seg=data
            a,b=pair(a,b);nrm=normal(b-a);e,f=basis(nrm)
            seg=int(seg)
            if level==1:seg=max(8,seg//2)
            if level>=2:seg=max(5,seg//3)
            dirs=[dx*e+dy*f for dx,dy in circle(1,seg)]
            rings=[[pos+radius*d for d in dirs] for pos,radius in ((a,outer),(b,outer),(b,inner),(a,inner))]
            smooth=True
        else: raise KeyError(mode)
        n=len(rings[0]);N=len(rings)
        roll=mode=='shell'
        base=len(self.v)
        for ring in rings:self.v.extend(ring)
        if not roll:
            xs=[p[0] for p in pts];ys=[p[1] for p in pts]
            u0=min(xs);v0=min(ys)
            us=s/(max(xs)-u0);vs=t/(max(ys)-v0)
            # Directional cap mapping: front and back both occupy their own atlas cell.
            cap=[(u+(x-u0)*us,v+(y-v0)*vs) for x,y in pts]
            self.f.extend([list(range(base+n-1,base-1,-1)),list(range(base+(N-1)*n,base+N*n))])
            self.uv.extend(reversed(cap));self.uv.extend(cap);self.smo.extend([False,False]);self.tri+=2*(n-2)
        layer_count=N if roll else N-1
        for j in range(layer_count):
            row=base+j*n;nxt=base+((j+1)%N)*n
            for i in range(n):
                k=(i+1)%n
                self.f.append((row+i,row+k,nxt+k,nxt+i))
                use_smooth=smooth and (not roll or j%2==0)
                self.smo.append(use_smooth)
                if mode in ('form','prism'):
                    # Map the lengthwise dimension to the first atlas axis.
                    if abs(nrm.z)>.985 and mat not in ('weld','wire'):
                        self.uv.extend(((u,v),(u+s,v),(u+s,v+t),(u,v+t)))
                    else:
                        self.uv.extend(((u,v+t),(u,v),(u+s,v),(u+s,v+t)))
                else:
                    ua=u+s*i/n;ub=u+s*(i+1)/n
                    va=v+t*j/layer_count;vb=v+t*(j+1)/layer_count
                    self.uv.extend(((ua,va),(ub,va),(ub,vb),(ua,vb)))
                self.tri+=2
    def finish(self,name,group,owner,level,origin=None,reason='',src=''):
        if self.n==0:return None
        assert self.tri<=20000,(name,self.tri)
        assert bpy.data.objects.get(name) is None, ('duplicate',name)
        if origin is None:
            a=np.array(self.v,dtype=np.float64)
            origin=tuple((a.min(0)+a.max(0))*.5)
        org=V(origin)
        me=bpy.data.meshes.new(name)
        me.from_pydata([v-org for v in self.v],[],self.f)
        me.materials.append(bpy.data.materials[ATLAS])
        layer=me.uv_layers.new(name='UVMap')
        layer.uv.foreach_set('vector',np.asarray(self.uv,dtype='f').ravel())
        me.polygons.foreach_set('use_smooth',np.asarray(self.smo,dtype='bool'))
        me.update()
        ob=bpy.data.objects.new(name,me)
        ob.location=origin
        link(group,ob)
        par=get(CONTROLS.get(owner,owner))
        ob.parent=par
        ob.matrix_parent_inverse.identity()
        # At build pose model controllers have unit basis and identity rotation.
        ob.matrix_basis=par.matrix_world.inverted()@Matrix.Translation(org)
        ob['level']=level
        ob['assembly']=owner
        ob['members']=self.n
        ob['role']=reason if reason else group
        ob['source']=src or 'Flight 16 • visible outline. Section depths estimated.'
        ob['triangles']=self.tri
        ob['finish']=', '.join(sorted(self.mats))
        if level=='COL':ob.display_type='WIRE';ob.hide_render=True
        return ob
class Part:
    def __init__(self,book,name,coll,owner='Static',origin=None,detail=2,role='',source=''):
        self.name=safe_name(name);self.coll=coll;self.owner=owner
        self.origin=vec(origin) if origin is not None else None
        self.level=detail;self.prim=[];self.role=role;self.source=source
        book.parts.append(self)
    def add(self,k,d,m,data):
        assert m in TEX,(self.name,m)
        self.prim.append((k,self.level if d is None else min(self.level,d),m,data))
    def member(self,a,b,w,h=None,m='steel',d=None,bv=0.,ux=None):
        if (V(a)-V(b)).length<.0001:raise AssertionError((self.name,'short',a,b))
        self.add('prism',d,m,(vec(a),vec(b),w,h if h is not None else w,bv,vec(ux) if ux is not None else None))
    def box(self,p,sz,m='steel',d=None,bv=0.,yaw=0.):
        a,b,h=sz;z0=h*.5*Z
        self.member(V(p)-z0,V(p)+z0,a,b,m,d,bv,(cos(yaw),sin(yaw),0.))
    def fitted(self,p,u,v,size,m='steel',d=None,bv=0.):
        # Width axis u, height axis v, depth along cross. X, Y, Z local.
        n=normal(v);delta=size[2]*.5*n
        self.member(V(p)-delta,V(p)+delta,size[0],size[1],m,d,bv,u)
    def rod(self,a,b,r,m='alloy',d=None,n=10):
        if (V(a)-V(b)).length<.0001:raise AssertionError((self.name,'short rod',a,b))
        self.add('rod',d,m,(vec(a),vec(b),r,n,0.,None))
    def disk(self,p,axis,r,depth,m='alloy',d=None,n=12):
        delta=normal(axis)*depth*.5;self.rod(V(p)-delta,V(p)+delta,r,m,d,n)
    def shell(self,p,axis,r,ri,width,m='steel',d=None,n=16):
        delta=normal(axis)*width*.5
        self.add('shell',d,m,(vec(V(p)-delta),vec(V(p)+delta),r,ri,n))
    def hose(self,path,r,m='seal',d=None,n=8):
        assert len(path)>=2
        self.add('hose',d,m,([vec(v) for v in path],r,n))
    def profile(self,c,axis,ux,points,depth,m='steel',d=None):
        axis=normal(axis)
        a=V(c)-axis*depth*.5;b=V(c)+axis*depth*.5
        ps=list(points)
        area=sum(p[0]*ps[(i+1)%len(ps)][1]-p[1]*ps[(i+1)%len(ps)][0] for i,p in enumerate(ps))
        if area<0:ps.reverse()
        assert abs(area)>.000001,(self.name,points)
        self.add('form',d,m,(vec(a),vec(b),vec(ux),ps))
    def bolt(self,p,axis,r=.035,d=0,washer=False):
        ax=normal(axis);p=V(p)
        if washer:
            self.disk(p+.10*r*ax,ax,r*1.46,.23*r,'dark',d,n=9)
            p+=.18*r*ax
        self.disk(p+.28*r*ax,ax,r,.66*r,'alloy',d,n=6)
    def flange(self,p,axis,r,m='alloy',d=1,n=8):
        p=V(p);ax=normal(axis);e,f=basis(ax)
        for side in [-1,1]:
            self.disk(p+ax*(side*.122*r),ax,r*1.41,.184*r,m,d,16)
        self.disk(p,ax,r*1.35,.07*r,'seal',min(d,1),12)
        for j in range(n):
            a=(2*pi*j)/n
            q=p+(e*cos(a)+f*sin(a))*1.193*r
            self.disk(q,ax,r*.105,.58*r,'dark',0,6)
    def i_beam(self,a,b,w,h,m='beam',d=None,flange=.045,ux=None):
        a,b=pair(a,b);n=normal(b-a);u,v=basis(n,ux)
        delta=v*(h-flange)*.5
        self.member(a+delta,b+delta,w,flange,m,d,0,u)
        self.member(a-delta,b-delta,w,flange,m,d,0,u)
        self.member(a,b,flange,h-2*flange,m,d,0,u)
    def asdict(self): return dict(name=self.name,coll=self.coll,owner=self.owner,origin=self.origin,primitives=self.prim,role=self.role,source=self.source)
def store_mesh(desc,level=0,prefix='',limit=17700,collision=False):
    label='COL' if collision else f'LOD{level}'
    group='col' if collision else desc['coll'] if level==0 else f'lod{level}'
    name=prefix+desc['name']
    batch=Batch()
    objects=[]
    def write(b):
        if not b.n:return
        tag=name if not objects else name+f'_{len(objects)+1:02}'
        assert len(tag)<62, tag
        objects.append(b.finish(tag,group,desc['owner'],label,desc.get('origin'),desc.get('role',''),desc.get('source','')))
    for p in desc['primitives']:
        if level>p[1]:continue
        if batch.tri>=limit:
            write(batch);batch=Batch()
        batch.add(p,level)
    write(batch)
    return objects
class Book:
    def __init__(self,stage):
        self.parts=[];self.stage=stage
    def part(self,*args,**kwargs):return Part(self,*args,**kwargs)
    def commit(self):
        bpy.context.view_layer.update()
        names=set()
        entries=[];out=[]
        for part in self.parts:
            assert part.name not in names,part.name
            names.add(part.name)
            desc=part.asdict();entries.append(desc)
            out.extend(store_mesh(desc,prefix='T2_'))
        with gzip.open(AUDIT/f'parts{self.stage:02}.json.gz','wt',encoding='utf8') as f:json.dump(entries,f,separators=(',',':'))
        print('BUILT',self.stage,len(out),'meshes',sum(o['triangles'] for o in out),'triangles')
        bpy.context.view_layer.update()
        return out
def descriptors():
    data=[]
    for i in range(2,9):
        p=AUDIT/f'parts{i:02}.json.gz'
        if p.is_file():
            with gzip.open(p,'rt',encoding='utf8') as f:data.extend(json.load(f))
    return data
def direct_empty(name,pt,coll,owner,style='PLAIN_AXES',scale=.4,role=''):
    o=empty(name,pt,coll,owner,style,scale)
    o['role']=role
    bpy.context.view_layer.update()
    return o
def wall(index):
    a,b=[V((*FACEPTS[j%4],0)) for j in (index,index+1)]
    u=normal(b-a)
    n=normal(u.cross(Z))
    return (a+b)*.5,u,n,(a-b).length*.5
def wallpart(g,c,u,size,m='steel',d=2,bv=0):
    g.fitted(c,u,Z,size,m,d,bv)
def shape(g,c,u,n,poly,width,m='steel',d=2):
    g.profile(c,n,u,poly,width,m,d)
def stanchions(g,a,b,h=1.07,space=1.8,mat='alloy',d=1,toe=True,roundbar=False):
    a,b=pair(a,b);axis=normal(b-a)
    n=max(1,math.ceil((b-a).length/space))
    for i in range(n+1):
        p=line(a,b,i/n)
        if roundbar:g.rod(p,p+Z*h,.026,mat,d,8)
        else:g.member(p,p+Z*h,.05,.045,mat,d)
    for height in (h*.51,h):
        if roundbar:g.rod(a+Z*height,b+Z*height,.026,mat,d,8)
        else:g.member(a+Z*height,b+Z*height,.041,.045,mat,d)
    if toe:g.member(a+Z*.074,b+Z*.074,.045,.14,'dark',d)
