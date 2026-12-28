"""Read-only launch envelope review of the frozen handoff."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clearance import *
bpy.ops.wm.open_mainfile(filepath=str(OUT/(NAME+'.blend')))
s=scene();s.frame_set(391)
for key in ('lod1','lod2','col'):bpy.data.collections[GROUPS[key]].hide_viewport=False
for side,sign in [('L',-1.),('R',1.)]:
    for name in ('MZ_Pivot_','MZ_Stabilizer_','MZ_Sled_','MZ_Pusher_'):
        get(name+side).animation_data_clear()
    get('MZ_Pivot_'+side).rotation_euler.z=radians(34.*sign)
    get('MZ_Stabilizer_'+side).location.x=-sign*.23
    get('MZ_Sled_'+side).location.y=-16.4
    get('MZ_Pusher_'+side).location.y=-27.17
bpy.context.view_layer.update()
def clearance(ob):
    v=ob.points@ob.m.T+ob.c
    p=v[np.asarray(ob.tri),:2]
    q=np.roll(p,-1,axis=1)
    orient=p[:,:,0]*q[:,:,1]-p[:,:,1]*q[:,:,0]
    assert not np.any(np.all(orient>1e-8,axis=1)|np.all(orient<-1e-8,axis=1))
    e=q-p
    t=np.clip(-np.sum(e*p,axis=2)/np.maximum(1.e-14,np.sum(e*e,axis=2)),0,1)
    a=p+t[:,:,None]*e
    return float(np.sqrt(np.min(np.sum(a*a,axis=2))))
shift=np.array((0.,SHIP_Y,0.))
models=('LOD0','LOD1','LOD2','COL')
motions={l:[] for l in models}
static={l:[] for l in models}
for ob in s.objects:
    level=ob.get('level')
    if level not in motions:continue
    shape=Shape(ob)
    shape.place(shift)
    if ob.get('assembly') in ('SQD','Head'):motions[level].append(shape)
    else:static[level].append(shape)
static_radius={k:min(clearance(ob) for ob in v) for k,v in static.items()}
assert min(static_radius.values())>16.3
rows={}
for f in range(391,452):
    s.frame_set(f)
    radii={}
    for k,v in motions.items():
        for ob in v:ob.place(shift)
        radii[k]=min(min(clearance(ob) for ob in v),static_radius[k])
    assert abs(get('MZ_Carriage').location.z-114.55)<.0001
    rows[f]=radii
report=dict(description='Full projected-triangle radial clearance about the vertical launch axis during connector release. Arm and shoe channels held open. Vehicle removed. Frame timing is an animation choice.',rail_height_m=114.55,open_each_deg=34.,axis_xy_m=[0,SHIP_Y],fully_parked_radius_m=rows[451],minimum_after_full_retraction_m={k:min(d[k] for f,d in rows.items() if f>=407) for k in models},samples=len(rows),release_radius_m={k:v for k,v in rows.items() if k<=407 or k%5==0 or k==451})
assert min(report['minimum_after_full_retraction_m'].values())>4.6,report
print(json.dumps(report))
(AUDIT/'liftoff.json').write_text(json.dumps(report,indent=2),encoding='utf8')
