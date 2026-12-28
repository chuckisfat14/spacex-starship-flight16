"""Handoff FBX. Merge only within control owners and bake axis conversion on game meshes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geom import *
import csv
from collections import defaultdict
from io_scene_fbx import parse_fbx
FOLDER=OUT/'FBX'
REFERENCE=OUT/'Reference'
PREFIX='Tower2_'
MANIFEST=REFERENCE/'Rig.json'
def stud(v):
    return [round(float(v[k])*s*SCALE,6) for k,s in [(0,1),(2,1),(1,-1)]]
def size(v):
    return [abs(x) for x in stud(v)]
def load():
    bpy.ops.wm.open_mainfile(filepath=str(TRACK/'11.blend'))
    for k in ('lod1','lod2','col','ref'):bpy.data.collections[GROUPS[k]].hide_viewport=False
    scene().frame_set(1)
    bpy.context.view_layer.update()
def faces(me):
    return len(me.loops)-2*len(me.polygons)
def center(o):
    me=o.data
    v=np.empty((len(me.vertices),3),dtype='f');me.vertices.foreach_get('co',v.ravel())
    m=np.asarray(o.matrix_world)
    return v@m[:3,:3].T+m[:3,3]
def record(o,source=None):
    v=center(o)
    lo=v.min(0);hi=v.max(0)
    return dict(name=o.name,assembly=o.get('assembly','Static'),position=stud((lo+hi)*.5),size=size(hi-lo),triangles=faces(o.data),
        source=source or [o.name])
def base_report():
    load()
    labels=[]
    for o in sorted(scene().objects,key=lambda x:x.name):
        if o.type!='EMPTY':continue
        labels.append(dict(name=o.name,parent=o.parent.name if o.parent else '',xyz_m=[round(z,6) for z in o.matrix_world.translation],
            studs=stud(o.matrix_world.translation),role=o.get('role',o.get('usage',''))))
    cols=['object','parent','control','collection','members','triangles','pivot_x_m','pivot_y_m','pivot_z_m','finishes','purpose','basis']
    with open(REFERENCE/'Components.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(cols)
        for o in sorted(scene().objects,key=lambda x:x.name):
            if o.get('level')!='LOD0':continue
            xyz=[round(z,6) for z in o.matrix_world.translation]
            w.writerow([o.name,o.parent.name,o.get('assembly'),o.users_collection[0].name,o['members'],faces(o.data),*xyz,o['finish'],o['role'],o['source']])
    with open(REFERENCE/'Pivots.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['object','parent','Blender_X_m','Blender_Y_m','Blender_Z_m','Studio_X_studs','Studio_Y_studs','Studio_Z_studs','role'])
        for q in labels:w.writerow([q['name'],q['parent'],*q['xyz_m'],*q['studs'],q['role']])
    return dict(asset='Mechazilla Tower 2',variant='Pad 2 / Flight 16 / December 2026',units='Studs in game FBX mesh records. Metres in Blender frame channels and collision boxes.',
        map='(x,y,z) Blender metres -> (3.5*x, 3.5*z, -3.5*y) Roblox studs',metres_to_studs=SCALE,stud_height=HEIGHT*SCALE,pivots=labels,
        controls=CONTROLS,frame1=dict(height=132,left=0,right=0,swing=-103,retract=4),fps=30,period_frames=570,
        channels_blender=json.loads((AUDIT/'channels.json').read_text()),collision_boxes_blender=json.loads((AUDIT/'boxes.json').read_text()),
        meshes={},atlas=ATLAS)
def triangulate(ob):
    me=ob.data
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    assert len(me.uv_layers)==1 and len(me.materials)==1 and len(me.polygons)<=20000
def pack_bins(targets,limit=19000):
    owners=defaultdict(list)
    for o in targets:owners[o['assembly']].append(o)
    for owner in sorted(owners):
        groups=[];counts=[]
        for o in sorted(owners[owner],key=lambda x:(-faces(x.data),x.name)):
            t=faces(o.data)
            idx=next((i for i,n in enumerate(counts) if n+t<=limit),-1)
            if idx==-1:groups.append([o]);counts.append(t)
            else:groups[idx].append(o);counts[idx]+=t
        for i,group in enumerate(groups):
            yield f'MZ2_L0_{owner}'+(f'_{i+1:02}' if i else ''),owner,group
def compact(targets):
    results=[];entries=[]
    for name,owner,src in pack_bins(targets):
        points=[];polys=[];smooth=[];atlas=[];k=0
        for item in src:
            pts=center(item)
            points.append(pts)
            me=item.data
            polys.extend(tuple(a+k for a in p.vertices) for p in me.polygons)
            smooth.extend(p.use_smooth for p in me.polygons)
            uv=np.empty(len(me.loops)*2,dtype='f');me.uv_layers.active.uv.foreach_get('vector',uv)
            atlas.append(uv);k+=len(pts)
        points=np.concatenate(points,axis=0)
        origin=(points.min(0)+points.max(0))*.5
        me=bpy.data.meshes.new(name)
        me.from_pydata((points-origin).tolist(),[],polys)
        me.materials.append(bpy.data.materials[ATLAS])
        uv=me.uv_layers.new(name='UVMap')
        uv.uv.foreach_set('vector',np.concatenate(atlas))
        me.polygons.foreach_set('use_smooth',np.asarray(smooth,dtype='bool'));me.update()
        ob=bpy.data.objects.new(name,me)
        scene().collection.objects.link(ob)
        ob.location=origin
        ob['level']='LOD0';ob['assembly']=owner;ob['control']=CONTROLS[owner]
        ob['triangles']=faces(me)
        results.append(ob);entries.append([x.name for x in src])
    bpy.context.view_layer.update()
    return results,entries
def flatten(objects):
    for o in objects:
        xyz=center(o)
        origin=(xyz.min(0)+xyz.max(0))*.5
        me=o.data
        o.parent=None
        me.vertices.foreach_set('co',np.asarray(xyz-origin,dtype='f').ravel())
        o.matrix_world=Matrix.Translation(origin)
        me.update()
        o['control']=CONTROLS[o['assembly']]
    bpy.context.view_layer.update()
def export(objects,key,animate=False,original=False):
    f=FOLDER/(PREFIX+key+'.fbx')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.context.view_layer.update()
    assert set(bpy.context.selected_objects)==set(objects)
    print('EXPORT',key,len(objects),'objects',flush=True)
    outcome=bpy.ops.export_scene.fbx(filepath=str(f),check_existing=False,use_selection=True,global_scale=SCALE,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',bake_space_transform=not original,
        object_types={'MESH','EMPTY'} if original else {'MESH'},use_mesh_modifiers=False,use_triangles=True,
        use_custom_props=True,use_tspace=not original,path_mode='RELATIVE',bake_anim=animate,
        bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=.004,
        bake_anim_step=1.,add_leaf_bones=False)
    assert 'FINISHED' in outcome and f.is_file()
    return f
def canonical(key):
    load()
    if key=='RigidRig':
        objs=[o for o in scene().objects if o.type=='EMPTY' or o.get('level')=='LOD0']
        entries=[record(o) for o in objs if o.type=='MESH']
        for o in objs:
            if o.type=='MESH':triangulate(o)
        export(objs,key,animate=True,original=True)
        return entries
    level='COL' if key.startswith('COL_') else key
    targets=[o for o in scene().objects if o.get('level')==level]
    if key.startswith('COL'):
        labels={q['label'] for q in json.loads((AUDIT/'boxes.json').read_text()) if q['kind']!=('access' if key=='COL_Exterior' else 'outer_only')}
        targets=[o for o in targets if o.name.removeprefix('MZ2_COL_') in labels]
        assert len(targets)==len(labels)
    if level=='LOD0':
        objects,sources=compact(targets)
    else:
        objects=sorted(targets,key=lambda o:o.name)
        flatten(objects)
        sources=[None]*len(objects)
    for o in objects:
        triangulate(o)
        assert np.max(np.abs(np.asarray(o.matrix_world.to_3x3())-np.eye(3)))<1.e-6
    entries=[record(o,src) for o,src in zip(objects,sources)]
    assert sum(t['triangles'] for t in entries)==sum(faces(o.data) for o in targets)
    if key.startswith('LOD'):assert set(e['assembly'] for e in entries)==set(CONTROLS)
    export(objects,key)
    return entries
if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['LOD0','LOD1','LOD2','COL_Exterior','COL_Galleries','RigidRig']
    meta=base_report()
    if MANIFEST.exists():meta['meshes']=json.loads(MANIFEST.read_text(encoding='utf8'))['meshes']
    for key in keys:
        entries=canonical(key)
        meta['meshes'][key]=entries
        MANIFEST.write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf8')
        print('WROTE',key,len(entries),'meshes',sum(x['triangles'] for x in entries),'triangles',flush=True)
