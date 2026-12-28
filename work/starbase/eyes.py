from pathlib import Path
import sys,json
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import bpy,numpy as np
from clearance import readposes,camera
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath=str(base/'stages'/'S09_L0.blend'))
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def hit(a,b):
 t=V(b)-V(a)
 ok,pt,normal,i,o,m=sc.ray_cast(dg,V(a),t,distance=t.length)
 if ok:return o.name,round((pt-V(a)).length,3)
 return '',None
def sample_ball(o):
 good=[]
 for x in (-1,0,1):
  for y in (-1,0,1):
   for z in (-1,0,1):
    if not x and not y and not z:continue
    d=V([x,y,z]).normalized()
    a,b=hit(o,o+d*12.0)
    if b!=None:good.append((b,a))
 return sorted(good)[:1]
for n,(p,t,cam) in readposes().items():
 d=(t-p)/np.linalg.norm(t-p)
 eye,follow=camera(p,t)
 print('POSE',n,'walk',sample_ball(p),hit(eye,t),'follow',sample_ball(follow),hit(follow,eye),'fly',sample_ball(cam),hit(cam,t),flush=True)

