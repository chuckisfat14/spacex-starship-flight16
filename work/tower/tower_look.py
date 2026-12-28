from geom import *
STUDIO='MZ2_Studio'
def studiopart(name,data):
    c=bpy.data.collections.get(STUDIO)
    if not c:
        c=bpy.data.collections.new(STUDIO);scene().collection.children.link(c)
    ob=bpy.data.objects.new(name,data);c.objects.link(ob)
    return ob
def cam(name,eye,target,width=0,lens=80):
    ob=studiopart('View  ·  '+name,bpy.data.cameras.new('MZ2 '+name))
    ob.location=V(eye)
    ob.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
    ob.data.lens=lens
    if width:
        ob.data.type='ORTHO';ob.data.ortho_scale=width
    ob.data.clip_start=.10;ob.data.clip_end=6500;ob.data.display_size=.43
    return ob
def engine(s,quality=32):
    s.render.engine='CYCLES'
    s.cycles.samples=quality
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.024
    s.cycles.max_bounces=5
    s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
    s.cycles.sample_clamp_indirect=6
    s.cycles.use_light_tree=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    s.render.resolution_percentage=100
    s.render.resolution_x=1560;s.render.resolution_y=2620
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except:pass
    s.view_settings.exposure=.42
    s.render.film_transparent=False
    s.render.use_compositing=False
    s.render.use_sequencer=False
def gpu():
    s=scene();pref=bpy.context.preferences.addons['cycles'].preferences
    for kind in ['OPTIX','CUDA','HIP','METAL']:
        try:
            pref.compute_device_type=kind
            pref.refresh_devices()
            used=False
            for dev in pref.devices:
                dev.use=(dev.type==kind)
                if dev.use:used=True;print('CYCLES DEVICE',dev.name)
            if used:s.cycles.device='GPU';return
        except Exception as e:print('GPU',str(e)[:92])
    s.cycles.device='CPU'
def world():
    s=scene()
    w=s.world;w.use_nodes=True
    nt=w.node_tree;nt.nodes.clear()
    def add(t,x,y):
        a=nt.nodes.new('ShaderNode'+t);a.location=(x,y);return a
    c=add('TexCoord',-950,220)
    sep=add('SeparateXYZ',-718,220)
    nt.links.new(c.outputs['Normal'],sep.inputs[0])
    stretch=add('Math',-508,220);stretch.operation='MULTIPLY_ADD'
    stretch.inputs[1].default_value=-.81;stretch.inputs[2].default_value=.55
    nt.links.new(sep.outputs[2],stretch.inputs[0])
    col=add('ValToRGB',-302,220);cr=col.color_ramp
    cr.interpolation='EASE'
    cr.elements[0].color=(.136,.153,.188,1.)
    cr.elements[1].color=(.125,.348,.627,1.)
    for pos,v in [
      (.31,(.35,.416,.505,1)),(.46,(.599,.733,.944,1)),(.515,(.829,.862,.925,1)),
      (.587,(.698,.806,1.,1)),(.674,(.419,.65,.939,1)),(.80,(.251,.471,.744,1))]:
        e=cr.elements.new(pos);e.color=v
    nt.links.new(stretch.outputs[0],col.inputs[0])
    env=add('Background',35,220);nt.links.new(col.outputs[0],env.inputs[0]);env.inputs[1].default_value=.835
    ext=add('Background',34,-20);nt.links.new(col.outputs[0],ext.inputs[0]);ext.inputs[1].default_value=.83
    path=add('LightPath',63,520);mix=add('MixShader',345,220)
    nt.links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(env.outputs[0],mix.inputs[1]);nt.links.new(ext.outputs[0],mix.inputs[2])
    out=add('OutputWorld',565,178);nt.links.new(mix.outputs[0],out.inputs[0])
def lamps():
    for name,pos,target,col,power,size in [
        ('Daylight',(-114,-142,215),(0,0,74),(1,.941,.847),3.72,1.9),
        ('Steel edge',(86,31,160),(0,-18,116),(.634,.774,1),108000,68),
        ('Arm fill',(42,-62,136),(0,-23,124),(.796,.906,1),27120,39),
        ('Overhead',(-21,28,210),(0,0,97),(1,.965,.907),142000,98)]:
        sun=name=='Daylight'
        l=bpy.data.lights.new('MZ2  '+name,'SUN' if sun else 'AREA')
        l.color=col;l.energy=power
        if sun:l.angle=radians(size)
        else:l.shape='DISK';l.size=size
        o=studiopart('Light  ·  '+name,l)
        o.location=pos
        o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
        o.hide_set(True)
def setup_scene():
    s=scene()
    engine(s)
    world();lamps()
    s.camera=cam('Whole tower',(-149,-197,132),(-2,-9,73),163)
    detail=cam('Arm assembly',(-57,-83,155),(0,-17,124),64)
    head=cam('Suspension',(-17,-38,146),(-1,-11,132),33)
    side=cam('Service arm',(-52,-78,94),(-5,-16,78),53)
    for o in [s.camera,detail,head,side]:o.hide_set(True)
    quat=s.camera.matrix_world.to_quaternion()
    bpy.context.view_layer.update()
    for area in [a for sc in bpy.data.screens for a in sc.areas if a.type=='VIEW_3D']:
        sp=area.spaces.active
        if sp.type!='VIEW_3D':continue
        sp.clip_start=.075;sp.clip_end=3500.
        sp.overlay.show_overlays=False
        sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE'
        sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.shading.show_object_outline=False
        sp.shading.curvature_ridge_factor=1.08;sp.shading.curvature_valley_factor=1.26
        sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.173,.224,.288)
        sp.region_3d.view_rotation=s.camera.matrix_world.to_quaternion()
        sp.region_3d.view_location=V((-3,-9,74))
        sp.region_3d.view_distance=156
        sp.region_3d.view_perspective='ORTHO'
    bpy.ops.object.select_all(action='DESELECT')
    get('MZ_Carriage').select_set(True)
    bpy.context.view_layer.objects.active=get('MZ_Carriage')
