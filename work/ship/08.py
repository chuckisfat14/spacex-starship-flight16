import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from livery import *
main_exterior()
from rivets import fasten
fasten()
refresh()
for s in [-1,1]:
    o=get(seat_id(s))
    assert abs(min((o.matrix_world@v.co).z for v in o.data.vertices)-SEAT)<1e-5
o=get(QD)
q=max((o.matrix_world@v.co).y for v in o.data.vertices)
assert abs(q-4.70)<1e-5,q
prs=[o for o in scene.objects if o.get('role')=='primary']
assert len(prs)==50
save_stage(8,'50 independently detachable components. Both contact pads sit at 38.55 m and the twin service collars reach 4.70 m on the tower side. Exterior includes the rotated S43 stencil, door, antenna panels and the asymmetric aft test patch.',dict(contact=[4.82,0,38.55],service_face=round(q,5),primary=[o.name for o in prs]))

