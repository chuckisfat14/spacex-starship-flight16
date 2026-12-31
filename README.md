# Starship • Flight 16

A Roblox recreation of Ship 43, Booster 23 and the second launch tower at Starbase. The default 4 minute 22 second simulation follows liftoff, separation, the booster catch and convoy, a compressed lap with 24 Starlink V3 deployments, then Ship’s return and catch. Separate scenarios cover engine-out crashes, local tower damage and full collapse.

**Current Roblox release · HD v7.1** · [Flight16_Publish_v7_1.rbxlx](Build/Flight16_Publish_v7_1.rbxlx) · [Flight controls](Build/PlayerUpdate7/Previews/Launch-controls.jpg) · [Changes and previews](Build/PlayerUpdate7/README.md) · [v7.1 source](Build/PlayerUpdate7/Source/) · [Earlier builds](Build/Publish.md)

**Previous Roblox release · HD v6** · [Flight16_Publish_v6.rbxlx](Build/Flight16_Publish_v6.rbxlx) · [Stage audio and re-entry checks](Build/PlayerUpdate6/README.md) · [v6 source](Build/PlayerUpdate6/Source/)

**Studio build v5** · [Flight16_Publish_v5.rbxlx](Build/Flight16_Publish_v5.rbxlx) · [Controls and previews](Build/PlayerUpdate5/README.md) · [v5 source](Build/PlayerUpdate5/Source/) · [Engine audio](Build/PlayerUpdate5/Previews/Flight16_Engines_v5.wav)

[Studio guide](outputs/Roblox/Guide.md) · [Asset catalogue](outputs/README.md) · [Flight references](outputs/Roblox/References.md) · [Validation](outputs/Roblox/Review/Checks.md)

![Booster and Ship on the launch mount](outputs/LaunchSite/View_01.png)

## Get a working copy

Install [Git LFS](https://git-lfs.com/) first. Models, Studio places, textures and movies use large file storage. A source ZIP can contain pointers in place of the assets.

```sh
git lfs install
git clone https://github.com/chuckisfat14/spacex-starship-flight16.git
cd spacex-starship-flight16
git lfs pull
```

To get just the current HD place and the regular Git files, clone with `GIT_LFS_SKIP_SMUDGE=1` set in your shell and run `git lfs pull --include="Build/Flight16_Publish_v7_1.rbxlx"`. To rebuild v7.1, also fetch the v6 base with `git lfs pull --include="Build/Flight16_Publish_v6.rbxlx"`. Full package verification requires all LFS files.

## Play in Studio

1. **HD v7.1** is the version published to Roblox. Open [Flight16_Publish_v7_1.rbxlx](Build/Flight16_Publish_v7_1.rbxlx), select **Play** and wait for `F16 READY PublishHD-7.1`. Models load during play. See the [audio permissions and playback notes](Build/PlayerUpdate6/README.md#engine-audio) if you use a different Roblox account.
2. **Portable** uses lighter meshes and built-in sounds. Open [Flight16_Portable.rbxlx](outputs/Roblox/Flight16_Portable.rbxlx) in Roblox Studio and select **Play**.
3. **Original editing edition** includes Edit-mode models and the original sound effects. Follow the [local content instructions](outputs/Roblox/Guide.md#if-a-studio-update-changes-the-content-directory) for [Flight16_Stack.zip](outputs/Roblox/Flight16_Stack.zip) before opening [Flight16.rbxlx](outputs/Roblox/Flight16.rbxlx). The content folder belongs beside Studio's installed assets and can need restoring after an update.

Open [Start.html](outputs/Start.html) locally after a full checkout for the five films, measured debris paths, model views and Starbase atlas. Each player controls their own simulation.

| Try this | Where to find it |
| --- | --- |
| Inspect v7.1 | **Camera → Ground** follows the rocket up to the clouds. **Scenes → Ship catch** shows the revised final burn. Each stage’s static stops at its own catch. [View the test results and previews](Build/PlayerUpdate7/README.md). |
| Read the colors | Explore panels use orange and Launch panels use blue. Firing engines and propellant bars always use orange for Super Heavy and blue for Starship. |
| Pause and inspect Ship | **Space** toggles playback. **Free cam** lets you drag around either vehicle, pan with the middle mouse button and zoom by scrolling or pinching. Click **S43 ⇄** or **B23 ⇄** to follow the other stage. |
| Follow the payload | **Scenes → Starlink deploy** shows the retracting bay door, feed mechanism and unfolding arrays. |
| Board the stack | **Scenes → Walk up and ride**. Hold **E** at the hull to attach or detach. Select **Launch**. The upper deck is accessible by stairs or lift. |
| Read telemetry | **Sensors** and **Coordinates** start hidden. Select either to see stage motion relative to Tower 2. |
| Fly around Starbase | In **Explore**, double-tap **Space** to fly or land. Point the camera and use **WASD** to move. |
| Explore and damage the pad | **Explore → Places** opens the city. **Scenes** also contains the individual scrapes, strikes and ground impacts, plus speed and debris settings. |

## Make changes

### Published HD v7.1

Edit the [v7.1 scripts](Build/PlayerUpdate7/Source/). [HudTheme](Build/PlayerUpdate7/Source/HudTheme.luau) defines the mode palettes and vehicle colors. Keep the original v6 place as the build input. Run `python Build/PlayerUpdate7/build_update.py` to create the place and `python Build/PlayerUpdate7/verify_release.py` to compare it with the recorded Studio build. [Build and verification notes](Build/PlayerUpdate7/README.md#build-and-verify) cover the reference samples, camera changes and terrain load tests.

### Published HD v6

The [41 v6 scripts](Build/PlayerUpdate6/Source/) and [four engine recordings](Build/PlayerUpdate6/Audio/) accompany the place. Keep the original v5 place available as the build input. From the repository root, run `python Build/PlayerUpdate6/build_update.py` to rebuild v6 and `python Build/PlayerUpdate6/verify_release.py` to check it against the sources and [recorded Studio tests](Build/PlayerUpdate6/README.md#verification).

### Studio build v5

Edit the [41 scripts for v5](Build/PlayerUpdate5/Source/). Run `python Build/PlayerUpdate5/build_update.py` to rebuild the local Studio file from the original HD place. [Verification and playback notes](Build/PlayerUpdate5/README.md) cover the muted test build, release comparison and recorded Studio checks.

### Published HD v4

Edit the 39 scripts in [Build/PlayerUpdate4/Source/](Build/PlayerUpdate4/Source/). From the repository root, run `python Build/PlayerUpdate4/build_update.py` to replace the local v4 place with a rebuilt copy. Use `--test F16_Test01` for a separate muted Studio test. The [release verifier](Build/PlayerUpdate4/verify_release.py) checks this specific release against its sources and earlier places. Run `python Build/PlayerUpdate4/verify_checks.py` to validate the recorded Studio results.

### Original editing and portable editions

[outputs/Roblox/Source/](outputs/Roblox/Source/) is the editable Luau mirror shared by these two editions. Studio runs the scripts embedded in its place files. To copy script changes into test places without modifying the originals, use Python 3.10 or later. No third-party Python packages are required for these commands.

```sh
python tools/studio.py check
python tools/studio.py build --out Build/first-test
python tools/studio.py verify
python -m unittest discover -s tools
```

- `check` compares the source mirror with both releases. Run it before editing.
- `build` writes two new places from the mirror. Pick a fresh directory for each build. It preserves every other byte, including instance references, names and embedded art. It does not add or remove scripts.
- `verify` checks a clean release against [File_index.csv](outputs/File_index.csv). Edits in `outputs` will change the recorded hashes.
- The offline tests cover unchanged builds, source edits, missing scripts, Git LFS pointers and incomplete or altered releases.

The [combined Blender scene](outputs/LaunchSite/Flight16.blend) contains the assembled stack, pad and city. Projects for [Ship](outputs/Ship43/Guide.md), [Booster](outputs/Booster23/Guide.md), [Tower 2](outputs/Mechazilla/Guide.md), [Starlink](outputs/StarlinkV3/Guide.md), [terrain](outputs/Starbase/Ground/Guide.md) and the [transporter](outputs/Transport/Guide.md) include edit sources and export notes. Blender units are metres. The Studio scene uses 3.5 studs per metre.

[work/](work/) contains the authoring and test scripts for the different production stages. Some expect Blender 5.3, the Studio MCP server, third-party Python libraries, or intermediate captures and mesh caches from the original workstation. Those transient files and installed programs are excluded. Use the delivered places, models and script builder as the starting point for a fresh checkout.

## On orbit

[![A Starlink V3 satellite emerging from Ship 43 in Roblox Studio](outputs/Roblox/Review/Deployment.jpg)](outputs/Roblox/Review/Deployment.mp4)

[Watch the 54-second deployment](outputs/Roblox/Review/Deployment.mp4) · [Watch the full flight and both catches](outputs/Roblox/Review/Recovery.mp4) · [Browse the controls](outputs/Roblox/Review/OnBoard.html)

## Sources and scope

This is an independent simulation. [SpaceX’s mission report](https://www.spacex.com/launches/starship-flight-16/) and [Starlink’s V3 overview](https://starlink.com/us/updates/starlink-version-3-satellites) informed the hardware and sequence. Flight times are compressed, vehicle steering is reconstructed visually, and the alternative crashes are fictional. See [orbit and NASA imagery credits](outputs/Roblox/Orbit.md) and the [geographic data register](outputs/Starbase/References.md).

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Land cover © ESA WorldCover project 2021. Contains modified Copernicus Sentinel data processed by the ESA WorldCover consortium, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

