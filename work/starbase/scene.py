"""Meter-scale, georeferenced Blender geometry for the city around the flight hardware."""
from pathlib import Path
import sys, os, json, time, random, re
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'booster'))
from layers import *
import geom,bpy,bmesh,mapbox_earcut
from geom import V,X,Y,Z,OR,Matrix
from collections import defaultdict,Counter
OUT=base.parents[1]/'outputs'/'Starbase'
TEMP=base/'revstages'
REVIEW=base/'revchecks'
for name in (OUT,TEMP,REVIEW,OUT/'Textures',OUT/'Studio',OUT/'Inspection'):name.mkdir(parents=True,exist_ok=True)
K=3.5
GROUND=-13.048
A=GROUND+.082
PAD=V((0,-33.5,0))
COLOR='Starbase'
STAGES=['Reference alignment','Surface atlas and streets','Boca Chica blocks','Civic core and west district','Starfactory and offices','Assembly halls and Sanchez','Launch apron and tank farms','Pad 1 reconstruction','Massey test grounds','Level of detail and collision audit','Export and game integration']
DIST=['PadTwo','Approach','Farm','PadOne','Dunes','Causeway','Civic','Village','Residences','Works','Bays','Sanchez','SH4West','RioWest','MilkyWay','Massey']
def vec(p,z=0):return V((p[0],p[1],z))
def axis(a):return V((cos(radians(a)),sin(radians(a)),0))
def uvgrid(kind,slot,u,v):
 return ((int(slot)%8+.022+.956*min(1,max(0,u)))/8,1-(int(slot)//8+.022+.956*(1-min(1,max(0,v))))/8)
geom.atlas=uvgrid
def material(kind):
 name=COLOR if kind=='City' else kind
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=bpy.data.materials.new(name)
 if kind!='City':
  m.diffuse_color=(.075,.67,.82,1) if kind=='Study' else (.25,.7,.13,1)
  return m
 m.diffuse_color=(.53,.51,.48,1)
 m.use_nodes=True
 nt=m.node_tree
 nd=nt.nodes
 p=next(x for x in nd if x.type=='BSDF_PRINCIPLED')
 p.location=(0,60)
 for j,src in enumerate(['BaseColor','Metallic','Roughness','Normal']):
  f=OUT/'Textures'/f'{COLOR}_{src}.png'
  assert f.is_file(),str(f)
  t=nd.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(f),check_existing=True)
  t.image.colorspace_settings.name='sRGB' if src=='BaseColor' else 'Non-Color'
  t.location=(-660,390-294*j)
  t.name=COLOR+'_'+src;t.label=src
  if src=='Normal':
   norm=nd.new('ShaderNodeNormalMap');norm.location=(-340,-340)
   nt.links.new(t.outputs[0],norm.inputs['Color']);nt.links.new(norm.outputs[0],p.inputs['Normal'])
  else:nt.links.new(t.outputs[0],p.inputs['Base Color' if not j else src])
 return m
geom.make_mat=material
def meshname(s):return re.sub(r'[^0-9a-zA-Z_]+','_',s).strip('_')
def coll(name,parent=None):
 if name in bpy.data.collections:return bpy.data.collections[name]
 c=bpy.data.collections.new(name);(parent or bpy.context.scene.collection).children.link(c);return c
def group(s):
 idx=DIST.index(s)
 return f'{idx+1:02}_{s}'
def hashv(s):return sum((j+1)*ord(x) for j,x in enumerate(str(s)))
def xyz(p):return [round(float(t),5) for t in p]
class Draw(geom.G):
 def __init__(self,kind='City'):
  super().__init__(kind)
 def extrude(self,geom2d,z,b,slot,wall=None,r=None,simplify=.004):
  """Arbitrary multiring footprint. Triangulate caps separately and preserve boundary UVs."""
  for pl in polygons(simple(geom2d,simplify)):
   if pl.area<.008:continue
   pl=sh.orient_polygons(pl)
   cells=[np.array(a.coords,dtype=np.float64)[:-1] for a in (pl.exterior,*pl.interiors)]
   rings=np.cumsum([len(q) for q in cells]).astype(np.uint32)
   v=np.vstack(cells)
   f=mapbox_earcut.triangulate_float64(v,rings).reshape(-1,3)
   if not len(f):continue
   # Keep exact original shape, including indexed curved boundaries.
   u=(v-v.min(axis=0))/np.maximum(np.ptp(v,axis=0),1e-6)
   bottom=self.row([(*pt,z) for pt in v]);top=self.row([(*pt,z+b) for pt in v])
   low=0
   for hi in rings:
    hi=int(hi)
    self.link(bottom[low:hi],top[low:hi],slot if wall is None else wall,False,nrep=hi-low)
    low=hi
   for tris in f:
    self.face([bottom[i] for i in tris[::-1]],slot,[u[i] for i in tris[::-1]])
    self.face([top[i] for i in tris],slot,[u[i] for i in tris])
 def stacked(self,p,q,slot=0,upper=None):
  n=len(p);assert len(q)==n
  a=self.row(p);b=self.row(q)
  self.link(a,b,slot,False,nrep=n)
  self.cap(a,slot,True);self.cap(b,slot if upper==None else upper)
 def absorb(self,obj):
  off=len(self.v);self.v.extend(obj.v);self.f.extend([tuple(n+off for n in f) for f in obj.f]);self.uv.extend(obj.uv);self.smooth.extend(obj.smooth);self.ntri+=obj.ntri
class Local(Draw):
 def __init__(self,c,ang=0,z=A,kind='City'):
  super().__init__(kind)
  self.c=vec(c,z);self.ang=ang;self.x=axis(ang);self.y=axis(ang+90)
 def p(self,x=0,y=0,z=0):return self.c+self.x*x+self.y*y+Z*z
 def rect(self,x,y,z,w,d,h,slot,angle=0,bevel=0,steps=1):
  ux,uy=(self.x,self.y) if not angle else (axis(self.ang+angle),axis(self.ang+angle+90))
  self.box(self.p(x,y,z),(w,d,h),slot,(ux,uy,Z),bevel,steps)
 def tube(self,p,q,r,slot,n=10):self.rod(self.p(*p),self.p(*q),r,slot,n)
 def shaft(self,p,q,w,d,slot,hint=None):self.beam(self.p(*p),self.p(*q),w,d,slot,hint)
 def disc(self,x,y,z,r,h,slot,n=16):self.wheel(self.p(x,y,z),r,h,Z,n,slot)
 def hoop(self,x,y,z,r,t,h,slot,n=16):self.ring(self.p(x,y,z),r,t,h,slot,Z,n)
 def band(self,x,y,z,r0,r1,h,slot,n=16):self.lathe(self.p(x,y,z),[(r0,-h/2),(r1,h/2)],n,slot,False)
 def line(self,pts,r,slot,n=8):self.pipe([self.p(*a) for a in pts],r,slot,n)
 def profile(self,pts,d0,d1,slot):
  self.prism([self.p(x,d1,z) for x,z in pts],self.y*(d0-d1),slot)
 def roof(self,v,w,z,x,y,rise,ridge,slot):
  a=[(-v/2+x,y-w/2,z),(v/2+x,y-w/2,z),(v/2+x,y+w/2,z),(-v/2+x,y+w/2,z)]
  b=[(-ridge/2+x,y-.04,z+rise),(ridge/2+x,y-.04,z+rise),(ridge/2+x,y+.04,z+rise),(-ridge/2+x,y+.04,z+rise)]
  self.stacked([self.p(*q) for q in a],[self.p(*q) for q in b],slot)
class City:
 def __init__(self,k,lod=0):
  self.stage=k
  self.lod=lod
  self.scene=bpy.context.scene
  self.identifier='SB'+str(lod)
  self.main=coll(self.identifier+'_Starbase')
  self.visible=coll(self.identifier+'_'+str(k).zfill(2)+'_'+meshname(STAGES[k-1]),self.main)
  self.prefix=f'{self.identifier}_{k:02}_'
  self.counter=Counter()
  self.records=[]
  self.proxies=[]
  self.bins={}
  self.rng=random.Random(1600+k)
  self.pre={}
 def choose(self,*values):return values[self.lod]
 @property
 def high(self):return self.lod==0
 @property
 def mid(self):return self.lod<2
 def out(self,g,n,ref,origin=None,dist=None,role='Architecture',owner=None):
  if g.ntri==0:return None
  if origin is None:
   if isinstance(g,Local):origin=g.c
   else:
    a=np.array(g.v);origin=mid(a)
  if dist is None:dist=district(*origin[:2])
  stem=(self.prefix+dist+'_'+meshname(n))[:58]
  self.counter[stem]+=1
  objname=stem+(f'_{self.counter[stem]:03}' if self.counter[stem]>1 else '')
  c=coll(self.prefix+group(dist),self.visible)
  o=g.output(objname,c,None,origin,'study' if self.stage==1 else role,ref,owner or objname,self.lod)
  o['district']=dist
  o['stage']=self.stage
  o['source_date']='2026-12-26 snapshot'
  self.records.append(o)
  return o
 def batch(self,g,n,ref,dist=None,step=190):
  if not g.ntri:return
  c=g.c if isinstance(g,Local) else mid(np.array(g.v))
  if dist is None:dist=district(*c[:2])
  key=(dist,n,ref,floor(c[0]/step),floor(c[1]/step))
  u=self.bins.get(key)
  if u and u.ntri+g.ntri>17800:
   self.out(u,n,ref,dist=dist,role='Detail')
   u=None
  if u is None:u=self.bins[key]=Draw()
  u.absorb(g)
 def flush(self):
  for (dist,n,ref,_,_),g in self.bins.items():self.out(g,n,ref,dist=dist,role='Detail')
  self.bins={}
 def hit(self,label,p,size,ang=0,dist=None,shape=1,matrix=None):
  if self.lod:return
  if not dist:dist=district(*p[:2])
  assert min(size)>.001 and max(size)<578,(label,size)
  m=[xyz(a) for a in ((axis(ang),axis(ang+90),Z) if matrix is None else matrix)]
  self.proxies.append((label,dist,xyz(p),xyz(size),m,shape))
 def boxhit(self,label,g,size,offset=(0,0,0),dist=None,shape=1):
  self.hit(label,g.p(*offset),size,g.ang,dist,shape)
 def validate(self):
  self.flush()
  bpy.context.view_layer.update()
  rec=[]
  for o in self.records:
   w=o.matrix_world.translation
   assert (w-V(o['origin_m'])).length<.002,(o.name,list(w))
   assert list(o.scale)==[1,1,1] and o.type=='MESH'
   d=np.array(o.dimensions);bb=np.array(o.bound_box)
   assert np.isfinite(d).all() and min(d)>.0005 and max(d)<579,(o.name,d.tolist())
   assert len(o.data.materials)==1 and len(o.data.uv_layers)==1 and o['source']
   assert o['tris']<=20000,(o.name,o['tris'])
   rec.append(dict(mesh=o.name,role=o['role'],district=o['district'],triangles=o['tris'],pivot=xyz(w),dimensions=xyz(d),references=o['source']))
  for lbl,dist,pt,sz,m,shape in self.proxies:
   assert abs(np.linalg.det(m)-1)<.001,(lbl,m)
   assert np.isfinite(pt+sz).all()
  assert rec
  report=dict(stage=self.stage,lod=self.lod,label=STAGES[self.stage-1],triangles=sum(o['triangles'] for o in rec),meshes=len(rec),proxies=len(self.proxies),largest=max(o['triangles'] for o in rec),manifest=rec)
  dest=REVIEW/f'S{self.stage:02}_L{self.lod}'
  dest.with_suffix('.json').write_text(json.dumps(report))
  if self.lod==0:(REVIEW/f'S{self.stage:02}_collision.json').write_text(json.dumps(self.proxies))
  print('CHECKED',json.dumps({k:v for k,v in report.items() if k!='manifest'}),flush=True)
  return report

