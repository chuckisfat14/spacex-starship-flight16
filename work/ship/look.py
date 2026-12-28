from forge import *
def setup(samples=14,preview=True):
    s=scene
    s.render.engine='CYCLES'
    cp=bpy.context.preferences.addons['cycles'].preferences
    try:
        cp.compute_device_type='OPTIX';cp.refresh_devices()
        for dev in cp.devices:dev.use=dev.type=='OPTIX'
        s.cycles.device='GPU' if any(dev.use for dev in cp.devices) else 'CPU'
    except Exception:s.cycles.device='CPU'
    s.cycles.samples=samples;s.cycles.max_bounces=5;s.cycles.glossy_bounces=3;s.cycles.diffuse_bounces=2
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035 if preview else .014
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
    s.render.resolution_percentage=100;s.render.film_transparent=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.fps=30
    s.view_settings.exposure=-.36
    s.render.use_persistent_data=True
def world(dark=False):
    w=D.worlds.new('S43 | Hangar light')
    w.use_nodes=True;scene.world=w
    # Energy in linear light. Tall diffusion cards form legible reflections on stainless skin.
    n=1536;h=n//2
    x=np.arange(n,dtype='f')[None,:]/n
    y=np.arange(h,dtype='f')[:,None]/h
    def rect(x0,y0,dx,dy,e):
        a=np.abs((x-x0+.5)%1-.5)-dx/2;b=np.abs(y-y0)-dy/2
        return np.clip(.5-a/e,0,1)*np.clip(.5-b/e,0,1)
    arr=np.zeros((h,n,4),dtype='f')
    arr[:,:,:3]=np.array([.24,.27,.33],dtype='f')+np.clip((y-.485)/.22,0,1)[:,:,None]*np.array([.36,.47,.62],dtype='f')
    arr[:,:,:3]+=np.exp(-((y-.475)/.034)**2)[:,:,None]*np.array([.26,.20,.16],dtype='f')
    for p,col in [
        ((.02,.48,.126,.72,.02),(-.18,-.22,-.29)),
        ((.18,.53,.125,.82,.04),(2.6,2.25,1.95)),
        ((.29,.45,.072,.84,.012),(-.2,-.21,-.28)),
        ((.348,.58,.014,.74,.005),(3.6,3.6,4.1)),
        ((.404,.60,.082,.7,.018),(-.18,-.2,-.25)),
        ((.52,.45,.08,.65,.028),(.61,.74,.9)),
        ((.61,.48,.024,.59,.004),(-.2,-.22,-.28)),
        ((.73,.54,.125,.58,.027),(1.9,2.,2.1)),
        ((.834,.52,.014,.65,.004),(4.6,4.6,5.45)),
        ((.89,.52,.047,.68,.01),(-.205,-.24,-.30)),
        ((.937,.55,.017,.71,.004),(.45,.4,.29)),
        ((.33,.805,.39,.14,.03),(1.85,1.92,2.25))]:
        arr[:,:,:3]+=rect(*p)[:,:,None]*np.array(col,dtype='f')
    arr[:,:,3]=1
    im=D.images.new('Ship | neutral reflection stage',width=n,height=h,float_buffer=True)
    im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.maximum(arr,.002).reshape(-1));im.update()
    im.file_format='OPEN_EXR';im.pack()
    nodes=w.node_tree.nodes;nodes.clear();ln=w.node_tree.links.new
    def node(id,x,y):
        no=nodes.new('ShaderNode'+id);no.location=(x,y);return no
    env=node('TexEnvironment',-660,260);env.image=im
    bg=node('Background',-310,300);bg.inputs[1].default_value=.70
    ln(env.outputs[0],bg.inputs[0])
    lp=node('LightPath',-180,620);mi=node('MixShader',110,220)
    bk=node('Background',-300,40);bk.inputs['Color'].default_value=(.009,.014,.022,1) if dark else (.99,1.06,1.18,1)
    out=node('OutputWorld',380,220)
    ln(lp.outputs['Is Camera Ray'],mi.inputs[0]);ln(bg.outputs[0],mi.inputs[1]);ln(bk.outputs[0],mi.inputs[2]);ln(mi.outputs[0],out.inputs[0])
def aim(ob,eye,target):
    ob.location=eye
    ob.rotation_euler=(Vec(target)-Vec(eye)).to_track_quat('-Z','Y').to_euler()
def camera(name,a,elev,target,ortho=60,dist=110,lens=None):
    c=D.cameras.new(name);ob=D.objects.new(name,c);group('S43_Studio').objects.link(ob)
    c.type='PERSP' if lens else 'ORTHO';c.clip_start=.025;c.clip_end=1600
    if lens:c.lens=lens
    else:c.ortho_scale=ortho
    c.passepartout_alpha=1.
    direction=cos(radians(elev))*az(radians(a))+sin(radians(elev))*Z
    aim(ob,Vec(target)+direction*dist,target)
    scene.camera=ob
    return ob
def light(name,pos,trg,siz,height,power,col):
    l=D.lights.new(name,'AREA')
    l.shape='RECTANGLE';l.size=siz;l.size_y=height;l.energy=power;l.color=col
    ob=D.objects.new(name,l);group('S43_Studio').objects.link(ob)
    aim(ob,pos,trg)
    return ob
def lights():
    light('Relief | aft softbox',(1,0,-4.2),(0,0,3.0),4.2,4.2,290,(.88,.925,1.0))
    light('Key | broad',(-18,-15,46),(0,0,29),11,40,11000,(1,.925,.83))
    light('Edge | polar',(10,10,40),(0,0,28),5,35,9300,(.67,.83,1))
    light('Base | bounce',(-6,-3,-14),(0,0,2),9,12,2100,(1,.96,.91))
    light('Rim | stripe',(20,-4,23),(0,0,23),2,46,4600,(.86,.91,1))
def render(path,x=640,y=1280):
    scene.render.resolution_x=x;scene.render.resolution_y=y
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

