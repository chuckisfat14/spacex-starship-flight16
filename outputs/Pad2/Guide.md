# Pad 2 launch mount

[Blender source](Pad2.blend) · [Studio FBX](Pad2.fbx) · [Component positions](Pad2.json) · [Fit checks](Validation.json)

![The mount and the base of B23](../LaunchSite/View_04.png)

The launch table bridges the two outlets of the flame trench. The table, walls, service bunker and headers share the Tower 2 origin. The Blender model is in metres with Z up. Its vehicle axis passes through **(0, −33.50)**. The FBX uses studs, Y up, with **3.5 studs per metre** already applied. At launch, place the B23 root at (0, 12.95, 117.25) in Studio.

## Moving hardware

The 36 meshes include 20 independently pivoted clamps, two moving booster connections and 14 fixed pieces. Each mesh has a row in the component file with its source keys, group, triangle count and pivot in metres. In the complete scene, the heads slide away first. The clamps shift outward, then rotate around their individual tangential axes. The simplified motion leaves room for the rising skirt.

- See [the Blender assembly](../LaunchSite/Flight16.blend) from frames 68 to 135 for the service arm, heads, clamps and liftoff together.
- The [Studio rig](../Roblox/Source/Rig.luau) uses the same axes and release travel. The 20 clamps are named `P2_Release_00` through `P2_Release_19`. The heads are `P2_Bqd_L` and `P2_Bqd_R`.
- The raised apron, deck and trench collision volumes belong to the [city site](../Starbase/Inspection/Collision.json). Use the visible mount with that site. Keep the 36 decorative meshes out of collision in the intact assembly.

The launch-table atlas uses four 2048 × 2048 PNG maps. [Base color](Textures/Pad2_BaseColor.png) is in sRGB. Use data space for [normal](Textures/Pad2_Normal.png), [roughness](Textures/Pad2_Roughness.png) and [metallic](Textures/Pad2_Metallic.png). The normal map is tangent space.

## Visual sources

| Key | Reference and use |
| --- | --- |
| P2A | [SpaceX V3 and Pad 2 changes](https://www.spacex.com/updates/starship-testing-may-2026) for the redesigned hold-downs, split exhaust path and top deck. |
| P2B | [RGV aerial photographs](https://www.ixbt.com/news/2026/01/17/starship-mechazilla-starbase.html) and the [December stack views](https://www.space.com/space-exploration/launches-spacecraft/spacex-stacks-starship-megarocket-ahead-of-flight-16-double-catch-mission-photos) for the mount silhouette, apron, service equipment, bunker and relative placement. |
| P2C | [Pad 2 design comparison](https://starpath.global/news/starbase-pad-2-design-advancements-from-pad-1/) and [first-launch photographs](https://starpath.global/news/spacexs-new-starship-pad-readies-for-first-launch/) for the arrangement of 20 clamps, the two booster connections, trench and service structure. |
| B23 | [Booster 23 interface notes](../Booster23/References.md) for matching the lower skirt and connections. |
| Site | The [city register](../Starbase/References.md) documents the geographic plan and its date. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). |

The supplied older aerial photos show a raised circular table on legs. The Flight 16 model uses the trench and bridge arrangement of Pad 2. Visible proportions, beam sections, service line routes, moving clearances and timing are estimates for the simulation. Concealed mechanisms and exact actuator strokes are unresolved.

## Verification

The 36 meshes have 105,484 triangles in total. The largest has 13,216. Blender reimport of the FBX preserved all mesh names, triangle counts, material and pivots. A triangle intersection test compared 62 lower booster meshes with the fixed hardware and sampled 32 poses of the 22 moving parts. It found no intersections at those samples. The test checks this model at specific poses and does not certify physical hardware.

