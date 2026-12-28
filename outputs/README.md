# Flight 16 at Starbase

[Open the local project viewer](Start.html) · [Play in Roblox Studio](Roblox/Flight16.rbxlx) · [Open the combined Blender scene](LaunchSite/Flight16.blend)

## Watch or play

Open **Flight16.rbxlx** in Studio and press **F5**. The full place reads the installed **Flight16_Stack** content folder. Both editions are local and unpublished.

- Select **Free cam**. Drag to rotate, scroll or pinch to zoom and middle-drag to pan. Click **S43 ⇄** or **B23 ⇄** to change stages. **Space** is the only viewer shortcut and toggles pause.
- Choose **Scenes → Starlink deploy** to follow the [24 V3 satellites](StarlinkV3/Guide.md) through the open payload slot. [Watch the payload sequence](Roblox/Review/Deployment.mp4) for a closer view of the dispenser and both solar arrays.
- **Scenes → Walk up and ride** starts at Pad 2. Approach B23 or take the tower stairs or lift to S43. Hold **E** at the hull to attach and ragdoll immediately. Hold again to detach before launch. Select **Launch** to fly.
- Use the on-screen **Sensors**, **3D map**, **Onboard**, **Pad** and lighting controls. Choose **Explore → Places** to visit Starbase, then **Fly** or **Walk**.
- Choose **Scenes** for the alternate ground impacts, tower strikes and local scrapes. Change speed or switch from live physics to choreographed paths there. Cycle the camera button to **Chase** for individual debris.
- To use the game on a machine without the local content pack, open [Flight16_Portable.rbxlx](Roblox/Flight16_Portable.rbxlx) and press **F5**. Its lighter models build during Play. It uses built-in sounds. See the [Studio guide](Roblox/Guide.md) for the complete controls, installation and [content archive](Roblox/Flight16_Stack.zip).

The 4 minute 22 second recovery follows both catches, the offload and road convoy, one compressed lap of Earth and Ship’s return to service. The earlier 79-second engine-out sequence and tower damage remain available under **Scenes**.

| Review | Contents |
| --- | --- |
| [Double recovery](Roblox/Review/Recovery.mp4) | The default flight, with original sound effects |
| [Starlink V3 deployment](Roblox/Review/Deployment.mp4) | Dispenser, exit slot, spacecraft cameras and solar array rollout |
| [Ride the rocket](Roblox/Review/Ride.mp4) | Native hold, immediate ragdoll, release on deck and the ride into orbit |
| [Riding and controls](Roblox/Review/OnBoard.html) | Boarding, rope physics, sensors, night views and changes of perspective |
| [Orbit comparison](Roblox/Review/OrbitCompare.html) | Eight matching views before and after widening the horizon |
| [Recovery checks](Roblox/Review/Checks.md) | Tests of the catches, R6, carrier, orbital rendering and instruments |
| [Debris film](Roblox/Review/Debris.mp4) | Panel chase, overhead spread, two scrapes, two tower strikes and the wreckage |
| [Alternate impact film](Roblox/Review/Flight16.mp4) | The launch through both ground impacts, with original sound effects |
| [Interactive debris paths](Roblox/Review/Paths.html) | Orbit, zoom, filter and scrub measured trajectories from six Studio runs |
| [Frame times](Roblox/Review/Performance.md) | Matched Live and Choreographed Studio runs in both places, with [raw intervals](Roblox/Review/Frame_times.csv) |
| [Starbase atlas](Starbase/Explore.html) | The city plan with 23 rendered views |
| [Tower motion](Mechazilla/Previews/Tower2_Motion.mp4) | Carriage, arms, pivots and service hardware |

## Edit the models

The combined [Blender 5.3 project](LaunchSite/Flight16.blend) contains the assembled stack, active mount, launch tower, city, coast and twelve cameras. Press **Space** for the mechanical release animation. The [assembly guide](LaunchSite/Guide.md) gives frame numbers and attachment positions. The full cinematic and live physics run in Studio.

| Asset | Blender source | Exports, pivots and references |
| --- | --- | --- |
| Ship 43 · 52.1 m | [Vehicle](Ship43/Ship43.blend) · [Fragments](Ship43/Ship43_Fragments.blend) | [Guide](Ship43/Guide.md) · [Studio files](Ship43/Studio/) · [Maps](Ship43/Textures/) · [Evidence](Ship43/References.md) |
| Booster 23 · 72.3 m | [Vehicle](Booster23/Booster23.blend) · [Fragments](Booster23/Booster23_Fragments.blend) | [Guide](Booster23/Guide.md) · [Studio files](Booster23/Studio/) · [Maps](Booster23/Textures/) · [Evidence](Booster23/References.md) |
| Mechazilla · Tower 2 | [Rig](Mechazilla/Mechazilla_Tower2.blend) · [Damage scenes](Mechazilla/Destruction/Tower2_Damage.blend) | [Guide](Mechazilla/Guide.md) · [FBX](Mechazilla/FBX/) · [Maps](Mechazilla/Textures/) · [Damage guide](Mechazilla/Destruction/Guide.md) · [Evidence](Mechazilla/References.md) |
| Pad 2 | [Mount](Pad2/Pad2.blend) | [Guide and evidence](Pad2/Guide.md) · [FBX](Pad2/Pad2.fbx) · [Maps](Pad2/Textures/) |
| Transport | [Carrier and escorts](Transport/Transport.blend) | [Guide](Transport/Guide.md) · [FBX](Transport/Transport.fbx) · [Maps](Transport/Textures/) |
| Starlink V3 | [Satellite](StarlinkV3/StarlinkV3.blend) | [Guide](StarlinkV3/Guide.md) · [Stowed](StarlinkV3/StarlinkV3_Stowed.fbx) · [Deployed](StarlinkV3/StarlinkV3.fbx) · [Maps](StarlinkV3/Textures/) |
| Starbase | [City and coast](Starbase/Starbase.blend) | [Guide](Starbase/README.md) · [FBX](Starbase/Studio/) · [Maps](Starbase/Textures/) · [Ground](Starbase/Ground/Guide.md) · [Evidence](Starbase/References.md) |

Blender uses metres and Z up. The Roblox files use 3.5 studs per metre and Y up. Keep the delivered folder structure when moving the package. The [Luau source](Roblox/Source/) mirrors the scripts embedded in the two places.

## Scope and checks

The visible vehicles and launch hardware follow the Flight 16 preflight configuration. The references distinguish older supplied images, dated photographs and estimated geometry. The orbit cameras show a larger apparent distance to Earth than the telemetry altitude. [Orbit notes](Roblox/Orbit.md) explain the difference. The terrain, equipment locations and hidden interfaces are approximate. The [flight notes](Roblox/References.md) identify the visual and sound references. The flight path, crash speeds and 40 m/s collapse threshold are game settings.

Live debris uses unanchored bodies, simplified collisions, spin, drag and rebound. The simulation freezes resting pieces and holds the final frame for inspection. Seeking past a collision uses a repeatable reconstruction of that earlier event. Physics and camera controls run per viewer. Shared multiplayer state, publishing and hosted asset uploads are outside this local release.

[Staged production checks](Build%20progress.md) · [Launch assembly](LaunchSite/Validation.json) · [Studio tests](Roblox/Validation.json) · [Measured travel](Roblox/Review/Displacement.json) · [File sizes and checksums](File_index.csv)

The file index covers all delivered files except the index itself. If you edit a project in Studio or Blender, its checksum will change. Save a separate copy to preserve the original.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Land cover © ESA WorldCover project 2021. Contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
