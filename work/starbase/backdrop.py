"""Reconstruct the game's parent-supplied coastline for assembled Blender reviews."""
from scene import *
import struct
src=base.parent/'studio'
content=src/'Flight16_Stack'
tx=np.array([[1,0,0],[0,0,1],[0,-1,0]])
def read(row,folder):
 data=(content/folder/(row['name']+'.mesh')).read_bytes()
 assert data[:13]==b'version 2.00\n'
 n,nf=struct.unpack_from('<II',data,17)
 arr=np.ndarray((n,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))
 idx=np.frombuffer(data,dtype='<u4',offset=25+40*n).reshape((-1,3)).astype('i4')
 assert nf==len(idx)
 co=(arr[:,:3]+row['ctr'])@tx/3.5
 uv=arr[:,6:].copy();uv[:,1]=1-uv[:,1]
 return co,uv,idx
def coastmat(name):
 m=bpy.data.materials.new('Setting · '+name)
 m.use_nodes=True
 nt=m.node_tree
 bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 tex=nt.nodes.new('ShaderNodeTexImage')
 tex.image=bpy.data.images.load(str(content/'Coast'/(name+'.png')),check_existing=True)
 tex.location=(-680,120)
 bs.inputs['Roughness'].default_value=.93
 nt.links.new(tex.outputs[0],bs.inputs[0])
 if name!='Scrub':
  sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-400,-180)
  nt.links.new(tex.outputs[0],sep.inputs[0])
  cmp=nt.nodes.new('ShaderNodeMath');cmp.operation='GREATER_THAN';cmp.location=(-220,-170)
  nt.links.new(sep.outputs['Blue'],cmp.inputs[0]);nt.links.new(sep.outputs['Red'],cmp.inputs[1])
  amount=nt.nodes.new('ShaderNodeMath');amount.operation='MULTIPLY_ADD';amount.location=(-62,-225)
  amount.inputs[1].default_value=-.631;amount.inputs[2].default_value=.921
  nt.links.new(cmp.outputs[0],amount.inputs[0]);nt.links.new(amount.outputs[0],bs.inputs['Roughness'])
 return m
def load_terrain(cc,foliage=True):
 objects=[]
 for folder in (['Coast','Scrub'] if foliage else ['Coast']):
  pool=defaultdict(list)
  for row in json.loads((src/(folder+'.json')).read_text()):
   pool[row['mat']].append(read(row,folder))
  for mat,arr in pool.items():
   offset=0;faces=[]
   for v,uv,idx in arr:
    faces.append(idx+offset)
    offset+=len(v)
   q=np.concatenate(faces)
   coords=np.vstack([a[0] for a in arr])
   uv=np.vstack([a[1] for a in arr])
   me=bpy.data.meshes.new('Setting · '+mat)
   me.from_pydata(coords.tolist(),[],q.tolist());me.update()
   m=coastmat(mat);me.materials.append(m)
   layer=me.uv_layers.new(name='Coastal surface')
   layer.uv.foreach_set('vector',np.array(uv[q.ravel()],dtype='f').ravel())
   obj=bpy.data.objects.new(me.name,me);cc.objects.link(obj)
   obj['role']='Setting only'
   obj['source']='Game coast • U.S. Census Bureau TIGER/Line water and stylized dune elevations'
   objects.append(obj)
 print('GAME TERRAIN',len(objects),sum(len(o.data.polygons) for o in objects),flush=True)
 bpy.context.view_layer.update()
 return objects

