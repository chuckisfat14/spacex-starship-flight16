# Booster 23 ground convoy

[Open the Blender assembly](Transport.blend) · [Import the FBX](Transport.fbx) · [Texture maps](Textures/) · [Round-trip checks](Validation.json)

![Carrier on two self-propelled modular platforms](Stand.png)

## Use the assembly

The scene uses metres, with +Z up and −Y forward. **BTR_00** moves the entire carrier. **BTR_01** moves the levelling platform and circular stand. Rotate the steering empties around local Z and roll their child axles around local X. Each axle has four tires. The two trucks share a level upper deck. The lead patrol, pilot truck and rear patrol each have their own root. Their positions in this file show a straight segment for inspection.

The FBX contains 103 mesh objects with 91,844 triangles in total. The wheel banks and escort axles reuse source meshes. Blender includes four cameras and a separate light stage. The FBX omits the floor, lights and cameras. The four packed texture maps also appear as PNGs under **Textures**. Some importers require manually reconnecting the normal, metallic and roughness maps.

| Reference | Game model dimensions |
| --- | ---: |
| Outside carrier width | 12.407 m |
| Overall carrier length | 16.934 m |
| Axle spacing on each platform | 1.26 m |
| Height of booster model origin above road | 2.96 m |
| Height of skirt seating surface | 6.21 m |
| Highest work light | 8.013 m |

![Independent wheel banks and running lights](Axles.png)

## See it in motion

In [the Studio place](../Roblox/Flight16.rbxlx), press **F5**, then choose **Scenes → Unload and transfer**. Watch the service connections retract, the two arms slew, the skirt settle on the stand and the green lights come on. **Convoy to Mega Bay 1** starts at the end of that transfer. Cycle **Auto cam** to **Booster** to follow the load while the automatic camera cuts to orbit.

[Convoy.luau](../Roblox/Source/Convoy.luau) positions the wheel banks, running lights, lift posts and escorts. [Road.luau](../Roblox/Source/Road.luau) defines the centreline at Starbase. [RoadTime.luau](../Roblox/Source/RoadTime.luau) compresses the road trip in the film. Steering angles follow the tangent at each axle. Height compensators keep the load vertical on the pad ramp.

![White pilot truck](Escort.png)

## Reference and limits

[SpaceX’s Flight 16 transport sequence](https://x.com/SpaceX/status/2135446949251985744) shows the arm transfer, dark stand, bright handrails, vehicle lighting, leading pickups and the night haul. The [Booster 23 history](https://starshipdesk.com/v/B23/) supplies the offload, lift and return order. This is an exterior reconstruction. The axle count, working heights, escort spacing, small fittings and lighting intensity are visual estimates. The trucks follow a reconstructed route to the apron outside Mega Bay 1. The scene ends there without opening a bay or entering a building.

The road and yard alignment use the project's [Starbase survey](../Starbase/References.md). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The reconstructed route and the local apron paths are included with the project.

![Convoy in a straight inspection layout](Convoy.png)

