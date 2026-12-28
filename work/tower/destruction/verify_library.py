import sys,math,json
from pathlib import Path
W=Path(__file__).resolve().parent
P=W.parents[1]/'studio'
sys.path.insert(0,str(W.parent))
from geom import *
DEST=OUT/'Destruction'
manifest=json.loads((DEST/'Sections.json').read_text())
stats=json.loads((W/'lib_audit.json').read_text())
for name,entries in manifest['files'].items():
    for native in (True,False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        f=DEST/'FBX'/name
        if native:bpy.ops.wm.fbx_import(filepath=str(f),use_anim=False)
        else:bpy.ops.import_scene.fbx(filepath=str(f),use_anim=False,use_image_search=False)
        bpy.context.view_layer.update()
        objects=[o for o in scene().objects if o.type=='MESH']
        assert {o.name for o in objects}==set(entries)
        count=0;peak=0;err_pos=0.;err_size=0.;err_rot=0.
        minZ=1e9;maxZ=-1e9
        for ob in objects:
            me=ob.data;r=entries[ob.name]
            assert len(me.materials)==1 and len(me.uv_layers)==1
            assert me.materials[0].name.startswith(ATLAS)
            n=len(me.loops)-2*len(me.polygons)
            assert n==r['triangles']
            count+=n;peak=max(n,peak)
            pts=np.empty((len(me.vertices),3),dtype='f')
            me.vertices.foreach_get('co',pts.ravel())
            M=np.asarray(ob.matrix_world)
            world=pts@M[:3,:3].T+M[:3,3]
            origin=np.array(r['positionStuds'])[[0,2,1]]*np.array([1,-1,1])
            R=np.asarray(Matrix.Rotation(math.radians(r['yawDegrees']),3,'Z'))
            local=(world-origin)@R
            size=np.array(r['sizeStuds'])[[0,2,1]]
            lo=local.min(0);hi=local.max(0)
            transl=np.max(np.abs(M[:3,3]-origin))
            shifted=np.max(np.abs(.5*(lo+hi)))
            dims=np.max(np.abs((hi-lo)-size))
            # FBX local vertices are already in Studio Y-up. Blender reimports by
            # restoring an additional +90-degree X basis on the object.
            back=np.asarray(Matrix.Rotation(math.pi/2,3,'X'))
            e=np.max(np.abs(R@back-M[:3,:3]))
            assert max(transl,shifted,dims,e)<.003,(name,ob.name,native,transl,shifted,dims,e,M)
            err_pos=max(err_pos,float(transl),float(shifted))
            err_size=max(err_size,float(dims))
            err_rot=max(err_rot,float(e))
            minZ=min(minZ,float(world[:,2].min()))
            maxZ=max(maxZ,float(world[:,2].max()))
        if 'Sections' in name:assert abs(maxZ-512.05)<.002 and abs(minZ)<.002,(minZ,maxZ)
        report=dict(meshes=len(objects),triangles=count,peakMeshTriangles=peak,positionErrorStuds=err_pos,
            sizeErrorStuds=err_size,maxBasisError=err_rot,heightStuds=maxZ-minZ)
        key='nativeImport' if native else 'pythonImport'
        stats[f.stem][key]=report
        print(key,f.stem,report,flush=True)
(W/'fbx_test.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
print('ROUNDTRIP PASS')
