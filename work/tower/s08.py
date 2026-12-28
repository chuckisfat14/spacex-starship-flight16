"""Finish atlas mapping and exterior details after rig staging."""
from decor import *
def align_uvs():
    # Tall panels receive vertical UVs for cable, hatch and grille direction.
    for desc in descriptors():
        if desc['name'].startswith(('Main_Service','Riser_','Vertical_Containment')):pass
        name='T2_'+desc['name']
        batch=Batch();i=0
        def commit(buf,idx):
            if not buf.n:return
            key=name if idx==0 else name+f'_{idx+1:02}'
            obj=bpy.data.objects.get(key)
            if obj is None:return
            layer=obj.data.uv_layers.active
            assert len(layer.uv)==len(buf.uv),(key,len(layer.uv),len(buf.uv))
            layer.uv.foreach_set('vector',np.asarray(buf.uv,dtype='f').ravel())
        for prim in desc['primitives']:
            if batch.tri>=17700:
                commit(batch,i);batch=Batch();i+=1
            batch.add(prim,0)
        commit(batch,i)
def illumination(mat):
    # Lamp faces have their own atlas cell. The four surface maps stay conventional.
    nt=mat.node_tree
    def mk(name,x,y,label):
        n=nt.nodes.new('ShaderNode'+name);n.location=(x,y);n.label=label;return n
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.location=(560,200)
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');out.location=(916,190)
    geom=mk('TexCoord',-571,787,'Lamp aperture from UV')
    sep=mk('SeparateXYZ',-365,762,'Atlas row and column');nt.links.new(geom.outputs['UV'],sep.inputs[0])
    comb=mk('Math',114,701,'Lamp cell');comb.operation='MULTIPLY'
    for i in (0,1):
        k=mk('Math',-139,787-i*167,'Eighth of atlas');k.operation='LESS_THAN';k.inputs[1].default_value=.125
        nt.links.new(sep.outputs[i],k.inputs[0]);nt.links.new(k.outputs[0],comb.inputs[i])
    scale=mk('Math',335,633,'Cool inspection panels');scale.operation='MULTIPLY'
    nt.links.new(comb.outputs[0],scale.inputs[0]);scale.inputs[1].default_value=2.3
    bs.inputs['Emission Color'].default_value=(.738,.883,1.,1.)
    nt.links.new(scale.outputs[0],bs.inputs['Emission Strength'])
    tex=nt.nodes[ATLAS+'_BaseColor'];nt.nodes.active=tex
    for n in nt.nodes:n.select=n==tex
def build():
    mat=material(True);illumination(mat)
    align_uvs()
    b=Book(8)
    trunk_lines(b);electrical(b);crown_work(b);capture_details(b);sqd_details(b)
    b.commit()
    # Tight cutover keeps hidden control widgets out of texture and rendered view.
    for k in ('ref','guide'):
        col=bpy.data.collections[GROUPS[k]]
        col.hide_render=True
        if not k=='ref':col.hide_viewport=True
    bpy.context.view_layer.update()
