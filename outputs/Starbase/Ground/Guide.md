# Boca Chica ground materials

The [local and portable places](../../Roblox/Guide.md) both assemble close ground detail at runtime. These are the unscaled, 1024 × 1024 PNG sources. For Blender, use sRGB for Base Color and non-color data for the other maps. Feed Normal through a tangent-space Normal Map node. All eight surfaces are dielectric.

| Surface and base color | Nominal repeat | Data maps |
| --- | ---: | --- |
| [Dune](Textures/Dune_BaseColor.png) | 7.31 m | [Normal](Textures/Dune_Normal.png) · [Roughness](Textures/Dune_Roughness.png) · [Metallic](Textures/Dune_Metallic.png) |
| [Prairie](Textures/Prairie_BaseColor.png) | 6.70 m | [Normal](Textures/Prairie_Normal.png) · [Roughness](Textures/Prairie_Roughness.png) · [Metallic](Textures/Prairie_Metallic.png) |
| [Scrubland](Textures/Scrubland_BaseColor.png) | 6.30 m | [Normal](Textures/Scrubland_Normal.png) · [Roughness](Textures/Scrubland_Roughness.png) · [Metallic](Textures/Scrubland_Metallic.png) |
| [Lawn](Textures/Lawn_BaseColor.png) | 6.15 m | [Normal](Textures/Lawn_Normal.png) · [Roughness](Textures/Lawn_Roughness.png) · [Metallic](Textures/Lawn_Metallic.png) |
| [Fill](Textures/Fill_BaseColor.png) | 9.16 m | [Normal](Textures/Fill_Normal.png) · [Roughness](Textures/Fill_Roughness.png) · [Metallic](Textures/Fill_Metallic.png) |
| [Shell](Textures/Shell_BaseColor.png) | 6.25 m | [Normal](Textures/Shell_Normal.png) · [Roughness](Textures/Shell_Roughness.png) · [Metallic](Textures/Shell_Metallic.png) |
| [Apron](Textures/Apron_BaseColor.png) | 6.31 m | [Normal](Textures/Apron_Normal.png) · [Roughness](Textures/Apron_Roughness.png) · [Metallic](Textures/Apron_Metallic.png) |
| [Road](Textures/Road_BaseColor.png) | 6.73 m | [Normal](Textures/Road_Normal.png) · [Roughness](Textures/Road_Roughness.png) · [Metallic](Textures/Road_Metallic.png) |

The original [coastline and streets](../References.md) determine where surface patches go. Triangles follow the city paving and coastal meshes. Near the camera, the client recycles tufts of grass and small stones. Grading, individual plant locations, sand grains, pebbles, shell pieces, road wear and aggregate are visual estimates. No additional terrain collision is introduced.

## Studio

[GroundDetail](../../Roblox/Source/GroundDetail.luau) streams nearby lots. A detail patch fades into the mapped surface over distance. The full place indexes 1,550 lots. The lighter coast and street meshes in Portable use 966. On clients that accept the combination of static texture data and procedural meshes, the material can use additional roughness and normal maps. The tested build rejected this combination, so it displays base color with baked fine shading and the near-field geometry. Portable reduces the color maps to 512 pixels. Original vehicle and satellite materials have a separate path.

The eight materials and individual geometry clusters are created for this scene. The [map credits](../README.md) apply to the underlying site layout.
