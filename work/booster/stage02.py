import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from sections import *
from checks import check
study=bpy.data.collections['B23_Study']
for ob in list(study.objects):
    m=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(m)
bpy.data.collections.remove(study)
for m in list(bpy.data.materials):
    if m.name.startswith('Study_'):bpy.data.materials.remove(m)
ctx=Build()
hull(ctx)
bpy.context.view_layer.update()
assert len(ctx.subgroup('02_Barrel').objects)==16
assert sum(o['course_last']+1-o['course_first'] for o in ctx.subgroup('02_Barrel').objects)==34
check(2,'Sixteen removable steel sections cover 34 ring courses from the aft joint to the tank crown. All have closed return edges, a full PBR assignment and a separate 24-sided collision proxy.')

