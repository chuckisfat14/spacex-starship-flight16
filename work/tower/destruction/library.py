"""Regenerate the exact oriented native and portable cells as editable welded Blender meshes."""
from pathlib import Path
import sys,math,json,time
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from pieces import *
D=W
from mathutils import Matrix,Vector
from io_scene_fbx import parse_fbx
DEST=OUT/'Destruction'
FOLDER=DEST/'FBX'
FOLDER.mkdir(parents=True,exist_ok=True)
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def studs(p):
    return [round(p[0]*3.5,6),round(p[2]*3.5,6),round(-p[1]*3.5,6)]
def xyz(p):
    return (p[0]/3.5,-p[2]/3.5,p[1]/3.5)
def cname(level,chip):
    return 'Tower2_'+('Fragments' if chip else 'Sections')+'_L'+str(level)
def report(name,specs):
    f=FOLDER/(name+'.fbx')
    root,version=parse_fbx.parse(str(f))
    cfg=next(x for x in root.elems if x.id==b'GlobalSettings')
    values={q.props[0].decode():q.props[-1] for q in next(e for e in cfg.elems if e.id==b'Properties70').elems}
    assert values['UpAxis']==1 and values['UpAxisSign']==1 and values['UnitScaleFactor']==100.,values
    obs=next(x for x in root.elems if x.id==b'Objects')
    nodes={e.props[0]:e for e in obs.elems if e.id==b'Model'}
    geo={e.props[0]:e for e in obs.elems if e.id==b'Geometry'}
    materials=[x for x in obs.elems if x.id==b'Material']
    assert len(nodes)==len(geo)==len(specs) and len(materials)==1
    links=next(x for x in root.elems if x.id==b'Connections')
    parent={x.props[1]:x.props[2] for x in links.elems if x.props[0]==b'OO' and x.props[1] in geo}
    maps=[]
    for v in [x for x in obs.elems if x.id==b'Video']:
        rel=next(e.props[0] for e in v.elems if e.id==b'RelativeFilename').decode()
        assert (f.parent/rel).resolve().is_file(),rel
        maps.append(Path(rel).name)
    assert len(maps)==4,maps
    err=0
    for k,mesh in geo.items():
        node=nodes[parent[k]]
        label=node.props[1].split(b'\x00')[0].decode()
        spec=specs[label]
        v=np.asarray(next(e.props[0] for e in mesh.elems if e.id==b'Vertices')).reshape((-1,3))
        ind=np.asarray(next(e.props[0] for e in mesh.elems if e.id==b'PolygonVertexIndex')).reshape((-1,3))
        assert len(ind)==spec['triangles'] and (ind[:,2]<0).all() and (ind[:,:2]>=0).all()
        ind[:,2]=-1-ind[:,2]
        p=v[ind]
        assert np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).min()>1.e-10
        uvBlocks=[q for q in mesh.elems if q.id==b'LayerElementUV']
        assert len(uvBlocks)==1
        uv=np.asarray(next(e.props[0] for e in uvBlocks[0].elems if e.id==b'UV')).reshape(-1,2)
        assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
        props={e.props[0].decode():e.props[4:] for e in next(e for e in node.elems if e.id==b'Properties70').elems}
        dims=v.max(0)-v.min(0)
        for actual,expected in [(dims,spec['sizeStuds']),(props.get('Lcl Translation',[0.,0.,0.]),spec['positionStuds']),(props.get('Lcl Scaling',[1,1,1]),[1,1,1])]:
            off=np.max(np.abs(np.array(actual)-np.array(expected)))
            assert off<.004,(label,actual,expected)
            err=max(err,float(off))
        rot=np.array(props.get('Lcl Rotation',[0.,0.,0.]))
        expect=yaw(spec['yawDegrees'])
        actual=np.asarray(__import__('mathutils').Euler(tuple(np.deg2rad(rot)), 'XYZ').to_matrix())
        assert np.abs(actual-expect).max()<.0001,(label,rot,spec['yawDegrees'])
    return dict(meshes=len(geo),materials=len(materials),maps=maps,maximumDimensionsErrorStuds=err,
        triangles=sum(q['triangles'] for q in specs.values()),peakMeshTriangles=max(q['triangles'] for q in specs.values()))
def export(name,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.context.view_layer.update()
    assert len(bpy.context.selected_objects)==len(objects)
    f=FOLDER/(name+'.fbx')
    outcome=bpy.ops.export_scene.fbx(filepath=str(f),check_existing=False,use_selection=True,global_scale=3.5,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',bake_space_transform=True,
        object_types={'MESH'},use_mesh_modifiers=False,use_triangles=True,
        use_custom_props=True,use_tspace=True,path_mode='RELATIVE',bake_anim=False,add_leaf_bones=False)
    assert 'FINISHED' in outcome and f.is_file()
def hierarchy(tag):
    if tag.startswith('Mast'):return 'Bays   /   '+tag[4:6]
    if tag.startswith(('Base','Foot')):return 'Base and footing'
    if tag.startswith(('Service','QMount','Coupler')):return 'Quick disconnect'
    if tag.startswith(('Arm','Drive','Pad','Journal')):return 'Left arm' if 'L' in tag else 'Right arm'
    if tag.startswith(('Guide','Block','Cable')):return 'Carriage and suspension'
    if tag.startswith(('Roof','Hoist')):return 'Crown'
    if tag.startswith('Shard'):return 'Fragment kit'
    return 'Galleries'
def make(level,key,root,mat):
    cells.clear()
    src.clear()
    populate(level);scatter(level)
    stock={r['zone']:r for r in read(P/(key+'.json'))}
    groups={}
    exported={False:[],True:[]}
    maps={False:{},True:{}}
    for id,batches in sorted(cells.items()):
        assert len(batches)==1
        b=batches[0]
        r=stock[id]
        n=r['name']
        chip=id.startswith('Shard')
        angle=r['yaw']
        pts=np.asarray(b.v,dtype='d')
        local=pts@np.asarray(Matrix.Rotation(math.radians(angle),3,'Z'))
        origin=.5*(local.max(0)+local.min(0))
        me=bpy.data.meshes.new(('L1_' if level else 'L0_')+n)
        me.from_pydata((local-origin).tolist(),[],b.f)
        uv=me.uv_layers.new(name='UVMap')
        uv.uv.foreach_set('vector',np.asarray(b.uv,dtype='f').ravel())
        me.polygons.foreach_set('use_smooth',np.asarray(b.smo,dtype='bool'))
        me.update()
        assert not me.validate(verbose=False)
        bm=bmesh.new();bm.from_mesh(me)
        assert not any(not e.is_manifold or not e.is_contiguous for e in bm.edges)
        assert bm.calc_volume(signed=True)>0
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(me);bm.free()
        me.materials.append(mat);me.update()
        assert len(me.polygons)==r['tri']<=20000
        family=hierarchy(id)
        if family not in groups:
            col=bpy.data.collections.new(family+'   /   L'+str(level))
            col.color_tag='COLOR_%02d'%(1+(len(groups)%7))
            root.children.link(col)
            groups[family]=col
        ob=bpy.data.objects.new(n,me)
        groups[family].objects.link(ob)
        ob['piece']=id;ob['lod']=level;ob['assembly']=family
        ob['source_elements']=r['members']
        if chip:
            i=int(id[-2:])
            ob.location=((i%5-2)*3.6,(1.5-i//5)*2.4,0)
        else:ob.location=xyz(r['ctr'])
        ob.rotation_euler.z=math.radians(angle)
        assert ob.name==n
        exported[chip].append(ob)
        maps[chip][n]=dict(id=id,assembly=family,positionStuds=studs(ob.location),
            sizeStuds=[round(x,6) for x in r['size']],yawDegrees=angle,
            triangles=r['tri'],elements=r['members'],movable=(id!='Foot'))
    for chip in (False,True):
        title=cname(level,chip)
        print('FBX',title,len(exported[chip]),flush=True)
        export(title,exported[chip])
        counts=report(title,maps[chip])
        audit[title]=counts
        manifest['files'][title+'.fbx']=maps[chip]
        print(counts,flush=True)
    for chip,items in exported.items():
        for ob in items:ob.name=('L0  /  ' if level==0 else 'L1  /  ')+ob.name
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=scene();s.name='Stock'
    s.unit_settings.system='METRIC'
    mat=material(True)
    for level,key in enumerate(('DF','EF')):
        root=bpy.data.collections.new('Library L'+str(level))
        s.collection.children.link(root)
        make(level,key,root,mat)
    manifest['contacts']=[dict(section=q[0],surface=q[1],centerStuds=[round(x,5) for x in q[2]],halfSizeStuds=[round(x,5) for x in q[3]],u=[round(x,6) for x in q[4]],v=[round(x,6) for x in q[5]]) for q in read(D/'proxies.json')]
    (DEST/'Sections.json').write_text(json.dumps(manifest,indent=1),encoding='utf8')
    (D/'lib_audit.json').write_text(json.dumps(audit,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'library.blend'),compress=True,relative_remap=False)
    print('DONE',len(s.objects),flush=True)
audit={}
manifest={'asset':'Tower 2 launch pose. Starbase Pad 2. Cinematic debris kit.',
    'scale':'3.5 Roblox studs per metre. Blender (x,y,z) metres become (3.5x,3.5z,-3.5y) studs.',
    'basis':'Roblox +Y up. +Z toward vehicle. Yaw rotates local geometry about world +Y at the mesh centre.',
    'pose':dict(height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4),
    'files':{}}
if __name__=='__main__':main()
