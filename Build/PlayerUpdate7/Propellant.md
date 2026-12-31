# Flight 16 propellant gauges

The bottom right of the simulation shows an estimated percentage and bar under each stage. Gold identifies B23 and cyan identifies S43, as in Sensors and Coordinates. These readings track the visible length of the broadcast bars. They cannot establish the kilograms of usable propellant, the contents of individual tanks, or the reserves available for landing.

## Reading the display

Both stages start full in the simulation. The first readable in-flight bars are about 98% for each stage, at different times. The gauges follow the two vehicles independently after staging. To compare the webcast and this compressed replay, use flight events as landmarks. A second on the simulation clock can represent different amounts of time for the two vehicles.

| Game clock | Event | B23 | S43 |
| --- | --- | ---: | ---: |
| T−00:05 | Pad | 100% | 100% |
| T+00:10 | Ascent | 47% | 100% |
| T+00:16.6 | Booster main cutoff | 12% | 100% |
| T+00:22.8 | Boostback | 6% | 90% |
| T+00:28.2 | Booster coast | <1% | 79% |
| T+01:04 | Booster catch | <1% | 9% |
| T+01:08 | Ship cutoff | <1% | 1% |
| T+01:37.4 | Booster offload complete | 0% | 1% |
| T+03:52 | Ship catch | 0% | 1% |

**Why does the ship stay at 1%?** The extracted bar reads 1.04% in every available sample from T+00:08:12.93 through the last catch sample, including during later engine burns. The booster readings sit below 1% after boostback. The HUD rounds to a whole percent and shows positive values under 1% as `<1%`. Engine dots continue to show the active engines. A steady low reading means the recorded bar cannot resolve the change.

## Evidence and interpolation

- The [SpaceX Flight 16 webcast](https://x.com/i/broadcasts/2YRrVkRznZoApm) is the visual source. The numeric input comes from the [StarDash Flight 16 replay](https://stardash.live/?replay=16), under **Raptors → Propellant**. The [public replay data](https://stardash.live/assets/raptors_f16-DLIvSQrL-r2.js) contain 162 booster and 191 ship bar samples. StarDash is a community transcription of the display. SpaceX did not publish calibrated tank readings in its [mission timeline](https://www.spacex.com/launches/starship-flight-16/).
- The [Bunko replay](https://bunko.me/starship/?replay=16) provides a second check on engine changes. Its separate methane and oxygen figures refer to ground loading. The on-screen gauges here each show one combined reading.
- [Propellant.luau](Source/Propellant.luau) interpolates between selected bar readings. During staging B23 briefly appeared to refill, from 11.91% to 13.17%. The curve holds near 12.3% until boostback so it never suggests the vehicle refueled in flight. S43 has a missing section around webcast T+00:06:35.7–00:07:39.1. The replay interpolates between the nearby 27.17% and 8.15% readings.
- The simulation estimates the interval from a full load to each first reading. B23 offload at game T+01:26–01:37.36 is part of the ground animation. The simulation shows 0% after the transfer. Damage scenes hold the last estimate at early shutdown and lose the reading at impact. Standalone scrape scenes have no launch history and show a dash.

## Checks

The [reference checker](Checks/reference.py) compares the actual gauge implementation with [all 353 readings](Checks/HudReference.csv), checks the selected [attitude samples](Checks/shipAttitude.csv) and tests the current overlay at 3,453 viewport sizes with simulated UI objects. The separate Studio test measures the rendered text at the test client’s actual viewport size.

Comparison against all 353 sampled bar lengths, before rounding or time compression, gave a mean absolute difference of 0.12 percentage points for B23 and 0.15 for S43. The largest differences were 0.87 and 0.46 percentage points respectively, rounded upward. These compare the fitted curves with the replay bars. They do not measure accuracy against actual tank levels.

Run [Checks/propellant.luau](Checks/propellant.luau) with the Luau CLI to test the reference readings, every frame at 60 Hz, chapter jumps, backward seeks and alternate damage scenes. On the muted Studio test client, the same check also reads both rendered HUDs at 15 playback positions and checks that the labels fit. Playback ends paused at T+00:10.
