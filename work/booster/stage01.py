import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from params import *
from mathutils import Vector
import bpy,bmesh,itertools
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1.
sc.name='B23 | 01 Dimensions'
def coll(n,p=None):
    c=bpy.data.collections.new(n);(p or sc.collection).children.link(c);return c
vehicle=coll('B23_SuperHeavy')
refs=coll('B23_Datums',vehicle)
test=coll('B23_Study')
def ref(n,p,parent=None):
    ob=bpy.data.objects.new('B23_'+n,None);refs.objects.link(ob)
    ob.parent=parent;ob.location=p;ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.26;ob['role']='datum';return ob
root=ref('Booster',(0,0,0));root['role']='root'
root['asset']='Flight 16 | Super Heavy 23'
root['world_units']='metres'
root['studs_per_metre']=K
root['configured']='Intact launch condition, 21 December 2026'
for n,p in [('Ship_Interface',(0,0,H)),('Contact_L',(-PADX,0,ZPAD)),('Contact_R',(PADX,0,ZPAD)),('Engine_Plane',(0,0,0))]:
    ref(n,p,root)
def study_mesh(n,bm,p=(0,0,0),dark=False):
    mesh=bpy.data.meshes.new(n);v=Vector(p)
    for a in bm.verts:a.co-=v
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0
    bm.to_mesh(mesh);bm.free();mesh.update()
    assert not mesh.validate()
    o=bpy.data.objects.new(n,mesh);test.objects.link(o);o.parent=root;o.location=p
    swatch='Study_dark' if dark else 'Study_silver'
    mat=bpy.data.materials.get(swatch) or bpy.data.materials.new(swatch)
    mat.diffuse_color=(.07,.105,.15,1) if dark else (.45,.54,.62,1);mesh.materials.append(mat)
    o['role']='calibration';return o
def cyl(n,r,z0,z1,dark=False):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=r,radius2=r,depth=z1-z0)
    for v in bm.verts:v.co.z+=(z1+z0)*.5
    return study_mesh(n,bm,(0,0,(z0+z1)*.5),dark)
body=cyl('Fit_Barrel',R,Z0,ZT);cap=cyl('Fit_Stage',R,ZT,H,True)
for group,radius,angles,z in ENGINES:
    bm=bmesh.new()
    for a in angles:
        mod=bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=.65,radius2=.23,depth=Z0-z)
        for v in mod['verts']:v.co+=Vector(az(a,radius,(z+Z0)*.5))
    study_mesh('Fit_'+group,bm,(0,0,(z+Z0)*.5),True)
for uid,deg in FINS:
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    tangent=Vector(az(deg+90,1,0))
    for v in bm.verts:
        a,b,c=v.co
        v.co=Vector(az(deg,(FIN_OUT+FIN_IN)/2+(FIN_OUT-FIN_IN)*a,ZFIN+c*FIN_H))+tangent*(2*FIN_HW*b)
    study_mesh('Fit_Fin_'+uid,bm,az(deg,FIN_IN,ZFIN),True)
bpy.context.view_layer.update()
assert abs(body.dimensions.x-2*R)<1e-5
assert abs(cap.location.z+cap.dimensions.z*.5-H)<1e-5
assert abs(3.7+H+52.10-128.10)<.00001 and abs(64.3+ZPAD-129)<.0001
assert len(test.objects)==8 and all(o.parent==root and len(o.data.materials)==1 for o in test.objects)
gap=min(dist(a[3][:2],b[3][:2])-1.3 for a,b in itertools.combinations(engines(),2))
assert gap>.05
assert not (4.62>PADX or PADX>5.3 or R>=4.62)
assert all(abs(o.scale[i]-1)<1e-6 for i in range(3) for o in test.objects)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ST/'01.blend'),compress=True)
record(1,dict(meshes=len(test.objects),nominal_height=H,diameter=2*R,nozzle_gap=gap,nominal_catch=ZPAD,fin_pivots=[az(a,FIN_IN,ZFIN) for s,a in FINS],engine_positions=list(engines()),ring_pitch=PITCH,units='metres',material='two study swatches',topology='closed'),
'The 72.30 m envelope and 9 m body passed. Eight closed study meshes establish three fin pivots, the stage plane and 33 engine centres. The tightest nominal nozzle gap is %.0f mm.'%(gap*1000))

