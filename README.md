# Starbase • Flight 16

A local Roblox Studio recreation of Ship 43, Booster 23 and the second launch tower at Starbase. The default 4 minute 22 second simulation follows liftoff, separation, the booster catch and convoy, a compressed lap with 24 Starlink V3 deployments, then Ship’s return and catch. Separate scenarios cover engine-out crashes, local tower damage and full collapse.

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

For a lighter checkout, clone with `GIT_LFS_SKIP_SMUDGE=1` set in your shell and run `git lfs pull --include="outputs/Roblox/Flight16_Portable.rbxlx"`. Full package verification requires all LFS files.

## Play in Studio

1. **Portable** is the simplest way to start. Open [Flight16_Portable.rbxlx](outputs/Roblox/Flight16_Portable.rbxlx) in Roblox Studio. Select **Play** and let the progress bar finish. Geometry loads during play. This version uses lighter meshes and built-in sounds.
2. **Full detail** includes Edit-mode models and the original sound effects. Follow the [local content instructions](outputs/Roblox/Guide.md#if-a-studio-update-changes-the-content-directory) for [Flight16_Stack.zip](outputs/Roblox/Flight16_Stack.zip) before opening [Flight16.rbxlx](outputs/Roblox/Flight16.rbxlx). The content folder belongs beside Studio's installed assets and can need restoring after an update.

Open [Start.html](outputs/Start.html) locally after a full checkout for the five films, measured debris paths, model views and Starbase atlas. The project runs locally. There is no published Roblox place or shared multiplayer flight state.

| Try this | Where to find it |
| --- | --- |
| Pause and inspect Ship | **Space** toggles playback. **Free cam** lets you drag around either vehicle, pan with the middle mouse button and zoom by scrolling or pinching. Click **S43 ⇄** or **B23 ⇄** to follow the other stage. |
| Follow the payload | **Scenes → Starlink deploy** shows the retracting bay door, feed mechanism and unfolding arrays. |
| Board the stack | **Scenes → Walk up and ride**. Hold **E** at the hull to attach or detach. Select **Launch**. The upper deck is accessible by stairs or lift. |
| Read telemetry | **Sensors** and **3D map** start hidden. Select either to see stage motion relative to Tower 2. |
| Explore and damage the pad | **Explore → Places** opens the city. **Scenes** also contains the individual scrapes, strikes and ground impacts, plus speed and debris settings. |

## Make changes

[outputs/Roblox/Source/](outputs/Roblox/Source/) is the editable Luau mirror shared by both editions. Studio runs the scripts embedded in its place files. To copy script changes into test places without modifying the originals, use Python 3.10 or later. No third-party Python packages are required for these commands.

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

