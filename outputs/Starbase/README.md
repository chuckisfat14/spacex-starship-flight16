# Starbase, Texas

**December 2026 exterior scenery for Flight 16**  
Start with [Explore.html](Explore.html) to tour 23 rendered views and compare them with the street plan. Open [Starbase.blend](Starbase.blend) for the editable city, the surrounding coast, collision solids and 29 camera positions.

![Production campus and village](Views/01_Production_campus.png)

## Where to find the rocket

The standalone city contains the raised Pad 2 apron and its approaches. It intentionally leaves room for the separate mount, tower, Booster 23 and Ship 43. The **combined Flight 16 project** and the **Roblox experience** include those assemblies. Pad 1 appears under reconstruction. The display vehicles at the Rocket Garden are simplified historical exhibits.

The city follows a late December exterior layout while the moving hardware and launch activity follow Flight 16. The [reference register](References.md) explains changes between versions and identifies which details are estimated. The scenery has no private interiors. The water line, equipment positions and construction work are approximate.

## Scales and coordinates

- Each Blender unit is one metre. X runs east, Y north and Z up.
- The origin is the Pad 2 tower centre at apron level. The launch stack centre is at **(0, −33.5)** metres in plan. The typical surrounding grade is **−13.048 m**.
- For a Blender point (X, Y, Z), the matching Roblox position in studs is **3.5 × (X, Z, −Y)**. The FBX files already carry this conversion.
- The modeled corridor spans about **11.75 km** east to west and **5.71 km** north to south. Travel along State Highway 4 connects the coast, production site and western districts.

## Editable Blender project

The project was built and reopened in Blender 5.3. The texture maps, coastal materials and sky are packed into the file. The opening camera looks toward the production halls from the Sanchez side. For another view, select a camera in **SB_Views** and press **Ctrl + Numpad 0**.

| Collection | What it contains |
| --- | --- |
| SB0_Starbase | Full city with independent building shells, major façades, district detail groups and roads |
| SB1_Starbase | Medium version with simplified equipment, fewer vegetation meshes and reduced small details |
| SB2_Starbase | Distant version retaining the major industrial silhouettes and road network |
| SB_Setting | Shared coastal terrain and scrub from the integrated game |
| SB_Collision | Hidden wire shapes aligned with the Roblox collisions |
| SB_Views | Inspection cameras and morning illumination |

To compare detail levels, disable the current city collection and enable a single alternate. Use the monitor column for the viewport and the camera column for rendering. The terrain stays visible. Each city mesh records its district, role, origin and reference tags in Custom Properties.

## Studio and exports

The delivered Roblox places include the city. No separate import is needed for normal playback. A city client chooses between district models by camera distance. Each of the sixteen districts swaps as one group. The simulation clock on the office lawn reads the flight playback time.

| Model | Blender meshes | Studio meshes | Triangles |
| --- | ---: | ---: | ---: |
| [Full detail](Studio/City_LOD0.fbx) | 2,406 | 148 | 1,506,738 |
| [Medium](Studio/City_LOD1.fbx) | 1,947 | 95 | 402,356 |
| [Distant](Studio/City_LOD2.fbx) | 948 | 51 | 57,372 |

These totals exclude the separately shared shoreline. Each export preserves the original assembly placement while grouping nearby pieces into one-material meshes. The largest export mesh is **17,740 triangles**. The source objects behind each FBX mesh are recorded in [Assemblies.csv](Inspection/Assemblies.csv).

The local place uses all three levels and the full 4096² base-colour map. The portable place builds the distant and medium versions from embedded geometry and uses a 1024² colour image. Their visible detail therefore differs. Full PBR shading is available in the Blender file and the [texture folder](Textures/).

If importing an FBX separately, retain its component offsets and choose only one level at a time. Verify a 100 m Mega Bay against a 350-stud height before combining separate assets. Keep render geometry noncollidable when using the supplied collision data. A separate ground surface is needed outside the city meshes. The integrated game already supplies it.

### Reusable materials

The city uses one 8 × 8 atlas with 64 finishes. Base colour is sRGB. Use non-colour data for the tangent-space normal, metallic and roughness textures. The [atlas key](Inspection/Atlas.csv) lists each cell from the top left. UVs intentionally reuse these cells across independent faces.

[Base colour](Textures/Starbase_BaseColor.png) · [Normal](Textures/Starbase_Normal.png) · [Metallic](Textures/Starbase_Metallic.png) · [Roughness](Textures/Starbase_Roughness.png)

## Build and validation

Twenty control shapes established the initial plan. Every subsequent modeling stage checked dimensions, origin, mesh identity, closed geometry, material, UVs and reference tags before the next checkpoint. The control shapes are excluded from the final project.

| Stage | Scope | Full-detail triangles | Proxy solids |
| --- | --- | ---: | ---: |
| 2 | Surface atlas, roads and planted verges | 387,234 | 252 |
| 3 | Boca Chica blocks and trailer courts | 320,888 | 405 |
| 4 | Civic buildings, parking and west district | 204,324 | 416 |
| 5 | Starfactory and offices | 58,572 | 48 |
| 6 | Assembly halls and Sanchez | 162,892 | 297 |
| 7 | Launch apron, Starhopper and tank farms | 141,148 | 218 |
| 8 | Pad 1 reconstruction | 65,820 | 77 |
| 9 | Massey’s test grounds and boundary details | 165,860 | 148 |

The last two stages built and checked the three FBX models, then converted them to the Studio assemblies. All three round trips preserved triangle counts. The largest measured size, pivot or centre discrepancy was under **0.003 studs**. The nine walk destinations cleared the city proxies and follow-camera sightlines. Collision uses **1,861 simplified solids**. Decorative fences, loose stock and small plants are not individually simulated.

- [Validation results](Inspection/Validation.json) include per-stage counts, image checks, Blender archive inspection and Studio packaging metrics.
- [Districts](Inspection/Districts.csv) and [FBX batches](Inspection/FBX.csv) give render budgets, bounds and pivots.
- [Collision.json](Inspection/Collision.json) gives metres and exact Studio transforms in row-major order. Cylinders use local Z in Blender and local X in Roblox.
- [Destinations.csv](Inspection/Destinations.csv) lists walk and drone positions from the integrated place.
- [Control points](Inspection/ControlPoints.json) and [map geometry](Inspection/MapGeometry.json) provide the local plan. These approximate coordinates are for scene alignment.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Terrain includes [U.S. Census Bureau TIGER/Line area water](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html). See [References.md](References.md) for the dated evidence and limitations.

