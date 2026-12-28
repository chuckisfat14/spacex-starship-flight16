"""Build a self-contained, keyed cinematic study using the Luau controller's launch pose and solved CFrames."""
import sys,json,math,bpy,os,time
from pathlib import Path
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent))
from tower_look import *
from mathutils import Quaternion
DEST=OUT/'Destruction'
PROJECT=DEST/'Tower2_Damage.blend'
R=np.array(((1.,0.,0.),(0.,0.,-1.),(0.,1.,0.)))
def xyz(p):return Vector(R@np.asarray(p,dtype='d')/3.5)
def active(s):
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
def folder(host,name,index=8):
    c=bpy.data.collections.new(name);host.children.link(c)
    c.color_tag='COLOR_%02d'%index
    return c
def allcurves(ob):
    return [f for l in ob.animation_data.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
def motion(ob,path):
    path=path.astype('d')
    frames=path[:,0].astype('f')
    loc=path[:,1:4]@R.T/3.5
    matrices=R@path[:,4:].reshape((-1,3,3)).transpose((0,2,1))@R.T
    quats=np.array([tuple(Matrix(m).to_quaternion()) for m in matrices],dtype='d')
    bad=np.einsum('ij,ij->i',quats[1:],quats[:-1])<0
    quats[1:]*=np.where(np.cumsum(bad)%2==0,1.,-1.)[:,None]
    ob.rotation_mode='QUATERNION'
    ob.location=loc[0];ob.rotation_quaternion=Quaternion(quats[0])
    ob.keyframe_insert(data_path='location',frame=frames[0])
    ob.keyframe_insert(data_path='rotation_quaternion',frame=frames[0])
    ob.animation_data.action.name='Flight   /   '+ob.name
    for fc in allcurves(ob):
        vals=loc if fc.data_path=='location' else quats
        keys=fc.keyframe_points
        keys.add(len(frames)-1)
        co=np.column_stack((frames,vals[:,fc.array_index])).astype('f')
        keys.foreach_set('co',co.ravel())
        for k in keys:k.interpolation='LINEAR'
        fc.update()
    return int(frames[0])
def reveal(o,frame):
    for i,h in ((frame-1,True),(frame,False)):
        o.hide_viewport=h;o.hide_render=h
        o.keyframe_insert(data_path='hide_viewport',frame=i)
        o.keyframe_insert(data_path='hide_render',frame=i)
    for fc in allcurves(o):
        if fc.data_path.startswith('hide'):
            for p in fc.keyframe_points:p.interpolation='CONSTANT'
def sceneconfig(s):
    s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS';s.unit_settings.scale_length=1
    s.frame_start=1;s.frame_end=265
    s.sync_mode='FRAME_DROP'
    s.render.fps=24
    engine(s,32)
    s.render.resolution_x=1300;s.render.resolution_y=1580
    s.render.filepath='//Renders/'+s.name[:2]+'_'
    s.view_settings.exposure=.18
def height(u,v):
    bottom=-45.668
    if abs(v)<36.22:
        if abs(u)<36.22:return 10.02
        if abs(v)<28.9:return bottom+max(0,4.24-.03*abs(u))
    if 157.5<u<385 and 80.5<v<129.5:return (u-157.5)/227.5*bottom
    d=max(abs(u)-157.5,v-143.5,-v-94.5)
    return bottom*max(0,min(1,d/42.))
def ground(coll):
    points=[];faces=[]
    us=sorted(set(list(np.arange(-204,205,4.0))+[-990,-199.5,-157.5,-141.33,-36.23,-36.21,36.21,36.23,141.33,157.5,199.5,385,990]))
    vs=sorted(set(list(np.arange(-144,196,4.0))+[-990,-136.5,-94.5,-36.23,-36.21,-28.91,-28.89,28.89,28.91,36.21,36.23,80.49,80.51,129.49,129.51,143.5,185.5,990]))
    for i,u in enumerate(us):
        for j,v in enumerate(vs):
            x=.83867057*u+.54463904*v
            z=117.25+.54463904*u-.83867057*v
            if i>0 and j>0:
                n=len(points)
                faces.append((n-1-len(vs),n-1,n,n-len(vs)))
            points.append((x/3.5,-z/3.5,height(u,v)/3.5-.002))
    me=bpy.data.meshes.new('Grade and ledges')
    me.from_pydata(points,[],faces)
    ob=bpy.data.objects.new('Terrain   /   support surface',me)
    coll.objects.link(ob)
    ob.hide_select=True
    ob['role']='Display surface sampled from the same height field as the rubble. Excluded from the kit.'
    mat=bpy.data.materials.new('Support surface   /   neutral')
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(.27,.294,.328,1.)
    shader.inputs['Roughness'].default_value=.79
    shader.inputs['Metallic'].default_value=.005
    mat.diffuse_color=(.25,.275,.305,1.)
    me.materials.append(mat)
def camera(host,name,target,az,el,span):
    o=bpy.data.objects.new(name,bpy.data.cameras.new(name))
    host.objects.link(o)
    o.data.type='ORTHO';o.data.ortho_scale=span
    o.data.clip_start=.1;o.data.clip_end=2500
    o.data.display_size=.28
    o.rotation_mode='QUATERNION'
    setview(o,target,az,el,span)
    return o
def setview(o,p,az,el,span):
    a=radians(az);e=radians(el)
    v=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    o.location=Vector(p)+v*max(122,span*1.82)
    o.rotation_quaternion=(-v).to_track_quat('-Z','Y')
    o.data.ortho_scale=span
def animatecam(o,keys):
    for frame,point,az,el,span in keys:
        setview(o,point,az,el,span)
        o.keyframe_insert(data_path='location',frame=frame)
        o.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        o.data.keyframe_insert(data_path='ortho_scale',frame=frame)
    for ob in (o,o.data):
        for fc in allcurves(ob):
            for p in fc.keyframe_points:
                p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
def inspect(s,host,prefix,mode,d,arr):
    case=int(mode)
    if case>=4:
        side=1 if case==4 else -1
        keys=[(1,(0,-5,73),side*7,12,172),
              (25,(0,-5,73),side*8,10,167),
              (49,(0,-5,71),side*9,10,165),
              (94,(-2,-5,60),side*15,13,149),
              (130,(-2,-6,42),side*5,19,125),
              (170,(-2,-4,16),side*-9,24,94),
              (207,(-2,-3,9),side*-22,26,91),
              (265,(-2,-3,8),side*-37,22,86)]
    else:
        name=mode+'|T2F_'+d['cell']
        points=arr[name]
        spot=xyz(d['position'])
        def at(f):
            return xyz(points[np.argmin(np.abs(points[:,0]-f)),1:4])
        keys=[(1,spot,28,11,27),(25,spot,23,10,24)]
        for f,az,el,span in ((38,21,10,27),(55,16,14,31),(75,9,20,34),(96,2,20,36),(118,-9,18,40),(141,-22,19,33),(160,-29,23,28)):
            keys.append((f,at(f),az,el,span))
        close=camera(host,prefix+'  /  Inspect opening',spot+Vector((0,1.5,0)),19,8,29)
        s.timeline_markers.new('Inspect the missing section',frame=167).camera=close
    cam=camera(host,prefix+'  /  Track',*keys[0][1:])
    animatecam(cam,keys)
    s.camera=cam
    s.timeline_markers.new('Approach',frame=1).camera=cam
    s.timeline_markers.new('First contact   /   '+d['cell'],frame=25)
    s.timeline_markers.new('First touchdown',frame=25+round(min(q['hit'] for q in d['rows'].values())*24))
    s.timeline_markers.new('At rest',frame=25+math.ceil(d['duration']*24))
def viewport(s):
    for a in bpy.context.screen.areas:
        if a.type!='VIEW_3D':continue
        sp=a.spaces.active
        sp.clip_start=.05;sp.clip_end=2500
        sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE'
        sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
        sp.shading.curvature_ridge_factor=1.08;sp.shading.curvature_valley_factor=.98
        sp.shading.show_object_outline=False
        sp.overlay.show_overlays=False
        sp.camera=s.camera
        sp.region_3d.view_rotation=s.camera.matrix_world.to_quaternion()
        sp.region_3d.view_location=Vector((0,-5,71))
        sp.region_3d.view_distance=145.
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=1.5
def setup():
    bpy.ops.wm.open_mainfile(filepath=str(W/'library.blend'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action='DESELECT')
    s=scene();s.name='05   Sections'
    sceneconfig(s)
    s.frame_end=1
    s.world=bpy.data.worlds.new('Daylight')
    world();lamps()
    platform=folder(s.collection,'Grade   /   display only')
    ground(platform)
    skies=bpy.data.collections[STUDIO]
    stock={o['piece']:o for o in s.objects if o.type=='MESH' and o.get('lod',-1)==0}
    ref=json.loads((W.parents[1]/'studio'/'DF.json').read_text(encoding='utf8'))
    sizes={r['zone']:np.array(r['size']) for r in ref}
    tray=bpy.data.scenes.new('06   Fragment kit')
    sceneconfig(tray);tray.world=s.world;tray.frame_end=1
    tray.collection.children.link(skies)
    tray.render.resolution_x=1600;tray.render.resolution_y=1120
    for level in (0,1):
        library=bpy.data.collections['Library L'+str(level)]
        kit=next(c for c in library.children if c.name.startswith('Fragment kit'))
        tray.collection.children.link(kit)
        library.children.unlink(kit)
        if level:
            library.hide_viewport=library.hide_render=True
            kit.hide_viewport=kit.hide_render=True
    tray.camera=camera(tray.collection,'06  /  Fragments',(0,0,0),4,68,19.6)
    tray.collection.children.link(platform)
    for ob in tray.objects:
        if ob.type=='MESH' and ob.get('piece','').startswith('Shard'):
            ob.location.z=-min(x.co.z for x in ob.data.vertices)+.001
    s.camera=camera(s.collection,'05  /  Sections',(0,-5,73),7,12,168)
    archive=np.load(W/'motion.npz')
    records=json.loads((W/'motion.json').read_text())
    activeScenes=[]
    for mode,title in [('4','01   Ship strike'),('5','02   Booster strike'),('2','03   Ship scrape'),('3','04   Booster scrape')]:
        print('STUDY',title,flush=True)
        d=records[mode]
        s2=bpy.data.scenes.new(title)
        activeScenes.append(s2)
        active(s2)
        sceneconfig(s2)
        prefix=title[:2]
        s2.world=s.world
        s2.collection.children.link(skies)
        s2.collection.children.link(platform)
        s2.frame_end=d['last']
        s2['case']=title;s2['stage']='S43' if mode in ('2','4') else 'B23'
        s2['cell']=d['cell'];s2['region']=d['region'];s2['speed_mps']=d['speedMps']
        s2['impact_frame']=d['impactFrame'];s2['releases']=d['released'];s2['fragments']=d['chips']
        s2['purpose']='Fictional impact. Keyed preview sampled from the Luau effect in this package.'
        main=folder(s2.collection,prefix+'   /   Tower 2',5)
        flying=folder(s2.collection,prefix+'   /   Small debris',3)
        studio=folder(s2.collection,prefix+'   /   Cameras and datums',2)
        cols={}
        for id,source in stock.items():
            if id.startswith('Shard'):continue
            family=source['assembly']
            if family not in cols:cols[family]=folder(main,prefix+'   /   '+family,4)
            ob=source.copy();ob.name=prefix+'   /   '+id
            cols[family].objects.link(ob)
            n='T2F_'+id
            if n in d['rows']:
                r=d['rows'][n]
                ob['release_s']=r['release'];ob['touchdown_s']=r['hit']
                motion(ob,archive[mode+'|'+n])
        for n,r in d['rows'].items():
            if not n.startswith('Shard'):continue
            id=r['id']
            ob=stock[id].copy();ob.name=prefix+'   /   '+n
            flying.objects.link(ob)
            scale=np.array(r['extents'])/sizes[id]
            assert np.ptp(scale)<.0001
            ob.scale=(scale.mean(),)*3
            first=motion(ob,archive[mode+'|'+n])
            reveal(ob,first)
        for n,r in d['rims'].items():
            id=r['id']
            ob=stock[id].copy();ob.name=prefix+'   /   '+n
            flying.objects.link(ob)
            scale=np.array(r['extents'])/sizes[id]
            ob.scale=scale[[0,2,1]]
            first=motion(ob,archive[mode+'|'+n])
            reveal(ob,first)
        for title2,kind in [('Contact','SPHERE'),('Stage datum','ARROWS')]:
            point=bpy.data.objects.new(prefix+'   /   '+title2,None)
            studio.objects.link(point)
            point.empty_display_type=kind
            point.empty_display_size=.58 if kind=='SPHERE' else 4.5
            if title2=='Contact':
                point.location=xyz(d['position']);point['surface']=d['member']
            else:
                motion(point,archive[mode+'|Stage datum'])
                point['use']='Optional vehicle alignment using the incoming stage origin. Ends at contact for the high-speed cases.'
        inspect(s2,studio,prefix,mode,d,archive)
        s2.frame_set(1)
        print('SCENE',title,len(s2.objects),'objects',s2.frame_end,'frames',flush=True)
    active(activeScenes[0])
    s=scene()
    s.frame_set(1)
    viewport(s)
    for i in bpy.data.images:
        if i.name.startswith(ATLAS):
            assert Path(bpy.path.abspath(i.filepath)).is_file()
            if not i.packed_file:i.pack()
            i.filepath_raw='//../Textures/'+i.name
    notes=bpy.data.texts.new('Read me')
    notes.write('''TOWER 2   /   COLLISION STUDIES
Press Space to play. Each scene starts one second before contact.
01   Ship strike      Mast 22, right guide. Full collapse.
02   Booster strike   Left arm, catch rail. Full collapse.
03   Ship scrape      Mast 08, front guide. Local loss.
04   Booster scrape   Mast 09, front guide. Local loss.
05   Sections         Static launch-pose stock. L1 collection is hidden.
06   Fragment kit     Twenty loose pieces. L1 collection is hidden.

Frame 25 marks first contact. Use the timeline markers to find the first
ground collision and settled rubble. The camera cuts back to the damaged
structure at the end of each scrape. Activate overlays to inspect the
stage datum and contact empties. The vehicle, fire and sound are separate
effects in the Roblox place. This file isolates the tower response.

All moving meshes carry keyed positions and quaternions sampled from
the cinematic Luau solver at 24 fps. No Python, drivers or simulation
cache is needed to play them. The floor is a display-only support model.
The four tower maps are packed. Blender metres, Z up, pad toward -Y.
These fictional design studies do not predict real structural behaviour.
''')
    assert len(activeScenes)==4
    bpy.ops.wm.save_as_mainfile(filepath=str(PROJECT),compress=True,relative_remap=False)
    print('SAVED',PROJECT,PROJECT.stat().st_size,flush=True)
if __name__=='__main__':setup()
