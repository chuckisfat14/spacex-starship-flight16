"""Topology, UV occupancy, component grouping and datum checks."""
from geom import *
def geometry_quality(o):
    m=o.data;m.calc_loop_triangles()
    count=len(m.loop_triangles)
    uv=m.uv_layers.active
    coords=np.empty(len(uv.data)*2,'f');uv.uv.foreach_get('vector',coords)
    tri=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('loops',tri)
    mat=coords.reshape((-1,2))[tri].reshape((-1,3,2)).astype(np.float64)
    ab=mat[:,1]-mat[:,0];ac=mat[:,2]-mat[:,0]
    uv_a=abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])
    triangle_a=np.empty(count,'f');m.loop_triangles.foreach_get('area',triangle_a)
    return {'triangles':count,'zero_uv':int((uv_a<1e-13).sum()),'zero_geo':int((triangle_a<1e-11).sum()),'lo_uv':float(coords.min()),'hi_uv':float(coords.max()),'min_area':float(triangle_a.min())}
def audit(objects):
    problems={};lo,hi=1.,0.;amina=100.;total=0
    for ob in objects:
        if ob.type!='MESH':continue
        r=geometry_quality(ob)
        if r['zero_uv'] or r['zero_geo'] or r['lo_uv']<-.00001 or r['hi_uv']>1.00001 or r['triangles']>20000 or r['triangles']!=ob['tris']:problems[ob.name]=r
        amina=min(amina,r['min_area']);total+=r['triangles']
        lo=min(lo,r['lo_uv']);hi=max(hi,r['hi_uv'])
    if problems:
        (W/'geometry_errors.json').write_text(json.dumps(problems,indent=2))
        raise AssertionError(str(len(problems))+' bad meshes '+str(list(problems.items())[:3]))
    return dict(triangles=total,uv_min=lo,uv_max=hi,zero_area_faces=0,zero_uv_faces=0,smallest_triangle=amina)
def metrics(level):
    op=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('role') in ('primary','detail') and o['lod']==level]
    primaries=[o for o in op if o['role']=='primary']
    assert len(primaries)==60
    src=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('role')=='primary' and o['lod']==0]
    for o in primaries:
        orig=bpy.data.objects[o['owner']]
        assert orig in src and (orig.matrix_world.translation-o.matrix_world.translation).length<.001
        if 'engine_index' in orig:
            assert o.get('engine_index')==orig['engine_index']
            assert len([q for q in o.children if q.get('role')=='datum'])==1
    xyz=[o.matrix_world@V(b) for o in op for b in o.bound_box]
    lo=[min(v[i] for v in xyz) for i in range(3)];hi=[max(v[i] for v in xyz) for i in range(3)]
    assert abs(hi[0]-FIN_OUT)<.001 and abs(lo[0]+FIN_OUT)<.001 and abs(lo[2])<.001 and abs(hi[2]-H)<.001
    stat=dict(meshes=len(op),detachable=len(primaries),by_subassembly={},
              largest_mesh=max(o['tris'] for o in op),min_m=lo,max_m=hi)
    for c in sorted(set(o.users_collection[0].name for o in op)):
        stat['by_subassembly'][c]=sum(o['tris'] for o in op if o.users_collection[0].name==c)
    stat.update(audit(op))
    return stat

