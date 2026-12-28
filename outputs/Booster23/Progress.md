# Booster 23 · Flight 16

**11 of 11 stages checked** · Assembly review complete.

[Booster project](Booster23.blend) · [Breakup library](Booster23_Fragments.blend) · [Model guide](Guide.md) · [Studio guide](Studio/StudioGuide.md) · [Reference register](References.md) · [Validation results](Validation.json)

[Build index](../Build%20progress.md) · [Mission record](https://www.spacex.com/launches/starship-flight-16/) · [Flight 16 gallery](https://www.spacexfrance.com/booster-23-plus-belles-images-capture-starship-16/)

![Three Blender detail levels from close-up to distant](Progress.png)

| Stage | Result |
| --- | --- |
| 1. Dimensions and fit | The 72.30 m envelope and 9 m body passed. Eight closed study meshes establish three fin pivots, the stage plane and 33 engine centres. The tightest nominal nozzle gap is 67 mm. |
| 2. Steel tank sections | Sixteen removable steel sections cover 34 ring courses from the aft joint to the tank crown. All have closed return edges, a full PBR assignment and a separate 24-sided collision proxy. |
| 3. Dome and hot-stage truss | The open truss has 40 struts, 20 paired connections, a 72.30 m flange and a plated dome with 1.10 m of centre clearance to the Ship joint. |
| 4. Three grid fins and catch pads | Three grid fins have radial pivots and open diamond cells with scalloped lower edges. Both catch bars sit at 64.70 m and overlap their Tower 2 rail datums. |
| 5. Four chines and raceway | Two tall and two short chines are separately removable, with the single raceway on the tower side. Lower pipe sections follow their tank joints. |
| 6. Thrust plate and aft skirt | A tapered, shielded thrust plate sits inside the skirt. The five main pipes, 40 junction housings and paired foil-faced disconnects are separate from the engine assemblies. |
| 7. 33 individual Raptor 3 engines | All 33 engines have independent pivots, open bells, collision proxies and named exhaust sockets. The three centre, ten inner and twenty outer meshes have no mutual intersections. |
| 8. Flight 16 exterior details | The serial, upper ribbed band, port faces and crown strip follow the selected reference views. All 60 major components have their own mesh, pivot, assembly and collision proxy. |
| 9. Distance models and collision review | All 60 primary pivots, 33 exhaust sockets and the full 72.30 m profile match in three models. Their triangle counts are 917,912, 135,236, 37,208 from near to far. |
| 10. Separate breakup library | The independent breakup library contains 12 large, 12 medium and 12 small pieces. A hidden example shares those 36 meshes across 288 visual fragments. Each template has its own proxy. |
| 11. Assembly, export and verification | Both packed projects and all six FBXs passed. Ship 43 and Tower 2 each touch the booster only at their intended seats. A 1 mm lift clears both static tests. |

## Alignment in metres

| Datum | Blender coordinates |
| --- | --- |
| Ship interface in booster space | 0, 0, 72.30 |
| Left and right catch seats | ±4.82, 0, 64.70 |
| Booster origin on the launch mount | 0, −33.50, 3.70 |
| Booster origin at catch | 0, −33.50, 64.30 |

The vehicle is shown in intact launch trim. Local dimensions and catch locations are photo-based estimates used for simulation. The lowest central nozzle exits define the origin.
