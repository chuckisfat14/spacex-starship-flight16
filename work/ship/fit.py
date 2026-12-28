import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
from mathutils.bvhtree import BVHTree
armtest=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
filepath=W.parent/'tower'/'stages'/((armtest[0] if armtest else '07')+'.blend')
with D.libraries.load(str(filepath),link=False) as (f,t):
    t.collections=['MZ2_Starbase']
ct=D.collections['MZ2_Starbase']
scene.collection.children.link(ct)
root=get('S43_Ship')
ship=[q for q in D.collections['S43_Flight'].all_objects if q.type=='MESH' and q.get('role') in ('primary','detail')]
tow=[b for b in ct.all_objects if b.type=='MESH' and not b.hide_render and not b.name.startswith(('COL','L1_','L2_','LOD')) and not any(('LOD' in c.name or 'Collision' in c.name or 'Layout' in c.name) for c in b.users_collection)]
print('TESTING',len(ship),len(tow),flush=True)
def getbox(ob):
    a=np.array([ob.matrix_world@Vec(u) for u in ob.bound_box])
    return a.min(0),a.max(0)
def check(name,sz,h=132,left=0,right=0,swing=-103,offset=4):
    root.location=(0,-33.5,sz)
    get('MZ_Carriage').location.z=h
    get('MZ_Pivot_L').rotation_euler.z=radians(-left)
    get('MZ_Pivot_R').rotation_euler.z=radians(right)
    get('MZ_SQD').rotation_euler.z=radians(swing)
    get('MZ_SQD_Tip').location.y=-31.6+offset
    refresh()
    tables={}
    def bvh(x):
        if x not in tables:
            o=x.data
            co=np.empty(len(o.vertices)*3,dtype='f')
            o.vertices.foreach_get('co',co)
            mat=np.array(x.matrix_world)
            verts=co.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
            faces=np.empty(len(o.loop_triangles)*3,dtype='i');o.loop_triangles.foreach_get('vertices',faces)
            tables[x]=BVHTree.FromPolygons(verts.tolist(),faces.reshape(-1,3).tolist(),all_triangles=True,epsilon=0)
        return tables[x]
    a=[getbox(x) for x in ship];b=[getbox(x) for x in tow]
    pairs=np.logical_and(np.array(a)[:,None,0,:]<=np.array(b)[None,:,1,:]+1e-6,np.array(a)[:,None,1,:]>=np.array(b)[None,:,0,:]-1e-6).all(-1)
    hits=[]
    for i,j in np.argwhere(pairs):
        s,t=ship[i],tow[j]
        c=bvh(s).overlap(bvh(t))
        if c:hits.append([s.name,t.name,len(c)])
    print(name,sz,h,swing,offset,'tested',int(pairs.sum()),'contacts',len(hits),hits[:12],flush=True)
    return dict(ship_base=sz,contact_elevation=h,aperture=[left,right],swing=swing,offset=offset,overlaps=hits,broadphase=int(pairs.sum()))
report={}
report['caught']=check('caught',93.45)
report['above']=check('above',93.451)
report['mated']=check('mated',76.,114.55,0,0,0.,0.)
report['release']=check('release',76.001,114.55,0,0,0.,.001)
report['fuel']=check('fuel',76.,132.,34,34,0.,0.)
report['sqd_clear']=check('sqd_clear',76.,132.,34,34,0.,.005)
report['raised']=check('raised',76.,132.,34,34)
for z in [88.,112.,125.,129.,132.,135.5,138.0,142.0]:
    report[f'passing {z}']=check('passing',z,132,34,34)
(W/'checks'/'Interface.json').write_text(json.dumps(report,indent=2))

