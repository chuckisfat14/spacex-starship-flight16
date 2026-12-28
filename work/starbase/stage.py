from pathlib import Path
import sys,os,json,time,importlib
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from scene import *
from mathutils import Quaternion
names=['alignment','streets','village','town','factory','bays','apron','tower','westsite']
def stagefile(j,l):return TEMP/f'S{j:02}_L{l}.blend'
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.name='Starbase | Texas'
 sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
 sc.render.engine='CYCLES'
 sc['location']='Texas | launch site and production corridor'
 sc['scale_studs_per_metre']=K
 sc['origin']='Pad 2 tower centre at apron level'
 sc['copyright']='Map data © OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright'
 bpy.context.preferences.filepaths.save_version=0
def execute(j,l,checkpoint):
 start=time.time()
 if j<=2:clear()
 elif not len(bpy.data.objects) or bpy.context.scene.get('stage')!=j-1 or bpy.context.scene.get('lod')!=l:
  assert stagefile(j-1,l).exists(),(j,l)
  bpy.ops.wm.open_mainfile(filepath=str(stagefile(j-1,l)))
 bpy.context.preferences.filepaths.save_version=0
 city=City(j,l);sc=city.scene
 sc['lod']=l;sc['stage']=j
 m=importlib.import_module(names[j-1])
 print('STAGE',j,l,STAGES[j-1],flush=True)
 m.build(city)
 r=city.validate()
 if checkpoint:
  bpy.ops.wm.save_as_mainfile(filepath=str(stagefile(j,l)),compress=True)
 print(f'Elapsed {time.time()-start:.1f}s',flush=True)
if __name__=='__main__':
 args=[int(s) for s in sys.argv[sys.argv.index('--')+1:]]
 j=args[0];l=args[1] if len(args)>1 else 0;end=args[2] if len(args)>2 else j
 for n in range(j,end+1):
  execute(n,l,not l or n==end)

