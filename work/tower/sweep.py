"""Sample reach of exposed carriage vs stationary tower and parked service arm."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clearance import *
from collections import defaultdict
trial='trial' in sys.argv
stagepath=(HERE/'trial'/'stages' if trial else TRACK)
bpy.ops.wm.open_mainfile(filepath=str(stagepath/('08.blend' if trial else '10.blend')))
s=scene();s.frame_set(1)
for o in ('MZ_SQD','MZ_SQD_Tip','MZ_Carriage'):
    get(o).animation_data_clear()
get('MZ_SQD').rotation_euler.z=math.radians(-103)
get('MZ_SQD_Tip').location.y=-27.6
car=get('MZ_Carriage')
bpy.context.view_layer.update()
zero=np.array((0.,0.,0.))
obj=[o for o in s.objects if o.get('level')=='LOD0']
fixed=[Shape(o) for o in obj if o.get('assembly') in ('SQD','Head','Static')]
moved=[Shape(o) for o in obj if o.get('assembly') not in ('SQD','Head','Static','Hoist')]
pairs=defaultdict(list)
for r in fixed:r.place(zero)
for o in moved:o.place(zero)
def near(x,y):return not(np.any(x.hi[:2]<y.lo[:2]) or np.any(x.lo[:2]>y.hi[:2]))
cands={o:[r for r in fixed if near(o,r)] for o in moved}
print('candidates',len(moved),len(fixed),sum(map(len,cands.values())))
grid=np.linspace(68.4,132.,65 if 'quick' in sys.argv else 319)
for z in grid:
    car.location.z=z;bpy.context.view_layer.update()
    for o,li in cands.items():
        if not li:continue
        o.place(zero)
        for r in li:
            if o.hi[2]<r.lo[2] or o.lo[2]>r.hi[2]:continue
            if o.tree().overlap(r.tree()):pairs[(o.obj.name,r.obj.name)].append(z)
print('PAIR COUNT',len(pairs))
report=[]
for p,L in sorted(pairs.items()):
    print(p,round(min(L),2),round(max(L),2),len(L))
    report.append(dict(moving=p[0],fixed=p[1],first_m=min(L),last_m=max(L),count=len(L)))
(AUDIT/('sweep_trial.json' if trial else 'sweep.json')).write_text(json.dumps(dict(test='Carriage against fixed tower and parked service arm. Vertical translation at closed-arm position. Reel segment at crown excluded.',pair_count=len(report),pairs=report,samples=len(grid),low_m=min(grid),high_m=max(grid)),indent=2),encoding='utf8')
