from look import *
import csv,re
PUB=O/'Studio'
REVIEW=O/'Review'
def layout(frag=False):
    # Texture mode uses active albedo even on installations without material preview.
    for m in D.materials:
        if m.use_nodes:
            for node in m.node_tree.nodes:
                if node.type=='TEX_IMAGE' and node.image and 'BaseColor' in node.image.name:m.node_tree.nodes.active=node
    for s in D.screens:
        for a in s.areas:
            if a.type!='VIEW_3D':continue
            sp=a.spaces.active
            sp.overlay.show_overlays=False
            sp.clip_start=.008;sp.clip_end=2000
            sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
            sp.shading.light='STUDIO'
            sp.shading.show_object_outline=False
            sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.shading.curvature_ridge_factor=.36
            r=sp.region_3d
            r.view_distance=13.6 if frag else 49.3
            r.view_location=(0,0,3.99 if frag else 26.)
            r.view_rotation=Vec((.13,.96,-.1) if frag else (-.63,-1.,.07)).to_track_quat('-Z','Y')
            r.view_perspective='ORTHO'
    if D.collections.get('S43_Studio'):D.collections['S43_Studio'].hide_select=True
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=get('S43_Breakup' if frag else 'S43_Ship')
def setup_cams(frag=False):
    setup(32,False)
    world();lights()
    scene.render.use_persistent_data=False
    if not frag:
        camera('02 | Ceramic',.1,-3,(0,0,26),56.4)
        camera('03 | Nose tiles',2,-3,(0,0,44.5),16.3)
        camera('04 | Raptor bay',0,-34.3,(0,0,1.08),11.3)
        camera('05 | Shoulder',146,-13,(.6,1.4,37.2),14.2)
        camera('06 | Seal and text',138,-5,(3.3,2.7,34.95),7.16)
        camera('07 | Aft',182,-4,(0,1.78,6.43),17.62)
        camera('08 | Three-quarter',46,-4,(0,0,26.03),56.2)
        camera('01 | Ship 43',199,-7,(0,0,26.03),56.4)
        scene.render.resolution_x=1616;scene.render.resolution_y=2560
    else:
        camera('01 | Gallery',0,0,(0,0,4.0),21.8)
        scene.render.resolution_x=2412;scene.render.resolution_y=1280
    layout(frag)
def unpacked():
    # Purge stale datablocks to keep the two packages independent.
    bpy.ops.outliner.orphans_purge(do_recursive=True)
def remove_group(name):
    ct=D.collections.get(name)
    if not ct:return
    kill=list(ct.all_objects)
    for q in kill:D.objects.remove(q,do_unlink=True)
    def destroy(c):
        for d in list(c.children):destroy(d)
        D.collections.remove(c)
    destroy(ct)
    refresh()
def publish_native(frag):
    for key in (['S43_Flight','S43_Distance','S43_Proxies'] if frag else ['S43_Fragments']):remove_group(key)
    if frag:
        ct=D.collections['S43_Fragments'];ct.hide_render=False;ct.hide_viewport=False
        scene.name='S43 | Breakup library'
    else:
        ct=D.collections['S43_Proxies'];ct.hide_render=True
        for o in ct.objects:o.hide_set(False)
        ct.hide_viewport=True
    refresh()
    setup_cams(frag)
    text=D.texts.new('START HERE')
    text.write(('SHIP 43     /     FRAGMENT LIBRARY\n\nAll 36 gallery pieces have centered origins and their own proxies. The three FX collections separate large, medium and small pieces. Move or duplicate the visible mesh to bring its paired proxy along. The preview camera frames the entire gallery.\n' if frag else
        'SHIP 43     /     FLIGHT 16\n\nS43_Ship is the origin at the center of the aft sill. Select any of the 50 primary meshes to carry the associated details and proxy. The four flap meshes rotate about their own shaft in Axis Angle mode. External fairings remain on the hull. Each engine includes an exit marker.\n\nToggle S43_Flight off before enabling exactly one LOD collection in the viewport and for renders. The alternate meshes have the same component keys and pivots. Collision geometry is wireframe and hidden by default. Use the numbered cameras for close inspection. The separate breakup project is the source for fragments.\n')+
        '\nAll dimensions are in metres, Z up. Roblox scale is 3.5 studs per metre. Please see the reference guide and pivot tables alongside this file for measurement limits and sources.\n')
    scene['design_scope']='Visual reconstruction for a game from published dimensions and images. Not a surveyed vehicle.'
    unpacked()
    for image in D.images:
        if image.name.endswith('.png') and image.source=='FILE' and image.users:
            if not image.packed_file:image.pack()
            image.filepath='//Textures/'+image.name
    name='Ship43_Fragments' if frag else 'Ship43'
    bpy.ops.wm.save_as_mainfile(filepath=str(O/(name+'.blend')),compress=True,relative_remap=False)
def portable(**kwargs):
    from io_scene_fbx import export_fbx_bin as lib,encode_bin
    path_method=lib._gen_vid_path
    string_method=encode_bin.FBXElem.add_string_unicode
    def normalized(im,scene_data):
        val=path_method(im,scene_data)[1]
        return val,val
    def clean(self,st):
        if st==D.filepath:st='Ship43_Fragments.blend' if 'Frag' in kwargs['filepath'] else 'Ship43.blend'
        if st=='/foobar.fbx':st=Path(kwargs['filepath']).name
        return string_method(self,st)
    try:
        lib._gen_vid_path=normalized
        encode_bin.FBXElem.add_string_unicode=clean
        return bpy.ops.export_scene.fbx(**kwargs)
    finally:
        lib._gen_vid_path=path_method
        encode_bin.FBXElem.add_string_unicode=string_method
def strip(name):return re.sub('^L[12]_','',name)
def stud(v):return [round(3.5*float(f),6) for f in (v[0],v[2],-v[1])]
def xyz(v):return [round(float(q),6) for q in v]
def record(o):
    p=o.matrix_world.translation
    info=dict(name=strip(o.name),source_name=o.name,parent=strip(o.parent.name) if o.parent else None,kind=o.type,role=o.get('role','root'),assembly=o.users_collection[0].name,component=o.get('component',strip(o.name)),pivot_m=xyz(p),pivot_studs=stud(p))
    if o.type=='MESH':
        corners=np.array([o.matrix_world@Vec(c) for c in o.bound_box])
        mn,mx=corners.min(0),corners.max(0)
        center=(mn+mx)/2
        info.update(center_m=xyz(center),center_studs=stud(center),size_m=xyz(mx-mn),triangles=o['triangles'],material=o.data.materials[0].name,reference=o.get('references',''))
        for key in ('collision','hinge_axis','hinge_start_m','hinge_end_m','fold_sign','breakout','gimbal','vacuum','exit_radius_m','tile_islands','tier','variant'):
            if key in o:
                v=o[key]
                info[key]=list(v) if hasattr(v,'to_list') else v
    return info
def export_file(coll,name,output):
    for ct in D.collections:ct.hide_viewport=False
    bpy.context.view_layer.update()
    obs=[o for o in D.collections[coll].all_objects if o.type in ('MESH','EMPTY')]
    items=[record(o) for o in obs]
    changes=[];mask=[];detach=[]
    bpy.ops.object.select_all(action='DESELECT')
    if 'Collision' in name:
        for o in obs:
            mat=o.matrix_world.copy()
            detach.append((o,o.parent,o.location.copy()))
            o.parent=None;o.matrix_world=mat
        refresh()
    for o in obs:
        n=strip(o.name)
        if n!=o.name:
            alt=D.objects.get(n)
            if alt:mask.append((alt,n));alt.name='TMP_'+n
            changes.append((o,o.name));o.name=n
        o.hide_set(False);o.select_set(True)
    refresh()
    assert set(bpy.context.selected_objects)==set(obs)
    filepath=output/(name+'.fbx')
    ok=portable(filepath=str(filepath),use_selection=True,global_scale=3.5,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_space_transform=True,bake_space_transform=False,object_types={'MESH','EMPTY'},axis_forward='-Z',axis_up='Y',use_mesh_modifiers=False,use_custom_props=False,use_triangles=True,mesh_smooth_type='OFF',add_leaf_bones=False,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
    assert 'FINISHED' in ok and filepath.exists()
    for o,n in changes+mask:o.name=n
    for o,parent,local in detach:o.parent=parent;o.location=local
    refresh()
    return dict(source=coll,fbx=filepath.name,items=items,count=sum(i['kind']=='MESH' for i in items),triangles=sum(i.get('triangles',0) for i in items))
FILES=[('S43_Flight','S43_LOD0'),('LOD1_Ship','S43_LOD1'),('LOD2_Ship','S43_LOD2'),('S43_Proxies','S43_Collision'),('S43_Fragments','S43_Fragments'),('FX_Proxies','S43_FragmentCollision')]
def fbx_publish():
    # Export intact and loose geometry in independent files.
    files=[]
    for coll,name in FILES:
        if coll=='S43_Fragments':
            # Only the 36 pieces in the gallery, without their wireframe proxies.
            parent=D.collections[coll];pr=D.collections['FX_Proxies']
            parent.children.unlink(pr);scene.collection.children.link(pr);refresh()
        doc=export_file(coll,name,PUB)
        files.append(doc)
        print(name,doc['count'],doc['triangles'],flush=True)
    info=json.loads((W/'interfaces.json').read_text())
    info.update(assets=files,source_note='Each file is independent. For visual LODs, use the same component IDs and pivots. Convert from Blender axes by (x,z,-y) times 3.5.')
    (PUB/'S43_Assembly.json').write_text(json.dumps(info,indent=2))
    (PUB/'S43_Fragments.json').write_bytes((W/'fx.json').read_bytes())
    with (PUB/'S43_Pivots.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(['Name','Assembly','Role','Separation','Pivot X (m)','Y (m)','Z (m)','Roblox X','Roblox Y','Roblox Z','Collision reference','Visual total triangles','Reference'])
        for fig in files[:1]+files[4:5]:
            for i in fig['items']:
                if i['role'] not in ('primary','fragment'):continue
                tot=sum(a['triangles'] for a in fig['items'] if a['kind']=='MESH' and a['component']==i['name'])
                writer.writerow([i['name'],i['assembly'],i['role'],i.get('breakout',i.get('tier','')),*i['pivot_m'],*i['pivot_studs'],i['collision'],tot,i.get('reference','')])

