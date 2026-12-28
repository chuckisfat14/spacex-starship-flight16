from geom import *
def check(k,ref,extra=None):
    sc=bpy.context.scene;hide=[c for c in bpy.data.collections if c.hide_viewport]
    for c in hide:c.hide_viewport=False
    bpy.context.view_layer.update()
    objs=[o for o in sc.objects if o.type=='MESH']
    vs=[o for o in objs if o.get('role') in ['primary','detail'] and o.get('lod',0)==0]
    prim=[o for o in vs if o['role']=='primary'];col=[o for o in objs if o.get('role')=='proxy']
    assert len(prim)==len(col),(len(prim),len(col))
    assert all(o.get('proxy') in bpy.data.objects and bpy.data.objects[o['proxy']].parent==o for o in prim)
    assert len({o.data.name for o in objs})==len(objs)
    for o in objs:
        assert len(o.users_collection)==1 and len(o.data.materials)==1 and o.data.materials[0] is not None,o.name
        assert len(o.data.uv_layers)==1,o.name
        assert all(abs(q-1)<1e-6 for q in o.scale) and o.get('source'),o.name
        assert (o.matrix_world.translation-V(o['origin_m'])).length<.0001,(o.name,o.matrix_world.translation,o['origin_m'])
        assert o.parent or o.get('role')=='fragment',o.name
        assert o['tris']<=20000,(o.name,o['tris'])
        if o.get('role')=='detail':assert o.parent['role']=='primary',o.name
        if o.get('role')=='proxy':assert o.hide_render and sum(x for x in o.dimensions)>0,o.name
        if o.get('role') not in ['proxy','fragmentProxy']:
            m=o.data.materials[0];p=[q for q in m.node_tree.nodes if q.type=='TEX_IMAGE']
            assert len(p)==4 and all(q.image and q.image.size[0]>0 for q in p),o.name
    for key,loc in [('Ship_Interface',(0,0,H)),('Contact_L',(-PADX,0,ZPAD)),('Contact_R',(PADX,0,ZPAD))]:
        assert (bpy.data.objects['B23_'+key].matrix_world.translation-V(loc)).length<.0001
    allp=[o.matrix_world@V(p) for o in vs for p in o.bound_box]
    bounds={'min':[min(v[i] for v in allp) for i in range(3)],'max':[max(v[i] for v in allp) for i in range(3)]}
    if k>=3:assert abs(bounds['max'][2]-H)<.0001,bounds
    if k>=7:assert abs(bounds['min'][2])<.0001,bounds
    if k>=4:assert abs(bounds['max'][0]-FIN_OUT)<.005,bounds
    info={'visual_meshes':len(vs),'primary':len(prim),'proxies':len(col),'bounds_m':bounds,
          'material_sets':sorted({o.data.materials[0].name for o in vs}),'triangles':sum(o['tris'] for o in vs),
          'largest_mesh':max(o['tris'] for o in objs),'source_keys':sorted({o['source'] for o in vs}),
          'checks':['Closed oriented manifold edges and positive volume at creation','Unique mesh data and name','One material and one UV set','Assembly and pivot transforms','Reference coordinates in metres','Primary-to-proxy links']}
    if extra:info.update(extra)
    sc.name='B23 | '+str(k).rjust(2,'0')+' '+STAGENAMES[k-1]
    for c in hide:c.hide_viewport=True
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(ST/f'{k:02d}.blend'),compress=True)
    record(k,info,ref)
    print(info)

