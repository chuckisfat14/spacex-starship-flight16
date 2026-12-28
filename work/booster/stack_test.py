"""Interstage fit in tower coordinates. Appends the Ship to RAM only."""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from params import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ss=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '08'
f=W.parent/'ship'/'stages'/(ss+'.blend')
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
    dst.collections=['S43_Flight']
coll=dst.collections[0];bpy.context.scene.collection.children.link(coll)
bo=bpy.data.objects
bo['B23_Booster'].location=(0,-33.5,3.7)
bo['S43_Ship'].location=(0,-33.5,76.0)
bpy.context.view_layer.update()
def meshdata(ob):
    v=[ob.matrix_world@v.co for v in ob.data.vertices]
    return min(x.z for x in v),max(x.z for x in v),BVHTree.FromPolygons(v,[p.vertices[:] for p in ob.data.polygons],all_triangles=False)
def check():
    b=[o for o in bpy.data.collections['B23_SuperHeavy'].all_objects if o.type=='MESH' and not o.hide_render]
    s=[o for o in coll.all_objects if o.type=='MESH' and not o.hide_render and o.visible_get()]
    def rng(ob):return [(ob.matrix_world@Vector(x)).z for x in ob.bound_box]
    zbot=min((min(rng(o)),o.name) for o in s)
    ztop=max((max(rng(o)),o.name) for o in b)
    verts=[o for o in b if max(rng(o))>=75.0]+[o for o in s if min(rng(o))<=77.0]
    bm={o.name:meshdata(o) for o in verts}
    hits=[]
    for u in b:
        if u.name not in bm:continue
        for v in s:
            if v.name not in bm:continue
            p=bm[u.name];q=bm[v.name]
            if p[1]<q[0]:continue
            overlap=p[2].overlap(q[2])
            if overlap:hits.append([u.name,v.name,len(overlap),p[1],q[0]])
    print('B23 x S43',len(b),len(s),zbot,ztop,len(bm),hits)
    return dict(booster_count=len(b),ship_count=len(s),ship_lowest=zbot,booster_highest=ztop,touched=hits,interface_m={n:[v[0],v[1]] for n,v in bm.items()})
report={'ship_stage':ss,'booster_stage':Path(bpy.data.filepath).stem,'stacked':check()}
bo['S43_Ship'].location.z+=.001
bpy.context.view_layer.update()
report['raised_1mm']=check()
(W/'stack_check.json').write_text(json.dumps(report,indent=2))
assert not report['raised_1mm']['touched']

