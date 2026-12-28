# Flight 16 in Roblox Studio

Open [Flight16.rbxlx](Flight16.rbxlx) and press **F5**. A ten-second countdown starts the launch. The default 4 minute 22 second sequence follows Booster 23 to the tower, its road convoy and Ship 43’s return. Both Studio files are local and unpublished.

[Watch the recovery](Review/Recovery.mp4) · [Watch the 24 satellite releases](Review/Deployment.mp4) · [Watch the rider demo](Review/Ride.mp4) · [Riding and camera guide](Review/OnBoard.html) · [Compare orbital views](Review/OrbitCompare.html) · [Return to the project viewer](../Start.html)

## Ride the rocket

1. Choose **Scenes → Walk up and ride** or select **Explore** before an impact. The assembled stack stays at T−10 as you move around Pad 2.
2. Follow **B23** for the booster. For orbit, follow **S43 → Tower 02**, take the stairs or ride the lift, then cross the upper gangway. The 12-level access route is a temporary gameplay structure. The steel wayfinding signs and gangway disappear when you launch.
3. Stand next to the hull and use Roblox’s native **hold E** prompt. When the hold completes, the black rope connects to the existing body and your R6 avatar goes limp immediately. The prompt changes from **Attach** to **Detach** until launch. Releasing there returns control on the same deck.
4. Select **Launch**. You can look around while your avatar hangs from the rope. The booster ride continues through trucking. The upper ride continues through orbit and the second catch. Right-drag to look around and scroll to zoom. The camera button cycles perspectives. Return to **Auto cam** for the rider. **Explore** ends the ride.

The game loads your Roblox account appearance on an R6 rig. A classic R6 character covers unavailable profile data. Layered clothing or body shapes authored for R15 can look different, and large accessories can pass through nearby surfaces. There is no flight suit, visible attachment bracket or custom hold widget. Roblox controls all normal R6 animations, including idle, walking, running, jumping and falling. Rope physics take over while attached. Letting go returns control to the same Roblox animation script. Five simulated ball joints and a rope drive the visible character in a moving local reference frame. Apparent wind and weight change through flight. The solver does not have to cross the planet-sized coordinate system at reentry.

## Choose a chapter

Select **Scenes** and choose a chapter. Times below use the game's launch clock. The video begins ten seconds before T0.

| Chapter | Start | What to follow |
| --- | ---: | --- |
| Double recovery | −10 s | Lift off and watch the stages separate at +18 s. Ship departs east-southeast. |
| Booster catch | +45 s | Super Heavy relights, straightens up and settles onto the arms at +64 s. The carriage lowers it to the mount. |
| Unload and transfer | +81 s | The booster connections mate for offload, retract and clear the lift. The arms swing the booster onto the stand at +122 s. |
| Convoy to Mega Bay 1 | +123 s | The arms clear the load and two modular trucks carry the booster to the production site. |
| Ship in orbit | +68 s | The external camera follows the curved horizon. Select **Onboard** for the nose camera. |
| [Starlink deploy](../StarlinkV3/Guide.md) | +80 s | Follow 24 payloads from the rack through the open slot, then watch the solar blankets extend. |
| Reentry | +159 s | A single engine lights for deorbit. Plasma gathers around the windward side. |
| Ship catch | +207 s | Ship banks, flips, throttles down and reaches the arms at +232 s. The carriage lowers it to the service connection. |

The automatic camera cuts between the returning booster, Ship, and the dispenser. Select **Pad** for a fixed ground view. Ship leaves the local sky at +44 s. When the transporter arrives at +170 s, the return sequence brings Ship back from the west-northwest at +191 s. Cycle the camera button to **Ship** for the continuous external view or select **Onboard**.

The simulation condenses the mission into one illustrative lap. The 275 km coast in the instruments is shown with the curvature and horizon dip of about 908 km in the orbital cameras, giving Ship more visible separation from Earth. [Orbit notes](Orbit.md) describe the camera treatment and NASA imagery. [Reference notes](References.md) distinguish the flight record from the authored trajectory.

## Read the two vehicles

Both panels start off. Select **Sensors** for instruments and **3D map** for the tracking view. Show both at once or close one using its × button. Drag the map to rotate, use **+** and **−** to zoom, and select **Both** to cycle between both stages, B23 and S43. **Reset** restores the initial view. The grid changes scale with range. The globe view uses the telemetry coordinates, independent of the apparent distance in the orbital camera.

| Signal | Meaning |
| --- | --- |
| Tower position | Vehicle centre measured from the foot of Tower 2. X points east, Y up, Z south. Units change from metres to kilometres with distance. The launch axis sits 33.5 m south. |
| Gyro | Angular velocity around the vehicle’s own X, Y and Z axes, in degrees per second. Body +Y points to the nose. |
| Accel | Proper acceleration, in m/s². A supported upright vehicle reads about +9.8 along its length. The coast reads close to zero. |
| Field | Modelled terrestrial magnetic field in the same vehicle frame, in microteslas. The model excludes onboard electronics, magnetic steel and space weather. |

In Play mode inspect the client folders **Workspace → FlightPlayback → Telemetry → B23** and **S43**. They expose position, velocity, attitude, angular rate, acceleration, gravity, field and the time scale. The display uses synthetic measurements sampled from the scripted motion. The ground transport and orbital clocks are compressed separately. A single fixed replay speed would imply implausible road and orbital velocities. A crashed stage goes offline after contact.

The field uses [NOAA and BGS WMM2025](https://www.ncei.noaa.gov/products/world-magnetic-model/wmm-coefficients) coefficients evaluated for the mission date. The source is [WMM2025, DOI 10.25921/aqfd-sd83](https://doi.org/10.25921/aqfd-sd83). See the [numerical checks](Review/Checks.md).

## Try the alternate damage scenes

Choose **Scenes → Launch to impact** to play the earlier engine-out ending. These are fictional collision tests. The selected debris mode is preserved when you change scenes.

1. Select **Scenes → Booster impact** or **Ship impact**. Both begin a few seconds before the crash. Cycle the camera button to **Chase** to follow a panel as it breaks away, spins, bounces and settles.
2. Open **Scenes** to cycle playback speed between normal, half and quarter. Select **Overhead** with the camera button for a wider view of the spread.
3. Try **Ship scrape** or **Booster scrape** for a localized opening, or **Ship strike** or **Booster strike** for progressive tower collapse. Select **Live physics** in Scenes to switch to repeatable **Choreographed** motion.
4. Select **Explore** after contact to freeze the scene. **Places** lists wrecks available at that moment. **Fly** and **Walk** switch travel mode.

[Watch the 76-second debris reel](Review/Debris.mp4) · [Watch both ground impacts](Review/Flight16.mp4) · [Compare Studio performance](Review/Performance.md) · [Project viewer](../Start.html)

### Inspect the 3D paths

The [path viewer](Review/Paths.html) works offline. Choose one of the six impact tests, drag to orbit and move the slider to scrub. **Top** shows the spread over the ground. **Side** shows lift and rebound. Turn on **Show full trails** and select **Large sections** to see which paths belong to the main hardware.

The viewer follows the centres of actual Roblox bodies from separate playtests. It uses approximately ten samples per second and interpolates between them. Distances are measured from the first observed position of each piece. For example, the [Booster ground run](Review/Paths.html#1B) produced 102 large vehicle pieces. Of those, 89 moved more than 25 metres sideways. The [Ship ground run](Review/Paths.html#1S) produced 119 large pieces, of which 103 crossed the same distance. The [measurement file](Review/Displacement.json) also separates small fragments and tower members.

![Scenes menu in Studio](Review/Scenes.png)

## Controls

**Space** is the only simulation shortcut. Use it to pause and resume. The on-screen **Pause**, **Resume** and **Replay** buttons work with a mouse or touch. The native avatar controls and the proximity prompts still work when exploring.

| On-screen control | Action |
| --- | --- |
| Scenes | Pause to choose a chapter, a damage scenario, playback rate or debris mode. Close to continue. |
| Free cam | Orbit the current vehicle with a drag. Scroll or pinch to zoom. Middle-drag to pan. **Recenter** restores the framing. Select Free cam again to return to the prior camera. |
| S43 ⇄ or B23 ⇄ | Switch the free camera between stages, even while paused. |
| Auto cam | Cycle through the fixed perspectives. Dedicated **Onboard** and **Pad** buttons jump directly to those views. |
| Restart | Return to the start of the selected scene. |
| Sensors and 3D map | Toggle the instrument panels and tower coordinates independently. |
| Auto light | Cycle between mission lighting, night and day. |
| Mute or Sound | Toggle the project mix. |
| Scenes → Hide controls | Remove overlays. Use **Show controls** to restore them. |
| Explore | Walk at the pad or inspect the wreckage. **Launch** begins the flight. |

The bottom line is a seek bar. Tapping near an impact cue backs up briefly so the physical breakup can start. Jumping directly past an impact reconstructs the earlier wreckage with the Choreographed paths. Replay from before contact for a fresh live run. Restart restores the chapter’s starting camera. Playback speed and debris mode carry over.

### Explore Starbase

Select **Explore** before contact to walk around the assembled stack or after contact to inspect the damage. **Places**, **Prev** and **Next** change the destination. **Fly** opens the free camera. Drag to look around, hold the on-screen arrows to move and cycle the speed button between Slow, Cruise and Fast. Choose **Walk** to return to the ground and use regular Roblox character controls.

The nine permanent stops are Pad 2, Starhopper, Pad 1, Starbase sign, Gigabay, Mega Bays, Rocket Garden, Starbase Village and Massey’s. [Open the city atlas](../Starbase/Explore.html) to see the street plan and rendered locations. The scenery represents exteriors and approximate terrain. Decorative stock, fences, railings and small plants have selective collision. Clipping can occur in the rubble, on slopes and near thin geometry.

## The two local editions

| File | What to expect |
| --- | --- |
| [Flight16.rbxlx](Flight16.rbxlx) | Highest-detail vehicles, tower, destruction sections, three levels of city detail and eleven original sound effects. The model is visible in Edit mode. Play adds the real-time surface maps, effects and animation. This edition needs the local content folder. |
| [Flight16_Portable.rbxlx](Flight16_Portable.rbxlx) | A self-contained Play-mode version for another machine. It constructs reduced geometry and textures from data inside the place. An empty-looking edit view is expected. Press F5 and allow the progress bar to finish. It uses built-in Roblox sounds and medium or distant city geometry. |

Both use the same 37 scripts. The [ground materials](../Starbase/Ground/Guide.md) and orbital payloads are embedded in both editions. The MP4s contain a separate mix of the original effects. The recovery edition adds a hoist and road transport. Studio playback uses its own mixer. The portable edition cannot reproduce the local sound exactly. No livestream commentary or commercial soundtrack is embedded.

### If a Studio update changes the content directory

Check the full place against [this Edit mode screenshot](Review/Edit_mode.png). You should see both vehicles, the mount and the tower as soon as the meshes load. If the models are missing, check the content folder before changing the place.

The full build’s project folder was installed in the Studio version used for the tests. The place looks up files with local `rbxasset://Flight16_Stack/` paths. On this computer the tested directory is `%LOCALAPPDATA%\Roblox\Versions\version-f5b76192db064e09\content\Flight16_Stack`.

To restore it after a version change, close Studio and extract [Flight16_Stack.zip](Flight16_Stack.zip) into the **content** directory beside the active `RobloxStudioBeta.exe`. The archive includes its own folder. Check that the result has `content\Flight16_Stack\Audio\Impact.ogg` with only one copy of the folder name. Relaunch Studio and reopen the full place. The portable edition requires no local folder installation.

## What moves

- **Flight** uses scripted stage paths at 3.5 studs per metre. Local collision volumes sweep through 1,405 tower boxes. The simulation ignores the intended launch interface during initial release.
- **Tower severity** uses contact speed. Below 0.65 m/s the hit is ignored. Below 40 m/s, damaging hits remove the struck section and can reach a neighboring joint. At 40 m/s and above a collapse spreads outward from contact. The two scrape paths hit at about 7 m/s and each cuts out one section. The strike paths hit at about 166 and 206 m/s. These are game settings, with no claim about structural limits.
- **Live debris** separates into unanchored local rigid bodies with horizontal, vertical and rotational velocity. Each body can carry several meshes. Gravity during active normal-speed flight of the debris is 34.335 studs/s². A guard limits excess rebound speed and spin when a thin object hits an edge. Pausing holds the fragments and restores the usual workspace gravity. Resting pieces anchor once slow enough. Ending the scene freezes any remaining movement.
- **Collision cost** is limited by simple shapes. Small shards contact the environment and skip one another. Large panels and tower members begin colliding within their own groups after a short release delay. The groups can visually overlap. Player and world collision are simplified. Results vary across runs.
- **Choreographed debris** uses deterministic poses, rotation, rebound and sliding. Use it for direct timeline review or variable-performance devices. The [separate Blender damage project](../Mechazilla/Destruction/Tower2_Damage.blend) illustrates this mode.

Each viewer runs an independent local sequence. The server sets up the R6 appearance, simulation ownership and collision groups. This version does not synchronize player damage, debris ownership or tower state across clients. A synchronized multiplayer release would require additional networking and Roblox-hosted assets.

## Editing

The [source folder](Source/) contains the same Luau that runs inside both places. Studio runs the embedded scripts. Edit those in the place, or edit the source copies and run `python tools/studio.py build` from the Git checkout to produce new local copies.

| Files | Purpose |
| --- | --- |
| [Flight16.client](Source/Flight16.client.luau), [Overlay](Source/Overlay.luau), [Director](Source/Director.luau), [Chase](Source/Chase.luau) | Session controls, timeline, cameras and tracking |
| [Recovery](Source/Recovery.luau), [Cinema](Source/Cinema.luau), [Orbit](Source/Orbit.luau) | Stage paths, arm travel, space rendering and views |
| [Payload](Source/Payload.luau), [Vectoring](Source/Vectoring.luau) | Satellite feed, bay door travel, steerable nozzles and plume directions |
| [FreeCam](Source/FreeCam.luau), [GroundDetail](Source/GroundDetail.luau) | Mouse and touch framing, near-ground materials, grass and pebbles |
| [Convoy](Source/Convoy.luau), [Road](Source/Road.luau), [RoadTime](Source/RoadTime.luau), [Night](Source/Night.luau) | [Transporter](../Transport/Guide.md), road timing and city lighting |
| [Rider](Source/Rider.luau), [RiderSetup](Source/RiderSetup.server.luau) | R6 appearance, boarding, rope, camera and character physics |
| [Sensors](Source/Sensors.luau), [Magnetic](Source/Magnetic.luau), [Instruments](Source/Instruments.luau) | Virtual instruments, field model and position plot |
| [Flight](Source/Flight.luau), [Rig](Source/Rig.luau), [Tower](Source/Tower.luau) | Stage motion, moving hardware and mechanical references |
| [TowerDamage](Source/TowerDamage.luau), [TowerMap](Source/TowerMap.luau), [TowerScatter](Source/TowerScatter.luau) | Contact tests, damage limits, released sections and initial velocities |
| [Breakup](Source/Breakup.luau), [Dynamics](Source/Dynamics.luau), [DebrisContacts.server](Source/DebrisContacts.server.luau) | Vehicle parts, unanchored bodies, settling and contact filters |
| [Effects](Source/Effects.luau), [Soundtrack](Source/Soundtrack.luau), [Nozzles](Source/Nozzles.luau) | Plumes, deluge, fire, trails, impacts, sounds and engine positions |
| [Starbase.client](Source/Starbase.client.luau), [Places](Source/Places.luau), [BodyVolumes](Source/BodyVolumes.luau) | City streaming, visits and inspection collision |
| [Portable](Source/Portable.luau), [pbr](Source/pbr.luau) | Embedded geometry, textures and real-time surface materials |

[Validation record](Validation.json) · [Hardware fit](../LaunchSite/Guide.md) · [Visual and sound references](References.md)

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Land cover © ESA WorldCover project 2021. Contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
