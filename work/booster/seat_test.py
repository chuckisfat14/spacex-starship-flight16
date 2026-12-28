"""In-memory two-model seating check. Does not save either scene."""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from params import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
tst=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '07'
f=W.parent/'tower'/'stages'/(tst+'.blend')
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
    dst.collections=['MZ2_Starbase']
coll=dst.collections[0];bpy.context.scene.collection.children.link(coll)
bo=bpy.data.objects
bo['MZ_Carriage'].location.z=129
bo['MZ_SQD'].rotation_euler.z=radians(-103)
bo['MZ_SQD_Tip'].location.y=-27.6
bo['B23_Booster'].location=(0,-33.5,64.3)
bpy.context.view_layer.update()
def region(ob):
    p=[ob.matrix_world@Vector(x) for x in ob.bound_box]
    return [(min(v[i] for v in p),max(v[i] for v in p)) for i in range(3)]
def bvh(ob):
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons],all_triangles=False)
def check_pair():
    b=[o for o in bpy.data.collections['B23_SuperHeavy'].all_objects if o.type=='MESH' and not o.hide_render]
    t=[o for o in coll.all_objects if o.type=='MESH' and not o.hide_render and o.visible_get()]
    bounds={o.name:region(o) for o in b+t}
    cache={}
    hits=[]
    for u in b:
        for v in t:
            if any(a[1]<c[0] or c[1]<a[0] for a,c in zip(bounds[u.name],bounds[v.name])):continue
            for o in (u,v):
                if o.name not in cache:cache[o.name]=bvh(o)
            ov=cache[u.name].overlap(cache[v.name])
            if ov:hits.append((u.name,v.name,len(ov)))
    print('B23 v Tower',len(b),len(t),len(cache),hits)
    return hits
info={'tower_checkpoint':tst,'booster_checkpoint':Path(bpy.data.filepath).stem,'units':'metres'}
for side in 'LR':
    a=bo['B23_Contact_'+side].matrix_world.translation
    b=bo['MZ_Contact_'+side].matrix_world.translation
    print(side,'contacts',a,b,(a-b).length)
    assert (a-b).length<.001
    info['contact_'+side]=list(a)
info['touching']=check_pair()
bo['B23_Booster'].location.z+=.001
bpy.context.view_layer.update()
info['one_mm_clear']=check_pair()
(W/'seat_check.json').write_text(json.dumps(info,indent=2))
assert not info['one_mm_clear']

