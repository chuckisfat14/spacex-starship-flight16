import bpy,json,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent
out=p.parents[1]/'outputs'
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(src):
    bpy.ops.wm.fbx_import(filepath=str(src))
    bpy.context.view_layer.update()
load(out/'Booster23/Studio/B23_LOD0.fbx')
load(out/'Pad2/Pad2.fbx')
def geometry(o):
    return [o.matrix_world@v.co/3.5 for v in o.data.vertices], [list(f.vertices) for f in o.data.polygons]
def bvh(obs):
    pts=[];faces=[];ids=[]
    for o,m in obs:
        vs,fs=geometry(o);st=len(pts)
        if m:vs=[m@v for v in vs]
        pts+=vs;faces.extend([[st+i for i in f] for f in fs]);ids.extend([o.name]*len(fs))
    return BVHTree.FromPolygons(pts,faces),ids
T=Matrix.Translation
Z=Vector((0,0,1))
booster=[];moving=[];fixed=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    if o.name.startswith('B23') and min((o.matrix_world@Vector(v)).z for v in o.bound_box)<9*3.5:booster.append((o,T((0,-33.5,3.7))))
    if o.name.startswith('P2'):
        if 'Release' in o.name or 'Bqd' in o.name:moving.append(o)
        else:fixed.append((o,None))
bv,ids=bvh(booster)
def gaps(b):
    vol,names=b
    return sorted(set((ids[i],names[j]) for i,j in bv.overlap(vol)))
cols={'fixed':gaps(bvh(fixed))}
for k in range(32):
    q=(k*.002 if k<11 else (k-11)/20)
    om=[]
    for o in moving:
        pivot=o.matrix_world.translation/3.5
        if 'Bqd' in o.name:
            m=T((.4*q*(1 if o.name.endswith('R') else -1),q*2.15,0))
        else:
            a=int(o.name[-2:])*math.pi/10
            m=T(Vector((math.sin(a),-math.cos(a),-.81))*.32*min(q*4,1))@T(pivot)@Matrix.Rotation(math.radians(99)*max(0,(q-.25)/.75),4,Vector((math.cos(a),math.sin(a),0)))@T(-pivot)
        om.append((o,m))
    cols[str(k)]=gaps(bvh(om))
print('TEST',len(booster),len(fixed),len(moving))
print('INTERSECTIONS',[(k,len(v),v[:2]) for k,v in cols.items() if v][:6])
(p/'mount_check.json').write_text(json.dumps(cols,indent=1))
