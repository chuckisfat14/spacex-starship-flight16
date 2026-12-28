import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from topology import *
for i in ['09','10']:
    bpy.ops.wm.open_mainfile(filepath=str(ST/(i+'.blend')))
    print(i,check_solids([o for o in bpy.context.scene.objects if o.get('role')!='example']))
