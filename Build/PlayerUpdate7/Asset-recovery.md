# Starbase after camera cuts

## Diagnosis

The missing platform in the Player screenshot belongs to the Pad Two district. The tower, stairs and launch mount load separately, and collision still supports the avatar. The Player log showed a successful first load of the city, coast, scrub and all 837 vehicle and structure material bindings. It did not record a later script exception that would identify the specific rendering failure in that session.

In the v6 Studio test, eight switches between flight and Explore removed the Pad Two district from the active scene four times and removed the two detailed apron patches a total of sixteen times. They eventually returned in Studio. The old code treated a district with an unchanged detail level as healthy even when one of its parts was missing. It also permanently excluded a terrain patch after one failed load, and stopped checking the queue when the camera stood still. A controlled packet failure reproduced that permanent exclusion.

## Changes

- [Starbase](Source/Starbase.client.luau) keeps both original-detail Pad Two meshes in the scene. The other districts reuse display instances with the same baked mesh content as their templates. A level change brings the new geometry into view before hiding the old set. A low-frequency check restores missing or hidden copies without changing any collision shapes.
- [Ground detail](Source/GroundDetail.luau) keeps the 20 lots around the launch site, including the two apron halves. Their distance fade is unchanged. Outlying lots can still expire after 21 seconds away. A stationary camera gets a maintenance check every 1.5 seconds. Failed lots retry independently after 0.25 seconds, then at increasing intervals up to 8 seconds while needed.
- [Portable](Source/Portable.luau) and the ground texture loader release temporary editable objects even when a bake reports an error. The existing shared mesh limit and single ground worker remain in effect.

## Regression checks

In the [v7.1 Studio run](Validation.json), the eight switches caused zero pad and apron removals. A separate run kept the camera in orbit beyond the terrain eviction interval before switching back. The [concrete apron and sloping shoulders](Previews/Pad-return.jpg) remained visible. All nine destinations loaded, and the forced failure recovered in 2.08 seconds with 1.13 studs of camera movement, below the six-stud refresh threshold.

Run the three Luau checks in the muted, unpublished Studio test client after startup. Their guards reject a live place. The fault injection runs only inside the test.

| Check | Expected result |
| --- | --- |
| [Simulation swaps](Checks/asset-swap.luau) | Eight switches, zero pad or apron removals, 16 districts and both vehicles visible on return |
| [Ground travel](Checks/asset-travel.luau) | All nine stops reachable with one visible detail level per district and the same pad on return |
| [Forced repair](Checks/asset-repair.luau) | Restore a missing district, an individual mesh and hidden surfaces while the camera is stationary. The check temporarily withdraws the C2110Apron packet from the local test client, waits for failed loads and returns the packet. The expected warning identifies `C2110Apron`. |

[The offline queue test](Checks/asset_queue.py) runs the v6 and v7 schedulers in the Luau CLI against all 966 shipped lot bounds using simulated asset calls. The old scheduler made one attempt and left a hole. The revised scheduler recovered on the third attempt. It also passed 450 simulated camera switches, 32 seconds away in orbit and another forced removal with three temporary failures. All 21 lots near the on-foot camera were visible at the end with no duplicates.
