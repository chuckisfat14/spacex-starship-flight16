# Ship 43 · Starship V3

[Blender vehicle](Ship43.blend) · [Blender fragments](Ship43_Fragments.blend) · [Staged checks](Progress.md) · [References](References.md) · [Validation data](Validation.json)

**Select `S43_Ship` to move the assembled upper stage.** The aft sill centre is the origin. Blender uses metres with +Z up, +Y toward Tower 2 and X through the left and right bearings. A point (x, y, z) becomes (3.5x, 3.5z, −3.5y) in Roblox studs. The model is 52.10 m high and the steel barrel is 9 m across. With the aft flaps deployed, the geometry spans 16.568 m including edge trim.

[Steel face](Review/Ship_43.png) · [Windward face](Review/Shield_profile.png) · [Forward flaps](Review/Forward_flaps.png) · [Identification](Review/Nose_detail.png) · [Service equipment](Review/Aft_detail.png) · [Thermal protection](Review/Heat_shield.png) · [Engine bay](Review/Propulsion.png)

![The six engine exits and open aft skirt](Review/Propulsion.png)

## Edit in Blender

The master opens on `S43_Flight`. Press **Numpad 0** for its selected camera. The numbered cameras frame the two sides, nose, shoulder, aft section and engines. The packed materials can also be edited from the [texture folder](Textures).

- Select a primary mesh to move its attached details. Each of the 50 primaries owns a corresponding wireframe proxy in `S43_Proxies`. Enable the collection to check it. The [pivot table](Studio/S43_Pivots.csv) gives names, origins and proxy pairings.
- The 21 courses include two skirt sections. Eight independently removable nose pieces complete the body. Four flaps turn about shaft origins in Axis Angle mode. Four fixed fairings stay on the hull. Six independent engine mounts carry the exits. The remaining pieces are the thrust deck, payload door, paired raceways, paired contact pads and service unit.
- The ceramic mesh batches contain 18,324 disconnected solid tile islands. Select a linked island with **L** in Edit Mode to inspect or separate it. Grouping by structural owner keeps the number of game objects manageable.
- To inspect a lower resolution, hide the flight group for both viewport and render, enable `S43_Distance`, then enable one child level. All 50 owner names and pivots survive the change.

## Roblox Studio exports

Use **Studs** as the import unit, keep the scene origin and import separate meshes. Select Y up if the importer asks about the exported axes. Disable uploading for local review. The FBX vertices already include the stud conversion. The imported height should be approximately **182.35 studs**, with a barrel diameter of 31.5 studs. See the [Roblox 3D Importer](https://create.roblox.com/docs/studio/importer).

| Package | Meshes | Triangles | Largest mesh |
| --- | ---: | ---: | ---: |
| [LOD0 · close inspection](Studio/S43_LOD0.fbx) | 242 | 987,800 | 15,680 |
| [LOD1 · general play](Studio/S43_LOD1.fbx) | 124 | 114,908 | 5,436 |
| [LOD2 · distance](Studio/S43_LOD2.fbx) | 123 | 44,236 | 1,532 |
| [Vehicle proxies](Studio/S43_Collision.fbx) | 50 | 4,376 | 212 |
| [Fragment library](Studio/S43_Fragments.fbx) | 36 | 7,364 | 576 |
| [Fragment proxies](Studio/S43_FragmentCollision.fbx) | 36 | 432 | 12 |

Each mesh uses one of four 2048² sets named **Steel**, **Ceramic**, **Fittings** and **Nozzles**. Assign BaseColor to ColorMap, Normal to NormalMap, Roughness to RoughnessMap and Metallic to MetalnessMap. The normals use tangent space. Keep color in sRGB and the other three maps in data space. The local game uses smaller copies during play.

[Assembly data](Studio/S43_Assembly.json) records the owner, mesh origin, bounds, material, source key and engine exit positions. For a Studio part recentered by import, its rest pivot relative to its centre is `pivot_studs − center_studs` in the exported axes. Keep decorative collision off. Use the corresponding dedicated proxy when moving a part independently.

| Interface | Local Blender position, metres |
| --- | --- |
| Catch surfaces | (−4.82, 0, 38.55) and (+4.82, 0, 38.55) |
| Service face centre | (0, 4.70, 4.10) |
| Ship base above grade in launch trim | (0, −33.50, 76.00) in the tower frame |
| Ship base at high catch | (0, −33.50, 93.45) in the tower frame |

## Breakup

The [fragment project](Ship43_Fragments.blend) and [gallery](Review/Fragment_gallery.png) contain twelve shapes per size class. The [placement file](Studio/S43_Fragments.json) includes 360 example instances. Place the library in storage and spawn copies on impact. The game also replaces most barrel rings with torn skin panels so that the wreckage has bent edges. Its lightweight playback controls motion locally. An individual tile never needs a live physics body.

The [reference notes](References.md) distinguish published dimensions from estimates. The test records describe these digital assets and their fit at the given transforms.

