import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fbx_export import *
from s10 import timeline,sample
def close(a,b,tol=.002):
    return np.abs(np.asarray(a)-np.asarray(b)).max()<tol
def rawfile(path,key,lines):
    root,version=parse_fbx.parse(str(path))
    settings=next(x for x in root.elems if x.id==b'GlobalSettings')
    props=next(x for x in settings.elems if x.id==b'Properties70')
    values={c.props[0].decode():c.props[-1] for c in props.elems}
    assert values['UpAxis']==1 and values['UpAxisSign']==1 and values['CoordAxis']==0 and values['UnitScaleFactor']==100.
    objects=next(x for x in root.elems if x.id==b'Objects')
    nodes={x.props[0]:x for x in objects.elems if x.id==b'Model'}
    meshes={x.props[0]:x for x in objects.elems if x.id==b'Geometry'}
    materials=[x for x in objects.elems if x.id==b'Material']
    assert len(materials)==1 and len(meshes)==len(lines),(key,len(materials),len(meshes),len(lines))
    required={ATLAS+'_'+q+'.png' for q in SETS}
    paths=set()
    for vid in [c for c in objects.elems if c.id==b'Video']:
        rel=next(x.props[0] for x in vid.elems if x.id==b'RelativeFilename').decode()
        assert (path.parent/rel).resolve().is_file(),rel
        paths.add(Path(rel).name)
    assert paths==required,(paths,required)
    links=next(x for x in root.elems if x.id==b'Connections')
    parents={x.props[1]:x.props[2] for x in links.elems if x.props[0]==b'OO' and x.props[1] in meshes}
    lookup={o['name']:o for o in lines}
    maxerr=0.
    for idx,geo in meshes.items():
        node=nodes[parents[idx]];name=node.props[1].split(b'\x00')[0].decode()
        record=lookup[name]
        v=np.asarray(next(x.props[0] for x in geo.elems if x.id==b'Vertices')).reshape(-1,3)
        ind=np.asarray(next(x.props[0] for x in geo.elems if x.id==b'PolygonVertexIndex')).reshape(-1,3)
        assert (ind[:,2]<0).all() and (ind[:,:2]>=0).all()
        assert len(ind)==record['triangles'] and len(ind)<=20000
        ind[:,2]=-1-ind[:,2]
        p=v[ind]
        area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        assert np.all(area>1.e-10),(key,name,area.min())
        uvblocks=[x for x in geo.elems if x.id==b'LayerElementUV'];assert len(uvblocks)==1
        uv=np.asarray(next(x.props[0] for x in uvblocks[0].elems if x.id==b'UV')).reshape(-1,2)
        assert np.isfinite(uv).all() and uv.max()<=1. and uv.min()>=0.
        for layer in [x for x in geo.elems if x.id in (b'LayerElementNormal',b'LayerElementTangent',b'LayerElementBinormal')]:
            a=next(z for z in layer.elems if z.id in (b'Normals',b'Tangents',b'Binormals'))
            assert np.isfinite(np.asarray(a.props[0])).all()
        if key!='RigidRig':
            raw={x.props[0].decode():x.props[4:] for x in next(n for n in node.elems if n.id==b'Properties70').elems}
            assert close(raw.get('Lcl Rotation',[0]*3),[0]*3) and close(raw.get('Lcl Scaling',[1]*3),[1]*3)
            a=raw.get('Lcl Translation',[0,0,0]);assert close(a,record['position']),(name,a,record['position'])
            err=np.max(np.abs((v.max(0)-v.min(0))-np.asarray(record['size'])))
            assert err<.002,(name,err)
            maxerr=max(float(err),maxerr)
    return dict(version=version,unit_scale_cm=values['UnitScaleFactor'],up_axis='+Y',horizontal_axes='X, -Z',max_size_error_studs=maxerr,
        mapped_textures=sorted(paths),raw_meshes=len(meshes),raw_nodes=len(nodes),raw_materials=len(materials))
def imported(path,key,entries,native):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if native:bpy.ops.wm.fbx_import(filepath=str(path),use_anim=key=='RigidRig',anim_offset=0.)
    else:bpy.ops.import_scene.fbx(filepath=str(path),use_anim=key=='RigidRig',anim_offset=0.,use_image_search=False)
    s=scene();s.frame_set(1);bpy.context.view_layer.update()
    obs=[o for o in s.objects if o.type=='MESH']
    names={o.name for o in obs};expected={k['name']:k for k in entries}
    assert names==set(expected),(key,sorted(names-set(expected))[:8],sorted(set(expected)-names)[:8])
    lo=np.array([1.e6]*3);hi=-lo
    totals=0;budget=0;err=0.
    for o in obs:
        me=o.data
        assert len(me.materials)==1 and len(me.uv_layers)==1,(o.name,len(me.materials),len(me.uv_layers))
        assert me.materials[0].name.startswith(ATLAS)
        n=faces(me)
        info=expected[o.name]
        assert n==info['triangles'] and 0<n<=20000
        budget=max(budget,n)
        totals+=n
        co=center(o);a=co.min(0);b=co.max(0)
        lo=np.minimum(lo,a);hi=np.maximum(hi,b)
        origin=(a+b)*.5
        e=np.max(np.abs((b-a)-np.asarray(info['size'])[[0,2,1]]))
        p=np.array(info['position'])[[0,2,1]];p[1]*=-1.
        e=max(np.max(np.abs(origin-p)),e)
        assert e<.012,(native,key,o.name,e,b-a,origin,p)
        err=max(float(e),err)
    if key.startswith('LOD') or key=='RigidRig':
        assert abs(float(hi[2])-HEIGHT*SCALE)<.002 and abs(float(lo[2]))<.002,(key,lo,hi)
    report=dict(objects=len(obs),triangles=totals,max_triangles=budget,height_studs=float(hi[2]-lo[2]),max_mesh_bounds_error_studs=err)
    if key=='RigidRig':
        assert get('MZ_Pivot_L').parent.name=='MZ_Carriage'
        assert get('MZ_Arm_L').parent.name=='MZ_Pivot_L'
        assert get('MZ_Arm_R').parent.name=='MZ_Pivot_R'
        assert get('MZ_SQD_Tip').parent.name=='MZ_SQD'
        dev=0.
        for f in range(1,572):
            s.frame_set(f)
            chans={name:sample(keys,f) for name,prop,ax,keys in timeline()}
            for side,k in [('L',-1.),('R',1.)]:
                p=V((PIVOT_X*k,PIVOT_Y,PIVOT_Z))
                q=V((CONTACT_X*k,SHIP_Y,RAIL))
                exp=Matrix.Rotation(chans['MZ_Pivot_'+side],3,'Z')@(q-p)+p+Z*(chans['MZ_Carriage']-RAIL)
                delta=(get('MZ_Contact_'+side).matrix_world.translation-exp*SCALE).length
                dev=max(dev,delta)
            shift=chans['MZ_SQD_Tip']-(FACE[1]-QD[1])
            q=V(QD)+Matrix.Rotation(chans['MZ_SQD'],3,'Z')@(V(FACE)-V(QD)+Y*shift)
            d=(get('MZ_SQD_Face').matrix_world.translation-q*SCALE).length
            dev=max(dev,d)
        print('RIG MOTION MAX ERROR',native,dev)
        assert dev<.05,(native,dev)
        report['max_animated_contact_error_studs']=dev
        report['frame_samples']=571
    return report
if __name__=='__main__':
    records=json.loads(MANIFEST.read_text(encoding='utf8'))['meshes']
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(records)
    out=AUDIT/'fbx.json'
    result=json.loads(out.read_text()) if out.is_file() else {}
    for key in keys:
        path=FOLDER/(PREFIX+key+'.fbx')
        entries=records[key]
        r=dict(binary=rawfile(path,key,entries))
        print('RAW',key,r,flush=True)
        for native in [True,False]:
            test=imported(path,key,entries,native)
            r['native' if native else 'legacy']=test
            print('PASS',key,'native' if native else 'legacy',test,flush=True)
        result[key]=r
        out.write_text(json.dumps(result,indent=2),encoding='utf8')
