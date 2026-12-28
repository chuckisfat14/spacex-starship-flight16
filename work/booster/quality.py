"""Reopen packed files. Exercise transforms in memory and verify arm/engine axes."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from metrics import *
from topology import check_solids
from mathutils import Quaternion
from interfaces import name
def check_packs():
    count=0
    for im in bpy.data.images:
        if not im.name.startswith('B23_'):continue
        assert im.packed_file and im.packed_file.size>0,(im.name,im.filepath)
        assert min(im.size)>0,(im.name,im.size)
        if im.name.endswith('.png'):
            count+=1;q=T/im.name
            assert im.filepath.replace(chr(92),'/').startswith('//Textures/'),(im.name,im.filepath)
            assert im.packed_file.size==q.stat().st_size and im.packed_file.data==q.read_bytes()
            assert im.colorspace_settings.name==('sRGB' if 'BaseColor' in im.name else 'Non-Color')
    assert count==12
    assert bpy.context.scene.world.node_tree and bpy.context.scene.camera
    return dict(png_maps=count,embedded_studio=True,byte_matches=12)
def verify_ship():
    bpy.ops.wm.open_mainfile(filepath=str(O/'Booster23.blend'))
    info={'packed':check_packs()}
    sc=bpy.context.scene
    assert sc.unit_settings.system=='METRIC' and abs(sc.unit_settings.scale_length-1)<1e-6
    for c in ['B23_LOD1','B23_LOD2','B23_Collision']:
        cc=bpy.data.collections[c];assert cc.hide_render and cc.hide_viewport
        cc.hide_viewport=False
    bpy.context.view_layer.update()
    for k in (0,1,2):info['LOD'+str(k)]=metrics(k)
    in_model=[o for o in sc.objects if o.type=='MESH']
    info['geometry']=check_solids(in_model)
    assert not [o for o in in_model if o.get('role') in ('fragment','example','fragmentProxy')]
    prims=[o for o in in_model if o['role']=='primary' and not o['lod']]
    assert len(prims)==60
    # Move every part by a unique vector, then check that every detail mesh,
    # nozzle and matching collision proxy follows its owner, and nothing else.
    before={o.name:o.matrix_world.translation.copy() for o in sc.objects}
    shifts={}
    for i,o in enumerate(prims):
        s=V((.01167*(i+1),.0033*(i+1),-.00705*(i+1)))
        o.location+=s;shifts[o.name]=s
    bpy.context.view_layer.update()
    count=0;err_max=0
    for o in sc.objects:
        if o.name in shifts:main=o.name
        elif o.parent and o.parent.name in shifts:main=o.parent.name
        else:main=''
        if main:count+=1
        err=(o.matrix_world.translation-before[o.name]-shifts.get(main,V())).length
        err_max=max(err_max,err);assert err<.0001,(o.name,main,err)
    info['translation_test']={'primaries':len(prims),'moved_nodes':count,'max_shift_error_m':err_max}
    for o in prims:o.location=before[o.name]
    bpy.context.view_layer.update()
    # Unit test the three radial shaft pivots and optional engine orientations
    # without writing animation into an intact vehicle.
    for suffix,a in FINS:
        o=bpy.data.objects['B23_Fin_'+suffix]
        center=o.matrix_world.translation.copy()
        q=Quaternion(rad(a),radians(13.2))
        o.rotation_mode='QUATERNION';o.rotation_quaternion=q
        bpy.context.view_layer.update()
        assert (o.matrix_world.translation-center).length<1e-5
        grid=bpy.data.objects[o.name+'_Grid']
        assert (grid.matrix_world.translation-center).length<1e-5
        assert (grid.matrix_world.to_3x3()@rad(a)-rad(a)).length<1e-5
    for i,group,a,p in engines():
        o=bpy.data.objects[name(i,group)];exit=bpy.data.objects['B23_Exit_%02d'%i]
        if i<=13:
            rot=Quaternion(tan(a),radians(1.25))
            o.rotation_mode='QUATERNION';o.rotation_quaternion=rot
            bpy.context.view_layer.update()
            assert (exit.matrix_world.translation-(o.matrix_world.translation+rot@(-2.60*Z))).length<.0001
        else:assert (exit.matrix_world.translation-V(p)).length<.0001
    info['fin_hinge_axes']=3;info['tested_steerable_engines']=13;info['tested_fixed_engines']=20
    return info
def verify_fragments():
    bpy.ops.wm.open_mainfile(filepath=str(O/'Booster23_Fragments.blend'))
    info={'packed':check_packs()}
    sc=bpy.context.scene
    ex=bpy.data.collections['B23_Example_288'];co=bpy.data.collections['B23_FragmentCollision']
    assert ex.hide_render and ex.hide_viewport and len(ex.objects)==288
    assert co.hide_render and co.hide_viewport and len(co.objects)==36
    stock=[o for o in sc.objects if o.get('role')=='fragment']
    assert len(stock)==36
    assert {o.data for o in stock}=={o.data for o in ex.objects}
    assert all(o.get('proxy') in co.objects and co.objects[o['proxy']].parent==o for o in stock)
    info['linked_count']=len(ex.objects);info['visual_assets']=len(stock)
    info['geometry']=check_solids(stock+list(co.objects))
    info['stock']=audit(stock)
    return info
report={'master':verify_ship(),'fragments':verify_fragments()}
(W/'packed_checks.json').write_text(json.dumps(report,indent=2))
print('Packed projects, mesh transforms and pivots passed',flush=True)

