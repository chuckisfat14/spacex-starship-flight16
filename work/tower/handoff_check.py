"""Final pass reads the exact packed files. Nothing is saved to a .blend."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clearance import *
bpy.ops.wm.open_mainfile(filepath=str(OUT/(NAME+'.blend')))
s=scene()
s.frame_set(1)
tower_objects=[o for o in s.objects if o.get('level')=='LOD0']
assert len(tower_objects)==255
assert all(abs(o.scale.x-1)<1e-6 for o in tower_objects)
all_packed=[(o.name,len(o.packed_file.data)) for o in bpy.data.images if o.packed_file]
assert len(all_packed)==4
for fname,sz in all_packed:assert (OUT/'Textures'/fname).stat().st_size==sz
def add(name,col):
    with bpy.data.libraries.load(str(OUT.parent/name/(name+'.blend')),link=False) as (a,b):
        assert col in a.collections
        b.collections=[col]
    c=b.collections[0]
    scene().collection.children.link(c)
    bpy.context.view_layer.update()
    return c
ship=add('Ship43','S43_Flight')
b23=add('Booster23','B23_SuperHeavy')
craft=[Shape(o) for o in ship.all_objects if o.type=='MESH' and o.get('role') in ('detail','primary')]
booster=[Shape(o) for o in b23.all_objects if o.type=='MESH' and not o.hide_render and o.visible_get()]
tow=[Shape(o) for o in tower_objects]
print('VISIBLE',len(tow),len(craft),len(booster))
assert len(craft)>200 and len(booster)>=60
zero=np.zeros(3)
for ob in craft+booster:ob.place(zero)
def check(others,org):
    left=np.array([x.lo for x in others])
    right=np.array([x.hi for x in others])
    rows=[]
    for t in tow:
        t.place(org)
        ids=np.flatnonzero(((t.lo-1.2e-5<=right)&(t.hi+1.2e-5>=left)).all(axis=1))
        for j in ids:
            o=others[j]
            hits=t.tree().overlap(o.tree())
            if hits:rows.append((o.obj.name,t.obj.name))
    return sorted(rows)
def match(obj,vehicle):
    x=np.asarray(get('MZ_'+obj).matrix_world.translation)
    values=[float(np.linalg.norm(np.asarray(get('MZ_Contact_'+side).matrix_world.translation)-np.asarray(get(vehicle+'_Contact_'+side).matrix_world.translation)-x)) for side in ('L','R')]
    assert max(values)<.0001
    return dict(root_xyz_m=x.tolist(),bearing_differences_m=values)
pairs_43=[('S43_Catch_L','T2_L_Contact_Tread'),('S43_Catch_R','T2_R_Contact_Tread')]
pairs_23=[('B23_Fin_L','T2_L_Contact_Tread'),('B23_Fin_R','T2_R_Contact_Tread')]
pairs_sqd=[('S43_Umbilical','T2_SQD_Moving_Couplings'),('S43_Umbilical','T2_SQD_Moving_Feed')]
r=dict(source=['Mechazilla_Tower2.blend','Ship43.blend','Booster23.blend'],meshes=[len(tow),len(craft),len(booster)],packed_maps=len(all_packed),method='BVH triangle intersections in vehicle coordinates. Only active visual meshes. No collision proxies or presentation collections.')
ship_high=np.array((0.,SHIP_Y,93.45))
ship_service=np.array((0.,SHIP_Y,76.))
booster_high=np.array((0.,SHIP_Y,64.3))
booster_base=np.array((0.,SHIP_Y,3.7))
up=np.array((0.,0.,.001))
for title,f,org,expected in [('ship_caught',1,ship_high,pairs_43),('ship_serviced',361,ship_service,pairs_43+pairs_sqd)]:
    s.frame_set(f)
    a=match('Rocket_Captured','S43')
    a['contact_pairs']=check(craft,org)
    print(title,a,flush=True)
    assert all(p in expected for p in a['contact_pairs'])
    r[title]=a
s.frame_set(1)
r['ship_above_by_1mm']=check(craft,ship_high+up)
assert not r['ship_above_by_1mm']
for side,q in [('L',-1),('R',1)]:
    for name in ['MZ_Pivot_','MZ_Stabilizer_','MZ_Sled_','MZ_Pusher_']:get(name+side).animation_data_clear()
    get('MZ_Pivot_'+side).rotation_euler.z=radians(34*q)
    get('MZ_Stabilizer_'+side).location.x=-.23*q
    get('MZ_Sled_'+side).location.y=-16.4
    get('MZ_Pusher_'+side).location.y=-27.17
# Animation exercise only. Static until the quick disconnect tip is withdrawn, then an illustrative ascent.
bad=[]
for f in range(391,452):
    s.frame_set(f)
    dz=max((f-407)/30.,0.)**2*2.7
    delta=np.array((0.,0.,dz))
    sp=check(craft,ship_service+delta)
    bp=check(booster,booster_base+delta)
    if f==391:r['liftoff_initial']=sp
    if (f==391 and not all(p in pairs_sqd for p in sp)) or (f>391 and sp) or bp:bad.append((f,sp,bp))
print('UNEXPECTED INTERSECTIONS',bad[:5])
assert not bad
r['liftoff']={'frames_tested':61,'unexpected_contacts':bad,'movement':'Rail 114.55 m, both arms open 34 degrees, quick disconnect frames 391 to 451. Stack held during 4 m tip withdrawal, then animated upwards 2.7 times elapsed seconds squared (illustrative).'}
s.frame_set(1)
for side,q in [('L',-1),('R',1)]:
    get('MZ_Pivot_'+side).rotation_euler.z=0
    get('MZ_Stabilizer_'+side).location.x=-.55*q
car=get('MZ_Carriage');car.animation_data_clear();car.location.z=129.
bpy.context.view_layer.update()
a=match('B23_Captured','B23')
a['contact_pairs']=check(booster,booster_high)
print('BOOSTER',a)
assert all(p in pairs_23 for p in a['contact_pairs'])
r['booster_caught']=a
r['booster_above_by_1mm']=check(booster,booster_high+up)
assert not r['booster_above_by_1mm']
(AUDIT/'final_fits.json').write_text(json.dumps(r,indent=2),encoding='utf8')
print(json.dumps(r))
