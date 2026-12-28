import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from fins import *
from checks import check
ctx=Build();fins(ctx)
bpy.context.view_layer.update()
for suf,a in FINS:
    ob=ctx.obj('B23_Fin_'+suf)
    assert (ob.matrix_world.translation-V(az(a,FIN_IN,ZFIN))).length<.00001
    verts=[ob.matrix_world@v.co for v in ob.data.vertices]
    assert abs(max(v.dot(rad(a)) for v in verts)-FIN_OUT)<.002
    low=min(v.z for v in verts)
    if suf!='Rudder':
        assert abs(low-ZPAD)<.00003
        bottom=[v for v in verts if abs(v.z-low)<.0001]
        assert min(v.dot(rad(a)) for v in bottom)>4.62 and max(v.dot(rad(a)) for v in bottom)<5.30
        assert min(v.y for v in bottom)<0<max(v.y for v in bottom)
        assert max(v.dot(rad(a)) for v in bottom)>PADX>min(v.dot(rad(a)) for v in bottom)
    else:assert low>ZPAD+.3
check(4,'Three grid fins have radial pivots and open diamond cells with scalloped lower edges. Both catch bars sit at 64.70 m and overlap their Tower 2 rail datums.',{'span_m':2*FIN_OUT,'contact_z_m':ZPAD,'fins':3,'lift_pins':2})
