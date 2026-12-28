"""Join public city exteriors into streaming batches without editing the master assemblies."""
from pathlib import Path
import sys,os,json,time,importlib,shutil
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from scene import *
from mathutils import Matrix
META=OUT/'Inspection'
C=REVIEW/'City'
C.mkdir(exist_ok=True)
def box(o):
 b=np.array([o.matrix_world@V(v) for v in o.bound_box])
 return b.min(0),b.max(0)
def split_group(objs,limit):
 # Group nearby meshes without exceeding the Studio bounds or the triangle limit.
 out=[]
 for o in sorted(objs,key=lambda o:(round(o.location[0]/192),o.location[1],o.location[0],o.name)):
  a,b=box(o)
  n=o['tris']
  assert n<=20000 and (b-a).max()<579,(o.name,b-a)
  candidates=[]
  for i,(u,v,j,g) in enumerate(out):
   if j+n>limit:continue
   m=np.minimum(a,u);M=np.maximum(b,v)
   if (M-m).max()>570:continue
   # Keep small city blocks together first, even when a larger batch could fit them.
   candidates.append((np.linalg.norm((M-m)-(v-u))+.21*np.linalg.norm(a+b-u-v),i,m,M))
  if not candidates:out.append([a,b,n,[o]])
  else:
   _,i,m,M=min(candidates,key=lambda t:t[0])
   out[i][:2]=[m,M];out[i][2]+=n;out[i][-1].append(o)
 return out
def merge(it,lod,dist,num):
 a,b,n,group=it
 center=(a+b)*.5
 title=f'City{lod}_{dist}_{num:03}'
 names=[o.name for o in group]
 o=group[0]
 for x in group:x.select_set(True)
 bpy.context.view_layer.objects.active=o
 if len(group)>1:bpy.ops.object.join()
 assert len(o.data.materials)==1 and len(o.data.uv_layers)==1,(title,len(o.data.materials))
 d=V(center)-o.location
 o.data.transform(Matrix.Translation(-d))
 o.location=V(center);o.name=title;o.data.name=title
 o.select_set(False)
 o.data.calc_loop_triangles()
 assert len(o.data.loop_triangles)==n,(title,n,len(o.data.loop_triangles))
 return dict(mesh=title,district=dist,dimensions=xyz(b-a),pivot=xyz(center),triangles=n,components=names)
def export(lod):
 start=time.time()
 bpy.ops.wm.open_mainfile(filepath=str(TEMP/f'S09_L{lod}.blend'))
 bpy.context.view_layer.update()
 bpy.ops.object.select_all(action='DESELECT')
 district=defaultdict(list)
 for o in bpy.context.scene.objects:
  assert o.type=='MESH' and o['district'] in DIST
  district[o['district']].append(o)
 n=sum(len(g) for g in district.values())
 rows=[]
 for d,objs in sorted(district.items()):
  for i,p in enumerate(split_group(objs,[14400,8700,6200][lod])):
   rows.append(merge(p,lod,d,i+1))
 bpy.context.view_layer.update()
 bpy.ops.object.select_all(action='SELECT')
 assert len(rows)==len(bpy.context.selected_objects)
 assert sum(len(r['components']) for r in rows)==n
 dest=OUT/'Studio'/f'City_LOD{lod}.fbx'
 result=bpy.ops.export_scene.fbx(filepath=str(dest),use_selection=True,global_scale=3.5,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH'},use_triangles=True,mesh_smooth_type='OFF',use_mesh_modifiers=False,path_mode='RELATIVE',bake_anim=False)
 assert 'FINISHED' in result
 report=dict(stage=10,lod=lod,label=STAGES[9],meshes=n,batches=len(rows),triangles=sum(r['triangles'] for r in rows),max_tris=max(r['triangles'] for r in rows),max_axis=max(max(r['dimensions']) for r in rows),manifest=rows)
 (REVIEW/f'S10_L{lod}.json').write_text(json.dumps(report))
 print('EXPORT',json.dumps({k:v for k,v in report.items() if k!='manifest'}),f'Elapsed {time.time()-start:.1f}s',flush=True)
def bake(lod):
 ns={'__file__':str(base.parent/'studio'/'bake.py')}
 exec(Path(ns['__file__']).read_text().split('args=sys.argv')[0],ns)
 ns['p']=REVIEW
 folder=ns['lib']/'City';folder.mkdir(exist_ok=True)
 src=OUT/'Studio'/f'City_LOD{lod}.fbx'
 ns['gather'](f'City/L{lod}',src)
 manifest=json.loads((REVIEW/f'S10_L{lod}.json').read_text())
 by_name={r['mesh']:r for r in manifest['manifest']}
 tx=np.array([[1,0,0],[0,0,1],[0,-1,0]])
 seen=set()
 derror=0;perror=0;berror=0
 records=json.loads((C/f'L{lod}.json').read_text())
 for x in records:
  n=x['name'];r=by_name[n]
  assert n not in seen and x['tri']==r['triangles'] and x['mat']==COLOR,(n,x['tri'],r['triangles'],x['mat'])
  derror=max(derror,abs((abs(tx)@r['dimensions'])*K-x['size']).max())
  perror=max(perror,abs(tx@r['pivot']*K-x['pivot']).max())
  berror=max(berror,abs(tx@r['pivot']*K-x['ctr']).max())
  assert max(x['size'])<2048 and min(x['size'])>.001,(n,x['size'])
  seen.add(n)
 assert len(seen)==len(by_name)
 assert max(derror,perror,berror)<.06,(derror,perror,berror)
 proof=dict(stage=11,lod=lod,label=STAGES[10],triangles=sum(r['tri'] for r in records),batches=len(seen),max_vertices=max(r['vert'] for r in records),mesh_bytes=sum((folder/f'L{lod}'/(n+'.mesh')).stat().st_size for n in seen),max_axis_error_studs=derror,max_pivot_error_studs=perror,max_center_error_studs=berror)
 (REVIEW/f'S11_L{lod}.json').write_text(json.dumps(proof))
 print('FBX → STUDIO',proof,flush=True)
 if lod==0:shutil.copyfile(OUT/'Textures'/'Starbase_BaseColor.png',folder/'Starbase_BaseColor.png')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 for k in [0,1,2]:
  if not args or f'E{k}' in args:export(k)
 for k in [0,1,2]:
  if not args or f'B{k}' in args:bake(k)

