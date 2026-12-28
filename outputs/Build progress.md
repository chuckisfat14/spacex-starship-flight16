# Flight 16 · Build progress

The three launch assemblies completed all 11 stages independently. The logs below describe the saved geometry checks and exports.

- [Ship 43 · stage log](Ship43/Progress.md)
- [Mechazilla Tower 2 · stage log](Mechazilla/Progress.md)
- [Super Heavy Booster 23 · stage log](Booster23/Progress.md)
- [Starbase city · staged geometry and inspection](Starbase/README.md)
- [Pad 2 · release hardware and clearance](Pad2/Guide.md)
- [Tower breakup · section and fragment tests](Mechazilla/Destruction/Guide.md)
- [Integrated Blender assembly · 331 frames](LaunchSite/Guide.md)
- [Studio · live physics, replay and exploration](Roblox/Guide.md)

## Shared alignment

Blender uses metres and Z up. The lateral axis is X. The tower is on the positive Y side of the Ship. In Roblox, a Blender point (x, y, z) becomes (3.5x, 3.5z, −3.5y) in studs.

| Ship landmark | X, Y, Z in metres |
| --- | --- |
| Skirt origin | 0, 0, 0 |
| Nose tip | 0, 0, 52.10 |
| Left contact | −4.82, 0, 38.55 |
| Right contact | 4.82, 0, 38.55 |
| Quick disconnect face | 0, 4.70, 4.10 |

The interface coordinates are photo-based estimates. The [tower fit checks](Mechazilla/Validation.json) cover the Ship and booster contact points in their catch poses. The [combined scene checks](LaunchSite/Validation.json) cover the connected Ship service face and stack positions throughout the release. These checks establish agreement between the models. Actual hardware clearances remain unknown.


## Recovery and rider update

The same launch assemblies now support the return and servicing sequence in Studio. Both sets of contact attachments were checked throughout their travel. The [modular transporter](Transport/Guide.md) uses the same eight source meshes as the two Studio editions. Its [round-trip checks](Transport/Validation.json) cover axle counts, pivots, materials and geometry. The [game checks](Roblox/Review/Checks.md) cover the companion flight simulation, character, instrument and lighting work.

## Payload and flight viewer

The [Starlink V3](StarlinkV3/Guide.md) delivery uses the same primitives as the in-game payload. Both FBX variants were re-imported and their dimensions, materials, UVs and triangle counts checked. The source file contains four separate meshes, including two arrays with their pivots on opposite edges of the body.

The [nearby terrain](Starbase/Ground/Guide.md) uses eight textured surfaces, locally placed grass and stones. The [viewer](Roblox/Guide.md) now has free orbit, zoom, pan, recentering and independent stage selection. The [flight reference table](Roblox/References.md) distinguishes real mission times from the game clock.
