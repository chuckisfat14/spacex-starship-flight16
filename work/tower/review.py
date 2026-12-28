"""Non-destructive Cycles renders of the delivered geometry and mechanical sequence."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tower_look import *
views={
    'Tower2':(365,(-164,-196,30),(-2,-12,71),0,53,(1710,2900)),
    'Wide':(1,(-219,-114,39),(-3,-11,70),0,53,(1734,2740)),
    'Scene':(100,(-76,-152,27),(-1,-10,68),0,36,(1788,2700)),
    'Parked':(1,(-119,-168,96),(-2,-9,73.5),163,82,(1710,2900)),
    'Catch':(1,(-48,-73,150),(-2,-18,125),0,42,(2400,1512)),
    'Clear':(100,(21,-106,152),(0,-20,125),0,52,(2400,1512)),
    'Carriage':(171,(-19,-33,142),(-3.9,-10.63,129.4),0,46,(2400,1540)),
    'Guide':(207,(-18,-8.2,126.6),(-9.4,-.75,129.4),0,48,(2048,1536)),
    'Service':(369,(-53,-46,94),(-5.6,-14.7,78.2),0,48,(2376,1312)),
    'Couplings':(361,(6.49,-33.56,83),(.12,-27.06,79.54),0,49,(2048,1440)),
    'Stairs':(290,(-23,27,124),(-3.5,4.08,122.4),0,54,(1920,1600)),
    'Electrical':(1,(-24.18,15.43,3.74),(-6.47,7.71,5.16),0,36,(2112,1408)),
    'Hoist':(1,(-10.77,-19.25,145.13),(0,-11.26,141.66),0,51,(2112,1408)),
    'Arms':(1,(32,-59,114),(0,-24.4,124.8),0,36,(2320,1536))
}
def setup():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(NAME+'.blend')))
    gpu()
    bpy.ops.mesh.primitive_plane_add(size=5200.,location=(0,0,-.015))
    floor=bpy.context.object;floor.name='Preview white sweep'
    mat=bpy.data.materials.new('Review environment')
    mat.use_nodes=True;tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.468,.511,.554,1.)
    bs.inputs['Roughness'].default_value=.82
    bs.inputs['Emission Color'].default_value=(.284,.329,.372,1.)
    bs.inputs['Emission Strength'].default_value=.14
    floor.data.materials.append(mat)
    lamp=get('Light  ·  Daylight')
    lamp.location=(-167.,-44.,190.)
    lamp.rotation_euler=(V((0,0,73))-lamp.location).to_track_quat('-Z','Y').to_euler()
    lamp.data.energy=4.32
    lamp.data.color=(1.,.859,.672)
    lamp.data.angle=radians(2.4)
    world=scene().world.node_tree
    sky=next(n for n in world.nodes if n.type=='VALTORGB').color_ramp
    for p in sky.elements:
        if p.position>.99:p.color=(.078,.199,.455,1)
        elif p.position>.79:p.color=(.085,.287,.623,1)
        elif p.position>.659:p.color=(.238,.483,.823,1)
        elif p.position>.578:p.color=(.634,.792,.985,1)
        elif p.position>.506:p.color=(.942,.901,.843,1)
    scene().view_settings.exposure=.24
def render(k,small=False):
    s=scene();frame,eye,at,ortho,lens,dims=views[k]
    s.frame_set(frame)
    c=cam('Review '+k,eye,at,ortho,lens);s.camera=c
    s.render.resolution_x,s.render.resolution_y=dims
    s.render.resolution_percentage=39 if small else 100
    s.render.image_settings.compression=54
    s.cycles.samples=8 if small else 48
    s.cycles.adaptive_threshold=.045 if small else .018
    s.render.filepath=str((RENDERS if small else OUT/'Previews')/(k+'.png'))
    s.render.use_persistent_data=True
    bpy.ops.render.render(write_still=True)
    print('SAVED',k,flush=True)
if __name__=='__main__':
    mode=sys.argv[sys.argv.index('--')+1:]
    setup()
    for k in mode[1:]:
        if k=='ALL':
            for n in views:render(n,mode[0]=='small')
        else:render(k,mode[0]=='small')
