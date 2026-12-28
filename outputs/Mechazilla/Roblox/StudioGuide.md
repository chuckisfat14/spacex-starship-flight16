# Tower 2 in Roblox Studio

[Asset guide](../Guide.md) · [Luau controller](MechazillaController.luau) · [Default LOD1 model](../FBX/Tower2_LOD1.fbx) · [Coordinates and pivots](../Reference/Pivots.csv)

**Start with LOD1.** It uses 21 visual parts across 19 independently placed groups. The controller animates anchored parts from their reference transforms, so the tower can run in an empty place without a spacecraft.

## Import one tower

1. Keep the `FBX` and `Textures` folders beside each other. Choose **File → Import** and select `Tower2_LOD1.fbx`. For close shots choose [LOD0](../FBX/Tower2_LOD0.fbx). For distant views choose [LOD2](../FBX/Tower2_LOD2.fbx).
2. Choose **Studs** for the scale unit, **Top** for up and **Front** for forward. Enable anchoring and the scene-origin pivot. Leave **Merge Meshes** off. Import the file as one model containing its own MeshParts. For a local review you can disable **Upload to Roblox**. See the [Studio importer settings](https://create.roblox.com/docs/studio/importer).
3. Insert the model into Workspace and rename just its container to `Tower2`. Keep all child names intact. Expect 47, 21 or 19 parts for LOD0, LOD1 or LOD2 respectively. Keep only one level in this model. Leave the separate collision imports out when using the module's built-in proxies.
4. Create a **ModuleScript** named `MechazillaController` in `ReplicatedStorage`. Place the contents of [MechazillaController.luau](MechazillaController.luau) into it. The script already contains the mesh and collision records.
5. Place the example below into a Script in `ServerScriptService` for a one-cycle test. Run the place. The script positions the tower at world zero, opens its arms, closes them, lowers the carriage, operates the Ship connector and resets.

```lua
local Tower = require(game.ReplicatedStorage:WaitForChild("MechazillaController"))
local model = workspace:WaitForChild("Tower2")
local tower = Tower.new(model, CFrame.identity, {
    collisions = "exterior",
})

local seat = tower:get("MZ_Contact_R").Position
assert((seat - Vector3.new(16.87, 462, 117.25)).Magnitude < 0.01)
tower:play(false, 1)
```

The controller restores original sizes and absolute CFrames each time it binds. It accepts the frame 1 game exports, where the carriage is at 132 m, the chopsticks are closed, and the quick disconnect is parked and withdrawn. The FBX mesh vertices already use Studio axes. A neutral MeshPart has zero rotation and its CFrame origin at the centre of its axis-aligned bounds. Use `tower:place(worldCFrame)` to move the whole assembly. Each new origin describes the plinth centre at grade, in studs.

The project uses **3.5 studs per metre**. The tower is 512.05 studs tall. The rocket centreline is along local +Z, 117.25 studs from the tower. Local +Y is up. Negative X is the left arm when standing at the rocket and facing the tower. The module accepts lengths in metres and angles in degrees, and returns world CFrames in studs.

## Connect the four maps

All visual meshes use `MZ2_Surface` and one UV channel. Check the imported SurfaceAppearance on a MeshPart. If an image is missing, assign the corresponding project image in Studio. The module can clone an existing SurfaceAppearance into MeshParts that lack one via the `appearance` option. It preserves existing SurfaceAppearance instances. Use a neutral white part colour for untinted inspection.

| SurfaceAppearance property | File | Encoding |
|---|---|---|
| `ColorMap` | [BaseColor](../Textures/MZ2_Surface_BaseColor.png) | RGB, sRGB |
| `NormalMap` | [Normal](../Textures/MZ2_Surface_Normal.png) | RGB, OpenGL tangent space |
| `RoughnessMap` | [Roughness](../Textures/MZ2_Surface_Roughness.png) | 8-bit grayscale |
| `MetalnessMap` | [Metallic](../Textures/MZ2_Surface_Metallic.png) | 8-bit grayscale |

Each original map is 4096 × 4096. All LODs share the files. Test texture streaming and memory on your target clients. See [Roblox texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications) and [mesh specifications](https://create.roblox.com/docs/art/modeling/specifications).

## Pose the tower

Use the existing controller instance. Each call to `pose` changes only the supplied channels, subject to travel limits and the retraction guard. Stop any running playback first.

```lua
-- Show the independent left pivot
tower:reset():pose({left = 34, right = 0, shoeL = 0.32})

-- High Booster 23 catch
tower:reset():pose({height = 129})
local boosterRoot = tower:get("MZ_B23_Captured")

-- Ship 43 ready for service
tower:frame(361)
local shipRoot = tower:get("MZ_Rocket_Captured")
local serviceFace = tower:get("MZ_SQD_Face")

-- Launch configuration with a separate stack at the service station
tower:reset():pose({
    height = 114.55, left = 34, right = 34,
    shoeL = 0.32, shoeR = 0.32, swing = 0, retract = 0,
})
```

| Pose key | Range | Meaning |
|---|---|---|
| `height` | 114.55 to 132 m | Bearing height above grade |
| `left`, `right` | 0 to 34° each | Opening measured outward. Left and right rotation signs are handled internally. |
| `swing` | −103 to 0° | Service arm parked to aligned |
| `retract` | 0 to 4 m | Connector extended to withdrawn |
| `sledL`, `sledR` | 0 to 0.95 m | Guide travel toward each arm tip |
| `pushL`, `pushR` | 0 to 1.40 m | Tip stop travel toward the tower |
| `shoeL`, `shoeR` | 0 to 0.32 m | Outward release of each lower shoe |

### Release the vehicle

Keep both arms open and the Ship root fixed to the booster during departure. The demonstration timeline includes a service release with closed arms. To reuse just its quick-disconnect motion in a launch scene, call the following function from your existing update loop. Pass elapsed seconds since starting the connector withdrawal. It preserves the open arms and rail height in the launch pose above.

```lua
local function updateRelease(seconds)
    local frame = math.clamp(391 + seconds * 30, 391, 451)
    local p = Tower.sample(frame)
    tower:pose({swing = p.swing, retract = p.retract})
end
```

The head is fully withdrawn after 16 frames, about 0.53 seconds. The arm then takes 44 frames to swing clear. The tested example starts vertical stack motion after the first 16 frames. The controller forces a fully withdrawn connector whenever the service arm is off-axis. Retract it smoothly before commanding a swing to avoid a jump. These timings are illustrative.

### Capture and align

Use `tower:get("MZ_Contact_L")` and `tower:get("MZ_Contact_R")` for current world contacts. The fixed `MZ_Seat_L_Reference` and `MZ_Seat_R_Reference` are the high, closed positions. `MZ_Rocket_Alignment` marks the centreline at grade. The moving `MZ_Rocket_Captured` and `MZ_B23_Captured` follow the carriage even with the arms open. The game must decide when the vehicle is actually held.

Align the Ship or Booster's authored root to its moving reference after both contact patches are seated. Use the vehicle's own controller if its Model pivot differs from that root. No automatic weld, capture detector or vehicle physics is added. Release any attachment before opening the arms.

## Playback and collision

| Call | Effect |
|---|---|
| `tower:frame(100)` | Sample the clear, high position. Fractional frames are accepted. |
| `tower:play(true, 1)` | Loop continuously at the authored speed. Omit looping for one pass. |
| `tower:stop()` | Hold the current transforms. |
| `tower:reset()` | Stop and return to frame 1. |
| `tower:attachments()` | Return the named Attachments on the invisible reference part. |
| `tower:colliders("exterior")` | Create 33 anchored boxes including the solid tower envelope. |
| `tower:colliders("galleries")` | Replace that envelope with accessible structure, platforms and stair ramps. Total 243 boxes. |
| `tower:colliders("none")` | Remove generated collision boxes. |
| `tower:destroy()` | Reset and remove runtime helpers. Imported visual parts remain anchored and noncolliding. |

The visuals have collision and touch disabled. Enable `visualQueries = true` at construction only if you need direct ray hits on the mesh detail. The collision modes are alternatives. The gallery version approximates decks and stair slopes. It omits individual guardrails, grating openings and ladder mechanics. It does not simulate an elevator or provide a route through the lower equipment rooms.

For multiplayer testing, profile the default LOD1 and exterior proxies first. Use one authoritative controller for shared collisions. For client-only visuals, sample a synchronised clock with `tower:frame(1 + (seconds % 19) * 30)` and give each client its own visual instance. Avoid running a second controller on the same model.

**Validation scope.** The Luau source compiled and ran in an offline test harness. Its transforms were compared with the packed Blender project. Physical player traversal, device performance and replication require a playtest in the destination place. See [Validation.json](../Validation.json).
