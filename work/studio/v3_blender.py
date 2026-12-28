"""Export the orbit kit from its exact in-game primitives. Run inside Blender after kit_tray.py."""
from pathlib import Path
import json, math, shutil, struct
import bpy, bmesh, numpy as np
from mathutils import Vector, Quaternion
p=Path(__file__).resolve().parent
stage=p/'mission_parts'
out=p.parents[1]/'outputs'/'StarlinkV3'
tex=out/'Textures'
tex.mkdir(exist_ok=True,parents=True)
metadata={r['name']:r for r in json.loads((p/'OrbitParts.json').read_text())}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.name='V3  |  Photographic satellite'
sc['Reference']='Flight 16, Starlink V3. Visual reconstruction, not mechanical drawings. See Guide.md.'
sc['Studs per metre']=3.5
col=bpy.data.collections.new('Starlink  /  V3')
sc.collection.children.link(col)
mat=bpy.data.materials.new('V3 • Flight deck')
mat.use_nodes=True
nt=mat.node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
bs.location=(90,290)
next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(480,280)
for j,(key,socket) in enumerate([('BaseColor','Base Color'),('Metallic','Metallic'),('Roughness','Roughness'),('Normal','Normal')]):
    img='V3_'+key+'.png'
    shutil.copyfile(stage/img,tex/img)
    u=nt.nodes.new('ShaderNodeTexImage')
    u.image=bpy.data.images.load(str(tex/img))
    u.image.colorspace_settings.name='sRGB' if j==0 else 'Non-Color'
    u.location=(-660,400-j*332)
    u.label=key
    tail=u.outputs['Color']
    if key=='Normal':
        m=nt.nodes.new('ShaderNodeNormalMap')
        m.location=(-260,-580)
        nt.links.new(tail,m.inputs['Color'])
        tail=m.outputs['Normal']
    nt.links.new(tail,bs.inputs[socket])
def xyz(v):
    return np.column_stack((v[:,0],-v[:,2],v[:,1]))
def mesh(key,name,origin,spin=0):
    info=metadata[key]
    file=stage/'OrbitParts'/(key+'.mesh')
    steps=json.loads(file.with_suffix('.solids').read_text())
    data=file.read_bytes()
    nv,nf=struct.unpack_from('<II',data,17)
    assert nf==info['tri'] and steps[-1]==nv
    pts=np.ndarray((nv,8),'<f4',data,offset=25,strides=(40,4))
    faces=np.frombuffer(data,'<u4',offset=25+40*nv).reshape(-1,3)
    pos=xyz(pts[:,:3]+info['ctr'])/3.5
    # Keep distinct pieces separate, even if two faces are flush.
    if key=='V3Blanket':pos+=np.array([0,.011,-.002])
    else:pos-=origin
    verts=[]
    indices=np.zeros(nv,dtype=int)
    for a,b in zip(steps,steps[1:]):
        _,keep,lookup=np.unique(np.round(pos[a:b],6),axis=0,return_index=True,return_inverse=True)
        indices[a:b]=lookup.reshape(-1)+len(verts)
        verts.extend(pos[a:b][keep])
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],indices[faces].tolist())
    assert not me.validate(verbose=False)
    me.update()
    me.materials.append(mat)
    loops=faces.ravel()
    uv=me.uv_layers.new(name='V3 Atlas')
    arr=pts[loops,6:8].copy()
    arr[:,1]=1-arr[:,1]
    uv.data.foreach_set('uv',arr.flatten())
    me.polygons.foreach_set('use_smooth',np.ones(nf,bool))
    me.normals_split_custom_set(xyz(pts[loops,3:6]).tolist())
    obj=bpy.data.objects.new(name,me)
    col.objects.link(obj)
    obj.location=origin
    obj.rotation_euler.z=spin
    obj['Roblox source']=key
    obj['Separate solids']=len(steps)-1
    return obj
bus=mesh('V3Bus','V3_Bus',(0,0,0))
camera=mesh('V3Imager','V3_OptionalImager',xyz(np.array([metadata['V3Imager']['ctr']]))[0]/3.5)
left=mesh('V3Blanket','V3_Array_L',(-2.85,0,0),math.pi)
right=mesh('V3Blanket','V3_Array_R',(2.85,0,0))
for ob in [camera,left,right]:ob.parent=bus
bpy.context.view_layer.objects.active=bus
bpy.context.view_layer.update()
def extent(objs):
    corners=np.array([tuple(o.matrix_world@Vector(c)) for o in objs for c in o.bound_box])
    return np.round(corners.max(axis=0)-corners.min(axis=0),5)
proof={}
for name,group in [('StarlinkV3',[bus,camera,left,right]),('StarlinkV3_Stowed',[bus,camera])]:
    for o in col.objects:o.select_set(o in group)
    f=out/(name+'.fbx')
    ok=bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,global_scale=3.5,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH'},use_triangles=True,mesh_smooth_type='OFF',use_mesh_modifiers=False,path_mode='RELATIVE',bake_anim=False)
    assert 'FINISHED' in ok
    proof[name]=dict(extent_m=extent(group).tolist(),triangles=sum(len(o.data.polygons) for o in group),parts=[o.name for o in group])
for obj in sc.objects:obj.select_set(False)
bus.select_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active
            s.overlay.show_overlays=False
            s.shading.type='SOLID'
            s.shading.light='STUDIO'
            s.shading.color_type='TEXTURE'
            s.shading.show_cavity=True
            rv=s.region_3d
            rv.view_location=(0,0,0)
            rv.view_distance=32
            rv.view_rotation=Vector((.56,1,-1.05)).to_track_quat('-Z','Y')
            rv.view_perspective='ORTHO'
for n in nt.nodes:
    if n.type=='TEX_IMAGE' and n.label=='BaseColor':nt.nodes.active=n
bpy.ops.file.pack_all()
file=out/'StarlinkV3.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=True)
bpy.ops.wm.open_mainfile(filepath=str(file))
assert len(bpy.context.scene.objects)==4
assert sum(bool(img.packed_file) for img in bpy.data.images)==4
objstats={}
for o in bpy.context.scene.objects:
    g=bmesh.new()
    g.from_mesh(o.data)
    assert all(e.is_manifold and e.is_contiguous for e in g.edges),o.name
    assert all(f.calc_area()>1e-10 for f in g.faces),o.name
    assert g.calc_volume(signed=True)>0
    assert len(o.data.materials)==1 and len(o.data.uv_layers)==1 and o.data.has_custom_normals
    objstats[o.name]=dict(vertices=len(g.verts),triangles=len(g.faces),solids=o['Separate solids'],pivot_m=[round(float(a),5) for a in o.location],nonManifoldEdges=0)
    g.free()
for nm,r in proof.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(out/(nm+'.fbx')),use_custom_normals=True)
    group=list(bpy.context.scene.objects)
    assert {o.name for o in group}==set(r['parts'])
    assert sum(len(o.data.polygons) for o in group)==r['triangles']
    measured=extent(group)
    r['fbx_extent_studs']=measured.tolist()
    assert np.allclose(measured,np.array(r['extent_m'])*3.5,atol=.001),(r,measured)
    assert all(len(o.data.uv_layers)==1 and len(o.data.materials)==1 for o in group)
    r['roundTrip']=True
(out/'Validation.json').write_text(json.dumps(dict(objects=objstats,variants=proof,embeddedPNG=4,metric=True,blender=bpy.app.version_string),indent=2)+'\n')
print('V3 assets validated',proof)

