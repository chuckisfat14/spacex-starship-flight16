# Debris performance in Roblox Studio

These paired measurements were collected before the Starlink and terrain update. See [the current build checks](Checks.md) for the latest Studio tests.

**Live physics is the default.** In the full place, the four large impacts averaged 30.20 to 33.41 FPS in live mode. The largest difference between paired modes was 0.73 FPS. Of 2,479 live frames, 3 took longer than 50 ms. The slowest took 57.4 ms. Open **Scenes** and select **Live physics** to switch to Choreographed if a device struggles with the physics load.

Each large impact has two complete runs per motion mode in each edition. The order of the two modes was reversed in the second round. Recording was off, game sounds were muted and the regular HUD was visible. Setup preceded the measurement window. The two editions were tested in different Studio sessions on one PC. Compare modes within an edition. Device load and the exact resting positions of loose parts vary.

The comparison covers the first 9.8 seconds from contact. Frame time is the interval reported by the client’s PreRender signal. FPS is 1,000 divided by the mean interval in milliseconds, pooling both runs. The 95th percentile means 95% of intervals were at or below that time. The worst frame can be more noticeable than a small difference in the average.

Each window ends at the first crossing of 9.8 seconds. The first portable Ship strike logged a second timeline segment after 9.866 seconds. Only the first uninterrupted window contributes to the figures. A separate portable test stopped before the end of its window and was replaced with a complete run. The analysis checks that timestamps increase and the measured intervals span each window.

Live physics uses Roblox rigid bodies. Choreographed uses anchored poses and precomputed paths. Both modes render the same stages, fragments, tower cuts and effects. Peak counts refer to independent live bodies, which can each have several welded mesh children.

[Compare frame times on the chart](../../Start.html#motion) · [View the recorded 3D paths](Paths.html) · [Individual frame intervals](Frame_times.csv) · [Machine-readable results](../Validation.json) · [Play controls](../Guide.md)

## Full place

| Scene | Peak live bodies | Live FPS | Scripted FPS | Live p95 | Scripted p95 | Worst live frame | Live frames over 50 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Booster ground | 486 | 32.19 | 31.63 | 33.2 ms | 32.6 ms | 41.4 ms | 0 of 631 |
| Ship ground | 479 | 33.41 | 32.88 | 32.2 ms | 31.9 ms | 51.4 ms | 1 of 655 |
| Ship into tower | 976 | 30.65 | 29.92 | 36.4 ms | 36.5 ms | 57.4 ms | 2 of 600 |
| Booster into tower | 990 | 30.20 | 29.84 | 36.4 ms | 35.3 ms | 48.1 ms | 0 of 593 |

### Run-to-run variation

Differences this small in average frame rate can reflect ordinary changes in system load. The separate runs show how much the results moved. All entries are frames per second.

| Scene | Live 1 | Live 2 | Scripted 1 | Scripted 2 |
| --- | ---: | ---: | ---: | ---: |
| Booster ground | 32.21 | 32.17 | 31.64 | 31.62 |
| Ship ground | 33.43 | 33.38 | 32.92 | 32.84 |
| Ship into tower | 30.30 | 31.00 | 29.12 | 30.72 |
| Booster into tower | 30.14 | 30.26 | 29.76 | 29.92 |

### Physics cost

The client sampled Roblox Stats.PhysicsStepTimeMs about every 0.17 seconds during each run. This measures the physics step separately from total frame time. Other work can overlap a physics step, so the two numbers should not be added together.

| Scene | Live physics step p95 | Scripted physics step p95 | Peak rise | Farthest horizontal travel |
| --- | ---: | ---: | ---: | ---: |
| Booster ground | 4.40 ms | 0.21 ms | 80.6 m | 249.4 m |
| Ship ground | 4.55 ms | 0.24 ms | 79.7 m | 248.3 m |
| Ship into tower | 11.67 ms | 0.29 ms | 22.9 m | 235.7 m |
| Booster into tower | 11.02 ms | 0.25 ms | 22.3 m | 224.0 m |

Travel and rise are measured from each piece’s own release point. The table uses the highest observed value across the two timing runs. The interactive viewer uses a separate recording and measures from the first sample of each piece, so its maxima will differ.

The two single-run scrape checks covered 7 seconds each. Each released one section and 25 small fragments.
- Ship scrape averaged 34.24 FPS, with a 95th-percentile frame time of 30.1 ms.
- Booster scrape averaged 34.49 FPS, with a 95th-percentile frame time of 29.7 ms.

## Portable place

| Scene | Peak live bodies | Live FPS | Scripted FPS | Live p95 | Scripted p95 | Worst live frame | Live frames over 50 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Booster ground | 486 | 30.30 | 30.13 | 36.6 ms | 35.3 ms | 54.2 ms | 1 of 594 |
| Ship ground | 479 | 34.67 | 30.78 | 34.2 ms | 34.9 ms | 45.2 ms | 0 of 679 |
| Ship into tower | 976 | 28.54 | 28.55 | 40.5 ms | 38.4 ms | 56.5 ms | 3 of 559 |
| Booster into tower | 982 | 28.30 | 27.30 | 50.4 ms | 41.6 ms | 116.4 ms | 30 of 556 |

### Run-to-run variation

Differences this small in average frame rate can reflect ordinary changes in system load. The separate runs show how much the results moved. All entries are frames per second.

| Scene | Live 1 | Live 2 | Scripted 1 | Scripted 2 |
| --- | ---: | ---: | ---: | ---: |
| Booster ground | 30.55 | 30.05 | 30.17 | 30.09 |
| Ship ground | 38.24 | 31.08 | 30.85 | 30.71 |
| Ship into tower | 28.06 | 29.03 | 28.05 | 29.04 |
| Booster into tower | 28.55 | 28.05 | 26.96 | 27.64 |

### Physics cost

The client sampled Roblox Stats.PhysicsStepTimeMs about every 0.17 seconds during each run. This measures the physics step separately from total frame time. Other work can overlap a physics step, so the two numbers should not be added together.

| Scene | Live physics step p95 | Scripted physics step p95 | Peak rise | Farthest horizontal travel |
| --- | ---: | ---: | ---: | ---: |
| Booster ground | 6.98 ms | 0.34 ms | 80.6 m | 243.7 m |
| Ship ground | 6.80 ms | 0.33 ms | 80.0 m | 250.6 m |
| Ship into tower | 16.56 ms | 0.34 ms | 22.9 m | 250.0 m |
| Booster into tower | 37.12 ms | 0.40 ms | 22.9 m | 222.6 m |

Travel and rise are measured from each piece’s own release point. The table uses the highest observed value across the two timing runs. The interactive viewer uses a separate recording and measures from the first sample of each piece, so its maxima will differ.

The two single-run scrape checks covered 7 seconds each. Each released one section and 25 small fragments.
- Ship scrape averaged 32.74 FPS, with a 95th-percentile frame time of 32.6 ms.
- Booster scrape averaged 32.61 FPS, with a 95th-percentile frame time of 32.0 ms.

## How to compare on another PC

1. Open **Scenes** and choose **Booster strike**. Keep the automatic camera at normal speed.
2. Watch through the falling structure and the first contacts with the ground. **Restart** repeats the shot.
3. In **Scenes**, switch **Live physics** to **Choreographed** to restart the same scene. Switch it back for a fresh live run.
4. Cycle the camera button to **Chase** to follow a panel or **Overhead** to inspect spread. Camera changes alter the rendering load, so use the same view for timing comparisons.

## Stability checks

One early portable test produced an extreme secondary bounce when a shard hit the ground. Both editions now limit extreme increases in speed and spin while allowing the initial debris spray. The tables above use the revised builds. A separate stress test forces one falling shard upward at 540 studs/s, checks the speed correction after 0.32 seconds and tracks it to rest. No impulses were injected during performance measurement.

The high-speed test paths and the 40 m/s collapse threshold are fictional game settings. This is a playback stress test. It provides no real-world structural prediction.
