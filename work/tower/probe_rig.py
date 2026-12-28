import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fbx_export import *
from s10 import curves
for native in (True,False):
    for offset in (0.,1.):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        imp=bpy.ops.wm.fbx_import if native else bpy.ops.import_scene.fbx
        imp(filepath=str(FOLDER/'Tower2_RigidRig.fbx'),use_anim=True,anim_offset=offset)
        ob=get('MZ_SQD')
        print('NATIVE',native,'offset',offset,'fps',scene().render.fps,'base',scene().render.fps_base)
        for c in curves(ob):
            if c.data_path!='rotation_euler' or c.array_index!=2:continue
            print('COUNT',len(c.keyframe_points),'FIRST',[tuple(p.co) for p in c.keyframe_points][:4],'LAST',[tuple(p.co) for p in c.keyframe_points][-4:])
            print('ANGLE',[(f,math.degrees(c.evaluate(f))) for f in range(321,326)])
