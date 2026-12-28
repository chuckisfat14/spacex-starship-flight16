"""Reconstruct the static, editable carrier and convoy from the same transport meshes as Studio."""
import bpy, json, sys, math, shutil
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
here=Path(__file__).resolve().parent
src=here/'assets'
out=here.parents[1]/'outputs'/'Transport'
tex=out/'Textures'
tex.mkdir(exist_ok=True,parents=True)
cfg=json.loads((src/'instances.json').read_text())
lib=json.loads((src/'library.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
scene.render.fps=30
scene.name='Flight 16   |   Ground transport'
scene['Axis']='Z up, forward toward -Y, metres'
scene['Layout']='Inspection spacing on a straight, level road'
bpy.context.preferences.filepaths.save_version=0
def group(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c
ship=group('01   /   Transporter')
support=group('02   /   Escort vehicles')
studio=group('90   /   Light stage')
def tr(p):
    return Vector((p[0],-p[2],p[1]))
def instance(name,data,c,at=(0,0,0),parent=None):
    obj=bpy.data.objects.new(name,data)
    c.objects.link(obj)
    if parent:obj.parent=parent
    obj.location=tr(at)
    if data is None:
        obj.empty_display_type='PLAIN_AXES'
        obj.empty_display_size=.333
    return obj
def makeMaterial():
    m=bpy.data.materials.new('Ground support  /  32 finishes')
    m.use_nodes=True
    t=m.node_tree
    shader=t.nodes.get('Principled BSDF')
    shader.location=(150,120)
    t.nodes.get('Material Output').location=(515,105)
    for j,(slot,key) in enumerate([('Base Color','BaseColor'),('Metallic','Metallic'),('Roughness','Roughness'),('Normal','Normal')]):
        filename='GroundSupport_'+key+'.png'
        shutil.copyfile(src/filename,tex/filename)
        im=bpy.data.images.load(str(tex/filename))
        im.colorspace_settings.name='sRGB' if j==0 else 'Non-Color'
        im.pack()
        node=t.nodes.new("ShaderNodeTexImage")
        node.image=im
        node.location=(-520,310-330*j)
        node.label=slot
        o=node.outputs[0]
        if key=='Normal':
            n=t.nodes.new('ShaderNodeNormalMap')
            n.location=(-135,300-330*j)
            t.links.new(o,n.inputs['Color'])
            o=n.outputs[0]
        t.links.new(o,shader.inputs[slot])
    return m
mat=makeMaterial()
meshes={};centres={}
for key,*_ in lib:
    f=np.load(src/(key+'.npz'))
    tri=f['tri'].reshape(-1,8).copy()
    mid=f['center'] if 'Axle' not in key else np.zeros(3)
    positions=(tri[:,:3]-mid)[:,[0,2,1]]
    positions[:,1]*=-1
    xyz,idx=np.unique(np.round(positions,6),axis=0,return_inverse=True)
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(xyz.tolist(),[],idx.reshape(-1,3).tolist())
    assert not mesh.validate(),key
    mesh.update()
    uv=tri[:,6:].copy()
    uv[:,1]=1-uv[:,1]
    layer=mesh.uv_layers.new(name='GroundSupport')
    layer.data.foreach_set('uv',np.ascontiguousarray(uv).ravel())
    mesh.materials.append(mat)
    for poly in mesh.polygons:poly.use_smooth=True
    n=tri[:,[3,5,4]]
    n[:,1]*=-1
    mesh.normals_split_custom_set(n.tolist())
    meshes[key]=mesh
    centres[key]=mid
def model(key,name,collection,parent,point=(0,0,0)):
    o=instance(name,meshes[key],collection,point+centres[key],parent)
    o['Studio source']=key
    o['Triangles']=len(o.data.polygons)
    return o
def solid(key,color,metal=.55,light=False):
    m=bpy.data.materials.get(key)
    if m:return m
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=.32
    b.inputs['Metallic'].default_value=metal
    if light:
        b.inputs['Emission Color'].default_value=(*color,1)
        b.inputs['Emission Strength'].default_value=1.7
    return m
alloy=solid('Levelling piston',(.382,.442,.517),.87)
shoe=solid('Hydraulic head',(.074,.096,.129))
amber=solid('Amber lens',(.96,.295,.045),.24,True)
cool=solid('Work light',(.83,.921,1),.18,True)
red=solid('Red lens',(.91,.019,.004),.24,True)
green=solid('Landed',(.047,.81,.33),.24,True)
blue=solid('Blue lens',(.041,.115,.89),.24,True)
shapes={}
def block(name,c,parent,at,size,finish,yaw=0):
    key=(tuple(size),finish.name)
    if key not in shapes:
        a,b,d=np.asarray(size)[[0,2,1]]/2
        v=[(x,y,z) for z in (-d,d) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        f=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
        data=bpy.data.meshes.new('Hardware '+str(len(shapes)+1))
        data.from_pydata(v,[],f)
        data.materials.append(finish)
        data.update()
        shapes[key]=data
    o=instance(name,shapes[key],c,at,parent)
    o.rotation_euler[2]=yaw
    return o
main=instance('BTR_00  •  SPMT steering origin',None,ship)
ring=group('Stand and walkways',ship)
cradle=instance('BTR_01  •  Level platform',None,ring,parent=main)
cradle['Contact height [m]']=cfg['seat']
cradle['Booster datum [m]']=cfg['bell']
for i,k in enumerate(['BTR_Cradle','BTR_Catwalk']):
    model(k,k,ring,cradle)
for i in range(8):
    a=math.pi*i/4
    for j,(rad,h,dims,m) in enumerate([(5.66,5.95,(.503,.113,.05),cool),(6.18,5.25,(.205,.078,.047),cool),(5.638,7.85,(.46,.261,.114),green)]):
        if j==2 and i%2:continue
        block('Ring_L%02d_%d'%(i+1,j+1),ring,cradle,(rad*math.sin(a),h,rad*math.cos(a)),dims,m,a)
for side,k in [('West',-1),('East',1)]:
    c=group('SPMT   /   '+side,ship)
    name='SPMT_'+side
    base=instance(name+'_Root',None,c,(cfg['trackOffset']*k,0,0),main)
    model(name,name,c,base,(-3.42*k,0,0))
    for i,z in enumerate(cfg['axles'],1):
        spin=instance('%s_Steer_%02d'%(name,i),None,c,(0,.473,z),base)
        model('SPMT_Axle','%s_Axle_%02d'%(name,i),c,spin)
        if i%2:
            block('%s_Marker_%02d'%(name,i),c,base,(1.565*k,1.268,z),(.063,.069,.138),amber)
    for suffix,u in [('A',1),('B',-1)]:
        lab=name+'_'+suffix
        block(lab+'_Head',c,base,(-.04*k,1.618,4.33*u),(1.48,.143,1.064),shoe)
        block(lab+'_Piston',c,base,(-.04*k,1.821,4.33*u),(.714,.342,.879),alloy)
        block(lab+'_Running_light',c,base,(1.03*k,1.26,8.198*u),(.362,.158,.052),cool if u==1 else red)
        block(lab+'_Beacon',c,base,(1.19*k,2.415,7.89*u),(.142,.144,.133),amber)
for name,asset,z in [('Lead','Patrol',37),('Pilot','Pilot',19),('Tail','Patrol',-22)]:
    c=group('Escort   /   '+name,support)
    vehicle=instance(name+'_Root',None,c,(0,0,z))
    model(asset,name+'_Body',c,vehicle)
    for label,dz in [('Rear',-1.792),('Front',1.902)]:
        model('Pickup_Axle',name+'_'+label,c,vehicle,(0,.427,dz))
    for suffix,k in [('L',1),('R',-1)]:
        block(name+'_Front_'+suffix,c,vehicle,(.83*k,1.062,2.878),(.31,.152,.047),cool)
        block(name+'_Tail_'+suffix,c,vehicle,(.912*k,1.058,-2.875),(.142,.169,.046),red)
        block(name+'_Roof_'+suffix,c,vehicle,(.48*k,2.118,0),(.46,.128,.291),amber if asset=='Pilot' else (red if k==1 else blue))
# Bake an FBX containing only the model hierarchy.
bpy.context.view_layer.update()
def export():
    res=bpy.ops.export_scene.fbx(filepath=str(out/'Transport.fbx'),object_types={'MESH','EMPTY'},path_mode='RELATIVE',use_mesh_modifiers=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,use_custom_props=True,use_triangles=True)
    assert 'FINISHED' in res
def bounds(items):
    v=np.array([tuple(o.matrix_world@Vector(x)) for o in items if o.type=='MESH' for x in o.bound_box])
    return [v.min(0).round(5).tolist(),v.max(0).round(5).tolist()]
def stats():
    items=list(scene.objects)
    return dict(objects=len(items),meshObjects=sum(o.type=='MESH' for o in items),
        triangles=sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in items if o.type=='MESH'),
        carrierBounds=bounds(ship.all_objects),convoyBounds=bounds(items),
        layoutMetres={o.name:[round(q,5) for q in o.matrix_world.translation] for o in items if o.type in {'MESH','EMPTY'}},
        library={name:len(mesh.polygons) for name,mesh in meshes.items()})
report=stats()
(out/'Geometry.json').write_text(json.dumps(report,indent=1))
assert report['meshObjects']>94 and abs(report['carrierBounds'][0][-1])<.01
export()
print('MODEL',report['meshObjects'],report['triangles'],report['carrierBounds'])
scene.world=bpy.data.worlds.new('Overcast hangar')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.38,.48,.64,1)
bg.inputs[1].default_value=.51
floor=solid('Exhibition floor',(.112,.145,.195),.12)
floor.node_tree.nodes.get("Principled BSDF").inputs['Roughness'].default_value=.76
ground=block('Ground   /   render only',studio,None,(0,-.12,0),(450,.24,450),floor)
ground.hide_select=True
def point(obj,p,target):
    obj.location=p
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,p,colour,energy,w,h,target=(0,0,3)):
    data=bpy.data.lights.new(name,type='AREA')
    data.energy=energy
    data.shape='RECTANGLE'
    data.size=w
    data.size_y=h
    data.color=colour
    obj=instance(name,data,studio)
    point(obj,p,target)
for name,z in [('01',0),('02',-24),('03',24)]:
    scale=1 if z==0 else .59
    lamp('Key '+name,(2,z-12,19),(1,.89,.736),7100*scale,17,8,(0,z,3))
    lamp('Rim '+name,(4,z+12,12),(.664,.82,1),8320*scale,18,4,(0,z,3))
    lamp('Fill '+name,(-15,z+1,8),(.84,.921,1),3600*scale,6,14,(0,z,3))
    lamp('Strip '+name,(15,z-1,9),(.932,.971,1),4300*scale,5,15,(0,z,3))
def viewpoint(name,where,at,mm=52):
    data=bpy.data.cameras.new(name)
    data.lens=mm
    obj=instance(name,data,studio)
    point(obj,where,at)
    return obj
cam=viewpoint('01   /   Transport stand',(-19.4,-24.8,16.65),(0,0,2.58),47)
other=viewpoint('02   /   Escort trucks',(10.7,-32,4.4),(0,-19,1.12),51)
side=viewpoint('03   /   Wheel banks',(14.4,-9.6,2.48),(3,-1,1.72),51)
whole=viewpoint('04   /   Convoy',(-54,-22,30),(0,-9.8,1.6),32)
scene.camera=cam
scene.render.resolution_x=1440
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED'
scene.render.threads=6
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        area=a.spaces.active
        area.clip_end=1500
        area.region_3d.view_perspective='CAMERA'
        area.region_3d.view_camera_zoom=11
        area.overlay.show_overlays=False
        area.shading.type='MATERIAL'
        area.shading.studiolight_rotate_z=-.8
scene.render.filepath='//Stand.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Transport.blend'),compress=True)
if 'render' in sys.argv:
    for c,n in [(cam,'Stand'),(other,'Escort'),(side,'Axles'),(whole,'Convoy')]:
        if 'wider' in sys.argv and n not in ('Stand','Convoy'):continue
        scene.camera=c
        scene.render.filepath=str(out/(n+'.png'))
        bpy.ops.render.render(write_still=True)


