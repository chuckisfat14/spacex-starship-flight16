"""Integrated edit assembly with full-resolution independent launch hardware and terrain."""
from pathlib import Path
import bpy,sys,math,json,os,numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion
from math import pi,sin,cos,radians
base=Path(__file__).resolve().parent
out=base.parents[1]/'outputs'
sys.path.insert(0,str(base.parent/'starbase'))
from backdrop import load_terrain
D=bpy.data
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
final='final' in args
path=out/'LaunchSite' if final else base/'plate'
path.mkdir(exist_ok=True)
sceneFile=path/'Flight16.blend'
bpy.context.preferences.filepaths.save_version=0
def obj(key):return D.objects[key]
def group(s,n):
    c=D.collections.new(n);s.collection.children.link(c);return c
def put(c,n,data=None):
    o=D.objects.new(n,data);c.objects.link(o);return o
def append(s,path,name):
    with D.libraries.load(str(path),link=False) as (src,dst):
        assert name in src.collections,(name,src.collections[:10])
        dst.collections=[name]
    c=dst.collections[0]
    s.collection.children.link(c)
    return c
def ease(x,a,b):
    x=max(0,min(1,(x-a)/(b-a)))
    return x*x*(3-2*x)
def animate(s,coll):
    s.frame_start=1;s.frame_end=331;s.render.fps=30
    for n in [o for o in coll.all_objects if o.animation_data and o.animation_data.action]:n.animation_data_clear()
    obj('MZ_Carriage').location.z=114.55
    for side,sign in [('L',-1.),('R',1.)]:
        obj('MZ_Pivot_'+side).rotation_euler.z=radians(34*sign)
        obj('MZ_Stabilizer_'+side).location.x=-sign*.23
        obj('MZ_Sled_'+side).location.y=-16.4
        obj('MZ_Pusher_'+side).location.y=-27.17
    a=obj('MZ_SQD');nose=obj('MZ_SQD_Tip')
    stand=[obj('P2_Release_%02i'%i) for i in range(20)]
    links=[obj('P2_Bqd_'+side) for side in ['L','R']]
    initial={o:o.location.copy() for o in stand+links}
    for o in stand+links:
        assert o.rotation_euler.to_matrix().is_identity and not o.parent, o.name
        o.rotation_mode='QUATERNION'
    for start,part in [(3.7,'B23_Booster'),(76.,'S43_Ship')]:
        o=obj(part)
        o.location=(0,-33.5,start)
        for f in [1]+list(range(91,332)):
            t=max(0,(f-91)/30)
            o.location.z=start+2.3*t*t+.035*t**3
            o.keyframe_insert('location',index=2,frame=f)
    for f in [1]+list(range(67,138))+[331]:
        t=(f-91)/30.
        a.rotation_euler.z=radians(-103*ease(t,0,1.47))
        a.keyframe_insert('rotation_euler',index=2,frame=f)
        nose.location.y=-31.6+4*ease(t,-.56,-.02)
        nose.keyframe_insert('location',index=1,frame=f)
        if 109<f<331:continue
        q=math.pi/10
        v=ease(t,-.19,.48)
        for i,o in enumerate(stand):
            o.location=initial[o]+V((sin(i*q),-cos(i*q),-.81))*.32*min(4*v,1.)
            o.rotation_quaternion=Quaternion(V((cos(i*q),sin(i*q),0)),radians(99)*max(0,(v-.25)/.75))
            o.keyframe_insert('location',frame=f)
            o.keyframe_insert('rotation_quaternion',frame=f)
        for i,o in enumerate(links):
            o.location=initial[o]+V((.4 if i else -.4,2.15,0))*ease(t,-.75,-.04)
            o.keyframe_insert('location',frame=f)
    for n in D.objects:
        if not n.animation_data or not n.animation_data.action:continue
        ac=n.animation_data.action;ac.name='Release · '+n.name
        for l in ac.layers:
            for strip in l.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
    for f,n in [(1,'STACK'),(68,'BOOSTER QD'),(74,'SHIP QD'),(85,'CLAMPS'),(91,'LIFTOFF'),(135,'PARKED'),(249,'CLEAR')]:s.timeline_markers.new(n,frame=f)
    s.frame_set(1)
def light(s,c):
    sky=np.load(base/'daylight.npy')
    image=D.images.new('Boca Chica · sky',width=sky.shape[1],height=sky.shape[0],float_buffer=True)
    image.colorspace_settings.name='Non-Color';image.pixels.foreach_set(sky.ravel())
    image.update();image.file_format='OPEN_EXR';image.pack()
    s.world=D.worlds.new('Gulf daylight')
    s.world.use_nodes=True
    nt=s.world.node_tree;nt.nodes.clear()
    env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=image;env.location=(-555,0)
    b=nt.nodes.new('ShaderNodeBackground');b.inputs['Strength'].default_value=.737;b.location=(-190,0)
    ob=nt.nodes.new('ShaderNodeOutputWorld');ob.location=(120,0)
    nt.links.new(env.outputs[0],b.inputs[0]);nt.links.new(b.outputs[0],ob.inputs[0])
    sun=D.lights.new('Sun · late winter','SUN');sun.energy=5.64;sun.angle=.017
    sun.color=(1,.908,.788)
    o=put(c,sun.name,sun)
    o.location=(-150,-168,205)
    o.rotation_euler=V((.65,.635,-.52)).to_track_quat('-Z','Y').to_euler()
def atmosphere(site,coast):
    # The setting and city have a distance fade, leaving all flight materials unchanged.
    affected={slot.material for c in (site,coast) for o in c.all_objects for slot in o.material_slots if slot.material}
    for mat in affected:
        nt=mat.node_tree
        shader=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        surface=shader.inputs[0].links[0].from_socket
        shader.location=(1250,120)
        def node(kind,x,y):
            n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
        dist=node('LightPath',60,670)
        stretch=node('MapRange',330,670);stretch.clamp=True
        stretch.inputs['From Min'].default_value=103
        stretch.inputs['From Max'].default_value=3240
        stretch.inputs['To Max'].default_value=.75
        nt.links.new(dist.outputs['Ray Length'],stretch.inputs['Value'])
        fog=node('Emission',623,-277);fog.inputs[0].default_value=(.704,.967,1.349,1)
        amount=node('Math',637,507);amount.operation='MULTIPLY'
        nt.links.new(stretch.outputs[0],amount.inputs[0]);nt.links.new(dist.outputs[0],amount.inputs[1])
        mi=node('MixShader',925,133)
        mi.label='Coastal haze'
        nt.links.new(amount.outputs[0],mi.inputs[0]);nt.links.new(surface,mi.inputs[1]);nt.links.new(fog.outputs[0],mi.inputs[2])
        # Fade distant landscape boundaries into the world without affecting shadows and secondary rays.
        m=node('MapRange',705,823);m.clamp=True;m.interpolation_type='SMOOTHERSTEP'
        m.inputs['From Min'].default_value=1200;m.inputs['From Max'].default_value=3070
        vis=node('Math',969,690);vis.operation='MULTIPLY'
        nt.links.new(dist.outputs['Ray Length'],m.inputs['Value'])
        nt.links.new(m.outputs['Result'],vis.inputs[0]);nt.links.new(dist.outputs[0],vis.inputs[1])
        sky=node('BsdfTransparent',937,-88)
        fade=node('MixShader',1240,126)
        nt.links.new(vis.outputs[0],fade.inputs[0]);nt.links.new(mi.outputs[0],fade.inputs[1]);nt.links.new(sky.outputs[0],fade.inputs[2])
        shader.location=(1510,126);nt.links.new(fade.outputs[0],shader.inputs[0])
def settings(s):
    s.render.engine='CYCLES'
    cp=bpy.context.preferences.addons['cycles'].preferences
    try:
        cp.compute_device_type='OPTIX';cp.refresh_devices()
        for dev in cp.devices:dev.use=dev.type=='OPTIX'
        s.cycles.device='GPU' if any(dev.use for dev in cp.devices) else 'CPU'
    except Exception:s.cycles.device='CPU'
    s.cycles.samples=48 if final else 8;s.cycles.max_bounces=5
    s.cycles.transparent_max_bounces=32
    s.cycles.glossy_bounces=3;s.cycles.diffuse_bounces=2
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.017 if final else .055
    s.render.resolution_percentage=100 if final else 41
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.56
    s.render.use_persistent_data=True
    s.render.resolution_x=2560;s.render.resolution_y=1600
    s.render.filepath='//review_'
shots=[
    ('01 · Launch site',(-181.,-171.,90.),(-4,-13,68.),29.42,(2560,1600),1),
    ('02 · Coast',(-168.,-113.,173.),(0,-15,63.),43.,(1800,2400),1),
    ('03 · Catch hardware',(-52.,-71.,127.),(0,-24,114.5),44.,(2560,1600),1),
    ('04 · Mount',(-24.,-52.,6.),(0,-33.5,3.7),35.,(2560,1600),1),
    ('05 · Service',(-29.,-22.,88.),(-4,-20.4,80.),30.,(2560,1600),1),
    ('06 · Looking up',(19.,-55.,7.),(-2,-24.,59.),22.,(1800,2400),1),
    ('07 · Clearance',(146.,-72.,164.),(0,-21,135.),24.,(1680,2520),276),
    ('08 · Operations',(-433.,-213.,303.),(104,-48,74.),45.,(2560,1600),1),
    ('09 · Launch tower',(220.,49.,50.),(0,-15.,67.),44.,(1800,2400),1),
    ('10 · Apron',(-78.,-149.,1.95),(-3,-21.,49.),27.,(1840,2320),1),
    ('11 · Windward',(16.,-101.,114.),(0,-32,114.),42.,(2400,2000),1),
    ('12 · Service face',(-112.,56.,112.),(0,-27,97.),72.,(2240,2520),1)]
def views(s,c):
    for name,eye,at,lens,wh,frame in shots:
        cam=D.cameras.new(name)
        cam.lens=lens;cam.clip_start=.15;cam.clip_end=24000.
        cam.display_size=1.9;cam.sensor_fit='AUTO'
        oc=put(c,name,cam);oc.location=eye
        oc.rotation_euler=(V(at)-V(eye)).to_track_quat('-Z','Y').to_euler()
        oc['reference_frame']=frame;oc['output_dimensions']=list(wh)
        if name[:2]=='01':s.camera=oc
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active
                a.overlay.show_overlays=False
                a.shading.type='SOLID';a.shading.color_type='TEXTURE'
                a.shading.light='STUDIO';a.shading.show_cavity=True;a.shading.cavity_type='WORLD'
                a.shading.show_specular_highlight=True
                a.clip_start=.16;a.clip_end=24000
                a.region_3d.view_location=(0,-16,65)
                a.region_3d.view_distance=175
                a.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
                a.region_3d.view_perspective='CAMERA'
                a.region_3d.view_camera_zoom=8
def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.name='Pad 2 · Starbase, Texas'
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    ship=append(s,out/'Ship43/Ship43.blend','S43_Flight')
    booster=append(s,out/'Booster23/Booster23.blend','B23_SuperHeavy')
    stand=append(s,out/'Pad2/Pad2.blend','Pad2_Mount')
    mast=append(s,out/'Mechazilla/Mechazilla_Tower2.blend','MZ2_Starbase')
    site=append(s,base.parent/'starbase/stages/S09_L0.blend','SB0_Starbase')
    coast=group(s,'Coast · Terrain')
    load_terrain(coast)
    atmosphere(site,coast)
    edit=group(s,'Cameras and lighting')
    animate(s,mast);light(s,edit);settings(s);views(s,edit)
    report={}
    for c in (ship,booster,stand,mast,site,coast):
        objects=[o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
        total=sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in objects)
        report[c.name]=dict(meshes=len(objects),triangles=total)
    print('GEOMETRY',report,flush=True)
    guide=D.texts.new('00 · START HERE')
    guide.write("""STARBASE     /     ORBITAL LAUNCH PAD 2
Flight 16   •   Booster 23 + Ship 43   •   Winter 2026
Metres, Z up. The tower root defines the world origin.
Frame 1 shows the mated vehicle with catch arms open.
Frame 68 begins service disconnection. Liftoff starts on frame 91.
Play through 331 for a dry mechanical release study at 30 fps.
For VFX, sound, staging, tower impacts and free exploration, see Roblox/Flight16.rbxlx.
View the named cameras from the outliner. Camera 01 is the default framing.
The individual projects contain regional inspections, LODs and collision proxies.
Hide SB0_Starbase and Coast together for a hardware-only viewport.
See the source registers in the adjacent folders. Dimensions are reconstruction estimates.
City layout © OpenStreetMap contributors (ODbL) • https://www.openstreetmap.org/copyright
Land cover © ESA WorldCover project 2021. Contains modified Copernicus Sentinel data (2021)
processed by the ESA WorldCover consortium (CC BY 4.0). Hydrography adapted from US Census TIGER/Line.
""")
    bpy.context.view_layer.update()
    for o in s.objects:o.select_set(False)
    bpy.context.view_layer.objects.active=obj('S43_Ship')
    s.frame_set(1)
    bpy.ops.file.pack_all()
    bad=[im.name for im in D.images if im.source=='FILE' and not im.packed_file and im.users>0]
    print('NOT PACKED',bad,flush=True);assert not bad
    bpy.ops.wm.save_as_mainfile(filepath=str(sceneFile),compress=True)
    return s
if 'reopen' in args:
    bpy.ops.wm.open_mainfile(filepath=str(sceneFile))
    s=bpy.context.scene;settings(s)
else:s=assemble()
if 'check' not in args:
    for name,eye,at,lens,wh,frame in shots:
        if not (name[:2] in args or 'all' in args):continue
        print('RENDER',name,frame,flush=True)
        s.render.resolution_x,s.render.resolution_y=wh
        s.frame_set(frame);s.camera=obj(name)
        s.render.filepath=str(path/('View_'+name[:2]+'.png'))
        bpy.ops.render.render(write_still=True)

