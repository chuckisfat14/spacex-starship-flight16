import bpy,bmesh,os,sys,json,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from spec import *
from io_scene_fbx import parse_fbx
pub=O/'Studio'
def child(element,key):return next(e for e in element.elems if e.id==key)
def fields(element):return {e.props[0].decode():e.props[4:] for e in child(element,b'Properties70').elems if e.id==b'P'}
def raw(target):
    root,version=parse_fbx.parse(str(target))
    system=fields(child(root,b'GlobalSettings'))
    assert system['UnitScaleFactor']==[100.] and system['UpAxis']==[1]
    items=child(root,b'Objects')
    meshes=[q for q in items.elems if q.id==b'Geometry']
    sizes=[]
    for q in meshes:
        faces=np.array(child(q,b'PolygonVertexIndex').props[0],dtype='i')
        assert len(faces)%3==0 and np.all(faces.reshape(-1,3)[:,2]<0)
        sizes.append(len(faces)//3)
    assert max(sizes)<=20000
    with target.open('rb') as file:assert b'\\Users\\' not in file.read()
    return (int(version),int(max(sizes)),int(sum(sizes)),len(sizes))
def validation(entry):
    name=entry['fbx']
    target=pub/name
    ver,max_tris,total,count=raw(target)
    assert total==entry['triangles'] and count==entry['count']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(target),use_anim=False)
    bpy.context.view_layer.update()
    items={o.name:o for o in bpy.context.scene.objects}
    png=[im for im in bpy.data.images if im.filepath and 'png' in im.filepath.lower()]
    assert all(Path(bpy.path.abspath(im.filepath)).is_file() for im in png)
    missing=[];worst=0.;zero=0;failures=[]
    n=0;nonclean=[]
    for i in entry['items']:
        ob=items.get(i['name'])
        if not ob:
            missing.append(i['name']);continue
        p=ob.matrix_world.translation
        delta=float(np.linalg.norm(np.asarray(p)-np.asarray(i['pivot_m'])*3.5));worst=max(delta,worst)
        if delta>.0005:failures.append([ob.name,delta])
        if i['kind']!='MESH':continue
        n+=1
        assert ob.type=='MESH'
        m=ob.data
        if 'Collision' not in name:
            assert len(m.materials)==1 and m.materials[0].name==i['material'],ob.name
        assert len(m.uv_layers)==1
        u=np.empty(2*len(m.loops),dtype='f');m.uv_layers.active.data.foreach_get('uv',u)
        assert u.min()>=-.00001 and u.max()<=1.00001 and np.isfinite(u).all()
        assert len(m.loop_triangles)==i['triangles'],(ob.name,len(m.loop_triangles),i['triangles'])
        v=np.empty(3*len(m.vertices),dtype='f');m.vertices.foreach_get('co',v)
        tris=np.empty(3*len(m.loop_triangles),dtype='i');m.loop_triangles.foreach_get('vertices',tris)
        a,b,c=v.reshape(-1,3)[tris.reshape(-1,3)].transpose(1,0,2)
        areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
        zero+=int((areas<1e-12).sum())
        if (areas<1e-12).any():nonclean.append([ob.name,int((areas<1e-12).sum())])
        # Each undirected edge is paired and its two directions cancel.
        ti=tris.reshape(-1,3).astype(np.int64)
        upper=ti.reshape(-1);lower=np.roll(ti,-1,axis=1).reshape(-1)
        assert np.array_equal(np.sort(upper*len(v)+lower),np.sort(lower*len(v)+upper)),ob.name
    print('RESULT',name,count,total,'worst',worst,'missing',missing[:4],'drift',failures[:3],'degenerate',zero,nonclean[:12],'maps',len(png),flush=True)
    assert n==count and not failures and not missing
    return dict(file=name,fbx=ver,up='Y',unit_scale=100,mesh_count=count,triangles=total,largest_mesh=max_tris,drift_studs=worst,zero_areas=zero,exceptions=nonclean,png_links=len(png),paired_edges=True)
r=json.loads((pub/'S43_Assembly.json').read_text())
test=[validation(q) for q in r['assets']]
(W/'checks'/'Exchange.json').write_text(json.dumps(test,indent=2))

