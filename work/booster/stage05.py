import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from chines import *
from checks import check
ctx=Build();chines(ctx)
bpy.context.view_layer.update()
heights=[]
for suffix,a,z1 in CHINES:
    o=ctx.obj('B23_Chine_'+suffix)
    v=[o.matrix_world@v.co for v in o.data.vertices]
    assert abs(max(vv.dot(rad(a)) for vv in v)-5.85)<.001
    assert abs(max(vv.z for vv in v)-z1)<.0001
    heights.append(z1)
assert len(set(heights))==2
assert ctx.obj('B23_Raceway')['azimuth_deg']==180
check(5,'Two tall and two short chines are separately removable, with the single raceway on the tower side. Lower pipe sections follow their tank joints.',{'tip_heights_m':heights,'positions_deg':[a for n,a,z1 in CHINES]})
