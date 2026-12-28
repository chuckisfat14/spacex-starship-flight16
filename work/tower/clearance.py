"""Conservative radial clearance by measuring every projected triangle and interval test."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geom import *
from s10 import evaluate_all
from mathutils.bvhtree import BVHTree
def open_clearance():
    for k in ('lod1','lod2','col'):bpy.data.collections[GROUPS[k]].hide_viewport=False
    scene().frame_set(100)
    bpy.context.view_layer.update()
    dist={}
    # Compute exact distance in XY from projected triangle to tower-aligned vertical line.
    for ob in scene().objects:
        lid=ob.get('level')
        if lid not in ('LOD0','LOD1','LOD2','COL'):continue
        me=ob.data
        verts=np.empty(3*len(me.vertices),dtype='f')
        me.vertices.foreach_get('co',verts)
        m=np.asarray(ob.matrix_world,dtype='d')
        xy=verts.reshape(-1,3)@m[:2,:3].T+m[:2,3]-np.array([0,SHIP_Y])
        me.calc_loop_triangles()
        idx=np.empty(3*len(me.loop_triangles),dtype='i');me.loop_triangles.foreach_get('vertices',idx)
        a=xy[idx.reshape(-1,3)]
        b=np.roll(a,-1,axis=1)
        d=b-a
        f=np.clip(-(a*d).sum(axis=2)/np.maximum((d*d).sum(axis=2),1.e-15),0,1)
        pp=a+f[:,:,None]*d
        di=float(np.sqrt(np.min((pp*pp).sum(axis=2))))
        det=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
        face=((det>.00001).all(axis=1)|(det<-.00001).all(axis=1))
        assert not face.any(),ob.name
        best=dist.get(lid,{'distance_m':100000.,'object':None})
        if di<best['distance_m']:dist[lid]=dict(distance_m=di,object=ob.name)
    assert all(x['distance_m']>9.0 for x in dist.values()),dist
    for k in ('lod1','lod2','col'):bpy.data.collections[GROUPS[k]].hide_viewport=True
    return dist
def import_ship():
    src=HERE.parent/'ship'/'stages'/'08.blend'
    with bpy.data.libraries.load(str(src),link=False) as (a,b):
        assert 'S43_Flight' in a.collections
        b.collections=['S43_Flight']
    c=b.collections[0]
    scene().collection.children.link(c)
    bpy.context.view_layer.update()
    return c
class Shape:
    def __init__(self,o):
        self.obj=o
        me=o.data
        me.calc_loop_triangles()
        self.points=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',self.points.ravel())
        tri=np.empty((len(me.loop_triangles),3),dtype='i')
        me.loop_triangles.foreach_get('vertices',tri.ravel())
        self.tri=tri.tolist()
        self.local=np.asarray(o.bound_box)
        self.last=None
        self.bvh=None
    def place(self,offset):
        m=np.asarray(self.obj.matrix_world)
        self.m=m[:3,:3];self.c=m[:3,3]-offset
        bounds=self.local@self.m.T+self.c
        self.lo=bounds.min(0);self.hi=bounds.max(0)
        self.signature=tuple(np.round(np.r_[self.m.ravel(),self.c],5))
    def tree(self):
        if self.signature!=self.last:
            points=self.points@self.m.T+self.c
            self.bvh=BVHTree.FromPolygons(points.tolist(),self.tri,all_triangles=True)
            self.last=self.signature
        return self.bvh
def catch_clearance():
    ship=import_ship()
    s=scene()
    s.frame_set(1)
    s0=np.array([0,0,0.])
    obs=[Shape(o) for o in ship.all_objects if o.type=='MESH' and not o.hide_render and o.visible_get()]
    for x in obs:x.place(s0)
    tow=[Shape(o) for o in s.objects if o.type=='MESH' and o.get('level')=='LOD0' and o.name.startswith('T2_')]
    assert len(tow)==255 and len(obs)>30,(len(tow),len(obs))
    left=np.array([x.lo for x in obs])
    right=np.array([x.hi for x in obs])
    cache={}
    pairs=set()
    errors=[]
    contact={}
    frames=[1]+list(range(12,208))+[211,239,251,268,285,301]+list(range(302,362))+[376,391,403,445,451,541,571]
    for f in frames:
        s.frame_set(f)
        ship_org=np.asarray(get('MZ_Rocket_Captured').matrix_world.translation)
        if f in [1,181,301,361,571]:
            for side in ('L','R'):
                a=np.asarray(get('S43_Contact_'+side).matrix_world.translation)+ship_org
                b=np.asarray(get('MZ_Contact_'+side).matrix_world.translation)
                assert np.linalg.norm(a-b)<.0001
        if f==361:
            assert np.linalg.norm(np.asarray(get('S43_SQD').matrix_world.translation)+ship_org-np.asarray(get('MZ_SQD_Face').matrix_world.translation))<.0001
        for t in tow:
            t.place(ship_org)
            ids=(np.flatnonzero(((t.lo-1e-6<=right)&(t.hi+1e-6>=left)).all(axis=1)))
            for j in ids:
                o=obs[j]
                key=(t.obj.name,o.obj.name,t.signature)
                if key in cache:continue
                ov=t.tree().overlap(o.tree())
                cache[key]=len(ov)
                if not ov:continue
                p=(t.obj.name,o.obj.name)
                if p not in {('T2_L_Contact_Tread','S43_Catch_L'),('T2_R_Contact_Tread','S43_Catch_R'),
                    ('T2_SQD_Moving_Feed','S43_Umbilical'),('T2_SQD_Moving_Couplings','S43_Umbilical')}:
                    errors.append((f,*p,len(ov)))
                else:pairs.add(p)
        if len(errors)>10:break
    print('S43 probe',len(frames),'samples',len(cache),'tested pairs',sorted(pairs),'unintended',errors)
    assert not errors,errors
    return dict(ship_file='Ship43 checkpoint 8',tower_meshes=len(tow),ship_meshes=len(obs),frames_checked=len(frames),
        candidate_pairs=len(cache),contacts=sorted(pairs),unexpected=errors,
        method='Mesh surface intersection in Ship-local coordinates with both captured datums aligned. Repeated relative transforms cached to 0.01 mm.')
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(TRACK/'10.blend'))
    evaluate_all()
    result=dict(launch=open_clearance(),ship=catch_clearance())
    (AUDIT/'clearance.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result))
