import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from shards import *
sc,stats=library()
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(ST/'10.blend'),compress=True)
record(10,stats,'The independent breakup library contains 12 large, 12 medium and 12 small pieces. A hidden example shares those 36 meshes across 288 visual fragments. Each template has its own proxy.')
print(stats)
