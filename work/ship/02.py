import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from shell import *
c=D.collections['00_Fit study only']
for o in list(c.objects):D.objects.remove(o,do_unlink=True)
D.collections.remove(c)
scene.collection.children.unlink(D.collections['01_Datums'])
group('S43_Flight').children.link(D.collections['01_Datums'])
for i in range(3,22):addbarrel(i)
refresh()
for i in range(3,22):
    ob=get(hull_id(i))
    assert abs(ob.dimensions.x-9.0044)<.0001 and abs(ob.dimensions.z-1.826)<.0001 and abs(origin(ob).z-(i-.5)*PITCH)<.0001
save_stage(2,'19 closed barrel courses span 3.66–38.43 m. Each has a centered pivot, four-channel steel and its own 24-sided collision proxy.',{'ring_pitch_m':1.83,'nominal_radius_m':4.50,'rendered_weld_gap_m':.004})

