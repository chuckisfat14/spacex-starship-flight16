"""Render the isolated delivery from Blender in two deployment states."""
import bpy, math
from pathlib import Path
from mathutils import Vector
d=Path(__file__).resolve().parents[2]/'outputs'/'StarlinkV3'
bpy.ops.wm.open_mainfile(filepath=str(d/'StarlinkV3.blend'))
s=bpy.context.scene
s.world=bpy.data.worlds.new('Nadir')
s.world.color=(.025,.037,.072)
s.render.engine='CYCLES'
s.render.threads_mode='FIXED'
s.render.threads=3
s.cycles.samples=16
s.cycles.max_bounces=3
s.cycles.use_denoising=True
s.render.resolution_x=1800
s.render.resolution_y=960
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def track(obj,eye,look=(0,0,0)):
    obj.location=eye
    obj.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
def light(p,energy,color,diam):
    dat=bpy.data.lights.new('Key',type='AREA')
    dat.energy=energy
    dat.shape='DISK'
    dat.size=diam
    dat.color=color
    ob=bpy.data.objects.new('Key',dat)
    s.collection.objects.link(ob)
    track(ob,p)
light((-10,6,14),6400,(1,.907,.794),8)
light((6,-8,7),2350,(.58,.79,1),5)
light((-12,-5,-1.7),2280,(.77,.876,1),6)
light((13,14,-8),4820,(1,.869,.71),10)
light((0,0,-15),2890,(.7,.78,1),9)
sun=bpy.data.lights.new('Sun',type='SUN')
sun.energy=3.77
sun.angle=math.radians(3)
ob=bpy.data.objects.new('Sun',sun)
s.collection.objects.link(ob)
track(ob,(-4,-6,11))
camera=bpy.data.cameras.new("Survey")
camera.type='ORTHO'
s.camera=bpy.data.objects.new('Survey',camera)
s.collection.objects.link(s.camera)
for name,eye,w,visible in [('Deployment',(-.56,-1,.878),43.7,True),('Stowed',(1,-1.37,.947),7.92,False),('Optics',(-.27,-1,-.41),3.75,False)]:
    for key in ('V3_Array_R','V3_Array_L'):s.objects[key].hide_render=not visible
    camera.ortho_scale=w
    target=Vector((-.55,-1.77,-.013)) if name=='Optics' else Vector((0,0,0))
    track(s.camera,target+Vector(eye)*45,target)
    s.render.filepath=str(d/(name+'.png'))
    bpy.ops.render.render(write_still=True)

