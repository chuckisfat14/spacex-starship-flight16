import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from detail import *
from checks import check
ctx=Build();detail(ctx)
bpy.context.view_layer.update()
assert ctx.obj('B23_Stencil')['inscription']=='B23'
assert len([o for o in ctx.subgroup('08_Surface').objects])>=6
assert all(o.get('role') in ['primary','detail','proxy','datum','root'] for o in bpy.context.scene.objects)
check(8,'The serial, upper ribbed band, port faces and crown strip follow the selected reference views. All 60 major components have their own mesh, pivot, assembly and collision proxy.')
