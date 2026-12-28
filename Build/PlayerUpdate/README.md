# Flight 16 • HD update 2

Open [Flight16_Publish_v2.rbxlx](../Flight16_Publish_v2.rbxlx) in Roblox Studio and press **Play**. This is a stand-alone update to the [HD place you published](../Flight16_Publish.rbxlx). The models assemble during Play. Keep the original as your rollback copy.

[Launch](Previews/Liftoff.png) · [Pad after dark](Previews/Pad.png) · [Starbase](Previews/Starbase.png) · [Gigabay](Previews/Gigabay.png) · [Fly](Previews/Fly.png) · [Orbit](Previews/Orbit.png) · [Starlink](Previews/Starlink.png) · [Booster catch](Previews/BoosterCatch.png) · [Ship catch](Previews/ShipCatch.png)

## Try it

1. Choose **Explore → Fly**. Hold **WASD** to move relative to the camera. Hold **Space** to rise and **Shift** or **Ctrl** to descend. Drag with the right mouse button to look around. Release movement to hover. There are also on-screen directional controls and **Slow**, **Cruise** and **Fast** speeds. **Walk** restores normal gravity and Shift Lock.
2. Cycle **Auto light** to **Night**. Check the launch mount, the moving catch arms, the Mega Bays and the Gigabay. The city has a mix of warm windows, cool work lights, lit doorways and light falling on nearby ground.
3. Select **Launch**. Static is quieter during the pad wait. Wind responds to movement, fades out in space and returns on descent. The booster and ship each have a sustained engine mix that responds to firing engines, throttle, camera distance and flight phase. The game uses sounds included with Roblox, with no extra audio uploads. **Mute** silences the mix.
4. Watch the white exhaust at liftoff and during the landing burns. Engine vibration is strongest up close. It fades to zero at 650 m and stops on cutoff, pause or the scene menu. Free cam, tether and orbital views have lower limits. The game honors Roblox's Reduce Motion setting. Distance uses the active viewer's camera. Each client still runs its own mission and Explore keeps the stack idle.
5. In **Free cam**, follow S43 near T+01:07.6 and zoom out. The camera now transitions to a wider lens before the star background can cut across the atmospheric glow. During deployment the 24 satellites accelerate apart after clearing the opening. Faster drift and a fade at distance keep the formation readable on the compressed game timeline. The separation speeds are a visual choice for the simulation.
6. In the viewer **Space** pauses or resumes. The movement keys apply only to exploration.

## Update the live game

The update is local. The existing experience and the original HD file are unchanged. Back up any Studio changes made since the first release. To install this build, open the v2 file, stop any running local test and select **File → Publish As → Flight 16 → current start place → Overwrite**. [Roblox publishing guide](https://create.roblox.com/docs/production/publishing/publish-games-and-places)

In a fresh server, look for `F16 materials 837 837` and `F16 READY PublishHD-2` in the client console. Keep the same Mesh / Image API setting that worked for the original release. [Roblox mesh permissions](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)

## Studio checks

- All 37 scripts compiled. The HD test loaded 837 of 837 materials. The release matched the test place byte for byte after removing its single mute marker. The release includes sound and contains no local content pack references.
- A complete 262-second playback reached both catches, the transport sequence and the final service connection. Across 13,428 frames, engine vibration stayed within bounds and stopped at cutoff. [Mission trace](mission.json)
- The [button and input test](flightControls.json) moved the avatar 45.3 studs forward and the camera 45.7 studs. Hover drift measured zero. Shift and Ctrl both descended. Walk returned Shift Lock, then Launch removed the flight constraints.
- The [continuous launch check](launchAudio.json) measured signal in all 267 samples through 18 loop wraps. All 11 [wind and static checks](wind.json) passed, including walking, flying, switching between space and ground, and reentry. The long run included isolated zero readings while Studio changed focus. In a [repeat without focus changes](audioSweep.json), static registered in all 1,365 frames and the roar registered in all 848 samples during the main burn. The output was muted for testing. Speaker loudness and the live Player mix still need an in-game listen.
- The [vibration test](vibration.json) sampled 1,200 frames for each of 20 combinations of distance, thrust, zoom and camera mode. Vertical shake stayed below two pixels at 1080p. [Free cam and pause checks](shakeSweep.json)
- Across [200 deployment samples](payload.json), all 24 satellites cleared the door. At most two visible, released satellites were within 35 m of the opening. The closest visible pair measured 31.0 m apart. The door closed after deployment.
- The [paused exhaust check](plume.json) sampled 12 positions. At T+2.63 s all 33 booster nozzles had valid, active jets and the deluge was visible to the renderer. [Six scenario switches](scenes.json) preserved the sound mix, localized both glancing hits and triggered tower collapse on both fast strikes.
- The previews are screenshots from local Studio tests. The **Sound** label in the Fly preview reflects the muted test session. The publish file starts with audio enabled.

## Lighting references

The lighting pass uses the existing Flight 16 site geometry. The references informed contrast, colour and the distribution of work lights. Individual room lights are an artistic approximation.

- The pad lighting draws on [SpaceX's nighttime photos of the Flight 10 rollout](https://www.space.com/space-exploration/launches-spacecraft/spacex-moves-giant-super-heavy-rocket-to-pad-ahead-of-starship-flight-10-launch-photos) and [V3 rollout photographs](https://www.ixbt.com/news/2026/04/12/spacex-starship-super-heavy.html).
- The factory and street lighting draw on [Starbase headquarters](https://www.xataka.com/espacio/elon-musk-tiene-su-propia-ciudad-starbase-ha-adquirido-estatus-municipio-empleado-spacex-como-alcalde) and the project's [SpaceX transport reference](https://x.com/SpaceX/status/2135446949251985744).

## Source and verification

Run `python verify_checks.py` to validate the recorded measurements and local guide links. The audio measurements describe source activity before the output mute. A nonzero reading confirms signal, but cannot predict loudness on a particular device.

The [source](Source/) directory matches the scripts embedded in this update. [Exterior.xml](Exterior.xml) contains the additional lighting data. To rebuild locally from this folder, run `python build_update.py`, then `python verify_release.py`. The builder checks the original place hash, preserves model data, and refuses to overwrite an open destination. Only rerun `python bake_light.py` when changing the lighting geometry. That step uses the project's Starbase mesh sources, NumPy and Zstandard.

For a muted local check, run `python build_update.py --test F16_Test01` and `python verify_release.py --test F16_Test01` before saving that file in Studio. The [checks](Checks/) are optional Studio client snippets for the muted copy after loading. Run one at a time. The mission check writes its result to the `LocalQA` attribute on `Workspace.FlightPlayback` at completion. These checks are kept outside the release.
