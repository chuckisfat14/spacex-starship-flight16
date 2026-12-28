from tower_look import *
def build():
    assert (AUDIT/'clearance.json').is_file()
    s=scene();s.frame_set(1)
    setup_scene()
    s.frame_set(1)
    for n in [x for x in bpy.data.images if x.name.startswith(ATLAS)]:
        assert tuple(n.size)==(4096,4096)
        n.pack()
    assert len([n for n in bpy.data.images if n.name.startswith(ATLAS) and n.packed_file])==4
    root=get('MZ_Tower')
    root['guide']='Open the Text Editor and read 00_READ_ME. The 571st frame repeats frame 1.'
    data=bpy.data.texts.new('00_READ_ME')
    data.write("""TOWER 2    |    STARBASE    |    FLIGHT 16
December 2026 external reconstruction. No craft, pad mount or launch scenery is embedded.

Press Space over the viewport to play. Shift + Left Arrow returns to frame 1.
Frames 1 through 570 form a 19 second loop. Frame 571 repeats the start.
The animation demonstrates joint motion and handoff alignment. Its timing is illustrative.

Frame      1     Reset. Upper station. Arms closed. Service arm parked.
          91     Arms open with independent local Z pivots.
         181     Both seats close.
         211     Descent begins.
         301     Lower station. Service arm swings toward the parked craft.
         361     Service face engages. Ship base at world Z 76 m.
         391     Retract the head, then stow the arm.
         451     Carriage ascends.
         541     Upper station again.

MZ_Tower is the world parent. MZ_Carriage moves vertically.
MZ_Pivot_L and MZ_Pivot_R drive the vertical journals.
MZ_Arm_L and MZ_Arm_R group their own independent trusses.
MZ_SQD drives the service-arm yaw. MZ_SQD_Tip slides in local Y.
The hood, rod end and hoist lines follow their anchors automatically.
The rig uses plain parent transforms, locked tracking and a single local Z scale driver.
Edit the keyed channels in the Graph Editor. Mute each action before hand posing.
Controls have individual cyclic actions. Preserve their local axes.

Show overlays to expose interface datums. Hide overlays for a clear model view.
MZ_Rocket_Captured and MZ_B23_Captured move with the carriage.
MZ_Contact_L and MZ_Contact_R move with each arm.
MZ_SQD_Face travels with the quick-disconnect head.
The fixed vehicle centerline is (0, -33.50) in Blender metres. +Z is up.

For the assembly file append collection MZ2_Starbase only.
The separate MZ2_Studio collection contains just cameras and illumination.
The visible model is the selectable LOD0 source.
12 contains separate collision boxes. 13 and 14 contain optimized mesh sets.
Use the FBX files to choose a single game LOD. The four PBR maps are packed here.

Dimensions and mechanical packaging are estimates. See the accompanying guide.
""")
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='TEXT_EDITOR':a.spaces.active.text=data
    bpy.context.view_layer.update()
