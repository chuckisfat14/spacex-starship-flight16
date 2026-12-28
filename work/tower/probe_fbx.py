import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geom import *
bpy.ops.wm.open_mainfile(filepath=str(TRACK/'10.blend'))
bpy.data.collections[GROUPS['lod2']].hide_viewport=False
scene().frame_set(1)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
targets=[o for o in scene().objects if o.get('level')=='LOD2']
for o in targets:
    m=o.matrix_world.copy()
    o.parent=None
    me=o.data
    me.transform(m)
    v=np.asarray([v.co[:] for v in me.vertices])
    c=V((v.min(0)+v.max(0))*.5)
    me.transform(Matrix.Translation(-c))
    o.matrix_world=Matrix.Translation(c)
    o.select_set(True)
    if o.name.endswith('ArmL'):print('ArmL',c,v.max(0)-v.min(0))
bpy.context.view_layer.update()
for b in (True,False):
    f=HERE/f'probe_{int(b)}.fbx'
    bpy.ops.export_scene.fbx(filepath=str(f),check_existing=False,use_selection=True,global_scale=SCALE,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',bake_space_transform=b,object_types={'MESH'},
        bake_anim=False,use_custom_props=True,use_triangles=True,path_mode='RELATIVE')
    from io_scene_fbx import parse_fbx
    root,fmt=parse_fbx.parse(str(f))
    obj=next(c for c in root.elems if c.id==b'Objects')
    settings=next(c for c in root.elems if c.id==b'GlobalSettings')
    prop=next(c for c in settings.elems if c.id==b'Properties70')
    print('FORMAT',fmt,'UNITS',[c.props for c in prop.elems if b'UnitScale' in c.props[0] or b'Axis' in c.props[0]])
    for child in obj.elems:
        if child.id in (b'Model',b'Geometry') and b'ArmL' in child.props[1]:
            print(child.id,child.props[1])
            for p in child.elems:
                if p.id==b'Properties70':print([c.props for c in p.elems if c.props[0].startswith(b'Lcl ')])
                if p.id==b'Vertices':
                    a=np.asarray(p.props[0]).reshape(-1,3)
                    print(a.min(0),a.max(0))
        if child.id==b'Video':print([c.props for c in child.elems if b'Filename' in c.id or b'FileName' in c.id])
for b in (True,False):
    f=HERE/f'probe_{int(b)}.fbx'
    for native in [True,False]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if native:bpy.ops.wm.fbx_import(filepath=str(f))
        else:bpy.ops.import_scene.fbx(filepath=str(f))
        o=get('MZ2_L2_ArmL')
        print('ROUND',b,native,o.matrix_world,o.dimensions)
        lo=np.array([1e9]*3);hi=-lo
        for o in scene().objects:
            if o.type!='MESH':continue
            a=np.asarray([vec(o.matrix_world@v.co) for v in o.data.vertices])
            lo=np.minimum(lo,a.min(0));hi=np.maximum(hi,a.max(0))
        print('EXTENTS',lo,hi)
