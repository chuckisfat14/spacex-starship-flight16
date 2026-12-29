# Flight 16 · HD v5

Open [Flight16_Publish_v5.rbxlx](../Flight16_Publish_v5.rbxlx) in Studio and press **Play**. Geometry loads during playback. Look for `F16 READY PublishHD-5` in the client output. This Studio build provides the base for the [published v6 release](../PlayerUpdate6/README.md).

[Watch liftoff through staging](Previews/Liftoff_v5.mp4) · [Watch the onboard landing](Previews/S43_Landing_v5.mp4) · [Hear both stages](Previews/Flight16_Engines_v5.wav)

## Find the landing vents

Select **Scenes → Ship catch** and **Camera → Onboard**. The scene starts at T+03:27. The white jets begin at about T+03:34 and are especially clear near **T+03:37.7**. The right shoulder camera looks aft past the S43 stencil and the two circular outlets on the steel side. At T+03:49 the view cuts inboard so the catch rails can close without covering the lens. Catch is at T+03:52. **Space** pauses and resumes playback.

[Onboard](Previews/V5OnFlip.jpg) · [Outside view](Previews/V5AutoFlip.jpg) · [Night lighting](Previews/V5Night.jpg) · [Catch](Previews/V5FinalCatch.jpg)

### What the white stream represents

Venting is one way Starship regulates tank pressure. In a [Starbase interview about main and header tanks](https://www.youtube.com/watch?v=3Ux6B3bvO0w&t=290s), Elon Musk explains that Starship can reduce main tank pressure ahead of entry and use header tanks for landing. [Ringwatchers’ tank study](https://ringwatchers.com/article/s33-tanks) includes a photograph of venting during an earlier landing burn. A cold discharge can make a cloud visible as nearby water vapor cools and condenses. [NASA describes this cooling process](https://gpm.nasa.gov/resources/faq).

The supplied onboard frame is marked **S42**. It informs the taper and camera framing. [SpaceX’s Flight 16 timeline](https://www.spacex.com/launches/starship-flight-16/) sets the flip-to-catch interval, and [SpaceX photographs of S43’s return](https://www.spacexfrance.com/ship-43-plus-belles-images-retour-starship-16/) show the appearance around the final burn. Public imagery does not establish the gas species, exact outlet or valve commands for this flight.

[ShipVents](Source/ShipVents.luau) uses the outboard opening of the modeled paired ports on each side, 30.66 m above the skirt. The paired-port geometry is defined by `diskpair` in [the Ship model source](../../work/ship/livery.py). The short left/right offset, plume intensity, speed and wind are visual estimates. The model carries the outlet’s translation and rotation into the vapor, slows it in the air and adds wisps that dissipate as the vehicle slows. Replay time controls both the jet and the wisps. Pausing and seeking work in either direction. This is a visual effect and contributes no steering force. The older post-catch mist is separate.

## Controls

- [Explore](Previews/V5Explore.jpg) uses coral **Launch**, and the simulation uses matching **Explore**. **Mute** switches to **Unmute** in white in both modes.
- [Camera](Previews/V5Camera.jpg) uses the same list style as **Scenes**. Choose **Auto**, **Booster**, **Onboard**, **Ground** or **Ship**. An unavailable vehicle is disabled in single-stage damage scenarios.
- [Free cam](Previews/V5Free.jpg) uses blue text like **Coordinates**. Drag to rotate, scroll or pinch to zoom, and middle-drag to pan. The stage switch follows B23 or S43. Exit and re-enter **Free cam** to reset the view. Selecting a preset also exits Free cam.
- The lighting selector still cycles through **Auto**, **Night** and **Day**. In Explore, double-tap **Space** to start or stop flight, then aim and use **WASD**.

## Engine audio

Start with a low listening volume. The [22-second WAV](Previews/Flight16_Engines_v5.wav) is a Studio capture with the engines isolated. It starts with [B23 at 40 m](Previews/B23_Close.wav), moves out to [540 m](Previews/B23_Distant.wav) around 0:10, then switches to [S43 at 84 m](Previews/S43_Ascent.wav) at 0:16. The liftoff video includes wind and pad effects. The landing video isolates S43’s engines. These preview files are optional and the place runs independently of them.

The supplied film informed the sound at 0:36–0:44 and 0:47–0:52. None of its audio was sampled. [EngineMix](Source/EngineMix.luau) layers ten Roblox audio players per stage. They use steady sections of a built-in water noise recording, excluding the initial impact. The graph shapes low-frequency rumble, a wider combustion band and irregular crackle. Thrust changes gain and pitch. Between 90 m and 515 m the continuous roar recedes relative to the crackle. Distance attenuation reaches half gain near 310 m and silence at 2,100 m. The engine mix has a −1.8 dB limiter. Orbital views silence the engines and other game sounds.

## Build and verification

The [41 source scripts](Source/) match the published-format place. Run these commands from the repository root with Python 3.10 or later and the LFS files present.

```sh
python Build/PlayerUpdate5/verify_release.py
python Build/PlayerUpdate5/verify_checks.py
```

To rebuild, run `python Build/PlayerUpdate5/build_update.py`. The builder starts from the original HD place and keeps v4 intact. For a fresh muted test place, add `--test F16_Test55`. Before Studio saves that copy, run `python Build/PlayerUpdate5/verify_release.py --test F16_Test55` to check that its only difference is the mute marker. Run [the checks](Checks/) on a local test client after loading. The checks emit JSON, and `verify_checks.py` reads the saved results in this folder. The tests use the Studio-only simulation controls.

### Studio results

- The [uninterrupted run](replay.json) covered 10,839 frames from countdown to the end of the double catch. It reached all 24 deployments. Both monitored burn intervals had continuous audio. The sampled orbital interval was silent. To repeat this check, run [replay.luau](Checks/replay.luau) once, let the sequence reach Complete and read the JSON from `ReplicatedStorage.SilentTest.RunResult.Value`.
- The right vent first appeared at T+03:34.1. The last visible jet faded at about T+03:51. Replaying at quarter speed and seeking back to the flip reproduced the sampled positions exactly. The camera passed 29 clearance checks. The [onboard movie](Previews/S43_Landing_v5.mp4) shows the approach and the change of lens at T+03:49.
- The [audio probes](sound.json) measured the booster at −13.0 dBFS around 40 m and −27.5 dBFS around 540 m on Studio’s internal meter. The preview WAV uses the captured audio output, so absolute levels differ. The near and far recordings are about 14 dB apart. Tests covered 14 thrust settings, 11 planned mechanical contacts and 19 samples across space and atmosphere.
- The menu checks exercised real Studio button events and 28 available camera combinations. Regression tests covered the boarding gantry, 1,401 convoy samples and car collisions.

The release uses the same mesh and image API setting as v4. It contains no test marker, uploaded sound IDs or project-specific local content paths. Testing in a published Roblox Player session remains separate.

Release SHA-256 is `a53bdf1be9cb29c791a495c7b338f0704e19d4f01cd613b1138ddb1c58be2487`.
