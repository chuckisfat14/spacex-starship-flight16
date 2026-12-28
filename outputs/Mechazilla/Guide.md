# Mechazilla · Starbase Tower 2

[Open the Blender project](Mechazilla_Tower2.blend) · [Watch the 19-second motion test](Previews/Tower2_Motion.mp4) · [Set up Roblox Studio](Roblox/StudioGuide.md) · [Review the evidence](References.md)

**The tower operates independently of either vehicle.** The carriage moves in Z, each arm turns around its own vertical bearing and the Ship quick disconnect swings and telescopes. The model is 146.30 m tall, or 512.05 studs at project scale. The December 2026 Flight 16 configuration governs the visible design. Positions and mechanical dimensions are reconstruction estimates.

![Upper carriage, catch beams, sheaves and adjoining tower steelwork](Previews/Catch.png)

## Inspect the model

Open the project in Blender 5.3 or a compatible later version. It starts with the arms closed and the quick disconnect parked. Press **Space** over the viewport to play the mechanism, or **Shift + Left Arrow** to return to the starting pose. Enable overlays to see the empties. The Text Editor contains a short guide called `00_READ_ME`.

| View | What to check |
|---|---|
| [Full height](Previews/Wide.png) · [Service position](Previews/Tower2.png) | Main columns, chevrons, plated lower faces, plinth and crown |
| [Open arms](Previews/Clear.png) · [Arm detail](Previews/Arms.png) | Independent trusses, rail caps, sliding stops and lower shoes |
| [Carriage](Previews/Carriage.png) | Moving yoke, guide housings, pin joints and drive hardware |
| [Service arm](Previews/Service.png) · [Connection faces](Previews/Couplings.png) | Paired lines, braced elbow, telescopic carrier and Ship connector rings |
| [Access](Previews/Stairs.png) · [Base equipment](Previews/Electrical.png) | Switchback flights, grating, brackets, conduits, cabinets and lamps |

Append **MZ2_Starbase** into a metric Blender scene. Move `MZ_Tower` to position the entire structure. The independent `MZ2_Studio` collection holds cameras and lighting. The launch mount, spacecraft, booster and pad surroundings are separate assets.

### Editable structure

The close-up model has **255 named mesh objects**. Collections 01–03 hold the fixed structure and access decks. Collections 04–07 hold the carriage, left and right arms and pivots. Collections 08–11 hold mechanical details, services, lighting and the quick disconnect. Collection 12 contains alternate collision boxes. Collections 13 and 14 contain lighter visual versions. Collection 15 holds reference empties.

Use the Outliner to select an assembly by its controller. To isolate a single beam inside a shared structural object, select one of its vertices in Edit Mode and use **Select Linked**. Export groups only combine components that follow the same rigid motion. Lower-detail meshes and collision boxes are hidden by default. Keep one visual level visible and leave its control parents enabled.

[Components.csv](Reference/Components.csv) lists every close-up object, collection, controller, material region, origin and triangle count. [Pivots.csv](Reference/Pivots.csv) records all 36 empties at frame 1 in both coordinate systems. [Rig.json](Reference/Rig.json) includes the source members of every game mesh, the control mapping, animation channels, bounding boxes and both collision configurations.

## Drive the mechanism

Each keyed channel has its own cyclic action. Edit those curves in the Graph Editor. For a hand pose, mute the relevant action or curve first. Use the local bearing channels so the journals and trusses rotate together.

| Control | Operation |
|---|---|
| `MZ_Tower` | Parent for placement. The plinth centre at grade is the origin. |
| `MZ_Carriage` | Local Z equals the bearing elevation. The tested operating range is 114.55–132.00 m. |
| `MZ_Pivot_L` and `MZ_Pivot_R` | Local Z yaw. Closed is 0°. Open is −34° on the left and +34° on the right. |
| `MZ_Arm_L` and `MZ_Arm_R` | Separate truss parents carried by the journals. Use the pivots to command movement. |
| `MZ_Sled_L/R` and `MZ_Pusher_L/R` | Sliding guides along each arm. The sample sequence moves the sled −0.88 m and the pusher +1.13 m along local Y. |
| `MZ_Stabilizer_L/R` | Lower contact shoes move 0.32 m outward along local X. |
| `MZ_Ram_L/R` and `MZ_Rod_L/R` | Each actuator housing and rod tracks the opposing pin automatically. |
| `MZ_Hoist_Lines` | A local scale driver keeps the upper endpoint fixed as the travelling block changes height. |
| `MZ_SQD` | Ship quick-disconnect rotation. Engaged is 0°. Parked is −103° about local Z. |
| `MZ_SQD_Tip` | Centre the arm before extending the head. Its local Y travels between −27.60 m retracted and −31.60 m engaged. |

### Animation cues

The first 570 frames form a 19-second loop at 30 fps. Frame 571 duplicates frame 1. Each keyed movement eases into and out of its endpoints. This is a mechanical demonstration, with no recorded mission timing implied.

| Frame | Pose or action |
|---:|---|
| 1 | High catch station. Both rails are closed. Service arm parked. |
| 12–31 | Release both lower shoes. |
| 31–91 | Open the left arm, then start the right at frame 34. |
| 91–121 | Full opening. The vehicle axis is clear. |
| 121–181 | Close the two arms. |
| 181–207 | Seat guides, pushers and lower shoes move into place. |
| 211–301 | Lower the carriage 17.45 m to the service position. |
| 301–345 | Swing the retracted service arm into alignment. |
| 345–361 | Extend the Ship connector 4 m. |
| 361–391 | Connected hold. |
| 391–451 | Withdraw the head by frame 407, then swing the service arm away. |
| 451–541 | Raise the carriage and return the guide hardware. |
| 541–571 | Closed and ready to repeat. |

## Place a vehicle

Blender uses metres, +Z up, and −Y from the tower toward the vehicle. Left is negative X while looking toward the tower from the vehicle. The equivalent Studio coordinates are `(3.5 × X, 3.5 × Z, −3.5 × Y)` in studs. The values below are relative to `MZ_Tower`.

| Marker or point | Blender XYZ · m | Studio XYZ · studs |
|---|---|---|
| `MZ_Rocket_Alignment` at grade | 0, −33.50, 0 | 0, 0, 117.25 |
| `MZ_Carriage_Reference` | 0, 0, 132 | 0, 462, 0 |
| `MZ_Pivot_L/R` at reset | ±5.65, −10.80, 124 | ±19.775, 434, 37.80 |
| `MZ_Contact_L/R` at reset | ±4.82, −33.50, 132 | ±16.87, 462, 117.25 |
| `MZ_Catch_Reference` for Ship 43 | 0, −33.50, 93.45 | 0, 327.075, 117.25 |
| `MZ_Service_Reference` for Ship 43 | 0, −33.50, 76 | 0, 266, 117.25 |
| `MZ_QD_Reference` connected | 0, −28.80, 80.10 | 0, 280.35, 100.80 |
| `MZ_B23_High` for Booster 23 | 0, −33.50, 64.30 | 0, 225.05, 117.25 |

For Ship 43, align the skirt root to `MZ_Rocket_Captured` after both catch pins line up. Its Z coordinate is the current rail height minus 38.55 m. At service, `MZ_SQD_Face` should coincide with the Ship's `S43_SQD`. The connector sleeves are centred at X = ±0.593 m. Keep the Ship attached to its booster during launch and decouple its movement from the carriage.

For Booster 23, set the rail to **129.00 m**, close both arms and leave the service arm parked. Align the booster root to `MZ_B23_Captured`. Its Z coordinate is the rail height minus 64.70 m. At the default 132 m rail setting that moving marker is 3 m higher than the fixed Booster catch marker. The model supports the high catch and service interval. Lowering the booster all the way to its launch deck lies outside the tested travel.

## Choose an export

| FBX | Intended use | Meshes | Triangles | Largest mesh |
|---|---|---:|---:|---:|
| [LOD0](FBX/Tower2_LOD0.fbx) | Walkaround and close shots | 47 | 580,964 | 19,000 |
| [LOD1](FBX/Tower2_LOD1.fbx) | General play | 21 | 73,372 | 16,716 |
| [LOD2](FBX/Tower2_LOD2.fbx) | Distant tower | 19 | 15,384 | 9,404 |
| [Exterior collision](FBX/Tower2_COL_Exterior.fbx) | Compact ground and silhouette collision | 33 | 396 | 12 |
| [Gallery collision](FBX/Tower2_COL_Galleries.fbx) | Access decks and smooth stair ramps | 243 | 2,916 | 12 |
| [Rigid rig](FBX/Tower2_RigidRig.fbx) | Baked hierarchy for 3D animation tools | 255 | 580,964 | 17,708 |

Every visual LOD keeps the same 19 motion groups. Use the supplied Studio controller with one visual FBX. For independent FBX editing, the rigid rig adds the 36 control and alignment nodes. Its coordinates use the same 3.5× conversion as the game files. In Blender, set the animation import offset to **0** to keep the keyed frame numbers. The packed Blender file is the editable metre-scale source.

The atlas uses [base colour](Textures/MZ2_Surface_BaseColor.png), [OpenGL normal](Textures/MZ2_Surface_Normal.png), [roughness](Textures/MZ2_Surface_Roughness.png) and [metallic](Textures/MZ2_Surface_Metallic.png) maps. Each PNG is 4096 × 4096. Repeated parts share UV regions by finish. The Blender material also illuminates the inspection-lamp region. The conventional four-map FBX preserves its colour, while lighting in Studio depends on the scene.

## Validation and limits

All [11 checkpoints](Progress.md) passed separate save and reopen checks. The complete rig returned to its exact starting matrices. Both Blender FBX importers reconstructed the baked contacts to within 0.0001 stud. On the packed vehicles, only the intended bearing faces and quick-disconnect interfaces met the tower. Raising either caught vehicle 1 mm cleared both pads.

The [validation record](Validation.json) separates Blender checks, FBX reimports, measured clearances and offline Luau comparisons. The controller uses anchored geometry. The simulation omits load transfer, cable tension, bearing tolerances and internal machinery. Local overlaps inside the simplified guide and roller housings are possible. Performance and player movement still depend on the target place, client hardware and networking.
