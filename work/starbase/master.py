"""Starbase archive. Named viewpoints, full and distant city layers, wire collision proxies, game shoreline."""
from pathlib import Path
import sys, json
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from scene import *
sys.path.insert(0,str(base))
from review import VIEWS,camera
from backdrop import load_terrain
from mathutils import Matrix as M
D=bpy.data
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
DRAFT='draft' in args
root=REVIEW if DRAFT else OUT/'Views'
root.mkdir(exist_ok=True)
outfile=OUT/'Starbase.blend'
shots=[
 ('01','Production campus',((-3620,-1438,376),(-2982,-1120,4),32)),
 ('02','Main entrance',VIEWS['entry']),
 ('03','Gigabay',VIEWS['gigabay']),
 ('04','Mega Bays',VIEWS['bays']),
 ('05','Rocket Garden',VIEWS['garden']),
 ('06','Roadside sign',((-3088,-1583,-7.8),(-3124,-1550,-8.25),24)),
 ('07','Village',VIEWS['town']),
 ('08','LBJ Boulevard',VIEWS['lbj']),
 ('09','Residential blocks',VIEWS['homes']),
 ('10','Trailer court',VIEWS['trailers']),
 ('11','Rio West',VIEWS['riowest']),
 ('12','Starhopper',((75,128,-8),(68,169,-4),36)),
 ('13','East tank farm',VIEWS['farm']),
 ('14','Pad 1 works',VIEWS['pad1']),
 ('15','Massey grounds',((-8847,-4987,215),(-9193,-5174,-8),33)),
 ('16','Compression stand',((-9132.2,-5035.9,1.97),(-9161.4,-5068.7,-2.3),31)),
 ('17','Starfactory',((-2211,-1661,324),(-2849,-1102,17),38)),
 ('18','Village approach',((-1965,-613,102),(-2323,-435,-8),37)),
 ('19','Headquarters',VIEWS['front']),
 ('20','Civic frontage',VIEWS['civic']),
 ('21','Transfer yard',((-3349,-1516,201),(-3092,-1277,19),32)),
 ('22','West gate',((-2622,-1702,140),(-2980,-1286,28),38)),
 ('23','Residential streets',((-2762,-684,51),(-2589,-646,-6),38)),
 ('24','North service yard',((-3131,-860,115),(-2960,-1114,16),34)),
 ('25','Coastal approach',((-1637,-329,58),(-2254,-669,-1),58)),
 ('26','Bay doors',((-2890,-1454,-3),(-2950,-1268,43),28)),
 ('28','Coastal campus',((-2405,-1822,263),(-2840,-1116,9),38)),
 ('29','Tank farm road',((158,185,51),(285,9,-1),36)),
 ('27','Mars mural',((-2940,-1528,47),(-3016,-1295,2),38))]
def lighting(s,c,site,coast):
 # Share illumination and haze with the integrated flight scene without creating or modifying a launch file here.
 p=base.parent/'studio'
 code=(p/'stack.py').read_text(encoding='utf8')
 def put(cc,n,data=None):
  o=D.objects.new(n,data);cc.objects.link(o);return o
 ns=dict(base=p,put=put,D=D,V=V,np=np,bpy=bpy,final=not DRAFT)
 exec(code[code.index('def light(s,c):'):code.index('shots=[')],ns)
 ns['light'](s,c);ns['atmosphere'](site,coast)
 ns['settings'](s)
 # Morning view from the public road. Rotate the environment and sunlight together.
 sun=next(o for o in c.objects if o.type=='LIGHT')
 sun.rotation_euler=(M.Rotation(radians(104),4,'Z')@sun.rotation_euler.to_matrix().to_4x4()).to_euler()
 sun.data.color=(1,.879,.714);sun.data.energy=5.24
 nt=s.world.node_tree
 tex=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT')
 tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-1180,0)
 mapping=nt.nodes.new('ShaderNodeMapping');mapping.location=(-860,0)
 mapping.inputs['Rotation'].default_value[2]=radians(-104)
 nt.links.new(tc.outputs['Generated'],mapping.inputs['Vector']);nt.links.new(mapping.outputs[0],tex.inputs[0])
 for mat in D.materials:
  if not mat.node_tree:continue
  nt=mat.node_tree
  for n in nt.nodes:
   if n.type=='MAP_RANGE' and n.inputs['From Max'].default_value==3675:
    n.inputs['From Min'].default_value=269
    n.inputs['From Max'].default_value=6950
   if n.type=='TEX_IMAGE' and (n.name=='Starbase_BaseColor' or 'Setting' in mat.name):
    nt.nodes.active=n
 s.render.resolution_x=2160;s.render.resolution_y=1350;s.render.resolution_percentage=100
 s.cycles.samples=32;s.cycles.adaptive_threshold=.021
 s.render.filepath='//Views/Study_'
def add_lod(sc,k):
 name='SB'+str(k)+'_Starbase'
 with D.libraries.load(str(TEMP/f'S09_L{k}.blend'),link=False) as (src,load):
  assert name in src.collections
  load.collections=[name]
 for c in load.collections:
  sc.collection.children.link(c)
  c.hide_viewport=True;c.hide_render=True
  c.color_tag='COLOR_05'
  for o in c.all_objects:
   o.data.materials[0]=D.materials[COLOR]
  print('ALTERNATE',name,len(c.all_objects),flush=True)
def proxies(sc):
 cc=coll('SB_Collision');cc.color_tag='COLOR_01'
 records=sum([json.loads((REVIEW/f'S{j:02}_collision.json').read_text()) for j in range(2,10)],[])
 vm=D.materials.new('Collision only')
 vm.diffuse_color=(.057,.778,.731,1)
 for i,(kind,d,pt,size,m,k) in enumerate(records):
  name=f'SC_{i+1:04}_{kind}'
  g=geom.G()
  if k==2:g.wheel((0,0,0),size[0]*.5,size[2],Z,16,0)
  else:g.box((0,0,0),size,0)
  me=D.meshes.new(name);me.from_pydata([tuple(p) for p in g.v],[],g.f)
  me.materials.append(vm);me.update()
  o=D.objects.new(name,me);coll('SC_'+group(d),cc).objects.link(o)
  o.location=pt;o.rotation_mode='QUATERNION';o.rotation_quaternion=M(m).transposed().to_quaternion()
  o.display_type='WIRE';o.show_in_front=True;o.hide_render=True
  o['role']='Roblox collision';o['district']=d;o['shape']='Cylinder' if k==2 else 'Block'
  o['dimensions_m']=size;o['shape_id']=k
 cc.hide_viewport=True;cc.hide_render=True
 print('COLLISIONS',len(records),flush=True)
def fold(sc):
 for window in D.screens:
  for ar in window.areas:
   if ar.type!='VIEW_3D':continue
   area=ar.spaces.active
   area.overlay.show_overlays=False
   area.shading.type='SOLID';area.shading.color_type='TEXTURE'
   area.shading.light='STUDIO';area.shading.show_cavity=True;area.shading.cavity_type='WORLD'
   area.shading.show_specular_highlight=True;area.clip_start=.08;area.clip_end=30000
   view=area.region_3d
   view.view_location=shots[0][2][1];view.view_distance=(V(shots[0][2][0])-V(shots[0][2][1])).length
   view.view_rotation=sc.camera.rotation_euler.to_quaternion()
   view.view_perspective='CAMERA';view.view_camera_zoom=5
def prepare(save):
 bpy.ops.wm.open_mainfile(filepath=str(TEMP/'S09_L0.blend'))
 sc=bpy.context.scene
 sc.name='Starbase · exterior study'
 sc['stage']=11;sc['snapshot']='2026-12-26'
 sc['coordinates']='Local metres. X east, Y north. Ground Z −13.048 m. Up at the Pad 2 datum.'
 sc['model_scope']='Game scenery reconstructed from public maps and imagery. Dimensions include estimates.'
 site=D.collections['SB0_Starbase'];site.color_tag='COLOR_04'
 coast=coll('SB_Setting');coast.color_tag='COLOR_03';load_terrain(coast)
 cc=coll('SB_Views');cc.color_tag='COLOR_07'
 lighting(sc,cc,site,coast)
 for ident,label,pose in shots:
  o=camera(sc,cc,ident+' · '+label,*pose);o.data.display_size=1.6
  o['aim_m']=list(pose[1])
 sc.camera=D.objects.get(shots[0][0]+' · '+shots[0][1])
 fold(sc)
 if save:
  add_lod(sc,1);add_lod(sc,2)
  proxies(sc)
  for mat in list(D.materials):
   if mat.users==0:D.materials.remove(mat)
  for im in list(D.images):
   if not im.users and im.type=='IMAGE':D.images.remove(im)
  guide=D.texts.new('00 · Read first')
  guide.write("""STARBASE    /    SOUTH TEXAS
A game-scale reconstruction of exterior scenery, December 2026

Select one named camera in SB_Views and press Ctrl + Numpad 0 to use it.
The opening view looks toward Starfactory and the assembly halls.
SB0_Starbase is the high-detail city. Its stage collections contain districts.
Switch off SB0 before showing SB1 or SB2 for the reduced alternatives.
Toggle the monitor and camera columns for viewport and render visibility.
SB_Collision contains hidden wire models aligned with the Roblox solids.
SB_Setting contains the surrounding terrain shared with the Flight 16 game.

This file intentionally leaves the Pad 2 mount and tower socket open.
The LaunchSite project includes the installed hardware and vehicle.
The older tower and work in progress at Pad 1 are part of this scenery.
Each metre is 3.5 Roblox studs. X runs east, Y north and Z up.
The tower root is at the origin. Surrounding grade is Z −13.048 m.

For references, scale and approximations, see the adjacent documentation.
The snapshots describe surface geometry. They are unsuitable for surveying.
Map data © OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright
Terrain includes U.S. Census Bureau TIGER/Line coastal water data.
""")
  bpy.context.view_layer.update()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.file.pack_all()
  bpy.ops.wm.save_as_mainfile(filepath=str(outfile),compress=True)
 return sc
def inspect():
 bpy.ops.wm.open_mainfile(filepath=str(outfile))
 sc=bpy.context.scene;bpy.context.view_layer.update()
 reports={}
 for k in range(3):
  c=D.collections[f'SB{k}_Starbase']
  members=list(c.all_objects)
  proof=json.loads((REVIEW/f'S10_L{k}.json').read_text())
  assert len(members)==proof['meshes'] and sum(x['tris'] for x in members)==proof['triangles']
  assert all(o.type=='MESH' and o.data.materials[0]==D.materials[COLOR] for o in members)
  assert bool(c.hide_viewport)==bool(k) and bool(c.hide_render)==bool(k)
  reports[c.name]={'meshes':len(members),'triangles':proof['triangles']}
 c=D.collections['SB_Collision']
 assert len(c.all_objects)==sum(len(json.loads((REVIEW/f'S{j:02}_collision.json').read_text())) for j in range(2,10))
 assert all(o.hide_render and o.display_type=='WIRE' for o in c.all_objects)
 reports[c.name]={'proxies':len(c.all_objects)}
 c=D.collections['SB_Setting']
 reports[c.name]={'meshes':len(c.all_objects),'triangles':sum(len(x.data.polygons) for x in c.all_objects)}
 missing=[im.name for im in D.images if im.type=='IMAGE' and im.users and not im.packed_file]
 assert not missing,missing
 reports['packed_images']=[im.name for im in D.images if im.packed_file]
 reports['active_camera']=sc.camera.name
 reports['cameras']=len([o for o in D.collections['SB_Views'].all_objects if o.type=='CAMERA'])
 print('ARCHIVE VERIFIED',reports,flush=True)
 (REVIEW/'master.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8')
def render(sc):
 from stage_lighting import gpu
 gpu(sc)
 sc.render.resolution_x=830 if DRAFT else 2160
 sc.render.resolution_y=519 if DRAFT else 1350
 sc.render.resolution_percentage=100
 sc.cycles.samples=7 if DRAFT else 32
 sc.cycles.adaptive_threshold=.065 if DRAFT else .02
 sc.render.use_persistent_data=True
 for ident,label,pose in shots:
  if ident not in args:continue
  sc.camera=D.objects[ident+' · '+label]
  sc.render.filepath=str(root/(ident+'_'+label.replace(' ','_')+'.png'))
  print('RENDER',ident,label,flush=True)
  bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 if 'inspect' in args:inspect()
 elif 'open' in args:
  bpy.ops.wm.open_mainfile(filepath=str(outfile));render(bpy.context.scene)
 else:
  sc=prepare('save' in args)
  render(sc)
