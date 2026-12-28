# Starlink V3 | Flight 16

[Blender source](StarlinkV3.blend) · [Extended FBX](StarlinkV3.fbx) · [Stowed FBX](StarlinkV3_Stowed.fbx) · [2048 px PBR maps](Textures/) · [Geometry checks](Validation.json) · [Watch deployment in Studio](../Roblox/Review/Deployment.mp4)

![Twin roll-out blankets](Deployment.png)

[SpaceX reports that Ship deployed 24 V3 satellites and established contact with all of them.](https://www.spacex.com/launches/starship-flight-16/) Open **Scenes → Starlink deploy** in [either Studio edition](../Roblox/Guide.md) to follow the launch from the dispenser. The counter changes as the trailing edge clears the exterior. Pause on an exit and select **Free cam** to inspect the slot. Select **S43 ⇄** to switch stages. Choosing the chapter again returns to the deployment cameras.

## Model

[Starlink’s V3 hardware description](https://starlink.com/us/updates/starlink-version-3-satellites) establishes six optical links, four quad-band backhaul antennas, a phased array, and flexible photovoltaic blankets assembled from four 19 m lengths. The body width, individual panel shapes, placement of terminals, colors, seams, roll-out speed and interconnects are visual estimates. The 43.7 m span is a measurement of this model.

| Part | Triangles | Placement |
| --- | ---: | --- |
| V3_Bus | 3,948 | Main frame, radio deck, optical terminals, blanket cassettes and edge fittings |
| V3_OptionalImager | 260 | Detachable camera with two light housings |
| V3_Array_L | 816 | Left blanket with its origin at the cassette |
| V3_Array_R | 816 | Right blanket with its origin at the cassette |

The [photograph looking back at Ship](https://cdn.mos.cms.futurecdn.net/pDwfBfyJwbZgUHLEXXYruF.png) and [flight coverage](https://www.space.com/news/live/spacex-starship-flight-16-live-updates-december-22-2026-starship-launch-double-landing-attempt) informed the optional inspection package. Three of the 24 units carry it. Positions 6, 13 and 21 are illustrative. Both FBX files show the camera variant. Remove the imager child for a standard bus.

Blender uses metres and Z up. FBX files use Y up and 3.5 studs per metre. With the imager, the stowed model is 5.73 × 3.945 × 0.3025 m and the deployed version spans 152.95 studs. The two solar arrays can be scaled along local X at their root. The folded blankets are represented by side cassettes. For edits, select a linked solid in Blender Edit Mode. Each object uses one shared material and a single UV set. The packed maps and [external copies](Textures/) use sRGB color with non-color normal, metallic and roughness data.

![Stowed optical variant](Stowed.png)
![Forward edge terminals](Optics.png)

## Deployment evidence

The published [mission timeline](https://www.spacex.com/launches/starship-flight-16/) schedules the deployment window from T+00:34:47 to 01:15:10. The game's clock covers a much shorter interval. The following stills constrain the progression. Intermediate releases are interpolated.

| SpaceX coverage | Visible count | Time on the game clock |
| --- | ---: | ---: |
| [Early deployment](https://x.com/SpaceX/status/2135132957543161906) · [frame at 00:43:59](https://starshipdesk.com/media/videos/x-2135132957543161906-1-poster.jpg) | 2 | 01:31.0 |
| [One hour](https://x.com/SpaceX/status/2135137118473035847) · [frame at 01:00:02](https://starshipdesk.com/media/videos/x-2135137118473035847-1-poster.jpg) | 11 | 01:49.5 |
| [Rack empty](https://x.com/SpaceX/status/2135140756843069584) · [frame at 01:14:42](https://starshipdesk.com/media/videos/x-2135140756843069584-1-poster.jpg) | 24 | 02:06.5 |

The dark diagonal framing, bright rollers, stacked spacecraft, wiring and follower are based on the interior shots. The door motion uses [observed earlier hardware](https://ringwatchers.com/article/ship-pez-dispenser) and the [revised electric system](https://ringwatchers.com/article/s33-pez) as a guide. Public imagery did not establish the exact Flight 16 actuator travel, ejection forces or attitude history. Each release follows a scripted path. Distant spacecraft fade out to bound the number rendered.

The [payload module](../Roblox/Source/Payload.luau) installs a slotted copy of ring 20 in the orbital scene. The curved door retracts behind the skin, then rises. The actuator advances the bottom spacecraft and the stack drops by one pitch. Array extension starts after clearance. The fully assembled pad model retains its closed panel and original destruction sections. See the [flight notes](../Roblox/References.md) for propulsion and timing.

