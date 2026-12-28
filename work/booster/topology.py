"""Audit closed shells per disconnected solid, independent of Blender bmesh validation."""
from geom import *
def topology(mesh):
    m=mesh;m.calc_loop_triangles()
    count=len(m.vertices);ntri=len(m.loop_triangles)
    pts=np.empty(3*count,np.float32);m.vertices.foreach_get('co',pts)
    arr=np.empty(ntri*3,np.int32);m.loop_triangles.foreach_get('vertices',arr)
    pts=pts.reshape(-1,3).astype(np.float64);arr=arr.reshape(-1,3)
    # Opposed triangle-edge pairs must cover all edges exactly twice.
    a=arr.ravel();b=np.roll(arr,-1,axis=1).ravel()
    code=np.minimum(a,b).astype(np.int64)*count+np.maximum(a,b)
    index=np.argsort(code)
    pairs=index.reshape(-1,2)
    failures=((code[pairs[:,0]]!=code[pairs[:,1]]) | (a[pairs[:,0]]!=b[pairs[:,1]]))
    overfull=(code[pairs[1:,0]]==code[pairs[:-1,0]])
    # Parallel connected-component relaxation, one vertex group per closed solid.
    labels=np.arange(count,dtype=np.int32)
    for _ in range(100):
        old=labels.copy();ls=np.minimum(old[a],old[b])
        np.minimum.at(labels,a,ls);np.minimum.at(labels,b,ls)
        labels=labels[labels]
        if np.array_equal(labels,old):break
    assert np.array_equal(labels[a],labels[b])
    islands,node_labels=np.unique(labels,return_inverse=True)
    face_labels=node_labels[arr[:,0]]
    # Signed volume uses an anchor on the same solid to avoid cancellation on thin detail.
    tri=pts[arr]-pts[islands[face_labels]][:,None,:]
    vol=np.bincount(face_labels,weights=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2]))/6)
    return dict(solids=len(islands),bad_edges=int(failures.sum()+overfull.sum()),nonpositive_volumes=int((vol<=1.e-12).sum()),min_signed_volume_m3=float(np.min(vol)))
def check_solids(objects):
    reports={o.name:topology(o.data) for o in objects if o.type=='MESH'}
    bad={n:r for n,r in reports.items() if r['bad_edges'] or r['nonpositive_volumes']}
    if bad:
        print('Problem solids',len(bad),list(bad.items())[:5],flush=True)
        (W/'bad_topology.json').write_text(json.dumps(bad,indent=2))
        raise AssertionError('Mesh integrity review failed')
    return {'meshes':len(reports),'closed_solids':sum(v['solids'] for v in reports.values()),'bad_edges':0,'nonpositive_volumes':0,'min_local_signed_volume':min(r['min_signed_volume_m3'] for r in reports.values())}

