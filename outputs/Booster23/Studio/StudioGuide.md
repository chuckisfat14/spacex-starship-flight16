# Booster 23 in Roblox Studio

Use this optional helper for **one independent FBX import**. The source imports stay untouched. The module builds a fresh anchored model with 60 movable units, original pivots, 33 exhaust attachments and two lifting-bar attachments. Keep a single LOD active at a time.

## Set up

1. In Studio, import [B23_LOD1.fbx](B23_LOD1.fbx) for a first inspection. Use **Studs** as Scale Unit. Leave **Merge Meshes** off. Enable **Anchored**. To test locally, turn **Upload to Roblox** off. Preserve the separate MeshPart names. [Roblox importer settings](https://create.roblox.com/docs/studio/importer)
2. Move the imported model to ServerStorage and name it **B23Visual**. Import [B23_Collision.fbx](B23_Collision.fbx) the same way, move it to ServerStorage and name it **B23Collision**. The collision import is optional. The module leaves its visual clone non-colliding when no proxies are supplied.
3. Insert [Booster23Controller.rbxmx](Booster23Controller.rbxmx) as a local ModuleScript in ServerStorage. Alternatively, copy [the source](Booster23Controller.luau) into a ModuleScript named **Booster23Controller** there. These two files contain the same code. Use one copy.
4. Run the following in a server Script for a play session, or use Studio's Command Bar in edit mode to build a persistent copy in the place. Avoid running both on top of one another.

```luau
local storage = game:GetService("ServerStorage")
local Booster = require(storage:WaitForChild("Booster23Controller"))
local visual = storage:WaitForChild("B23Visual")
local proxies = storage:FindFirstChild("B23Collision")
local check = Booster.Audit(visual, proxies)
print(check.LOD, check.VisualMeshes, check.PrimaryCount, check.CollisionMeshes)

local rig = Booster.new(visual, {
    Proxies = proxies,
    Origin = Booster.LaunchOrigin,
    Parent = workspace,
    Surfaces = storage:FindFirstChild("B23Surfaces")
})

print(rig.Datums.B23_Ship_Interface.WorldPosition)
print(rig.Nozzles[1].WorldPosition)
```

The launch origin is **(0, 12.95, 117.25)** studs in the shared tower scene. Set Origin to **CFrame.identity** to put the lowest central nozzle exits at ground level in an independent scene. The table below lets you check the imported scale.

| Measurement | Studs |
| --- | ---: |
| Lowest nozzle to Ship seat | 253.05 |
| Nominal steel diameter | 31.50 |
| Lateral fin span | 60.48 |
| Height of Ship seat at launch | 266.00 |
| Height of lifting bars at tower capture | 451.50 |

The helper uses the exported centre, size and pivot of each mesh. It detects whether Studio retained local Z-up geometry or baked the vertices Y-up using the round shape of B23_Tank_Lower_01. For another importer, LocalZUp can be set explicitly. Keep one complete source model per LOD. A merged mesh or changed component names will cause the audit to fail before it assembles a clone.

## Surfaces

If the imported parts already have a SurfaceAppearance, the controller preserves it. To override the finishes, prepare a folder named **B23Surfaces** in ServerStorage containing three SurfaceAppearance templates. Give them the names **B23_Shell**, **B23_Structure** and **B23_Raptor**. The controller clones each template onto the matching pieces. The [PNG sets](../Textures/) use these assignments.

| PNG suffix | Studio property | Interpretation |
| --- | --- | --- |
| BaseColor | ColorMap | sRGB, no lighting baked in |
| Normal | NormalMap | OpenGL tangent space, positive green |
| Roughness | RoughnessMap | Linear |
| Metallic | MetalnessMap | Linear |

With existing image IDs, Booster.MakeSurfaceTemplates(ids) can prepare that folder from a table keyed first by the three template names and then by the four Studio properties. Run that authoring helper in Studio's Command Bar or a plugin. The map setters require plugin permissions. Regular game scripts should use the prepared instances. The project contains no remote IDs or upload code. [SurfaceAppearance API](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance) · [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance)

## Pose and release

These examples continue in the same scope as the rig above. The methods take absolute angles in degrees and model placements in studs.

```luau
rig:SetFin("L", 7)
rig:SetFin("R", -7)
rig:SetFin("Rudder", 3)
rig:SetGimbal(1, 1.25, 0)

rig:SetFin("L", 0)
rig:SetFin("R", 0)
rig:SetFin("Rudder", 0)
rig:SetGimbal(1, 0, 0)
rig:PivotTo(Booster.CatchOrigin)

local released = rig:Detach("B23_E01_Core")
released:PivotTo(released:GetPivot() * CFrame.new(0, -9, 0))
```

- **rig.Model** is the assembled clone. **rig.Components** maps every primary key from [Components.csv](Components.csv) to its individual Model.
- **rig.Nozzles[1]** through **rig.Nozzles[33]** are Attachment objects. Their forward direction points down the bell. Keep emitters on those attachments and use the Front axis for a downward stream.
- **rig.Datums** contains B23_Ship_Interface, B23_Contact_L and B23_Contact_R. Reset the fins to zero before using the shared catch alignment.
- **SetGimbal** accepts slots 1–13. The outer ring is fixed. Angles are visual controls. Large values can intersect adjacent bells or fin hardware.
- **Detach** moves a complete unit outside the booster, keeping its world pose. The default result stays anchored, which is convenient for a keyframed shot. For rigid motion, pass an options table with Physics set to true, an optional Velocity in studs per second, an optional Spin in radians per second and an optional Parent. The controller welds the unit's pieces to its primary before releasing it. The caller owns the detached model.
- **rig:Destroy()** removes the intact clone and leaves any released units under the caller's control. The source models remain available in ServerStorage.

## Debris

Import [B23_Fragments.fbx](B23_Fragments.fbx) with separate names and place it in ServerStorage as **B23Fragments**. Call **Booster.PrepareFragments(storage.B23Fragments, storage:FindFirstChild("B23Surfaces"))**. It returns an unparented folder of 36 anchored, non-colliding templates, each centered at its own origin. Keep that folder offstage. Clone individual pieces for a shot and move them with PivotTo. The SizeClass attribute is L, M or S. [Fragments.json](Fragments.json) contains the size table and 288 sample placements. The placement offsets there use Blender metres and XYZ Euler angles.

## Compatibility checks

The ModuleScript compiled with Luau 0.751. A local object-tree and transform harness checked every LOD in both axis conventions, with and without collision proxies. It tested 2,454 vector comparisons, gimbal resets, component releases and all 36 fragment templates. These are local software tests. Studio-specific FBX conversion, collision cooking, asset permissions, shadows and frame rate still depend on the target place.
