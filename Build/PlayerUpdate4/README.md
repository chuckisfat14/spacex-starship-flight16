# Flight 16 · HD v4

Open [Flight16_Publish_v4.rbxlx](../Flight16_Publish_v4.rbxlx) in Roblox Studio and press **Play**. The models load during play. Look for `F16 READY PublishHD-4` in the client output. This is a local release. Earlier versions remain available in [Build](../Publish.md).

[Traffic](Previews/V4Traffic.png) · [Boarding bridge](Previews/V4BridgeFinal.png) · [Camera menu](Previews/V4Menu.png) · [Convoy at T+02:22.1](Previews/V4Convoy.png)

## Explore

- All 43 traffic vehicles use fitted collision shapes. You can walk up against a Model 3 or Cybertruck, get pushed along the street or stand on its roof. A hit causes no health damage. The cars follow their existing routes.
- The simulation runs per viewer. Nearby cars have physical contact in Explore. The collision shapes switch off when you start playback. They leave with traffic when the booster transport route clears.
- Double-tap **Space** to fly and again to land. Aim and use **WASD**. The boarding bridge stays up during preflight exploration. Land on the catwalk to use the lift. The gantry clears for launch.

## Simulation viewer

The first two rows are **Scenes · Sound · Explore** and **Sensors · Coordinates · Auto**. The lighting control cycles through Auto, Night and Day. Explore uses the same blue as Launch.

**Auto cam** opens Auto cam, Booster, Onboard, Ground and Ship in the double-catch simulation. You can switch cameras while paused. **Free cam** keeps its stage switch and Recenter control. **Space** pauses or resumes. The dedicated pause, restart, onboard and pad buttons have been removed from the main grid.

The booster convoy now follows the surveyed slope once, then stays level as it turns onto the road. The change corrects 34 route heights. It leaves the convoy timing and horizontal path intact.

## Audio

The near-rocket static gain is 15% higher than v3. Continuous pitched airflow replaces the short repeating explosion samples under engine thrust. The jet, turbopump, throttle and distance controls remain. Catch, lowering and load events no longer trigger the Roblox landing sample. Normal avatar movement, crash impacts and the single reentry sonic report remain. Orbital views stay silent.

## Verification

The [Studio checks](Checks/) ran on a separate muted Play copy. They covered side contact and roof support on both car bodies, 12 highway impacts, traffic clearance, five flight toggles, a catwalk landing, menu clicks, 11 planned contacts, 19 orbit and atmosphere samples, distance falloff and 1,401 transport samples. The convoy checks also inspected 24 axles and three escorts at 12 playback positions including a rewind. The muted tests measured loading, timing and levels. The final mix still needs a listening check in Player. Screenshots show **Sound off** during the muted simulation.

[Source](Source/) contains the 39 scripts embedded in the place. Run `python Build/PlayerUpdate4/verify_checks.py` to check the saved Studio recordings. Run `python Build/PlayerUpdate4/verify_release.py` to check the place against its sources and previous releases. [build_update.py](build_update.py) rebuilds the place locally from the original HD release. The release contains no test marker and needs no local Studio content pack.

SHA-256 for the release is `7d24bb2b729d33de0e588f1a20ee52706d5c3a6440b5db341b8009b0e74b5d98`.

