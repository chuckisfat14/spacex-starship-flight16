# Tower 2 impact kit

Open [Tower2_Damage.blend](Tower2_Damage.blend), choose a scene and press **Space**. Frame **25** marks contact in every moving scene. Scrub backward to restore the original tower. The project contains the four packed tower maps, keyed animation and cameras. It plays without scripts or a physics cache.

This file isolates the tower response. The launch place contains the vehicles, fire, smoke and sound. Turn on Blender overlays to inspect the contact point and the moving stage origin. For a strike, the stage origin track ends at contact.

**This kit uses Choreographed motion.** In the launch place you can also try unanchored debris. Both options detect the same initial contact. The unanchored version sends lighter pieces farther upward and sideways, then lets Roblox resolve rotation and collisions. Final resting positions can vary between runs. The timing, poses and replay checks in this kit describe the Choreographed version.

| Blender scene | Launch scene | Contact in the test path | Result |
|---|---|---|---|
| 01 · Ship strike | 4 | Right guide, bay 22 at 206.47 m/s | [Progressive collapse](Previews/ShipStrike_096.png) and [settled rubble](Previews/ShipStrike_238.png) |
| 02 · Booster strike | 5 | Left arm rail at 165.52 m/s | [Collapse starting at the arm](Previews/BoosterStrike_057.png) |
| 03 · Ship scrape | 2 | Front track, bay 08 at 7.00 m/s | [One section separates](Previews/ShipScrape_052.png) |
| 04 · Booster scrape | 3 | Front track, bay 09 at 7.00 m/s | [One opening remains](Previews/BoosterScrape_179.png) |
| 05 · Sections | — | 290 independent meshes | [Intact launch pose](Previews/ShipStrike_001.png) |
| 06 · Fragment kit | — | 20 loose mesh variants | [Parts tray](Previews/FragmentKit_001.png) |

The four animated scenes use L0 geometry at 24 fps. On a scrape the camera follows the falling section and cuts back to the opening on frame 167. Scenes 05 and 06 also include hidden L1 collections. Enable only one level at a time.

## How the response works

1. The detector sweeps 207 Ship or 272 Booster sphere samples against **1,405 oriented contact boxes** on the tower. It tests continuous movement between poses and subdivides rotation to follow the arcs of the nose, flaps and grid fins. It ignores the intentional launch interface until 1.55 seconds after liftoff.
2. The speed of the contact point controls severity. By default, contact below **0.65 m/s** has no effect, a contact below **40 m/s** removes the struck section, and contact at or above **40 m/s** starts a collapse. These thresholds are tunable gameplay choices. They use the magnitude of contact velocity, including angular motion.
3. A small collision can also remove a neighbor if the hit lands on a shared joint. The affected colliders are cut around the opening. Bent plate edges and short line ends remain at joints with surviving support. The two included scrape paths each dislodge **one section and 25 small pieces**.
4. A major impact releases **289 structural sections** above the fixed concrete footing and **244 smaller fragments**. The initial hit determines the direction of rotation. Upper bays lean together, then release with their own velocity and spin. Drag, gravity, rebound and sliding bring the pieces to rest. The pile remains until a reset or a seek to an earlier time.
5. Each viewer evaluates anchored poses locally from the playhead. No server physics assemblies or vehicle damage are created by the tower module. The launch scene handles the vehicle response separately.

The breakup is a fictional cinematic effect. Its geometry comes from the [Tower 2 reconstruction](../References.md). Failure thresholds, fracture boundaries and trajectories are authored for playback. The code uses a height field and coarse pile support, so beams can interlock and pieces can partially penetrate sloped ground. Collision envelopes approximate the resting pile. This is unsuitable for predicting structural loads or real-world damage.

## FBX and placement

Choose one level for the tower, sections and fragments. Leave mesh merging off. The section files preserve the released launch pose. The fragments occupy a parts grid. Both use the same [four material maps](../Textures/) and a single UV set.

| Level | Sections | Triangles | Loose variants | Largest section |
|---|---|---:|---|---:|
| L0 · close | [290 sections](FBX/Tower2_Sections_L0.fbx) | 651,536 | [20 fragments](FBX/Tower2_Fragments_L0.fbx) | 8,444 triangles |
| L1 · portable | [290 sections](FBX/Tower2_Sections_L1.fbx) | 102,148 | [20 fragments](FBX/Tower2_Fragments_L1.fbx) | 1,766 triangles |

[Sections.json](Sections.json) records each mesh's centre, local dimensions, yaw, member count and grouping plus the contact boxes. [Timing.json](Timing.json) lists release, landing and rest times for the Blender tracks. [Validation.json](Validation.json) records the checks and tolerances.

Blender uses metres, Z up and the plinth centre at grade. FBX uses **3.5 studs per metre** and Y up. The conversion is `(x, y, z) → (3.5x, 3.5z, −3.5y)`. The tower is 512.05 studs tall. The launch pose has the rails at 114.55 m, arms open 34° each, shoes at 0.32 m and the service arm withdrawn 4 m and parked at −103°.

## Optional fresh-place Studio test

The launch place already handles the tower. Use this separate harness to test the kit in a blank place.

1. Import [Tower2_LOD1.fbx](../FBX/Tower2_LOD1.fbx) using the [tower import settings](../Roblox/StudioGuide.md). Keep the individual parts, scene origin, axes, names and material maps. Put the resulting model in Workspace as `Tower2`. L0 works with the matching L0 files.
2. In ReplicatedStorage, create a Folder named `TowerKit`. Add a Folder named `Stock` inside it. Import the matching section and fragment FBXs. Put both imported containers inside `Stock`. Preserve their individual MeshParts and UVs. The stock binder restores dimensions and positions from the manifest.
3. In `TowerKit` create five ModuleScripts named [MechazillaController](Roblox/MechazillaController.luau), [TowerStock](Roblox/TowerStock.luau), [TowerDamage](Roblox/TowerDamage.luau), [TowerMap](Roblox/TowerMap.luau) and [Flight](Roblox/Flight.luau). Copy the linked source into each.
4. Put [TowerDemo.client.luau](Roblox/TowerDemo.client.luau) into a LocalScript in StarterPlayerScripts. Add a numeric `Mode` attribute with a value from 2 through 5 and press Play. Mode 4 is the default. The optional Boolean `FrameCamera` disables automatic framing when false. The harness assumes a flat baseplate. Set `UsePad` true only when using the launch pad's terrain.

The demo tests the same flight paths without requiring vehicle meshes. To drive your own cinematic, use the same world origin and launch pose, give the Flight module a stage pose for each time, and recompute the scan after changing a path.

```lua
local damage = Damage.new({DF = stock}, controller)
Damage.CollapseSpeed = 40
Damage.MinimumSpeed = 0.65
Flight.prepare(mode)
local events = damage:scan()
Flight.resolve(events)

-- Update the tower controller first, then evaluate damage at the absolute time.
local impact = damage:step(timeInSeconds)
-- Reset for replay while preserving the current scan.
damage:reset()
-- When retiring this instance, release its cached objects.
damage:destroy()
```

`damage:sweep(kind, rootA, rootB, t0, t1)` evaluates one arbitrary motion segment and returns the earliest contact or nil. Pass `"S"` for the Ship or `"B"` for the Booster. A root CFrame is at the stage base, with its local +Y toward the nose. Each contact includes `time`, `point`, `normal`, `velocity`, `speed`, `closingSpeed`, `kind`, `cell`, `region`, `surface` and `collapse`. Points and velocity use studs and studs per second. The speed fields use metres per second.

The bundled scanner selects the first contact of each visible stage and stops considering the intact structure after a collapse. The proxies use the open release pose. Repositioning the tower or changing arm angles requires corresponding changes to the geometry and contact map. The standalone harness and launch scene are client-side demonstrations.
