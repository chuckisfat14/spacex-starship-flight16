import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from aft import *
from checks import check
ctx=Build();aft(ctx)
bpy.context.view_layer.update()
assert len([o for o in ctx.subgroup('06_Aft').objects if o.name.startswith('B23_QD_')])==2
assert ctx.obj('B23_Pipe_Y').parent==ctx.obj('B23_Skirt')
assert sum(o['course_last']-o['course_first']+1 for o in bpy.context.scene.objects if o.get('course_first'))==36
check(6,'A tapered, shielded thrust plate sits inside the skirt. The five main pipes, 40 junction housings and paired foil-faced disconnects are separate from the engine assemblies.',{'outer_mounts':20,'inner_mounts':13,'junctions':40,'paired_plates':2})
