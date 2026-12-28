from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from scene import *
from stage_lighting import gpu
from backdrop import load_terrain
def sunny(sc,cc,alt=41,az=-54):
 world=bpy.data.worlds.new('Coastal fill');sc.world=world;world.use_nodes=True
 nt=world.node_tree;bg=next(t for t in nt.nodes if t.type=='BACKGROUND')
 bg.inputs['Color'].default_value=(.53,.698,1.,1.)
 bg.inputs['Strength'].default_value=.66
 sun=bpy.data.lights.new('Gulf daylight','SUN');sun.energy=4.1;sun.color=(1,.866,.669);sun.angle=.0872
 o=bpy.data.objects.new('Sun',sun);cc.objects.link(o);o.location=(0,0,3800)
 d=axis(az)*cos(radians(alt))+Z*sin(radians(alt));o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 sc.render.engine='CYCLES';sc.cycles.max_bounces=4;sc.cycles.glossy_bounces=3;sc.cycles.diffuse_bounces=2
 sc.cycles.use_denoising=True
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.resolution_percentage=100;sc.render.film_transparent=False
def camera(sc,cc,name,p,c,optics=50,ortho=0):
 ca=bpy.data.cameras.new(name)
 ca.clip_end=30000;ca.clip_start=.28
 ob=bpy.data.objects.new(name,ca);cc.objects.link(ob);sc.camera=ob
 ob.location=V(p);ob.rotation_euler=(V(c)-V(p)).to_track_quat('-Z','Y').to_euler()
 ca.type='ORTHO' if ortho else 'PERSP';ca.lens=optics
 if ortho:ca.ortho_scale=ortho
 return ob
def baseboard(sc,cc):
 g=Draw()
 g.box((-3500,-2180,GROUND-1),(15100,12600,2),45)
 ob=g.output('Matte',cc,None,(-3500,-2180,GROUND),'study','Studio backdrop')
 m=bpy.data.materials.new('Dry ground');m.use_nodes=True
 nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=130
 ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.116,.137,.06,1)
 ramp.color_ramp.elements[1].color=(.472,.406,.26,1)
 nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
 ob.data.materials[0]=m
VIEWS={
 'homes':((-2563,-719,82),(-2636,-550,-11),38),
 'trailers':((-2583,-821,5),(-2595,-790,-11),37),
 'street':((-2732,-615,-4),(-2670,-588,-10),36),
 'civic':((-2324.5,-461.3,-10.34),(-2308,-432,-9.8),24),
 'lbj':((-2197,-544,-10.3),(-2244,-511,-10.22),32),
 'town':((-2241,-532,36),(-2324,-433,-10),39),
 'pool':((-2368,-335,17),(-2357,-284,-11),42),
 'riowest':((-5341,-4006,97),(-5490,-3775,-9),34),
 'factory':((-2415,-1248,88),(-2782,-1003,-6),35),
 'entry':((-2534,-877,1),(-2595,-906,-5),39),
 'front':((-2530,-1001,-4),(-2603,-975,-4),36),
 'clock':((-2527,-868,-9),(-2584,-910,-6),32),
 'complex':((-2014,-1400,374),(-2920,-1116,11),37),
 'gigabay':((-2690,-1485,70),(-2940,-1255,39),40),
 'bays':((-3300,-1148,90),(-3028,-1133,33),35),
 'sign':((-3088,-1583,-9),(-3124,-1550,-9),24),
 'garden':((-3115,-1320,55),(-3224,-1245,18),32),
 'spawn':((.1,-56.88,1.68),(0,-33.5,3.1),25),
 'ramp':((129,-159,42),(26,-35,-5),39),
 'apron':((-127,-106,55),(1,-34,-6),38),
 'farm':((392,161,54),(293,-12,-11),31),
 'hopper':((75,129,-8),(68,169,-4),39),
 'pad1':((109,-272,91),(345,-91,52),30),
 'launch':((36,532,238),(183,0,11),32),
 'press':((-9135.23,-5039.52,2.4),(-9161.4,-5068.7,-3.3),31),
 'massey':((-8960,-5039,167),(-9185,-5156,-4),30),
 'all':((-1456,-2538,940),(-2740,-942,-2),36)
}
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 k,width=int(args[0]),int(args[1])
 bpy.ops.wm.open_mainfile(filepath=str(TEMP/f'S{k:02}_L0.blend'))
 sc=bpy.context.scene
 cc=coll('Review')
 sc.render.resolution_x=width;sc.render.resolution_y=round(width*.625)
 sunny(sc,cc);gpu(sc)
 if k>=9:load_terrain(cc)
 else:baseboard(sc,cc)
 if k>=7:
  for name,src in [('Pad2_Mount','Pad2/Pad2.blend'),('MZ2_Starbase','Mechazilla/Mechazilla_Tower2.blend')]:
   with bpy.data.libraries.load(str(OUT.parent/src),link=False) as (data,l):
    l.collections=[name]
   for c in l.collections:
    cc.children.link(c)
    for tag in c.children:
     if tag.name[:2] in ('12','13','14','15'):tag.hide_render=True
 sc.cycles.samples=8 if width<1200 else 24
 for name in args[2:]:
  camera(sc,cc,name,*VIEWS[name])
  sc.render.filepath=str(REVIEW/(name+'.png'))
  bpy.ops.render.render(write_still=True)

