import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from fbx_ops import *
path=W/'test'/'B23_preview.fbx'
export(path,visual_scene(2))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=str(path),use_anim=False)
bpy.context.view_layer.update()
for n in ['B23_Booster','B23_Ship_Interface','B23_Contact_R','B23_Tank_Lower_01','B23_Fin_L','B23_Exit_04']:
    ob=bpy.data.objects.get(n)
    if ob:print(n,list(ob.location),list(ob.scale),list(ob.dimensions),list(ob.matrix_world.translation))
    else:print(n,'name missing')
print('total',len(bpy.context.scene.objects),'maps',len(bpy.data.images))
print([im.filepath for im in bpy.data.images][:6])

