"""Metric master file presentation and portable material packing."""
from stage_lighting import *
from mathutils import Quaternion
RV=O/'Review'
HERO=(149,-14,(0,0,33.4),80,1260,2600,124,53)
CAMERAS={
 '01_Flight16':HERO,
 '02_Raptors':(27,-38,(0,0,2.26),12.8,1820,1480),
 '03_HotStage':(26,30,(0,0,69.05),13.7,1710,1420),
 '04_CatchBar':(53,-16,(5.67,0,65.56),6.5,1680,1260,16.5,78),
 '05_Serial':(146,-9,az(143,4.46,6.255),8.,1680,1270,19.65,80),
 '06_Nozzles':(0,-90,(0,0,1.65),12.5,1600,1600),
 '07_Fins':(23,40,(0,-.4,66.9),21.8,1800,1430),
 '08_Manifolds':(9,-3,az(9,4.3,1.98),4.8,1750,1250,22,158),
 '09_Portside':(316,10,(0,0,36.1),80,1100,2380),
 '10_UpperBelt':(153,-3,az(145,4.2,50.34),6.8,1680,1150)}
def packed():
    for mat in bpy.data.materials:
        if mat.name=='B23_Collider' or not mat.node_tree:continue
        for node in mat.node_tree.nodes:
            node.select=False
            if node.type=='TEX_IMAGE' and node.name.endswith('BaseColor'):
                mat.node_tree.nodes.active=node;node.select=True
    num=0
    for im in bpy.data.images:
        if im.name.startswith('B23_') and im.name.endswith('.png'):
            q=T/im.name
            assert q.is_file(),im.name
            if not im.packed_file:im.pack()
            assert im.packed_file and im.packed_file.size==q.stat().st_size
            # Save using a package-relative image path, even when packed.
            im.filepath='//Textures/'+im.name
            for p in im.packed_files:p.filepath=im.filepath
            num+=1
    assert num==12,num
def setup_view(sc,eye,target,distance):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.clip_start=.014;sp.clip_end=2100
                sp.lens=45;sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_backface_culling=True
                sp.shading.show_specular_highlight=True;sp.shading.show_shadows=True
                sp.region_3d.view_rotation=eye.rotation_euler.to_quaternion()
                sp.region_3d.view_location=V(target)
                sp.region_3d.view_distance=distance;sp.region_3d.view_perspective='ORTHO'
            if area.type=='OUTLINER':
                sp=area.spaces.active
                for flag in ('show_restrict_column_render','show_restrict_column_viewport','show_restrict_column_select'):
                    if hasattr(sp,flag):setattr(sp,flag,True)
    sc.render.filepath='//Review/Render.png'
    sc.cycles.samples=36
    sc.cycles.device='CPU'
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.collections['B23_Studio'].objects:
        o.hide_select=True;o.hide_set(True)
    bpy.context.view_layer.update()
def add_notes(fragment=False):
    tx=bpy.data.texts.new('START HERE · B23')
    if fragment:tx.write("""SUPER HEAVY B23   /   BREAKUP LIBRARY

36 independent pieces in the Large, Medium and Small collections.
Choose a mesh, duplicate it as a linked copy and move it by its own origin.
The model dimensions are metres. The 6 × 2 arrangement per class is for browsing.

B23_FragmentCollision contains the matching oriented box proxies.
B23_Example_288 is a separate static scattering study with linked instances.
Hide B23_Fragments before enabling B23_Example_288 in the viewport or render.
Both the proxies and the example are off by default and excluded from the stock visual FBX.

The damage silhouettes and example placements are fictional game effects.
No physical fragmentation prediction is implied.
""")
    else:tx.write("""SUPER HEAVY B23   /   FLIGHT 16

The visible model is B23_SuperHeavy, with 60 independently movable primary meshes.
Each primary owns its detail children. Move the primary to detach the complete unit.
Move B23_Booster to reposition all 60 units. B23_Exit_01 through B23_Exit_33
are the centres of the 33 nozzle exits and face local −Z.

The file uses metres, Z up, +Y toward the tower and +X to the right.
The Ship seat is at 72.30 m, the two catch bars at ±4.82, 0, 64.70 m.
These are fitted visual datums for the experience.

Enable one of B23_LOD1 or B23_LOD2 and hide B23_SuperHeavy to see its alternate.
Toggle the collection's monitor and camera together for viewport and rendering.
B23_Collision is initially disabled. The cyan wires are 60 proxy meshes.
The collision meshes belong to the primary parts in the close-up model.

The default viewport is solid with textures. Render the camera for the PBR look.
The studio, atmosphere and additional named cameras are separate from flight geometry.
Object custom properties list the source, owner, role, LOD and local reference pivot.
See Guide.md and References.md for estimates, assembly and import instructions.

Booster23_Fragments.blend contains the separate visual debris library.
""")
def save_metric(fragment=False):
    source='10' if fragment else '09'
    bpy.ops.wm.open_mainfile(filepath=str(ST/(source+'.blend')))
    sc=equip()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    sc.name='B23 | Breakup library' if fragment else 'B23 | Flight 16'
    if fragment:
        c=view(sc,0,68,(0,.95,0),31,1780,994)
        setup_view(sc,c,(0,.95,0),21.4)
        filename='Booster23_Fragments.blend'
    else:
        c=view(sc,*HERO);c.name='B23_View_01_Flight16';c.data.name=c.name
        # A ready selection of inspection angles. Use the saved aspect ratios
        # from their custom properties when switching away from the hero camera.
        rig=bpy.data.collections['B23_Studio']
        for tag,cam in CAMERAS.items():
            if tag=='01_Flight16':new=c
            else:
                data=bpy.data.cameras.new('B23_View_'+tag)
                data.clip_end=2000
                new=bpy.data.objects.new(data.name,data)
                rig.objects.link(new);sc.camera=new;view(sc,*cam)
            new['output_pixels']=[cam[4],cam[5]]
            new['studio_view']=tag
        sc.camera=c;view(sc,*HERO)
        setup_view(sc,c,(0,0,36.05),94.5)
        filename='Booster23.blend'
    packed();add_notes(fragment)
    bpy.ops.wm.save_as_mainfile(filepath=str(O/filename),compress=True,relative_remap=False)
    print('Saved',filename,flush=True)

