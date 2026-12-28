# Super Heavy B23 · Flight 16

[Open the booster](Booster23.blend) · [Open the breakup library](Booster23_Fragments.blend) · [Roblox setup](Studio/StudioGuide.md) · [Visual references](References.md) · [Stage checks](Progress.md)

**The booster has 60 independent assemblies.** The Blender master opens with the highest-detail vehicle visible. Its 60 collision proxies, two lighter alternatives and studio cameras are organized separately. The debris templates live in their own project.

[Full vehicle](Review/01_Flight16.png) · [Opposite side](Review/09_Portside.png) · [Detached view](Review/11_Detached.png) · [LOD comparison](Review/12_LODs.png)

![Raptor 3 cluster and lower skirt](Review/02_Raptors.png)

## Choose the right model

| File | Use | Meshes | Triangles | Largest mesh |
| --- | --- | ---: | ---: | ---: |
| [B23_LOD0.fbx](Studio/B23_LOD0.fbx) | Walkaround, close-up and cinematic detail | 110 | 917,912 | 17,600 |
| [B23_LOD1.fbx](Studio/B23_LOD1.fbx) | General play and mid-distance shots | 92 | 135,236 | 5,800 |
| [B23_LOD2.fbx](Studio/B23_LOD2.fbx) | Distant flight and wide views | 86 | 37,208 | 1,920 |
| [B23_Collision.fbx](Studio/B23_Collision.fbx) | Shared primary proxies | 60 | 6,060 | 640 |
| [B23_Fragments.fbx](Studio/B23_Fragments.fbx) | Reusable stock | 36 | 8,180 | 508 |
| [B23_FragmentCollision.fbx](Studio/B23_FragmentCollision.fbx) | Optional fragment boxes | 36 | 432 | 12 |

Use one visual level at a time. The three FBXs share primary names and registration. The Blender alternatives have L1_ and L2_ prefixes to keep every object name unique. Geometry budgets follow [Roblox mesh specifications](https://create.roblox.com/docs/art/modeling/specifications). For a wide shot, LOD2 retains all engines and fins at about 4% of the close-up triangle count.

The independent visual FBXs use Y up and 3.5 studs per metre. For a first Studio import, begin with LOD1 and keep the meshes separate. The optional [Studio controller](Studio/Booster23Controller.rbxmx) restores the pivots, groups the details, sets up the engine sockets and can bind the collision import. See the [Studio guide](Studio/StudioGuide.md) for the full setup.

## Move an assembly in Blender

Use Blender 5.3 or a compatible later version. Move **B23_Booster** to place the vehicle. To separate a unit, select the primary Mesh object listed in [Components.csv](Studio/Components.csv). The detail children and matching proxy follow its transform. For a fin, the circular bearing on the tank stays on the tank. The grid, shaft and lifting bar follow the fin.

| Assembly | Primary count | Included work |
| --- | ---: | --- |
| Barrel | 16 | 34 stainless ring courses with thin closed returns, material welds and segmented detail |
| Staging | 2 | Forward dome and integrated open frame with 40 tapered struts |
| Fins | 3 | Two lateral catch fins and one rudder, all with open diamond grids |
| Chines and raceway | 5 | Two tall chines, two short chines and one upper raceway |
| Aft | 1 | Two additional ring courses, skirt, shielded thrust plate, mount collars, conduit band and service plates |
| Engines | 33 | Three central and ten inner steering units, plus twenty fixed outer units |

The **B23_SuperHeavy** collection holds the close-up vehicle. Toggle the monitor and render icons together when switching to **B23_LOD1** or **B23_LOD2**. Enable **B23_Collision** to inspect the low-detail envelopes. They are hidden from the camera by default. The **B23_Studio** collection holds ten named views and a neutral lighting rig. Each camera's output_pixels custom property gives its intended aspect ratio. Render the active camera to inspect the PBR response.

The applied object scales are 1 in the metric Blender source. The FBX hierarchy carries its coordinate conversion on the root. Compose parent transforms when reading raw mesh data. The full [Booster23.json](Studio/Booster23.json) manifest includes both coordinate systems, visual bounds, mesh owners, primary pivots, source keys, surface maps and LOD assignments. [Nozzles.csv](Studio/Nozzles.csv) lists all 33 exits. Slot numbers identify objects in this project and carry no claim about engine serials.

## Alignment

Blender uses metres with Z up, +Y toward the tower and +X to the right when viewed from −Y. The Studio conversion is (3.5x, 3.5z, −3.5y) in studs. The lowest central exits define the booster origin. Angles start at the rudder on −Y and increase toward +X.

| Datum | Blender metres | Studio studs |
| --- | --- | --- |
| Ship seat in booster space | (0, 0, 72.30) | (0, 253.05, 0) |
| Left and right contacts in booster space | (±4.82, 0, 64.70) | (±16.87, 226.45, 0) |
| Launch position of booster origin | (0, −33.50, 3.70) | (0, 12.95, 117.25) |
| Catch position of booster origin | (0, −33.50, 64.30) | (0, 225.05, 117.25) |
| Nominal body diameter | 9.00 | 31.50 |
| Lateral grid fin span | 17.28 | 60.48 |

Both side fins rotate about radial X shafts. The rudder rotates about the radial Y shaft. The Blender property shaft_axis gives each direction. Each engine pivots 2.60 m above its own exit. B23_Exit_01 through B23_Exit_33 face along local −Z. No effects, fuel logic or active physics are built into the flight meshes.

## Surface sets

The two Blender projects each embed the original twelve PNG maps and their studio lighting. Preserve the [Textures](Textures/) folder beside [Studio](Studio/) when moving FBXs. Each visual mesh has one material, a single normalized UV channel and a source key. Detail hardware deliberately reuses swatches in trim atlases. Those UVs are intended for tiled PBR detail and do not form a unique lightmap unwrap.

| Set | Resolution | Surface content |
| --- | --- | --- |
| B23_Shell | 4096 × 4096 | Brushed stainless, roll waviness, weld beads and fine spot welds |
| B23_Structure | 2048 × 2048 | Graphite, bare steel, foil, ribbing, dark recesses and the B23 marking |
| B23_Raptor | 2048 × 2048 | Bell exterior, axial inner lining, lighter rim band and upper equipment |

BaseColor is sRGB. Roughness and Metallic are linear grayscale. Normals are tangent-space OpenGL. Use a reflective environment to see the metal response. The renders show neutral studio lighting. [Roblox texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)

## Breakup library

Open [Booster23_Fragments.blend](Booster23_Fragments.blend) to browse 12 large, 12 medium and 12 small pieces at their actual scale. The classes range from 2.10–4.20 m, 0.94–1.76 m and 0.21–0.51 m respectively along the longest modeled dimension. Every piece has a centered origin and an optional box proxy. Each class includes twisted hull cuts, seam strips, folded flanges, grid pieces, conduit bundles, broken tubular members, pieces of the chines, arc bands, junctions and bell fragments.

The **B23_Example_288** collection demonstrates linked reuse with 24 large, 72 medium and 192 small pieces. To view it, hide **B23_Fragments** and enable the example in the viewport and renderer. The collection is a static illustration for staging a fictional breakup. The stock FBX contains only the 36 masters. Use non-colliding copies for the smaller particles and reserve physics for chosen pieces.

[Stock arrangement](Review/13_Library.png) · [288-instance example](Review/14_Breakup.png) · [Placement data](Studio/Fragments.json)

## Inspection results

- Both packed Blender files reopened with all twelve maps matching their original PNGs byte for byte. Moving each of the 60 primaries carried its own detail children, proxy and assigned markers.
- All six FBXs passed a binary transform check and an independent Blender reimport. Every imported triangle has nonzero geometric and UV area. The most detailed version contains 8,107 individually closed solids across 110 visual meshes. Joined hardware can overlap at assembly interfaces.
- Ship 43 and the hot-stage flange touched at 76.00 m. The two lifting bars met their Tower 2 rails at 129.00 m. In both Blender tests, lifting the upper object by 1 mm cleared all contact pairs. These are static pose tests.
- Local model checks, Luau tests and measured errors are in [Validation.json](Validation.json). The [reference register](References.md) identifies the fitted dimensions, omitted details and differences between the reference vehicles.

## Inspection views

[Hot-stage dome](Review/03_HotStage.png) · [Grid layout](Review/07_Fins.png) · [Catch bar](Review/04_CatchBar.png) · [B23 serial and aft conduits](Review/05_Serial.png) · [Nozzle plan](Review/06_Nozzles.png) · [Engine manifolds](Review/08_Manifolds.png) · [Upper belt](Review/10_UpperBelt.png)
