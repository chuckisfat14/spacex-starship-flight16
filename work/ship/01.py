import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from spec import *
from status import note
import bpy,bmesh,json,mathutils as mu
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='S43 | 01 Fit study'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1.
co=bpy.data.collections.new('01_Datums')
sc.collection.children.link(co)
sco=bpy.data.collections.new('00_Fit study only')
sc.collection.children.link(sco)
def obj(n,d,ct,loc,pa=None):
    ob=bpy.data.objects.new(n,d);ct.objects.link(ob);ob.parent=pa;ob.location=loc
    if not d:ob.empty_display_size=.22
    return ob
root=obj('S43_Ship',None,co,(0,0,0))
root['vehicle']='Flight 16 / Ship 43'
root['studs_per_metre']=3.5
for lab,loc in [('Base',(0,0,0)),('Apex',(0,0,H)),('Contact_L',(-4.82,0,SEAT)),('Contact_R',(4.82,0,SEAT)),('SQD',(0,4.7,4.10))]:
    ob=obj('S43_'+lab,None,co,loc,root);ob.empty_display_type='PLAIN_AXES';ob['role']='datum'
def rough(n,verts,faces,loc,col):
    m=bpy.data.meshes.new(n);m.from_pydata([Vector(v)-Vector(loc) for v in verts],[],faces)
    assert not m.validate()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0
    bm.to_mesh(m);bm.free()
    ob=obj(n,m,sco,loc,root);ob['role']='fit_only'
    mat=bpy.data.materials.new('Fit_'+n);mat.diffuse_color=(*col,1)
    m.materials.append(mat);return ob
zz=arc(0,START,21)+arc(START,JOIN,32)[1:]+arc(JOIN,H,9)[1:-1];N=64
v=[pos(a,z) for z in zz for a in arc(0,tau,N)[:-1]]
f=[tuple(reversed(range(N)))]
for j in range(len(zz)-1):
    for i in range(N):
        a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
v.append((0,0,H));last=len(v)-1
for i in range(N):f.append((last-N+i,last-N+(i+1)%N,last))
body=rough('Body envelope',v,f,(0,0,H/2),(.29,.4,.52))
for fw in [False,True]:
    for s in [-1,1]:
        p=blade(fw)
        vt=[(s*x,panel_y(fw,x,z)+d,z) for d in [-.08,.08] for x,z in p]
        ft=[(0,1,2,3),(4,7,6,5)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
        ob=rough('Fit_'+flap_id(fw,s),vt,ft,hinge(fw,s,.5),(.05,.13,.16))
        assert (ob.location-Vector(hinge(fw,s,.5))).length<.0001
bpy.context.view_layer.update()
assert abs(body.dimensions.z-H)<1e-4 and abs(body.dimensions.x-9)<1e-4
assert abs(2*(FWD)/9 - 277/176)<.02
assert abs((AFT*2)/9 - 296/162)<.02
min_clear=min(hypot(fwdx(z),fwdy(z))-radius(z) for z in arc(42.13,48.25,300))
assert min_clear>.09
r=spectrum()
r.update(fit_meshes=5,hinge_min_clearance_m=min_clear,material='Temporary swatches',datums=5,scale='metres',watertight=True)
(W/'calibration.json').write_text(json.dumps(r,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(vers(1)),compress=True)
note(1,r,'The 52.10 m envelope, 9 m diameter, 5 closed study meshes, 5 datums and four hinge origins passed. Minimum forward axis clearance is %.0f mm.'%(min_clear*1000))

