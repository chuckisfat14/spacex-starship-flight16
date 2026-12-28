"""Render inspection images from the delivered project without saving any inspection pose."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from presentation import *
def flight(which):
    bpy.ops.wm.open_mainfile(filepath=str(O/'Booster23.blend'))
    sc=bpy.context.scene
    for key in which:
        tag=list(CAMERAS)[key-1]
        sc.camera=bpy.data.objects['B23_View_'+tag]
        view(sc,*CAMERAS[tag]);render(sc,RV/(tag+'.png'),26)
def technical():
    bpy.ops.wm.open_mainfile(filepath=str(O/'Booster23.blend'))
    sc=bpy.context.scene
    for o in sc.objects:
        if o.get('role')!='primary' or o['lod']:continue
        dz=0.;dr=0.;a=o.get('azimuth_deg',0)
        if 'engine_index' in o:
            dz={'Core':-8.3,'Inner':-5.9,'Outer':-3.5}[o['cluster']]
            dr={'Core':.21,'Inner':1.13,'Outer':2.03}[o['cluster']]
        elif o.name.startswith('B23_Tank_'):dz=.97*((o['course_first']-1)/2)
        elif o.name=='B23_Dome':dz=19.
        elif o.name=='B23_HotStage':dz=22.4
        elif o.name.startswith('B23_Fin_'):dz=16.;dr=3.65
        elif o.name.startswith('B23_Chine_'):dr=4.5;dz=4.2
        elif o.name=='B23_Raceway':dr=5.58;dz=11.7
        o.location+=Z*dz+rad(a)*dr
    bpy.context.view_layer.update()
    view(sc,141,19,(0,0,43),109,1250,2670)
    render(sc,RV/'11_Detached.png',25)
def pieces():
    bpy.ops.wm.open_mainfile(filepath=str(O/'Booster23_Fragments.blend'))
    sc=bpy.context.scene;view(sc,0,68,(0,.95,0),31,1980,1100)
    render(sc,RV/'13_Library.png',30)
    bpy.data.collections['B23_Fragments'].hide_render=True
    bpy.data.collections['B23_Example_288'].hide_render=False
    view(sc,24,19,(0,0,.72),34,1760,1060)
    render(sc,RV/'14_Breakup.png',28)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    nums=[int(a) for a in args if a.isdigit()]
    if nums:flight(nums)
    if 'technical' in args:technical()
    if 'pieces' in args:pieces()

