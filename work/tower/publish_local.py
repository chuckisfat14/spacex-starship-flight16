import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geom import *
from s10 import evaluate_all
import shutil
results=json.loads((AUDIT/'fbx.json').read_text())
assert set(results)=={'LOD0','LOD1','LOD2','COL_Exterior','COL_Galleries','RigidRig'}
bpy.ops.wm.open_mainfile(filepath=str(TRACK/'11.blend'))
assert scene()['stage']==11
for n in [i for i in bpy.data.images if i.name.startswith(ATLAS)]:
    assert n.packed_file and n.packed_file.size>50000
    n.filepath_raw='//Textures/'+n.name
for k in ('guide','view'):
    col=bpy.data.collections[GROUPS[k]]
    if not col.objects and not col.children:bpy.data.collections.remove(col)
bpy.context.preferences.filepaths.save_version=0
path=OUT/(NAME+'.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(path))
s=scene()
assert s.camera and s.frame_current==1
assert sum(i.packed_file is not None for i in bpy.data.images if i.name.startswith(ATLAS))==4
for i in bpy.data.images:
    if i.name.startswith(ATLAS):
        assert Path(bpy.path.abspath(i.filepath)).resolve().is_file(),i.filepath
        assert tuple(i.size)==(4096,4096)
assert get('MZ_SQD').animation_data
evaluate_all()
print('FINAL BLENDER FILE',path,path.stat().st_size)
