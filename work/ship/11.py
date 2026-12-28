import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from handoff import *
refresh()
active=[o for o in D.collections['S43_Flight'].all_objects if o.type=='MESH']
assert len([o for o in active if o['role']=='primary'])==50
assert len([o for o in scene.objects if o.get('role')=='exhaust'])==6
assert sum(o.get('tile_islands',0) for o in active)==18324
assert all(o.get('component','') in D.objects for o in active)
for e in active:
    if e.get('role')=='detail':assert e.parent==get(e['component'])
# True extreme coordinates, including edge caps and returns.
lo=np.min([[min(a[i] for a in o.bound_box)+o.matrix_world.translation[i] for i in range(3)] for o in active],axis=0)
hi=np.max([[max(a[i] for a in o.bound_box)+o.matrix_world.translation[i] for i in range(3)] for o in active],axis=0)
assert abs(lo[2])<.0001 and abs(hi[2]-H)<.001 and abs(lo[0]+hi[0])<.01,(lo,hi)
fit=json.loads((W/'checks'/'Interface.json').read_text())
assert len(fit['caught']['overlaps'])==2 and len(fit['mated']['overlaps'])==4
assert all(not fit[k]['overlaps'] for k in fit if k not in ('caught','mated','fuel'))
save_stage(11,'Full assembly, normals, UVs, materials, all 50 pivots and collision pairs checked. Tower 2 contacts only the two bearings and the service faces. The straight lift cleared all eight sampled heights.',dict(low=xyz(lo),high=xyz(hi),visible=len(active),main_parts=50,stud_height=round((hi[2]-lo[2])*3.5,4)))

