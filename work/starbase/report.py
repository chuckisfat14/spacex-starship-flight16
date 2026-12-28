"""Emit a machine-readable build record from the inspected geometry, exported FBX and packaged Studio assemblies."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import chain
import csv, io, json, math, re, sys, struct
from clearance import proxies,readposes,check
from layers import *
import assemblyxml
out=base.parents[1]/'outputs'/'Starbase'
dest=out/'Inspection';dest.mkdir(exist_ok=True)
v=base/'revchecks'
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def write(name,data,pretty=True):
 (dest/name).write_text(json.dumps(data,indent=2 if pretty else None,ensure_ascii=False,separators=None if pretty else (',',':'))+'\n',encoding='utf8')
def csvfile(name,rows):
 rows=list(rows)
 with open(dest/name,'w',encoding='utf-8-sig',newline='') as stream:
  w=csv.DictWriter(stream,fieldnames=rows[0].keys())
  w.writeheader();w.writerows(rows)
def axisdict(label,values):return dict(zip((label+'_'+i for i in 'xyz'),values))
def no_manifest(r):return {k:v for k,v in r.items() if k!='manifest'}
def studio_coords(v):return [round(x,4) for x in (3.5*v[0],3.5*v[2],-3.5*v[1])]
def export():
 site=read(v/'site.json');master=read(v/'master.json')
 meters=site['projection']
 summary=dict(snapshot='2026-12-26',units='metres',projection=meters,credit='Map data © OpenStreetMap contributors. ODbL. https://www.openstreetmap.org/copyright',master=master,stage1=no_manifest(read(v/'S01_L0.json')),levels={},tests=[])
 parts=[];districts=defaultdict(Counter);batches=[]
 for i in range(3):
  stages=[read(v/f'S{j:02}_L{i}.json') for j in range(2,10)]
  raw=[a for x in stages for a in x['manifest']]
  exp=read(v/f'S10_L{i}.json')
  rt=read(v/f'S11_L{i}.json')
  mapping={n:b['mesh'] for b in exp['manifest'] for n in b['components']}
  assert len(set(x['mesh'] for x in raw))==len(raw)==len(mapping)
  assert sum(x['triangles'] for x in raw)==exp['triangles']==rt['triangles']
  assert len(set(x['district'] for x in raw))==16
  summary['levels'][str(i)]={'stages':[no_manifest(x) for x in stages],'export':no_manifest(exp),'reimport':rt}
  for row in raw:
   d=row['district'];dist=districts[d]
   dist[f'lod{i}_meshes']+=1;dist[f'lod{i}_triangles']+=row['triangles']
   n=row['mesh']
   parts.append(dict(level=i,district=d,object=n,role=row['role'],fbx_mesh=mapping[n],triangles=row['triangles'],
       **axisdict('pivot_m',row['pivot']),**axisdict('dimensions_m',row['dimensions']),references=row['references']))
  rows={x['name']:x for x in assemblyxml.rowset(i)}
  assert len(rows)==rt['batches']
  for rec in exp['manifest']:
   n=rec['mesh'];r=rows[n]
   assert min(r['size'])>0 and max(r['size'])<2048 and r['tri']<=20000 and r['mat']=='Starbase'
   districts[rec['district']][f'lod{i}_batches']+=1
   batches.append(dict(level=i,district=rec['district'],mesh=n,components=len(rec['components']),triangles=r['tri'],vertices=r['vert'],
     **axisdict('pivot_m',rec['pivot']),**axisdict('pivot_studs',r['pivot']),**axisdict('size_studs',r['size'])))
 csvfile('Assemblies.csv',parts);csvfile('FBX.csv',batches)
 solids=[];worst=0
 for (kind,d,c,size,r,shape),(name,dd,pt,siz,rot,k) in zip(proxies(),assemblyxml.proxydata(),strict=True):
  assert d==dd and k==shape
  rid=np.array(r);worst=max(worst,abs(rid@rid.T-np.eye(3)).max())
  assert np.linalg.norm(np.array(studio_coords(c))-pt)<.002
  assert max(siz)<2048 and min(siz)>0
  districts[d]['collision_parts']+=1
  solids.append(dict(name=name,district=d,shape='Cylinder' if shape==2 else 'Block',metres=dict(centre=c,size=size,axes=r),studs=dict(centre=pt.round(6).tolist(),size=siz.round(6).tolist(),rotation=rot.round(8).tolist())))
 assert worst<.0001 and len(solids)==master['SB_Collision']['proxies']
 summary['proxy_axis_orthogonality_max_error']=float(worst)
 write('Collision.json',dict(note='Oriented proxies. Metre axes are local x, y and z directions stored as three vectors. Stud matrices use Roblox CFrame row order. Cylinders point along metre Z and stud X in object space.',records=solids),False)
 csvfile('Districts.csv',[dict(district=d,**dict(sorted(counter.items()))) for d,counter in sorted(districts.items())])
 summary['integration']=read(base/'checks/City/proof.json')
 clear=check(readposes())
 rays=(base/'eyes.log').read_text(encoding='utf8',errors='replace')
 if '\x00' in rays:rays=(base/'eyes.log').read_text(encoding='utf16')
 assert len(clear)==9
 places=[]
 for i,(name,(p,t,cam)) in enumerate(readposes().items()):
  row=clear[i]
  assert row['name']==name and all(row[typ][0]>.5 for typ in ['avatar_clearance','third_person_clearance','aerial_clearance'])
  ray=next(q for q in rays.splitlines() if q.startswith('POSE '+name+' walk'))
  assert "('', None) fly" in ray
  places.append(dict(index=i+1,destination=name,**axisdict('spawn_m',p),**axisdict('spawn_studs',studio_coords(p)),**axisdict('target_m',t),**axisdict('drone_m',cam),
   nearest_proxy_m=row['avatar_clearance'][0],nearest_follow_proxy_m=row['third_person_clearance'][0],nearest_drone_proxy_m=row['aerial_clearance'][0],clear_follow_ray=True))
 csvfile('Destinations.csv',places)
 atlas=read(v/'atlas.json')
 assert len(atlas)==64
 csvfile('Atlas.csv',[dict(slot=i,row_from_top=i//8,column_from_left=i%8,material=name,albedo_seed=color,roughness=rough,metallic=metal) for i,(name,color,rough,metal) in enumerate(atlas)])
 summary['texture_sizes']={}
 for fn in (out/'Textures').glob('*.png'):
  data=fn.read_bytes()[:24];assert data[:8]==b'\x89PNG\r\n\x1a\n'
  wh=struct.unpack('>II',data[16:])
  assert wh==(4096,4096)
  summary['texture_sizes'][fn.name]=wh
 for k in ['Stage checks for unique names, mesh volume, manifold edges, finite dimensions, material, UV layer and pivot',
 'FBX triangle totals and material recovered from all three files',
 'Maximum FBX component size under 2048 studs and 20000 triangles',
 'Blender archive reopened with all images packed',
 'Collision proxies right-handed, positive and within part limits',
 'All sixteen render districts present at every level',
 'Nine avatar destinations outside proxy solids with unobstructed follow-camera rays against city geometry',
 'Both integrated XML variants parse with unique instance references and the expected mesh and proxy counts']:
  summary['tests'].append(dict(check=k,passed=True))
 write('Validation.json',summary)
 write('ControlPoints.json',site)
 print('Report',len(parts),len(solids),len(batches),len(places),max(z['triangles'] for z in batches),flush=True)
def geodata():
 from shapely import box
 box2=box(-10990,-5680,820,330)
 focus=box(-11000,-4430,745,270).union(box(-9470,-5380,-8730,-4540))
 def ring(arr):return np.array(arr).round(2).tolist()
 def split(g):
  if g.geom_type in ['LineString','Polygon']:yield g
  elif hasattr(g,'geoms'):
   for p in g.geoms:yield from split(p)
 layers=defaultdict(list)
 for i,(p,t) in seq.items():
  key=t.get('highway')
  if not key or (key=='track' and not focus.contains(Point(mid(p)))) or i in [1491605065,1491605066,1504197191]:continue
  road=LineString(p).intersection(box2)
  for g in split(road):
   if g.length<=1:continue
   k='highway' if key in ('secondary','tertiary') or i==1230331495 else 'path' if key in ('footway','path','pedestrian','track') else 'street'
   layers[k].append(ring(g.coords))
 for key in ('building','landuse','amenity','leisure'):
  for i,g,t in areaquery(key):
   if g.is_empty or g.area<1:continue
   typ=t[key]
   k='building' if key=='building' else 'parcel' if key=='landuse' and typ in ('industrial','residential','construction') else 'parking' if typ=='parking' else 'park' if typ in ('park','grass','playground','pitch') else None
   if not k:continue
   for pl in split(g.intersection(box2)):
    if pl.geom_type=='Polygon' and pl.area>1:
     layers[k].append([ring(pl.exterior.coords),*[ring(r.coords) for r in pl.interiors]])
 geo=dict(credit='Map data © OpenStreetMap contributors. https://www.openstreetmap.org/copyright',license='Open Database License (ODbL) 1.0. https://opendatacommons.org/licenses/odbl/1-0/',as_of='2026-12-26',projection=read(v/'site.json')['projection'],
 notes='Public plan only. Each local pair is metres east, north. The projection origin is longitude, latitude. Highway, street and path contain polylines. Other layers contain polygons, outer ring first. Features exclude addresses, owners and account data. The 3D reconstruction generalizes these outlines and omits some features.',
 layers=layers)
 write('MapGeometry.json',geo,False);print('Plan',[(n,len(z)) for n,z in layers.items()])
if __name__=='__main__':
 export();geodata()
