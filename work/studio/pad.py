"""Pad 2 / mount. All coordinates in metres relative to the tower datum."""
from pathlib import Path
import sys,json,os
path=Path(__file__).resolve().parent
sys.path.insert(0,str(path.parent/'booster'))
import geom
from geom import *
dst=path.parents[1]/'outputs/Pad2'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Pad 2 | Mount and diverter'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1.0
sc.render.engine='CYCLES'
bpy.context.preferences.filepaths.save_version=0
master=bpy.data.collections.new('Pad2_Mount')
sc.collection.children.link(master)
mat=bpy.data.materials.new('Pad2')
mat.use_nodes=True
nt=mat.node_tree
b=next(nd for nd in nt.nodes if nd.type=='BSDF_PRINCIPLED')
for i,k in enumerate(['BaseColor','Metallic','Normal','Roughness']):
    im=bpy.data.images.load(str(dst/'Textures'/f'Pad2_{k}.png'))
    im.colorspace_settings.name='sRGB' if i==0 else 'Non-Color'
    t=nt.nodes.new('ShaderNodeTexImage')
    t.image=im;t.location=(-590,330-i*288)
    if i==2:
        nm=nt.nodes.new('ShaderNodeNormalMap');nm.location=(-275,-300)
        nt.links.new(t.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs[k])
    else:nt.links.new(t.outputs[0],b.inputs['Base Color' if not i else k])
geom.make_mat=lambda kind:mat
center=V((0,-33.5,0))
colls={}
meta={}
def part(g,n,group,origin=None,ref='P2A'):
    if group not in colls:
        co=bpy.data.collections.new(group);master.children.link(co);colls[group]=co
    if origin==None:
        pts=np.array(g.v);origin=V((pts.max(0)+pts.min(0))*.5)
    turn=Matrix.Rotation(radians(-33),3,'Z')
    if group in ('01_Civil','02_Water','06_Bunker'):
        g.v=[turn@v for v in g.v]
        origin=turn@origin
    for i,v in enumerate(g.v):g.v[i]=v+center
    obj=g.output('P2_'+n,colls[group],None,center+origin,'moving' if group.startswith('04') or group.startswith('05') else 'fixed',ref)
    meta[obj.name]={'group':group,'triangles':g.ntri,'pivot':list(center+origin),'source':ref}
    return obj
# Hollow rectangular launch table, lined in arcs meeting a square flange, with a central bore.
g=G()
def deck(g,half,r,z0,z1,n=80):
    for j in range(n):
        a,b=rad(j*360/n),rad((j+1)*360/n)
        ends=(a*r,a*(half/max(abs(a.x),abs(a.y))),b*(half/max(abs(b.x),abs(b.y))),b*r)
        g.prism([u+Z*z0 for u in ends],Z*(z1-z0),2+(j%2))
deck(g,10.35,5.68,.35,2.83)
for s in (-1,1):
    g.box((0,s*9.36,-4.79),(20.7,2.2,10.28),1)
    for i in range(13):
        g.box(((i-6)*1.56,s*10.303,1.32),(1.514,.18,2.72),4+i%2)
    g.box((0,s*10.18,2.84),(20.82,.47,.25),5)
    for i in range(11):g.box((s*10.375,(i-5)*1.83,1.59),(.14,1.79,2.28),2+i%2)
    for y in (-9.36,9.36):
        g.box((s*10.423,y,-4.75),(.21,2.2,10.32),2)
part(g,'Bridge','01_Civil',ref='P2A P2B')
# Paired refractory channel and walls. Open centre deliberately left unobstructed below the table.
for side in (-1,1):
    g=G()
    for s in (-1,1):
        g.box((side*27.7,s*9.34,-6.02),(34.7,2,12),1)
        for j in range(14):
            r=11.59+2.475*j
            for band in range(5):
                g.box((side*r,8.286*s,-10.68+2.35*band),(2.456,.14,2.31),[2,2,3,14,12][band])
            g.box((side*r,9.28*s,-.06),(2.45,2.1,.17),1)
    g.box((side*22.5,0,-12.41),(45,16.9,.9),3)
    for j in range(16):
        for y in range(-3,4):
            g.box((side*(j+.5)*2.8,y*2.334,-11.935),(2.784,2.315,.075),3 if j<5 else 2)
    part(g,'Trench_'+('E' if side>0 else 'W'),'01_Civil',ref='P2A P2C')
    # Curved water cooled trough
    g=G()
    prof=[(.02,-1.27),(.65,-1.59),(1.51,-2.88),(2.45,-4.77),(3.25,-6.57),(4.32,-8.38),(5.62,-9.79),(7.27,-10.78),(9.43,-11.44),(12.05,-11.79),(14,-11.88)]
    for band in range(16):
        y=(band-7.5)*1.005
        for u,v in zip(prof,prof[1:]):
            x1,z1=u;x2,z2=v
            g.beam((side*x1,y,z1),(side*x2,y,z2),.993,.18,4+(band%2),Y)
    for i in range(1,15):
        a=V((0,-8.03+i*1.07,-1.25))
        g.pipe([V((side*x,a.y,z+.072)) for x,z in prof],.041,6,8)
    part(g,'Diverter_'+('E' if side>0 else 'W'),'02_Water',ref='P2A P2C')
g=G()
g.rod((0,-8.15,-1.24),(0,8.15,-1.24),.253,5,28)
for a in range(36):g.ring((0,(a-17.5)*.435,-1.24),.264,.018,.059,7,Y,20)
for s in (-1,1):
    g.rod((-39,8.12*s,-.345),(39,8.12*s,-.345),.148,6,16)
    for j in range(-20,21):
        g.wheel((1.89*j,8.12*s,-.345),.19,.086,X,12,4)
        g.rod((1.89*j,8.12*s,-.345),(1.89*j,7.76*s,-.469),.078,5,10)
part(g,'RidgeAndHeaders','02_Water',ref='P2A P2C')
g=G()
for r,h,w,z,slot in [(5.80,2.6,.18,1.63,3),(6.94,.68,1.3,3.025,8),(8.88,.18,2.13,2.914,5),(9.18,.06,.2,2.866,7),(5.91,.15,.29,3.371,7),(7.30,.087,.25,3.435,6),(8.51,.09,.14,3.118,8)]:
    g.ring(Z*z,r,w,h,slot,Z,120)
for j in range(40):
    g.arc(OR,j*9+.11,j*9+8.89,8.85,2.998,3.061,1.84,4+j%2,4)
    g.arc(OR,j*9+.08,j*9+8.92,6.95,3.362,3.417,1.02,6-j%2,4)
    for rr in [5.99,8.63]:
        g.wheel(rad(9*j+4.5)*rr+Z*(3.439 if rr<6 else 3.091),.056,.062,Z,6,7)
part(g,'Crown','03_Table',ref='P2A P2B')
for side in [-1,1]:
    g=G()
    for j in range(10):
        a=(j+(10 if side==1 else 0))*18
        r=rad(a);t=tan(a)
        for s in (-1,1):
            g.box(6.41*r+Z*4.216+s*.544*t,(.215,1.395,1.84),4,(t,-r,Z),.08)
            g.beam(7.68*r+Z*3.223+s*t*.541,6.55*r+Z*4.99+s*t*.541,.212,.43,5,t)
        g.wheel(r*6.41+Z*5.05,.293,1.443,t,24,4)
        for s in (-1,1):
            g.wheel(r*6.41+Z*5.05+s*t*.738,.226,.106,t,18,6)
            g.wheel(r*6.41+Z*5.05+s*t*.802,.111,.063,t,6,5)
        g.box(r*7.44+Z*3.617,(1.29,1.33,.875),4,(t,-r,Z),.11)
        g.box(r*7.5+Z*4.081,(1.063,1.03,.1),5,(t,-r,Z),.053)
        for offset in [-.38,0,.38]:
            g.rod(r*7.61+t*offset+Z*4.16,r*6.54+t*offset+Z*4.55,.1,8,12)
    part(g,'Pivots_'+('A' if side==1 else 'B'),'03_Table',ref='P2A P2C')
for j in range(20):
    a=j*18;r=rad(a);t=tan(a);g=G()
    pivot=r*6.41+Z*5.05
    g.wheel(pivot,.416,.848,t,24,5)
    head=r*4.855+Z*6.797
    g.beam(pivot,head,.65,.474,5,t,.075)
    for s in [-1,1]:
        g.beam(pivot+s*t*.377,head+s*t*.212,.122,.582,4,t,.029)
        g.wheel(head+s*t*.294,.135,.058,t,16,7)
        g.wheel(head+s*t*.329,.062,.04,t,8,2)
    g.box(r*4.711+Z*6.768,(.488,.588,.278),4,(t,-r,Z),.038)
    g.box(r*4.614+Z*6.904,(.346,.377,.026),7,(t,-r,Z),.016)
    g.box(r*4.76+Z*7.018,(.141,.178,.31),8,(t,-r,Z),.031)
    g.box(r*4.65+Z*7.233,(.121,.228,.158),6,(t,-r,Z),.022)
    for ofs in [-.194,.194]:
        g.beam(pivot+Z*.007+t*ofs,head+Z*.212+t*ofs,.08,.154,8,t)
        g.rod(pivot+Z*.30+t*ofs,r*5.2+Z*6.776+t*ofs,.046,6,12)
    part(g,f'Release_{j:02d}','04_Clamps',pivot,'P2A P2C B23')
g=G()
g.box((0,15.52,3.1),(18,10.21,6.2),0,bevel=.36)
g.box((0,15.52,6.243),(18.18,10.32,.16),12,bevel=.26)
h=G()
h.box((0,9.07,5.32),(5.664,2.143,5.21),4,bevel=.3)
h.box((0,9.07,2.79),(6.26,2.51,.37),3,bevel=.21)
h.box((0,9.33,7.86),(6.02,2.78,.35),6,bevel=.19)
for w in (-1,1):
    h.beam((w*2.43,9.38,6.94),(w*3.76,11.27,6.58),.486,.612,4)
    h.beam((w*2.24,9.53,9.09),(w*2.34+1.79,12.48,6.61),.667,.657,4)
    for j in range(3):
        h.pipe(soften([(w*1.58+j*.222,9.54,9.421-j*.49),(w*1.58+j*.222,11.15,9.421-j*.49),
            (w*1.18+2.36+j*.228,12.42,7.2-j*.185),(w*.82+4.73+j*.23,12.6,6.4)],.68),.166-j*.028,6,16)
for s in (-1,1):
    h.box((s*1.58,9.661,8.984),(2.493,3.11,2.56),5,bevel=.256)
    h.box((s*1.58,8.496,9.38),(2.942,.33,2.23),8,bevel=.073)
    for j in range(6):g.box((s*5.89,10.46,3.51+j*.435),(5.74,.166,.418),5 if j==5 else 12)
    for j in range(5):
        g.box((s*9.023,12+j*1.723,3.06),(.08,1.62,5.871),12)
        for k in range(5):g.box((s*9.1,12+j*1.723,4.47+.183*k),(.12,1.29,.111),8)
    for j in range(2):
        x=s*(1.5+j*.78)
        g.pipe(soften([(x,10.597,8.58),(x,12.44,8.58),(x,13.6,6.71),(x,19.2,6.71),(x,19.2,5.72)],.75),.244-j*.107,6,18)
        for yy in np.arange(14.1,19,1.13):
            g.ring((x,yy,6.71),.27-j*.107,.038,.133,4,Y,16)
            g.box((x,yy,6.383),(.672,.13,.15),5)
part(h,'ConnectorBridge','03_Table',ref='P2A B23')
part(g,'ServiceBunker','06_Bunker',ref='P2A P2B P2C')
for s in (-1,1):
    g=G()
    v=V((.8146*s,4.6197,9.69));axis=V((.173648*s,.984808,0))
    g.wheel(v+axis*.202,.322,.36,axis,36,8)
    for j in range(4):g.wheel(v+axis*(.088+.124*j),.322+.025*(j%2),.052,axis,32,6)
    g.pipe(soften([v+axis*.21,v+axis*1.412,(1.58*s,7.05,9.52),(1.58*s,9.72,9.52)],.566),.244,7,20)
    g.box((1.58*s,7.73,9.37),(1.944,1.57,1.822),4,bevel=.163)
    for sign in [-1,1]:
        g.beam((1.58*s+.697*sign,7.25,9.08),v+axis*.383+X*(.32*sign)-Z*.19,.178,.235,5)
        g.rod((1.58*s+.697*sign,7.12,9.91),v+axis*.435+X*(.26*sign)+Z*.106,.069,6)
        for j in range(5):
            g.wheel((1.58*s+.727*sign,6.949,8.78+.278*j),.057,.071,Y,8,7)
    part(g,'Bqd_'+('R' if s==1 else 'L'),'05_Disconnects',v,'P2A B23')
g=G()
for s in (-1,1):
    for i in range(8):
        x=(i-3.5)*2.5; y=s*10.885
        for z in (.64,1.96):
            g.box((x,y,z),(2.443,.48,.49),4,bevel=.041)
            g.box((x,y+s*.24,z),(2.301,.066,.391),8)
            for k in range(10):g.box((x+(k-4.5)*.213,y+s*.302,z),(.08,.155,.39),5)
    for i in range(3):
        x=10.77+i*.67
        g.pipe(soften([(s*x,21,.716),(s*x,12,.716),(s*12.91,11.44,.716),(s*20.8,11.44,.716),(s*20.8,11.44,-.55)],.72),.286-i*.041,6+i%2,16)
        for k in range(7):g.wheel((s*x,13.47+k*1.054,.716),.35-i*.041,.099,Y,16,5)
part(g,'FeedTrays','02_Water',ref='P2A P2B')
for j in [-1,1]:
    g=G()
    for i in range(19):
        y=10.51+(i%2)*.77
        x=(i-9)*1.56
        if j==1 and abs(x)<9:continue
        g.wheel((x,j*(y+1.07),.336),.294,.73,Z,16,5)
        g.wheel((x,j*(y+1.07),.745),.324,.108,Z,16,6)
        g.wheel((x,j*(y+1.07),.854),.13,.139,Z,12,8)
    for y in [-12.2,12.2]:
        for i in range(11):
            x=j*(13+i*2.92)
            g.box((x,y,.039),(2.48,.624,.081),3)
            for k in range(24):g.box((x+(.098*k-1.15),y,.083),(.02,.612,.057),5)
    part(g,'Drainage_'+('E' if j==1 else 'W'),'06_Bunker',ref='P2B')
bpy.context.view_layer.update()
sc.world=bpy.data.worlds.new('Daylight')
sc.world.color=(.37,.43,.51)
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.75,.83,1,1)
sun=bpy.data.lights.new('Sun','SUN');sun.energy=3.1;sun.angle=.1
so=bpy.data.objects.new('Key',sun);sc.collection.objects.link(so);so.rotation_euler=(.51,.3,-.96)
cam=bpy.data.cameras.new('Pad');oc=bpy.data.objects.new('Inspection',cam);sc.collection.objects.link(oc)
oc.location=(28,-65,25)
oc.rotation_euler=(V((0,-31,1.45))-oc.location).to_track_quat('-Z','Y').to_euler()
cam.lens=45;sc.camera=oc
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active;a.overlay.show_overlays=False;a.region_3d.view_location=center;a.region_3d.view_distance=48;a.region_3d.view_rotation=oc.rotation_euler.to_quaternion();a.shading.color_type='TEXTURE'
bpy.ops.object.select_all(action='DESELECT')
for o in master.all_objects:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(dst/'Pad2.fbx'),use_selection=True,global_scale=3.5,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH'},use_triangles=True,mesh_smooth_type='OFF',use_mesh_modifiers=False,path_mode='RELATIVE',bake_anim=False)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(dst/'Pad2.blend'))
(dst/'Pad2.json').write_text(json.dumps(meta,indent=2))
print('PAD CHECK',len(meta),sum(o['triangles'] for o in meta.values()),max(o['triangles'] for o in meta.values()))
exec((path/'bake.py').read_text().split("args=sys.argv")[0])
gather('P0',dst/'Pad2.fbx')

