# Flight 16 · HD v3

Open [Flight16_Publish_v3.rbxlx](../Flight16_Publish_v3.rbxlx) in Roblox Studio and press **Play**. The client builds the city and vehicles during loading. The ready message is `F16 READY PublishHD-3`. This is an unpublished local place. The original and v2 are unchanged.

## Explore Starbase

Double-tap **Space** within 0.34 seconds to start or stop flying. Aim the camera and hold **W** to go in that direction, including up or down. **S** reverses and **A/D** strafe. Releasing movement lets the avatar hover. Speed tops out at 440 studs per second, including diagonals. A single Space on foot still jumps. The simulation viewer uses Space to pause or resume.

**Places** stays open as you walk or fly. Pick a destination to travel there. The top controls include **Auto**, **Day**, **Night** and **Coordinates**. The flight pad, Fly, Prev and Next buttons are gone. [See the Explore menu](Previews/v3FlyMenu.png).

## Traffic

[Daytime on Boca Chica Boulevard](Previews/TeslaDayFinal.png) · [Starbase Village](Previews/v3Village.png) · [Evening by the pad](Previews/PadNight.png) · [Headlight beams](Previews/v3Headlights.png)

There are 43 cars across five routes. Simple Model 3 and Cybertruck shapes use the town sedan and angular pickup proportions. They drive in both directions on Boca Chica Boulevard and circulate through Starbase Village, the Mega Bays and Sanchez. The wheels turn up close. White headlights and red taillights come on with dusk or **Night**. Nearby headlights cast light on the roadway.

Cars are client-side scenery with no collisions, seats or audio. Parked vehicles remain in their parking spaces. Moving cars update by distance and appear within 925 metres. On the highway they fade at the ends of the route. In Explore they keep moving with Places open. In the viewer they follow playback time, speed, pause and timeline seeks.

The double recovery fades out civilian traffic from T+59 to T+64. The cars and their beams remain out of the world through T+173. The booster arrives at T+170. Traffic fades back in between T+173 and T+177. The transporters and their three escorts operate independently. Orbital views hide traffic.

## Sound

Near the rocket, the baseline static setting is 6.4% of v2. The main engine layers have roughly 3.6 times the former gain before falloff and limiting. Explore measures from the avatar and playback measures from the camera. Static falls to half strength at 125 m from the hull and ends by 780 m. Engine roar reaches half strength at 310 m from the nozzles and ends by 2.1 km. Weather can still be heard in the distance. Orbital views stop all 48 mission sounds and silence character audio. Ground views keep their local sound.

## Verification and sources

The [39 Luau scripts](Source/) compile and match the release byte for byte after XML decoding. All 837 materials loaded in a local muted Studio Play test. The test file differed by one SilentTest marker before Studio saved it. Keyboard controls were checked in the first v3 test, with the same control code. Traffic, sound ranges and orbital transitions were checked again in the final test. Neither a live Player session nor a touchscreen was tested. Sound checks measured the playback state and gain with the output muted.

- [Traffic measurements](traffic.json) include four districts, wheel rotation, night and day lighting, pause and 18 timeline samples in both directions.
- [Flight controls](flight.json) and [steering](steering.json) cover double taps, movement with Places open, upward and downward flight, diagonals and release on launch.
- [Sound ranges](ranges.json) and [orbital checks](orbit.json) show near and distant levels and 19 changes of time or camera.
- [Checks](Checks/) contains the Studio client tests. Run `python verify_checks.py` in this directory to verify the captured results. Run `python build_update.py` to rebuild from the original local HD place and `python verify_release.py` to check it against the sources, original and v2. Close v3 before rebuilding.
- [TrafficLanes.luau](Source/TrafficLanes.luau) is already baked. [bake_lanes.py](bake_lanes.py) uses the existing city tools to regenerate it and check asphalt and obstruction clearances. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.

