import bpy, numpy as np, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]/'outputs'/'Transport'
expected=json.loads((root/'Geometry.json').read_text())
report={}
def verify(which):
    bpy.context.view_layer.update()
    items=[bpy.context.scene.objects.get(o) for o in expected['layoutMetres']]
    assert None not in items,[name for name in expected['layoutMetres'] if not bpy.context.scene.objects.get(name)]
    m=[o for o in items if o.type=='MESH']
    report[which]=r=dict(objects=len(items),meshes=len(m),triangles=sum(len(o.data.loop_triangles) for o in m))
    assert r['meshes']==expected['meshObjects'],r
    assert r['triangles']==expected['triangles'],r
    v=np.array([tuple(o.matrix_world@Vector(x)) for o in m for x in o.bound_box])
    r['worstCornerDeltaM']=float(np.abs(np.array([v.min(0),v.max(0)])-expected['convoyBounds']).max())
    r['worstPivotDeltaM']=float(max((o.matrix_world.translation-Vector(expected['layoutMetres'][o.name])).length for o in items))
    r['wheelBanks']=len([o for o in m if o.name.startswith('SPMT') and '_Axle_' in o.name])
    r['vehicleTyres']=r['wheelBanks']*4
    assert r['wheelBanks']==24
    print('QA',which,r,flush=True)
    assert r['worstCornerDeltaM']<.001 and r['worstPivotDeltaM']<.001
    for o in m:
        if o.name.startswith('SPMT_') and '_Axle_' in o.name:assert o.parent and 'Steer' in o.parent.name
        assert len(o.data.materials)>=1 and not o.data.validate(verbose=True),o.name
    btr=bpy.context.scene.objects['BTR_Cradle']
    assert btr.data.uv_layers.active
    r['maps']=[i.name for i in bpy.data.images if 'GroundSupport' in i.name]
    if which=='blend':
        assert len(r['maps'])==4 and all(bpy.data.images[m].packed_file for m in r['maps'])
bpy.ops.wm.open_mainfile(filepath=str(root/'Transport.blend'))
verify('blend')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Transport.fbx'),use_image_search=False)
verify('fbx')
(root/'Validation.json').write_text(json.dumps(report,indent=1))
