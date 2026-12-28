from geom import *
def lit_world():
    sc=bpy.context.scene
    world=bpy.data.worlds.new('B23 | Inspection hangar')
    sc.world=world
    nt=world.node_tree;nt.nodes.clear()
    def node(kind,x,y):
        ob=nt.nodes.new('ShaderNode'+kind);ob.location=(x,y);return ob
    def wire(a,b):nt.links.new(a,b)
    # Procedural equirectangular light rig. The reflection horizon is defined in linear scene light.
    w=1536;h=768
    u,v=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
    e=(v-.5)*np.pi;theta=u*2*np.pi
    x=np.cos(e)*np.cos(theta);y=np.cos(e)*np.sin(theta)
    A=np.zeros((h,w,4),dtype='f');A[:,:,3]=1.
    sky=np.clip((e+.08)*3,0.,1.)**.8
    rim=np.exp(-((e-.10)/.18)**2)
    dim=1-.6*np.exp(-((e+.02)/.05)**2)
    for k,d in enumerate([.22,.205,.19]):
        A[...,k]=(d+sky*[.43,.54,.63][k]+rim*[.32,.32,.30][k])*dim
    def gauss(a,ww):return np.exp(-(a/ww)**4)
    def diffusion(deg,hw,lat,hh,intensity,col):
        c=np.radians(deg)
        wall=gauss(np.remainder(theta-c+np.pi,2*np.pi)-np.pi,np.radians(hw))*gauss(e-np.radians(lat),np.radians(hh))
        if intensity<0:A[...,:3]*=1+wall[...,None]*intensity
        else:A[...,:3]+=wall[...,None]*np.array(col)*intensity
    for deg,hw,iv,c in [(-164,13,2.1,(.97,.98,1.)),(-122,9,-.85,(1,1,1)),(-89,5,3.4,(.72,.86,1.)),(-46,22,-.68,(1,1,1)),(-16,5,1.9,(1.,.89,.78)),(17,14,.60,(.80,.91,1.)),(76,20,-.87,(1,1,1)),(103,9,2.3,(.76,.90,1.)),(127,11,-.51,(1,1,1)),(148,13,.6,(.9,.93,1.))]:
        diffusion(deg,hw,1,35,iv,c)
    im=bpy.data.images.new('B23_Studio_HDR',width=w,height=h,float_buffer=True)
    im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(A.ravel());im.update();im.pack()
    env=node('TexEnvironment',-620,250);env.image=im
    bg=node('Background',-255,240);bg.inputs[1].default_value=.83;wire(env.outputs[0],bg.inputs[0])
    tc=node('TexCoord',-870,-106)
    vec=node('VectorMath',-652,-77);vec.operation='DISTANCE';vec.inputs[1].default_value=(.48,.55,0.);wire(tc.outputs['Window'],vec.inputs[0])
    ramp=node('ValToRGB',-432,-81)
    ramp.color_ramp.elements[0].position=.07;ramp.color_ramp.elements[0].color=(.042,.067,.10,1)
    ramp.color_ramp.elements[1].position=.76;ramp.color_ramp.elements[1].color=(.005,.011,.021,1)
    wire(vec.outputs['Value'],ramp.inputs[0]);cb=node('Background',-125,-111)
    wire(ramp.outputs[0],cb.inputs[0])
    lp=node('LightPath',-185,494)
    mix=node('MixShader',155,160);wire(lp.outputs['Is Camera Ray'],mix.inputs[0]);wire(bg.outputs[0],mix.inputs[1]);wire(cb.outputs[0],mix.inputs[2])
    out=node('OutputWorld',430,165);wire(mix.outputs[0],out.inputs[0])
    return sc
def light(c,kind,pos,target,size,energy,color):
    l=bpy.data.lights.new('B23_'+kind,'AREA');l.energy=energy;l.shape='DISK';l.size=size;l.color=color
    ob=bpy.data.objects.new(l.name,l);c.objects.link(ob);ob.location=pos;ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler();return ob
def equip():
    sc=lit_world();rig=bpy.data.collections.new('B23_Studio');sc.collection.children.link(rig)
    camera=bpy.data.cameras.new('B23_View')
    camera.clip_end=2000
    c=bpy.data.objects.new('B23_View',camera);rig.objects.link(c);sc.camera=c
    light(rig,'Softbox_A',(-21,-33,62),(0,0,34),22,19600,(1,.93,.81))
    light(rig,'Softbox_B',(22,9,37),(0,0,36),16,8250,(.73,.84,1))
    light(rig,'Softbox_C',(8,-13,-12),(0,0,1.4),14,4700,(.93,.91,.85))
    light(rig,'Softbox_D',(-9,13,86),(0,0,66),15,5300,(.78,.89,1))
    sc.render.engine='CYCLES'
    sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
    sc.cycles.use_denoising=True
    sc.world.cycles.sampling_method='MANUAL';sc.world.cycles.sample_map_resolution=1024
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100;sc.render.film_transparent=False
    return sc
def gpu(sc):
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
        prefs.refresh_devices();found=False
        for d in prefs.devices:
            d.use=(d.type=='OPTIX')
            if d.use:found=True
        sc.cycles.device='GPU' if found else 'CPU'
    except Exception as exc:print('Fallback CPU',exc,flush=True)
def view(sc,azimuth=31,elev=8,target=(0,0,36.15),span=80,w=700,h=1400,distance=152,lens=0):
    c=sc.camera;d=rad(azimuth)*cos(radians(elev))+Z*sin(radians(elev))
    c.location=V(target)+d*distance
    c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=w;sc.render.resolution_y=h
    c.data.type='ORTHO' if lens==0 else 'PERSP'
    if lens==0:c.data.ortho_scale=span
    else:c.data.lens=lens
    return c
def render(sc,filepath,samples=10):
    gpu(sc)
    sc.cycles.samples=samples;sc.render.filepath=str(filepath)
    bpy.ops.render.render(write_still=True)

