"""Raw binary FBX object-space audit and independent Blender FBX reimports."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from raw_check import child,props
from io_scene_fbx import parse_fbx
from geom import *
from fbx_ops import to_stud
from topology import check_solids
from metrics import audit
from mathutils import Euler
def raw(path,expected):
    root,version=parse_fbx.parse(str(path));st=props(child(root,b'GlobalSettings'))
    assert st['UnitScaleFactor']==[100.] and st['UpAxis']==[1]
    obj=child(root,b'Objects');cx=child(root,b'Connections')
    models={q.props[0]:q for q in obj.elems if q.id==b'Model'}
    meshes={q.props[0]:q for q in obj.elems if q.id==b'Geometry'}
    ids={q.props[1].split(b'\x00')[0].decode():k for k,q in models.items()}
    uid={k:n for n,k in ids.items()}
    assert set(ids)==set(expected),(set(ids)-set(expected),set(expected)-set(ids))
    links={q.props[1]:q.props[2] for q in cx.elems if q.props[0]==b'OO' and q.props[1] in models}
    parts={q.props[2]:q.props[1] for q in cx.elems if q.props[0]==b'OO' and q.props[1] in meshes}
    wm={0:Matrix.Identity(4)}
    def pose(k):
        if k in wm:return wm[k]
        p=props(models[k])
        loc=p.get('Lcl Translation',[0.,0.,0.])
        rot=Euler(tuple(radians(x) for x in p.get('Lcl Rotation',[0.,0.,0.])))
        scale=p.get('Lcl Scaling',[1.,1.,1.])
        wm[k]=pose(links[k])@Matrix.LocRotScale(V(loc),rot,V(scale))
        return wm[k]
    maxerr=0.;peak=0.;tot=0;highest=0
    for n,x in expected.items():
        k=ids[n]
        assert uid.get(links[k])==x['parent'],(n,uid.get(links[k]),x['parent'])
        world=pose(k)
        maxerr=max(maxerr,(world.translation-V(x['pivot_stud'])).length)
        if x['type']=='MESH':
            geo=meshes[parts[k]]
            vertices=np.array(child(geo,b'Vertices').props[0],dtype=np.float64).reshape(-1,3)
            indices=np.array(child(geo,b'PolygonVertexIndex').props[0])
            triangles=int((indices<0).sum());assert triangles==x['tris'] and len(indices)==3*triangles,(n,triangles,x['tris'])
            tot+=triangles;highest=max(highest,triangles)
            assert np.isfinite(vertices).all()
            mat=np.asarray(world)
            coords=vertices@mat[:3,:3].T+mat[:3,3]
            b=np.array([to_stud(v) for v in x['bounds_m']])
            peak=max(peak,float(np.max(abs(coords.max(axis=0)-b.max(axis=0)))),float(np.max(abs(coords.min(axis=0)-b.min(axis=0)))))
    assert maxerr<.001 and peak<.001,(maxerr,peak)
    for e in obj.elems:
        if e.id!=b'Texture':continue
        local=child(e,b'RelativeFilename').props[0].decode()
        assert not Path(local).is_absolute() and (path.parent/local).is_file(),local
    assert b'\\Users\\' not in path.read_bytes()
    return {'version':version,'unit_factor':st['UnitScaleFactor'][0],'axis_up':'Y','nodes':len(models),'meshes':len(meshes),'max_pivot_error_studs':maxerr,'max_bounds_error_studs':peak,'triangles':tot,'largest_mesh':highest}
def reimport(path,expected):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(path),use_anim=False)
    bpy.context.view_layer.update()
    objs=bpy.context.scene.objects
    assert set(expected)=={o.name for o in objs}
    maxerr=0;peak=0
    for n,x in expected.items():
        o=objs[n]
        assert (o.parent.name if o.parent else None)==x['parent'],n
        maxerr=max(maxerr,(o.matrix_world.translation-V(x['pivot_m'])*K).length)
        if o.type=='MESH':
            assert len(o.data.materials)==1 and o.data.materials[0].name==x['material'],n
            assert len(o.data.uv_layers)==1,n
            assert len(o.data.polygons)==x['tris'],(n,len(o.data.polygons),x['tris'])
            o['tris']=x['tris']
            pts=[o.matrix_world@V(b) for b in o.bound_box]
            for d,f in enumerate([min,max]):
                b=V(f(p[i] for p in pts) for i in range(3))
                peak=max(peak,(b-V(x['bounds_m'][d])*K).length)
    assert maxerr<.001 and peak<.001,(maxerr,peak)
    nmap=0
    for im in bpy.data.images:
        if im.source!='FILE':continue
        assert Path(im.filepath).is_file() and min(im.size)>0,im.filepath
        nmap+=1
    if 'Collision' not in path.name:assert nmap==12,(nmap,path)
    a=audit(objs);top=check_solids(objs)
    return {'nodes':len(objs),'materials':len(bpy.data.materials),'png_maps':nmap,
        'max_pivot_error_studs':maxerr,'max_bounds_error_studs':peak,'triangles':a['triangles'],
        'zero_uv_triangles':a['zero_uv_faces'],'zero_area_triangles':a['zero_area_faces'],
        'uv_bounds':[a['uv_min'],a['uv_max']],'solids':top['closed_solids'],'edge_errors':top['bad_edges'],'nonpositive_volumes':top['nonpositive_volumes']}
report={}
for file in sorted(FB.glob('B23_*.fbx')):
    exp=json.loads((W/(file.stem+'_expected.json')).read_text())
    item=report[file.name]=dict(raw=raw(file,exp),roundtrip=reimport(file,exp))
    print('Checked',file.name,item['raw'],flush=True)
    assert item['raw']['triangles']==item['roundtrip']['triangles']
(W/'fbx_checks.json').write_text(json.dumps(report,indent=2))
print('All FBX checks passed',len(report),flush=True)

