import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from stage_lighting import *
sc=equip();stats=json.loads((W/'statistics.json').read_text())
c=view(sc,145,8,(0,0,35.1),84,1440,1770)
camX=c.rotation_euler.to_matrix()@X
camY=c.rotation_euler.to_matrix()@Y
ctr=V((0,0,35.10))
def label(text,pos,sz,warm=False):
    f=bpy.data.curves.new('Chart label','FONT');f.body=text;f.align_x='CENTER';f.align_y='CENTER';f.size=sz
    ob=bpy.data.objects.new('RenderLabel',f)
    sc.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=c.rotation_euler.copy()
    ob.visible_shadow=False;ob.visible_glossy=False
    mat=bpy.data.materials.get('Legend'+str(warm))
    if not mat:
        mat=bpy.data.materials.new('Legend'+str(warm));p=mat.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=(.41,.6,.73,1.) if not warm else (.92,.89,.79,1.)
        p.inputs['Emission Strength'].default_value=.97;p.inputs['Base Color'].default_value=(0.,0.,0.,1.)
    f.materials.append(mat)
for k in range(3):
    grp=bpy.data.collections['B23_SuperHeavy' if not k else 'B23_LOD'+str(k)]
    grp.hide_viewport=False;grp.hide_render=False
    ob=bpy.data.objects[('L'+str(k)+'_' if k else '')+'B23_Booster']
    shift=camX*((k-1)*22.0);ob.location=shift
    label('LOD '+str(k),ctr+shift-camY*37.95,1.24,True)
    label(f"{stats['LOD'+str(k)]['triangles']:,} triangles",ctr+shift-camY*39.32,.84)
render(sc,O/'Review'/'12_LODs.png',28)
import shutil
shutil.copyfile(O/'Review'/'12_LODs.png',PV/'09.png')

