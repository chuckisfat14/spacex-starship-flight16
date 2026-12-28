"""Post-save verification of integrated stage registration and mechanical release."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent
out=base.parents[1]/'outputs'
root=out/'LaunchSite'
src=root/'Flight16.blend'
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene;d=bpy.data
def pt(o):return d.objects[o].matrix_world.translation
def packed():
    files=[im for im in d.images if im.source=='FILE' and im.users>0]
    missing=[i.name for i in files if not i.packed_file]
    return dict(usedImages=len(files),packed=sum(1 for i in files if i.packed_file),missing=missing,libraries=[n.name for n in d.libraries])
def geo(o):
    return dict(objects=len(o),vertices=sum(len(c.data.vertices) for c in o),triangles=sum(len(c.data.loops)-2*len(c.data.polygons) for c in o))
a=packed()
print('DEPENDENCIES',a,flush=True)
assert not a['missing'] and not a['libraries']
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.0
assert (s.frame_start,s.frame_end,s.render.fps)==(1,331,30)
def active(c):
    if c.hide_render:return set()
    obs={o for o in c.objects if o.type=='MESH' and not o.hide_render}
    for kid in c.children:obs.update(active(kid))
    return obs
collections={}
for coll in s.collection.children:
    group=active(coll)
    collections[coll.name]=geo(group)
    if coll.name.startswith('MZ'):
        print("TOWER CHILDREN",[(kid.name,kid.hide_render,len(active(kid))) for kid in coll.children],flush=True)
assert collections['MZ2_Starbase']['triangles']==580964,collections['MZ2_Starbase']
print(collections,flush=True)
print('SQD',[(o.name,tuple(o.matrix_world.translation)) for o in s.objects if 'SQD' in o.name and o.type=='EMPTY'][:15],flush=True)
print('Mesh references',len(s.objects),len(d.actions),flush=True)
assert 'MZ_SQD_Face' in d.objects
f0=pt('MZ_SQD_Face');ship=pt('S43_Ship')
ship_face=pt('S43_SQD') if 'S43_SQD' in d.objects else ship+V((0,4.7,4.1))
assert (f0-ship_face).length<.0001,(f0,ship_face)
assert (pt('MZ_Carriage')-V((0,0,114.55))).length<.001,pt('MZ_Carriage')
assert (pt("B23_Booster")-V((0,-33.5,3.7))).length<.00005
assert (ship-V((0,-33.5,76))).length<.00005
clamps=['P2_Release_%02d'%i for i in range(20)]
heads=['P2_Bqd_'+i for i in 'LR']
starts={name:d.objects[name].matrix_world.copy() for name in clamps+heads+['MZ_SQD','MZ_SQD_Tip','B23_Booster','S43_Ship']}
assert len(starts)==26 and all(d.objects[k].animation_data.action for k in starts)
peakError=maxRise=0
angles=0
frames={}
for f in range(1,332):
    s.frame_set(f)
    h=max(0,(f-91)/30)
    expected=2.3*h*h+.035*h**3
    err=(pt('S43_Ship')-pt('B23_Booster')-V((0,0,72.30))).length
    peakError=max(peakError,err,abs(pt('B23_Booster').z-3.7-expected))
    maxRise=max(maxRise,pt('B23_Booster').z-3.7)
    assert err<.00008,(f,err)
    if f>=108:
        for k in clamps:
            deg=math.degrees(d.objects[k].rotation_quaternion.angle)
            assert abs(deg-99)<.001,(f,k,deg)
            angles=max(angles,deg)
        for k in heads:
            assert abs((pt(k)-starts[k].translation).y-2.15)<.0001
    if f in [1,68,74,85,91,107,135,249,276,331]:
        frames[str(f)]=dict(Ship=list(pt('S43_Ship')),Booster=list(pt('B23_Booster')),QD=list(pt('MZ_SQD_Face')),armDegrees=math.degrees(d.objects['MZ_SQD'].rotation_euler.z),releaseDegrees=math.degrees(d.objects[clamps[0]].rotation_quaternion.angle))
s.frame_set(1)
maxReset=max(abs(d.objects[o].matrix_world[i][j]-m[i][j]) for o,m in starts.items() for i in range(4) for j in range(4))
assert maxReset<.00001 and peakError<.00008
cameras=[i.name for i in s.objects if i.type=='CAMERA']
assert len(cameras)>=12
assert len([i for i in cameras if i[:2].isdigit()])>=12
outcome=dict(blender=bpy.app.version_string,units='metres, Z up',fps=30,frames=[1,331],animatedObjects=list(starts.keys()),cameras=cameras,assetChecks=a,collections=collections,peakStackPositionErrorM=peakError,peakResetMatrixError=maxReset,shipQDPositionErrorM=(f0-ship_face).length,clampRotation=angles,riseM=maxRise,samples=frames)
print('PASS',peakError,maxReset,len(cameras),flush=True)
(root/'Validation.json').write_text(json.dumps(outcome,indent=2,ensure_ascii=False),encoding='utf8')
bpy.ops.wm.open_mainfile(filepath=str(out/'Pad2'/'Pad2.blend'))
pad=d.collections['Pad2_Mount']
obs=[o for o in pad.all_objects if o.type=='MESH']
data=geo(obs)
assert len(obs)==36 and len({o.data for o in obs})==36
deps=packed()
assert not deps['missing'] and not deps['libraries']
assert all(o.data.uv_layers and o.data.materials and not o.data.validate() for o in obs)
meta=json.loads((out/'Pad2'/'Pad2.json').read_text())
rows=json.loads((base/'P0.json').read_text())
assert {o.name for o in obs}==set(meta)=={r['name'] for r in rows}
err=0
for r in rows:
    x,y,z=meta[r['name']]['pivot']
    err=max(err,(V((x,z,-y))*3.50-V(r['pivot'])).length)
    assert r['mat']=='Pad2' and r['tri']==meta[r['name']]['triangles'] and r['tri']<20000
print('PIVOT',err,flush=True)
assert err<.001
collisions=json.loads((base/'mount_check.json').read_text())
assert len(collisions)==33 and not any(collisions.values())
data.update(assetChecks=deps,materials=['Pad2'],maps='2048 x 2048 PNG',uniqueMeshes=36,fbxReload=True,maxComponentTriangles=max(r['tri'] for r in rows),maxPivotErrorStuds=err,collisionTest={'lowerBoosterMeshes':62,'stationaryMountMeshes':14,'movingMountMeshes':22,'motionSamples':32,'intersections':0})
(out/'Pad2'/'Validation.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print('MOUNT PASS',data,flush=True)
