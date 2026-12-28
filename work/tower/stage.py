import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, bmesh, json, math, time, importlib, os, numpy as np
from mathutils import Vector, Matrix
from params import *
def scene(): return bpy.context.scene
def get(n):
    x=bpy.data.objects.get(n)
    if x is None: raise KeyError(n)
    return x
def link(group,o):
    bpy.data.collections[GROUPS.get(group,group)].objects.link(o)
def attach(o,parent):
    if parent:
        p=get(CONTROLS.get(parent,parent))
        m=o.matrix_basis.copy()
        bpy.context.view_layer.update()
        o.parent=p
        o.matrix_parent_inverse.identity()
        o.matrix_basis=p.matrix_world.inverted() @ m
def empty(name,pt,group='ref',parent='Static',style='PLAIN_AXES',sz=.45):
    o=bpy.data.objects.new(name,None)
    o.location=pt
    o.empty_display_type=style
    o.empty_display_size=sz
    link(group,o)
    attach(o,parent)
    return o
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=scene()
    s.name='Tower 2   /   Starbase   /   Flight 16'
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=1
    s.unit_settings.length_unit='METERS'
    s.render.fps=30
    s.frame_start=1
    s.frame_end=571
    s.world=bpy.data.worlds.new('MZ2  •  sky')
    s.world.color=(.14,.16,.20)
    root=bpy.data.collections.new(PROJECT)
    s.collection.children.link(root)
    for g,name in GROUPS.items():
        col=bpy.data.collections.new(name)
        col.color_tag='COLOR_%02d'%({'car':3,'left':4,'right':5,'pivot':2,'col':1,'sqd':6,'ref':7,'guide':1}.get(g,8))
        root.children.link(col)
        if g in ['col','lod1','lod2']:
            col.hide_viewport=col.hide_render=True
    rootobj=empty(CONTROLS['Static'],(0,0,0),'base',None,sz=3)
    rootobj['role']='Static ground datum. +Z up, vehicle towards negative Y.'
    rootobj['stud_scale']=SCALE
    rootobj['configuration']='Starbase Pad 2  /  Flight 16  /  December 2026'
    rootobj['precision']='Photographic reconstruction. Dimensions and mechanisms are estimated.'
    for name,pt,description in [
        ('MZ_Rocket_Alignment',(0,SHIP_Y,0),'Vehicle centreline on apron'),
        ('MZ_Catch_Reference',(0,SHIP_Y,SEAT_Z),'Fixed high catch • use MZ_Rocket_Captured for animation'),
        ('MZ_Service_Reference',(0,SHIP_Y,LOW-CONTACT_Z),'Fixed service pose'),
        ('MZ_Carriage_Reference',(0,0,RAIL),'High carriage rail elevation'),
        ('MZ_QD_Reference',FACE,'Engaged ship-side quick-disconnect face'),
        ('MZ_Seat_L_Reference',(-CONTACT_X,SHIP_Y,RAIL),'Left bearing at high catch'),
        ('MZ_Seat_R_Reference',(CONTACT_X,SHIP_Y,RAIL),'Right bearing at high catch')]:
        e=empty(name,pt,style='ARROWS',sz=1.35)
        e['usage']=description
    def block(label,pt,sz,color,rot=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=pt)
        o=bpy.context.object
        o.name='Layout_'+label
        o.dimensions=sz
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        o.rotation_euler.z=rot
        o.color=(*color,1)
        for c in list(o.users_collection): c.objects.unlink(o)
        link('guide',o)
        o['purpose']='Non-exported reference envelope'
        return o
    silver=(.45,.52,.58); light=(.68,.72,.74); black=(.036,.05,.078); gold=(.89,.43,.06)
    block('Apron',(0,0,BASE/2),(13.6,13.6,BASE),silver,math.pi/4)
    for i,(x,y) in enumerate(FACEPTS): block(f'Leg_{i+1}',(x,y,(BASE+ROOF)/2),(1.35,1.35,ROOF-BASE),light,math.pi/4)
    for i in range(N_BAYS+1): block(f'Bay_{i:02}',(0,0,BASE+i*PITCH),(D*math.sqrt(2),D*math.sqrt(2),.26),silver,math.pi/4)
    block('Roof',(0,0,(ROOF+CROWN)/2),(13.35,13.35,ROOF-CROWN),silver,math.pi/4)
    block('Rail',(0,0,ROOF+.55),(13.35,13.35,1.10),light,math.pi/4)
    block('Carriage',(0,-8.7,RAIL-10),(17.5,4,20),black)
    for k in [-1,1]:
        block('Arm'+str(k),(k*5.65,-24.45,RAIL-3),(1.8,27.3,5.0),black)
        block('Bearing'+str(k),(k*4.96,-28.0,RAIL-.25),(.68,19.25,.5),gold)
    qd=Vector(QD); f=Vector(FACE); a=f-qd
    block('Service',.5*(qd+f),(3.8,a.length,3.1),black,math.atan2(a.y,a.x)-math.pi/2)
    for a in [0,1,2,3]:
        # Dimension cage only. No ship geometry is included.
        pos=(4.50*math.cos(a*math.pi/2),SHIP_Y+4.50*math.sin(a*math.pi/2),SEAT_Z+18.9)
        block('Diameter_'+str(a),pos,(.09,.09,37.8),gold)
    for i,z in enumerate([SEAT_Z,RAIL]):
        bpy.ops.mesh.primitive_torus_add(major_radius=4.50,minor_radius=.058,location=(0,SHIP_Y,z),major_segments=48,minor_segments=6)
        ring=bpy.context.object
        ring.name='Layout_Ring_'+str(i)
        ring.color=(*gold,1)
        for c in list(ring.users_collection): c.objects.unlink(ring)
        link('guide',ring)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.update()
    assert abs(get('Layout_Rail').location.z+.55-HEIGHT)<.0001
    assert abs((get('MZ_Seat_R_Reference').matrix_world.translation-get('MZ_Seat_L_Reference').matrix_world.translation).length-2*CONTACT_X)<.0001
def camera(name,eye,target,width=178,lens=80):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data)
    link('view',cam)
    cam.location=Vector(eye)
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    data.lens=lens
    if width:
        data.type='ORTHO';data.ortho_scale=width
    data.clip_end=3500
    data.clip_start=0.05
    return cam
def progress_image(st):
    s=scene()
    viewpos={1:((-97,-85,111),(0,-12,74),163),2:((-112,-88,98),(0,0,74),164),3:((-65,86,80),(0,0,60),54),
    4:((55,-87,163),(0,-6,123),55),5:((-49,-62,154),(-2,-19,124),57),6:((22,-113,159),(0,-22,127),57),
    7:((70,-111,159),(0,-17,122),74),8:((-97,-85,115),(0,-11,74),163),9:((104,-114,124),(0,-9,74),161),
    10:((-65,-96,130),(0,-13,112),85),11:((100,-116,113),(0,-11,74),164)}
    if st==2:viewpos[2]=((-104,-31,92),(0,0,74),159)
    if st==3:viewpos[3]=((-44,91,141),(-1,2,119),33)
    if st==7:viewpos[7]=((-59,-49,96),(-5,-14.98,78.4),37.8)
    if st==10:
        s.frame_set(100)
        viewpos[10]=((19,-119,159),(0,-22,126.7),62.8)
    eye,target,width=viewpos[st]
    cam=camera('Check_cam',eye,target,width)
    s.camera=cam
    s.render.engine='BLENDER_WORKBENCH'
    s.render.resolution_x,s.render.resolution_y=(740,1420) if st in (1,2,8,9,11) else (1220,930)
    s.render.resolution_percentage=100
    s.render.film_transparent=False
    s.view_settings.view_transform='Standard'
    s.world.color=(.68,.73,.79)
    shade=s.display.shading
    shade.light='STUDIO'
    shade.color_type='OBJECT' if st==1 else 'TEXTURE'
    shade.show_cavity=True;shade.cavity_type='BOTH'
    shade.curvature_ridge_factor=1;shade.curvature_valley_factor=1.35
    shade.show_specular_highlight=True
    shade.show_object_outline=False
    s.display.render_aa='8'
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(OUT/'Progress.png')
    bpy.ops.render.render(write_still=True)
    import shutil
    shutil.copy2(OUT/'Progress.png',RENDERS/f'stage_{st:02}.png')
def save(st):
    s=scene()
    s['stage']=st
    s['stage_name']=STAGES[st-1]
    s['height_m']=HEIGHT
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(TRACK/f'{st:02}.blend'),compress=True,relative_remap=True)
def run():
    st=int(sys.argv[sys.argv.index('--')+1])
    if st==1: init()
    else:
        assert (AUDIT/f'{st-1:02}.json').is_file(), 'Previous stage has not passed validation'
        bpy.ops.wm.open_mainfile(filepath=str(TRACK/f'{st-1:02}.blend'))
        assert scene()['stage']==st-1
        importlib.import_module(f's{st:02}').build()
    save(st)
    print('STAGE',st,'SAVED')
if __name__=='__main__': run()
