# Flight 16 in Roblox Player

## Published HD v7.1

Open [Flight16_Publish_v7_1.rbxlx](Flight16_Publish_v7_1.rbxlx) and press **Play**. The client reports `F16 READY PublishHD-7.1`. The controls and panels use orange in Explore and blue in Launch. Firing engines always light up orange for Super Heavy and blue for Starship. Each vehicle’s static fades out at its own catch. This release uses the same audio assets as v7. [See the HUD previews](PlayerUpdate7/README.md).

## HD v7 Studio build

Open [Flight16_Publish_v7.rbxlx](Flight16_Publish_v7.rbxlx) and press **Play**. The client reports `F16 READY PublishHD-7`. This version adds a marine cloud layer, light distance fog near the ground and propellant gauges. It revises steering and the landing burn, restores missing scenery when switching back to Explore and reuses the same four engine audio IDs as v6. See the [Studio previews and checks](PlayerUpdate7/README.md).

## Published HD v6

Open [Flight16_Publish_v6.rbxlx](Flight16_Publish_v6.rbxlx) and press **Play**. Look for `F16 READY PublishHD-6` in the client console. The four approved engine sounds are already linked to the original Flight 16 experience. See [audio assignments, re-entry previews and tests](PlayerUpdate6/README.md).

## HD v5 Studio build

Open [Flight16_Publish_v5.rbxlx](Flight16_Publish_v5.rbxlx) and press **Play**. The client reports `F16 READY PublishHD-5`. This local build adds the two-stage engine mix, S43 landing vents and the revised viewer. See the [v5 controls, recordings and checks](PlayerUpdate5/README.md). To see the side discharge, select **Scenes → Ship catch**, then **Camera → Onboard**.

## Published HD v4

Open [Flight16_Publish_v4.rbxlx](Flight16_Publish_v4.rbxlx) and press **Play**. This version adds collisions with city traffic, keeps the boarding gantry in place while flying, corrects the convoy's elevation, reorganizes the camera controls and updates the engine and landing sounds. See [v4 controls, previews and test notes](PlayerUpdate4/README.md). The client reports `F16 READY PublishHD-4`.

## Earlier versions

Open [Flight16_Publish_v3.rbxlx](Flight16_Publish_v3.rbxlx) and press **Play**. This build adds moving Teslas, automatic headlights, a clear route for booster transport, distance-based rocket audio, silent orbital views and double-Space flight. See [v3 controls, previews and test notes](PlayerUpdate3/README.md). The client reports `F16 READY PublishHD-3`.

Open [Flight16_Publish_v2.rbxlx](Flight16_Publish_v2.rbxlx) for the revised sound, subtle engine vibration, avatar flight, brighter exhaust, orbital views, satellite deployment and Starbase lighting. The [controls, previews and test notes](PlayerUpdate/README.md) cover this version. Look for `F16 READY PublishHD-2` in the client console. The original HD place below remains available for rollback.

The lighter [Portable edition](../outputs/Roblox/Flight16_Portable.rbxlx) loaded in Roblox Player and reported all 675 materials ready. Keep it as the fallback for smaller devices. The full Studio editing file depends on a local content pack. Publishing the editing file leaves models missing in Player.

## Original HD release

[Flight16_Publish.rbxlx](Flight16_Publish.rbxlx) embeds the full-detail Ship, Booster, Tower 2 and launch mount. It also adds detail in six scenery groups covering Pad 2, Pad 1, the farm, approach, dunes and bays. Other districts, distant terrain, damage meshes, texture resolutions and built-in Roblox sounds follow Portable. The scripts run the simulation independently for each viewer.

1. Open **Flight16_Publish.rbxlx** in Studio. Press **Play** and let the loading screen finish. The meshes appear during play. Allow for a longer startup on slower devices.
2. Check the [stack](Stack.png), [mount](Mount.png) and [Pad 2 walk-up](Pad2.png). Try **Scenes → Starlink deploy** and the [return](Catch.png). Stop the test.
3. To try it online without changing the current start place, publish it to a separate private test experience. Enable **Allow Mesh / Image APIs** under **File → Experience Settings → Security** for that experience. Test in Roblox Player on a target device.
4. To switch your existing game to this version, back up any newer edits, then use **File → Publish As → Flight 16 → current start place → Overwrite**. Join a fresh server. To roll back, repeat with the lighter Portable file.

In the client developer console (F9), look for `F16 materials 837 837` followed by `F16 READY PublishHD`. The local muted Studio test reached this point in 34.6 seconds. All 435 stack, mount and tower meshes had geometry and a surface material. The test reached 24 satellite releases. The owner confirmed this original HD release worked in Roblox Player. The test copy in PublishQA has its audio muted. Use the file linked above.

The [original HD source folder](PublishQA/Source/) contains the 37 scripts embedded in the original build. Six differ from Portable. For v2, use the [updated scripts](PlayerUpdate/Source/). Neither release depends on the project folder in Studio’s installation.

[Roblox publishing guide](https://create.roblox.com/docs/production/publishing/publish-games-and-places) · [Mesh API settings](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)
