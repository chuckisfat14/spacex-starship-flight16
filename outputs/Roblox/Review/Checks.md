# Flight 16 in Studio | Release checks

[Satellite release](Deployment.mp4) · [Double recovery](Recovery.mp4) · [Ride the rocket](Ride.mp4) · [Measurements](../Validation.json) · [Play guide](../Guide.md)

## Flight and payload

Both editions were played locally with a single client. The test copies muted the sound output. All times below use the compressed simulation clock.

| Check | Full | Portable |
| --- | ---: | ---: |
| Separate exits through the slot | 24 | 24 |
| Door movement | 1.173 m, 12.9° | 1.173 m, 12.9° |
| Largest stack offset | 0.294 mm | 0.294 mm |
| Position error after rewind | 0.000 mm | 0.000 mm |
| Nozzle and exhaust checks | 17 | 17 |
| Maximum exhaust origin error | 0.00195 studs | 0.00195 studs |
| Maximum engine mesh error | 0.00781 studs | 0.00392 studs |
| Peak turn rate before deorbit | 7.87°/s | 7.87°/s |
| Telemetry samples | 10,482 | 10,482 |
| Orbit accelerometer residual | 0.000509 m/s² | 0.000509 m/s² |
| Outbound and return bearings from north | 102.1° and 281.8° | 102.1° and 281.8° |
| Largest gap at either catch | 0.011 mm | 0.011 mm |
| Peak number of free bodies during a strike | 984 | 974 |

The dispenser starts full. The first spacecraft crosses the slot at +86.42 s and the last at +126.28 s. The checks counted 2, 11 and 24 at +91, +109.5 and +126.5 s. Seeking back to +100.84 s twice returned to six releases. The door returned to its closed position.

At +155.2 s the Ship coasts through a gradual turn with all six engines off. At +163.7 s one inner engine is lit. The return flip uses three, then two, then one, with none firing at +233.5 s. [The flight comparison](../References.md) separates confirmed events from the reconstructed steering, stage motion and camera timing.

## Viewer and walking

In both editions, the former viewer keys left the state unchanged. Space resumed and paused playback. Dragging and zooming changed the paused free camera. Recenter returned it to its initial range. Switching from Ship in orbit to the booster on the ground and back preserved the clock. The payload chapter, clean view, on-screen flight controls and panel toggles responded. The booster indicator and label both read `#FFBE6B`.

The booster ramp and the tower lift reached a working **Attach** prompt in each edition. The stair route was also completed in Full. A short tap cancelled. Completing the hold put the R6 avatar in a five-joint ragdoll on the first physics frame at T−10. The line runs from the torso to the original hull. **Detach** returned the avatar to the deck with its original animation controller.

| Edition | Stage | Observed hold | Active sockets | Travel in 0.84 s |
| --- | --- | ---: | ---: | ---: |
| Full | Booster | 0.385 s | 5 | 2.91 studs |
| Full | Ship | 0.401 s | 5 | 3.34 studs |
| Portable | Booster | 0.391 s | 5 | 3.27 studs |
| Portable | Ship | 0.389 s | 5 | 3.44 studs |

The separate return tests covered orbit, resetting on the transporter and leaving after the final catch. All six returned control to the same character without a remaining tether. Walking, jumping and idle playback used the default Roblox controller.

## Continuous runs

| Edition | Camera or rider | Frames | Average FPS | 95th percentile | Longest frame |
| --- | --- | ---: | ---: | ---: | ---: |
| Full | Automatic | 9,993 | 38.05 | 29 ms | 215.0 ms |
| Full | Ship ride | 9,403 | 35.89 | 32 ms | 78.1 ms |
| Full | Booster ride | 9,879 | 37.69 | 30 ms | 199.8 ms |
| Portable | Automatic | 12,753 | 48.67 | 26 ms | 81.4 ms |

Each run went from T−10 to +252 s without seeking, including the booster catch, loading, road transport, opposite approach and Ship catch. Full continuous runs preceded the last change to the independent city flight controls. A source comparison found only that module changed. Both final editions were then tested with those controls. Results are observations on one PC.

Six additional impact cases per edition covered both scrapes, two major strikes and two ground impacts. The live debris checks saw motion in all eight horizontal directions on the major strikes. No tested body was lost and reset cleared every free body. [Paired performance tests](Performance.md) and [recorded paths](Paths.html) are retained from the earlier debris build.

## Tower, transport and Starbase

In each edition the contact checks sampled the booster 243 times from +64 to +122 s, including the lift and transfer. The Ship checks used 90 samples from +232 to +252 s. The measured gaps describe alignment of the simulated anchors with the rails. They do not measure the real tower.

The [transporter](../../Transport/Guide.md) retained all 24 wheel banks and 96 tires after Blender and FBX reimport. All nine Starbase destinations loaded in both walking and flying views in Full. The avatar had ground support at every walking stop. The [field guide](OnBoard.html) includes the controls, lighting and night views.

## Local release and media

Both editions share 37 compiled scripts. Comparing each test file to its release accounted for the mute flag and renumbered instance references. The full Edit scene contains 1,866 local mesh parts. The content archive contains 1,936 checked files. Studio remains unpublished.

| Studio recording | Seconds | Frames | Dimensions | Peak amplitude |
| --- | ---: | ---: | ---: | ---: |
| [Recovery](Recovery.mp4) | 262.00 | 7,860 | 2064 × 960 | 0.749 |
| [Deployment](Deployment.mp4) | 54.50 | 1,635 | 2064 × 960 | 0.173 |
| [Ride](Ride.mp4) | 69.13 | 2,074 | 2064 × 960 | 0.753 |

The recordings use Studio client frames, captions and original effects. Decoding checked video frame counts, motion, audio length and peak levels. SHA-256 digests are recorded in the measurement file. The original impact films illustrate the earlier impact build.
