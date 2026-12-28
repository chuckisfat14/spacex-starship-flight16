from pathlib import Path
import bpy,sys,json
out=Path(__file__).resolve().parents[2]/'outputs'
paths=['Ship43/Ship43','Booster23/Booster23','Mechazilla/Mechazilla_Tower2','Pad2/Pad2']
for fn in paths:
    bpy.ops.wm.open_mainfile(filepath=str(out/(fn+'.blend')))
    s=bpy.context.scene
    print(fn,s.name,s.frame_current)
    print('STAGE',[(c.name,c.hide_viewport,c.hide_render,len(c.all_objects)) for c in s.collection.children])
    print('OBJECTS',[(o.name,[round(x,3) for x in o.location],o.type) for o in s.objects if not o.parent and o.type not in ('LIGHT','CAMERA')][:9])
    print('SIZES',len([o for o in s.objects if o.type=='MESH' and not o.hide_render]),[(o.name,o.data.type) for o in s.objects if o.type=='LIGHT'][:3])
    print('KEYS',[(o.name, o.animation_data.action is not None) for o in s.objects if o.animation_data][:30])
    print('materials',[(m.name,bool(m.use_nodes)) for m in bpy.data.materials if m.users>0][:20])

