# Flight 16 · Published HD v6

[Open the place](../Flight16_Publish_v6.rbxlx) · [Controls](../PlayerUpdate5/README.md) · [Source](Source/) · [Audio IDs](assets.json)

## Engine audio

The two recordings on each stage play together. Throttle and listening distance change the balance between the low rumble and the sharper crackle. The mix fades to silence by 2,100 metres. Orbital views remain silent. The wind, gust and character freefall loops are gone. Pad radio static, venting and water deluge remain.

| Stage | Rumble | Crackle |
| --- | --- | --- |
| S43 Starship | [01 Flame Trench](Audio/01-Flame-Trench.wav) | [03 Shock Front](Audio/03-Shock-Front.wav) |
| B23 Super Heavy | [10 Ground Shaker](Audio/10-Ground-Shaker.wav) | [07 Thirty Three](Audio/07-Thirty-Three.wav) |

All four 12-second loops loaded from their approved private Roblox IDs in Studio. The original Flight 16 experience uses these IDs directly. A different owner may need [asset permissions](https://create.roblox.com/docs/projects/assets/privacy). The WAV files here are the original build inputs.

## Orbital exit

In v5, pausing during the atmospheric transition could hold a fully opaque overlay on screen. The screenshots show the same paused instant at T+03:10.96.

| v5 | v6 |
| --- | --- |
| ![Opaque atmospheric overlay in v5](Previews/v5_at_cut.png) | ![Ship and Earth visible through the transition in v6](Previews/v6_at_cut.png) |

The transition now peaks at 38% opacity and clears on pause. One ship stays in the scene from orbit through the catch, keeping the same meshes and surface materials. Steel and tile fallback colors protect against texture loading delays. The separate intermittent white hull was harder to reproduce, so the checks also track the model and its surfaces directly.

| Landing burn | Catch |
| --- | --- |
| ![Ship during landing burn](Previews/live_landing.png) | ![Ship in the tower arms](Previews/live_catch.png) |

## Verification

Studio sampled [1,979 frames of continuous descent](descent.json) from T+03:05 through T+03:53. All 242 hull meshes retained their finishes at each inspection. The meter registered no dropouts during 654 landing burn frames. [Camera checks](reentry.json) covered seeking, pausing, switching views and free cam. The [audio tests](sound.json) measured both layers across liftoff, ascent and the catches. Separate runs checked [distance](ranges.json) and [orbital silence](orbit.json). The test client measured the mix before muting its speakers.

From this directory, run the following with Python 3.10 or later and the full [v5 place](../Flight16_Publish_v5.rbxlx) available.

```sh
python build_update.py
python verify_release.py
```

The verifier checks the release against the source files, audio references and saved test results. For a fresh Studio run, use `python build_update.py --test F16_Test63` with the local QA template installed. Run the [client checks](Checks/) individually in that local place after it reports ready. Use `python verify_release.py F16_Test63` to compare the unedited test file with the release. Only the test file contains the mute marker.

Release SHA-256 is `84111d4c4ed6ffde7f9bf3858b2ebb249ea3510d1622f7ff33bb37845b5b1294`.
