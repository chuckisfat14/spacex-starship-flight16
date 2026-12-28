import bpy, numpy as np,sys,json,struct,os,re,time
from pathlib import Path
p=Path(__file__).resolve().parent
out=p.parents[1]/'outputs'
lib=p/'Flight16_Stack'
lib.mkdir(exist_ok=True)
def gather(coll,source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(source))
    bpy.context.view_layer.update()
    data=[]
    path=lib/coll
    path.mkdir(exist_ok=True)
    tx=np.array([[1,0,0],[0,0,1],[0,-1,0]],np.float64)
    for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        if o.type!='MESH':continue
        m=o.data
        w=np.array(o.matrix_world)
        rot=tx@w[:3,:3]
        pos=tx@w[:3,3]
        m.calc_loop_triangles()
        n=len(m.loops)
        def arr(xs,key,sz=3,dtype='f'):
            a=np.empty(len(xs)*sz,dtype=dtype)
            xs.foreach_get(key,a)
            return a.reshape((-1,sz))
        v=arr(m.vertices,'co')@rot.T+pos
        hi=v.max(0)
        lo=v.min(0)
        c=(hi+lo)/2
        ids=arr(m.loops,'vertex_index',1,'i').ravel()
        if m.uv_layers.active:
            m.calc_tangents(uvmap=m.uv_layers.active.name)
            uv=arr(m.uv_layers.active.data,'uv',2)
            uv[:,1]=1-uv[:,1]
            t=arr(m.loops,'tangent')@rot.T
            ts=arr(m.loops,'bitangent_sign',1)
            t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-8)
        else:
            uv=np.zeros((n,2))
            t=np.zeros((n,3))
            ts=np.ones((n,1))
        normal=arr(m.corner_normals,'vector')@np.linalg.inv(rot)
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
        tangents=np.hstack((t,ts))
        tangents=np.clip(np.rint(tangents*127),-127,127).astype('i1')
        coords=np.hstack(((v-c)[ids],normal,uv)).astype('<f4')
        assert np.isfinite(coords).all()
        packed=np.hstack((coords.view('u1'),tangents.view('u1'),np.full((n,4),255,'u1')))
        unique,inds=np.unique(packed.view('V40').ravel(),return_inverse=True)
        triangles=inds.ravel()[arr(m.loop_triangles,'loops',3,'i')].astype('<u4')
        if np.linalg.det(rot)<0:triangles=triangles[:,::-1].copy()
        b=b'version 2.00\n'+struct.pack('<HBBII',12,40,12,len(unique),len(triangles))+unique.tobytes()+triangles.tobytes()
        name=o.name
        assert re.fullmatch('[a-zA-Z0-9_.-]+',name),name
        (path/(name+'.mesh')).write_bytes(b)
        mat=m.materials[0] if len(m.materials)>0 else None
        matname=mat.name if mat else ''
        images=[i.image.name for i in mat.node_tree.nodes if i.type=='TEX_IMAGE' and i.image] if mat and mat.node_tree else []
        data.append(dict(name=name,mat=matname,textures=images,ctr=c.tolist(),size=(hi-lo).tolist(),pivot=pos.tolist(),tri=len(triangles),vert=len(unique),parent=o.parent.name if o.parent else ''))
    print('BAKE',coll,len(data),sum(d['tri'] for d in data),max(d['vert'] for d in data),np.round(np.min([np.array(d['ctr'])-np.array(d['size'])/2 for d in data],axis=0),3),np.round(np.max([np.array(d['ctr'])+np.array(d['size'])/2 for d in data],axis=0),3),{d['mat'] for d in data},flush=True)
    (p/(coll+'.json')).write_text(json.dumps(data,indent=1))
args=sys.argv[sys.argv.index('--')+1:]
for prefix,folder,c in [('S43','Ship43/Studio','S'),('B23','Booster23/Studio','B'),('Tower2','Mechazilla/FBX','T')]:
    for j,ext in [('1','LOD1'),('0','LOD0'),('2','LOD2'),('F','Fragments'),('C','Collision')]:
        src=out/folder/f'{prefix}_{ext}.fbx'
        if src.is_file() and (not args or c+j in args):gather(c+j,src)

