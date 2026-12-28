# Flight 16 at Pad 2

[Open the packed Blender project](Flight16.blend) · [Watch the Studio launch](../Roblox/Review/Flight16.mp4) · [Check the animation](Validation.json)

![Flight 16 launch stack at Pad 2](View_01.png)

This is the full-size exterior assembly. The two vehicles share a centreline 33.5 m south of Tower 2. The Ship’s skirt sits on the 72.30 m booster, with its service face aligned to the retractable head. Both arms start open at 34°. The tower’s standalone animation is available in the [mechanical rig](../Mechazilla/Mechazilla_Tower2.blend).

## Open and play

Use Blender 5.3 or a compatible later release. The file opens in the launch-site camera. Press **Space** to play the mechanical release study. Press **Shift + Left Arrow** to return to the assembled start. Choose a camera in the Outliner and use **Ctrl + Numpad 0** to make it active. The combined file uses 30 frames per second.

| Frame | Action |
| ---: | --- |
| 1 | Inspect the mated stack, the open arms and the connected service hardware. |
| 68–74 | The two booster connections withdraw, then the Ship head retracts. |
| 85 | The clamps begin moving clear of the skirt. |
| 91 | The vehicle lifts away. The service arm starts its swing. |
| 135 | The service arm reaches its parked position. |
| 249–331 | The stack climbs above the launch tower. |

The combined animation covers the launch hardware through the first eight seconds of flight. It keeps the stack upright to make the clearances easy to examine. Use the [Roblox place](../Roblox/Flight16.rbxlx) for exhaust, sound, pitching flight, separation, tumbling, debris and player controls.

## View the assembly

| Cameras | Details |
| --- | --- |
| [01 · Launch site](View_01.png) and [02 · Coast](View_02.png) | Two views of the launch stack against the coast |
| [03 · Catch hardware](View_03.png) and [04 · Mount](View_04.png) | Carriage, arm structure, service connections and hold-downs |
| [05 · Service](View_05.png) and [06 · Looking up](View_06.png) | Ship disconnect and steel-side views |
| [07 · Clearance](View_07.png) and [08 · Operations](View_08.png) | The stack after release and the wider launch complex |
| [09 · Launch tower](View_09.png) and [10 · Apron](View_10.png) | Tower elevation and ground approach |
| [11 · Windward](View_11.png) and [12 · Service face](View_12.png) | Thermal protection and opposite-side hardware |

## Coordinates and editing

Blender uses metres, Z up. In Roblox, each point (x, y, z) becomes 3.5 × (x, z, −y) in studs. The local zero is apron level at the tower. The surrounding low ground is 13.048 m below the apron.

| Landmark at frame 1 | Blender XYZ, metres | Studio XYZ, studs |
| --- | --- | --- |
| Booster root | 0, −33.50, 3.70 | 0, 12.95, 117.25 |
| Ship skirt | 0, −33.50, 76.00 | 0, 266.00, 117.25 |
| Upper service fitting | 0, −28.80, 80.10 | 0, 280.35, 100.80 |
| Ship contacts | ±4.82, −33.50, 114.55 | ±16.87, 400.925, 117.25 |
| Ship tip | 0, −33.50, 128.10 | 0, 448.35, 117.25 |

Select **B23_Booster** or **S43_Ship** to inspect a stage’s animation. Select **MZ_SQD** and **MZ_SQD_Tip** for the two service movements. The 20 **P2_Release** and two **P2_Bqd** meshes have independent actions. Hiding **SB0_Starbase** and **Coast · Terrain** simplifies the viewport. The individual projects keep the alternative LODs, collision files and fracture libraries.

The reopened project was sampled at every frame. The 26 animated objects returned to their original transforms. The largest discrepancy from the modeled stack spacing or lift curve was under 0.02 mm, and the modeled Ship disconnect centres coincided within 0.01 mm. Those are numerical checks of this asset. Photography cannot establish real clearances to that precision.

## Sources and limits

The [SpaceX mission record](https://www.spacex.com/launches/starship-flight-16/) establishes the configuration. The model depicts the preflight exterior. The separate [Ship](../Ship43/References.md), [Booster](../Booster23/References.md), [tower](../Mechazilla/References.md), [mount](../Pad2/Guide.md) and [Starbase](../Starbase/References.md) registers explain version choices, estimates and image references. The positions of mobile equipment, fine mechanical interfaces and much of the terrain are approximate.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The [local plan](../Starbase/Inspection/MapGeometry.json) carries the database attribution. Water coverage uses [U.S. Census Bureau TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html).

The regional land-cover palette and distribution use [ESA WorldCover 2021](https://doi.org/10.5281/zenodo.7254221), remapped and combined with original procedural surface detail. © ESA WorldCover project 2021. Contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 2021 land-cover layer supplies background terrain. The December 2026 references govern the modeled buildings and pad. See the [data license](https://esa-worldcover.org/en/data-access).

