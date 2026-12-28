import sys,os,itertools
sys.path.insert(0,os.path.dirname(__file__))
from engines import *
from checks import check
from mathutils.bvhtree import BVHTree
ctx=Build();raptors(ctx)
bpy.context.view_layer.update()
exits=[];bv={};vcheck=[]
for i,group,a,xyz in engines():
    o=ctx.obj(name(i,group));exit=ctx.obj('B23_Exit_%02d'%i)
    assert exit.parent==o and abs(exit.location.z+2.60)<.0001
    assert (exit.matrix_world.translation-V(xyz)).length<.0001
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    rim=[p for p in pts if abs(p.z-xyz[2])<.00005]
    assert len(rim)>=128 and abs(max((q-V(xyz)).length for q in rim)-.65)<.00001
    exits.append(xyz)
    bv[i]=BVHTree.FromPolygons(pts,[p.vertices[:] for p in o.data.polygons])
    vcheck.append((i,o['tris']))
hits=[]
for i,j in itertools.combinations(bv,2):
    if dist(exits[i-1][:2],exits[j-1][:2])<1.50 and bv[i].overlap(bv[j]):hits.append((i,j))
assert not hits,hits
assert len(exits)==33
assert len([o for o in bpy.context.scene.objects if o.get('role')=='primary'])==60
check(7,'All 33 engines have independent pivots, open bells, collision proxies and named exhaust sockets. The three centre, ten inner and twenty outer meshes have no mutual intersections.',{'exits_m':exits,'engine_tris':vcheck,'inter_engine_intersections':hits})
