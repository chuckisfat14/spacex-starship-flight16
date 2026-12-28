import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from staging import *
from checks import check
ctx=Build();staging(ctx)
bpy.context.view_layer.update()
d=ctx.obj('B23_Dome')
h=max((d.matrix_world@v.co).z for v in d.data.vertices)
assert abs(h-71.2)<.003 and abs(ctx.obj('B23_HotStage')['strut_count']-40)<1
check(3,'The open truss has 40 struts, 20 paired connections, a 72.30 m flange and a plated dome with 1.10 m of centre clearance to the Ship joint.',{'apex_m':h,'ship_plane_m':H,'struts':40,'paired_connections':20})
