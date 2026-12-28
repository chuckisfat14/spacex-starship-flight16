"""Non-destructive lower carriage range exploration with parked SQD."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clearance import *
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath=str(OUT/(NAME+'.blend')))
s=scene();s.frame_set(1)
car=get('MZ_Carriage')
car.animation_data_clear()
zero=np.array((0.,0.,0.))
obj=[o for o in s.objects if o.get('level')=='LOD0']
fixed=[Shape(o) for o in obj if o.get('assembly') in ('SQD','Head','Static') and (o.name.startswith('T2_SQD') or o.name.startswith('T2_Main_Service') or o.name.startswith('T2_Riser') or o.name.startswith('T2_Gallery_Flood'))]
moved=[Shape(o) for o in obj if o.get('assembly') in ('RamL','RodL','Car','ArmL','HingeL','Hoist')]
pairs=defaultdict(list)
for r in fixed:r.place(zero)
for z in np.arange(67.8,108.2,.35):
    car.location.z=z;bpy.context.view_layer.update()
    for o in moved:
        o.place(zero)
        for r in fixed:
            if np.any(o.hi<r.lo) or np.any(o.lo>r.hi):continue
            if o.tree().overlap(r.tree()):pairs[(o.obj.name,r.obj.name)].append(z)
print('PAIR COUNT',len(pairs))
for p,L in sorted(pairs.items()):print(p,round(min(L),2),round(max(L),2))
