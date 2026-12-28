# Flight 16 visual and sound references

[SpaceX’s mission report and webcast](https://www.spacex.com/launches/starship-flight-16/) and the [December 19 stack photographs](https://www.space.com/space-exploration/launches-spacecraft/spacex-stacks-starship-megarocket-ahead-of-flight-16-double-catch-mission-photos) govern the Flight 16 vehicle pairing at Pad 2. The default simulation follows the double recovery. **Launch to impact** retains the fictional engine-out scenario.

## Starlink deployment and attitude

The [Flight 16 mission report](https://www.spacex.com/launches/starship-flight-16/) confirms 24 Starlink V3 satellites. The [payload register](../StarlinkV3/Guide.md) pairs three webcast stills with the game counter and explains the spacecraft model and hatch movement.

The table compares the published sequence with the condensed game clock. T+02:35.2 in the game is a coast before deorbit, long after the booster has been caught. At that time on the real launch clock, Super Heavy was still performing boostback. A direct comparison at equal timestamps would compare different stages of flight.

| Event | SpaceX timeline | Game time and treatment |
| --- | --- | --- |
| Separation and boostback | 00:02:20, then 00:02:25–00:03:02 | +18 s, with the outer boostback group joining the centre at about +20 s. Powered nozzles and their exhaust turn together, then countersteer. |
| Booster landing | 00:06:04–00:06:29 | +47 to +64 s. The model represents a missing centre relight and a substitute engine during terminal approach. The specific slot and failure timing are illustrative. |
| Ship insertion | 00:25:56–00:26:16 | +73.0 to +75.6 s. One sea-level nozzle lights. |
| Satellite releases | 00:34:47–01:15:10 | +80 to +129 s including opening and closing the slot. |
| Deorbit | 21:35:27–21:35:37 | The ship rotates gradually at +129 to +160 s. One sea-level engine lights around +162 to +165 s, after alignment. |
| Ship landing | 22:31:51–22:32:09 | Relight near +214 s, flip near +215 s and a three-to-two-to-one engine sequence ending at +232 s. |

The [insertion view](https://x.com/SpaceX/status/2135128499014787518), [deorbit view](https://x.com/SpaceX/status/2135448007923401142) and [landing footage](https://x.com/SpaceX/status/2135780179980992920) constrain which events have visible main-engine exhaust. Image evidence and the event order guide the reconstruction. We did not track a six-axis vehicle pose from every frame. The idle coast has no added Raptor plume. Exact attitude rates, individual jets, steering angles, and the local transition back to atmospheric flight are simulated. [Vectoring](Source/Vectoring.luau) applies the same transform to the engine model and the effect at its exit.

## Recovery footage

[This Flight 16 media index](https://starshipdesk.com/media/?flight=F16) catalogues multiple perspectives of each event. The selected views inform the original models and their motion. The times in the middle column refer to these clips.

| Evidence | Detail observed | How the game uses it |
| --- | --- | --- |
| [Booster landing](https://x.com/SpaceX/status/2135775985538830724) | Ground and wide angles show the approach, final burn, carriage and steam. | Relight, reduction to three engines, arm closure, vapor and shutdown. |
| [Aerial catch sequence](https://x.com/SpaceX/status/2135491927021932996) | In the first view the nose leans and straightens in roughly the first seven seconds. | Lateral alignment, a small counter-lean and a damped downward movement at contact. |
| [Nighttime transfer](https://x.com/SpaceX/status/2135446949251985744) | The booster moves off the mount onto a dark cylindrical stand. A truck-level view around 19 s shows railing, platforms and work lights. Overhead road views follow around 29–42 s. | Offload connections, lift, separate left and right arm angles, placement, stand lights, two platform trucks and escorts. |
| [Ship return](https://x.com/SpaceX/status/2135780179980992920) | The stage banks and flips upright. The arms close around 35–41 s in the first clip. Shutdown and vapor follow. | Heat-shield-first descent, ignition, pitch-over, three to two to one engine, arm contact and service position. |
| [B23 chronology](https://starshipdesk.com/v/B23/) and [S43 chronology](https://starshipdesk.com/v/S43/) | Order of recovery operations and the carrier’s destination. | The booster leaves the pad before the Ship returns from the opposite horizon. |
| [Orbital and entry references](Orbit.md) | Daylight, twilight, single-engine deorbit and the hot plasma envelope. | The renderer uses NASA map layers, curved atmosphere, orbital lighting and two orbital views. |

The [mission timeline](https://www.spacex.com/launches/starship-flight-16/) provides the order of events. The simulation compresses a flight of roughly 22½ hours to one schematic revolution and a 262-second experience. Orbital elements, Earth rotation and individual ejection times are approximations. The rising and descending paths meet an illustrative orbit over the launch site. Modelled attitude, service head travel, exact engine slots, the gap between the parallel road vehicles, escort timing and contact damping are estimates. The arm contact coordinates match the game models. They do not establish hardware tolerances on the real vehicle.

## Working lights at Starbase

The [nighttime move](https://x.com/SpaceX/status/2135446949251985744) guides the relative brightness of the tower, white work lights, amber vehicle lights, patrol lights, warm windows and dark unbuilt land. The [ground-level night rollout](https://www.space.com/space-exploration/launches-spacecraft/spacex-moves-next-starship-spacecraft-to-launch-pad-for-testing-photos), [aerial night photographs](https://www.space.com/space-exploration/launches-spacecraft/spacex-moves-giant-super-heavy-rocket-to-pad-ahead-of-starship-flight-10-launch-photos) and [V3 rollout](https://www.ixbt.com/news/2026/04/12/spacex-starship-super-heavy.html) supplement the lighting study. Those earlier flights provide lighting context only.

The light positions follow the existing city meshes. Distance-based light selection, simulated spill on façades and pavement, and emissive windows limit the cost. The sequence compresses dusk and morning into the booster service and return phases. The access scaffold, its steel route signs and all avatar physics are gameplay additions. The city represents the sampled exterior layout.

## Launch and alternate impact sequence

The [Pad 2 changes described by SpaceX](https://www.spacex.com/updates/starship-testing-may-2026) and the mission views guide the opposed trench plumes, the dense steam over the launch mount, engine startup, ascent, hot staging and the change in plume count. The camera sequence begins with a pad-wide view, a low view of the hold-down hardware and a view from the windward side. A downward-facing view along the vehicle shows the pad receding. The separation cameras frame first the gap between stages and then both unpowered vehicles in the damage study against the sky and coast.

The real countdown places diverter activation at T−17 seconds and the booster startup command at T−3 seconds. Hot staging takes place around 2 minutes 20 seconds into the mission. The game keeps the event order and compresses the ascent. The trajectory, component breakup, sparks, impact dust, small fires, smoke, camera shake and the damage paths use authored game values. No actual damage measurements are attributed to SpaceX.

| Simulation time | Event |
| --- | --- |
| T−10 s | Open on Pad 2 with the water system active |
| T−3 s to T0 | Ignition, connection release and liftoff |
| T+16.6 s | Most booster engines shut down |
| T+18 s | Ship engines ignite as the two stages separate |
| T+19 s | Remaining booster engines shut down |
| T+22 s | Ship engines shut down |
| T+44.74 s | Booster ground contact in the engine-out scene |
| T+55.18 s | Ship ground contact in the engine-out scene |
| T+69.03 s | Playback holds on the debris field |

The 79-second movie starts ten seconds before T0. The shorter impact scenes use the same simulation clock. The scrape tests are separate passes for examining localized damage.

## Original effects

The audio uses original sound-design sessions generated for this project with OpenAI Sound. The eleven edited stereo clips are 48 kHz Ogg Vorbis files. The edit cuts short transients, filters the low-frequency bed and crossfades the sustained sounds. The launch and release cues follow the visual rhythm of the broadcast. No broadcast audio, voices, music, telemetry stream or copied screen overlays are included.

| Clips | Role |
| --- | --- |
| [Deluge](Audio/Deluge.ogg), [ignition](Audio/Ignition.ogg), [rumble](Audio/Rumble.ogg) | Steam, ignition transient and engine bass |
| [Ascent](Audio/Ascent.ogg), [airflow](Audio/Slipstream.ogg), [hot stage](Audio/HotStage.ogg) | Sustained climb, wind and separation |
| [Impact](Audio/Impact.ogg), [shear](Audio/Shear.ogg), [collapse](Audio/Collapse.ogg) | Fictional ground impacts, tearing panels and falling steel |
| [Hoist](Audio/Hoist.ogg), [truck](Audio/Truck.ogg) | Carriage drive, metal coupling, hydraulic lift, rolling tires and engine load |

The flight uses separate ground and orbital audio perspectives. The orbital branch emphasizes vibration and quiet coasting. Airflow builds again during entry. Studio changes the blend with the camera. The recovery film follows the automatic cuts. All tracks contain original effects. No music is included.

The [effects script](Source/Effects.luau) uses the [nine particle and surface textures](FX/). The [audio script](Source/Soundtrack.luau) holds each cue, relative level and fade. The videos combine muted Studio viewport takes with the same original clips aligned to the game clock. The offline mix has a separate limiter. Slow-motion sections and camera changes can show separate runs, so the final positions of individual pieces may differ between shots.

## Geometry and site

- [Ship 43](../Ship43/References.md), [Booster 23](../Booster23/References.md), [Tower 2](../Mechazilla/References.md) and [Pad 2](../Pad2/Guide.md) identify the dated views, supplied references and uncertain dimensions.
- [Starbase](../Starbase/References.md) covers the December exterior plan, districts and work in progress. [Regional terrain notes](../LaunchSite/Guide.md) cover the land-cover and water datasets. The broad vegetation and foreshore treatment also use the [Boca Chica beach view by Jacob Collins](https://blog.txfb-ins.com/texas-travel/best-beaches-in-texas/attachment/tfbic-0608-beach-guide-boca-chica-beach-photo-by-jacob-collins/) and [coastal dune photographs](https://abcnews.go.com/Politics/elon-musks-spacex-corner-texas-coast/story?id=121361452).
- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Regional land cover © [ESA WorldCover project 2021](https://doi.org/10.5281/zenodo.7254221). Contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Water features were adapted from [U.S. Census TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html).
