"""Export Studio numeric stud FBX, uniform names across levels and audit expected pivots."""
from geom import *
def portable_fbx(**kwargs):
    # Store only package-relative texture links, so moving a project or changing
    # users cannot send an importer to an old copy of a texture on this machine.
    from io_scene_fbx import export_fbx_bin
    original=export_fbx_bin._gen_vid_path
    from io_scene_fbx import encode_bin
    write_text=encode_bin.FBXElem.add_string_unicode
    def name_only(self,value):
        if value==bpy.data.filepath:
            value='Booster23_Fragments.blend' if 'Fragment' in kwargs['filepath'] else 'Booster23.blend'
        elif value=='/foobar.fbx':value=Path(kwargs['filepath']).name
        return write_text(self,value)
    def both_relative(image,data):
        r=original(image,data)[1]
        return r,r
    try:
        export_fbx_bin._gen_vid_path=both_relative
        encode_bin.FBXElem.add_string_unicode=name_only
        return bpy.ops.export_scene.fbx(**kwargs)
    finally:
        export_fbx_bin._gen_vid_path=original
        encode_bin.FBXElem.add_string_unicode=write_text
def to_stud(v):return [v[0]*K,v[2]*K,-v[1]*K]
def visual_scene(level):
    c=bpy.data.collections['B23_SuperHeavy' if not level else 'B23_LOD'+str(level)]
    return [o for o in c.all_objects if o.type in ['MESH','EMPTY']]
def strip_level(n):return n[3:] if n.startswith(('L1_','L2_')) else n
def export(path,obs,clear_proxy=False):
    hidden=[c for c in bpy.data.collections if c.hide_viewport]
    for c in hidden:c.hide_viewport=False
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    changed=[]
    # A proxy FBX can be imported independently, without copying any visual meshes.
    if clear_proxy:
        for o in obs:
            if o.parent:
                mat=o.matrix_world.copy();changed.append((o,o.parent,o.location.copy()))
                o.parent=None;o.matrix_world=mat
        bpy.context.view_layer.update()
    for o in obs:o.hide_set(False);o.select_set(True)
    assert len(bpy.context.selected_objects)==len(obs),(len(bpy.context.selected_objects),len(obs))
    temp=[]
    for ob in obs:
        old=ob.name;new=strip_level(old)
        if new!=old:
            alt=bpy.data.objects.get(new)
            if alt:alt.name='hold_'+new
            ob.name=new
            temp.append((ob,old,alt,new))
    report={}
    for o in obs:
        n=o.name;v=o.matrix_world.translation
        record=dict(pivot_m=list(v),pivot_stud=to_stud(v),type=o.type,role=o.get('role',''),parent=o.parent.name if o.parent else None,owner=o.get('owner',''))
        if o.type=='MESH':
            b=[o.matrix_world@V(p) for p in o.bound_box]
            record.update(tris=int(o['tris']),material=o.data.materials[0].name,source=o['source'],
                bounds_m=[[min(p[i] for p in b) for i in range(3)],[max(p[i] for p in b) for i in range(3)]])
        report[n]=record
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    result=portable_fbx(filepath=str(path),use_selection=True,object_types={'MESH','EMPTY'},axis_forward='-Z',axis_up='Y',
        global_scale=3.5,apply_scale_options='FBX_SCALE_UNITS',apply_unit_scale=True,use_space_transform=True,bake_space_transform=False,bake_anim=False,
        use_mesh_modifiers=False,use_custom_props=False,use_triangles=True,mesh_smooth_type='OFF',add_leaf_bones=False,path_mode='RELATIVE',embed_textures=False)
    assert 'FINISHED' in result and path.is_file()
    for ob,old,alt,new in temp:
        ob.name=old
        if alt:alt.name=new
    for o,parent,location in changed:o.parent=parent;o.location=location
    for c in hidden:c.hide_viewport=True
    bpy.context.view_layer.update()
    (W/(path.stem+'_expected.json')).write_text(json.dumps(report,indent=2))
    return report

