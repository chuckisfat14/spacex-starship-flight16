"""Standalone rig reel. The cameras move in a separate, temporary review scene."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from review import *
def setview(o,eye,target,lens,f):
    o.location=V(eye)
    o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens
    o.keyframe_insert(data_path='location',frame=f)
    o.keyframe_insert(data_path='rotation_euler',frame=f)
    o.data.keyframe_insert(data_path='lens',frame=f)
def shot(label,frames):
    o=cam(label,*frames[0][:2])
    for eye,look,lens,f in frames:setview(o,eye,look,lens,f)
    mr=scene().timeline_markers.new(label,frame=frames[0][3])
    mr.camera=o
    return o
def layout():
    s=scene();s.timeline_markers.clear()
    a=shot('01    Clear the seats',[
        ((-51,-92,148),(0,-16.3,124.5),50.,1),
        ((-18,-107,147),(0,-20.1,124.),48.3,91),
        ((15,-113,146.7),(0,-20.1,124.1),51.,132)])
    b=shot('02    Pin and drive motion',[
        ((-20,-30,137),(-6,-11.22,126.7),38.,133),
        ((-30,-21,138),(-5.26,-10.83,125.1),40.,211)])
    c=shot('03    Lower to service',[
        ((40,-82,119),(.31,-17.8,123.0),43.,212),
        ((61,-64,112),(.25,-17.5,105.2),42.,291)])
    d=shot('04    Main service swing',[
        ((-64,-70,121),(-13,-9.4,79.52),56.,292),
        ((-53,-80,110),(-10.3,-14.4,79.3),58.,344)])
    e=shot('05    Dock and retract',[
        ((-8.9,-36.7,82.5),(0,-25.53,79.346),35.,345),
        ((-3.68,-37.5,81.8),(-.03,-26.71,79.57),42.,375),
        ((6.2,-37.12,83.04),(0,-25.88,79.45),39.,406)])
    g=shot('06    Park and raise',[
        ((-77,-94,111),(-12,-9,82),60.,407),
        ((-91,-77,111),(-13,-10,89),49.,451),
        ((-93,-60,112),(-8,-11,107.1),44.,482)])
    h=shot('07    Return to reset',[
        ((-66,-63,131),(0,-18.4,111.8),47.,483),
        ((-52,-91,147.4),(0,-16.5,124.5),49.9,553),
        ((-51,-92,148),(0,-16.3,124.5),50.,570)])
    s.frame_set(1)
    s.camera=a
def init(mode='cycles',size=(1280,720)):
    setup()
    layout()
    get("Preview white sweep").hide_render=True
    s=scene()
    if mode=='cycles':
        s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.adaptive_threshold=.041
        s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
        s.cycles.denoiser='OPTIX'
    if mode=='eevee':
        s.render.engine='BLENDER_EEVEE'
        s.eevee.taa_render_samples=8
    if mode=='workbench':
        s.render.engine='BLENDER_WORKBENCH'
        sha=s.display.shading;sha.color_type='TEXTURE';sha.light='STUDIO';sha.show_cavity=True;sha.cavity_type='BOTH'
        sha.curvature_ridge_factor=1.11;sha.curvature_valley_factor=1.23
        s.world.use_nodes=False;s.world.color=(.598,.669,.749)
        s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.
        s.display.render_aa='8'
    s.render.use_persistent_data=True
    s.frame_start=1;s.frame_end=570;s.render.fps=30
    s.render.resolution_x,s.render.resolution_y=size
    s.render.resolution_percentage=100
    s.render.filepath=str(OUT/'Previews'/'Tower2_Motion.mp4')
    return s
def film(mode,action):
    s=init(mode)
    if action=='film':
        s.render.image_settings.media_type='VIDEO'
        s.render.image_settings.file_format='FFMPEG'
        ff=s.render.ffmpeg;ff.format='MPEG4';ff.codec='H264';ff.constant_rate_factor='HIGH';ff.ffmpeg_preset='GOOD'
        ff.gopsize=30;ff.audio_codec='NONE'
        bpy.ops.render.render(animation=True)
    elif action=='test':
        for f in [1,105,158,262,316,378,449,530]:
            s.frame_set(f)
            s.render.resolution_percentage=48
            s.render.filepath=str(RENDERS/f'{mode}_{f}.png')
            print('CAMERA',f,s.camera.name,flush=True)
            bpy.ops.render.render(write_still=True)
    elif action=='probe':
        s.frame_start=38;s.frame_end=53
        s.render.image_settings.media_type='VIDEO'
        s.render.image_settings.file_format='FFMPEG'
        s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='NONE'
        s.render.filepath=str(RENDERS/f'{mode}_test.mp4')
        bpy.ops.render.render(animation=True)
if __name__=='__main__':
    film(*sys.argv[sys.argv.index('--')+1:])
