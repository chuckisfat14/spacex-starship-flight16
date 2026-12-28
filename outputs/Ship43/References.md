# Ship 43 · Visual references

The [SpaceX mission record](https://www.spacex.com/launches/starship-flight-16/) and [December rollout sequence](https://x.com/SpaceX/status/2134363928826159404) establish the flight configuration. This asset shows the intact vehicle before liftoff. The recovery footage supplies additional views. Thermal discoloration acquired during flight belongs to a different state of the vehicle.

Use the keys in the **Reference** column of [S43_Pivots.csv](Studio/S43_Pivots.csv) or each mesh's `reference` field in [S43_Assembly.json](Studio/S43_Assembly.json). Older images support features that remain visible on the later Ship. The source materials are linked for inspection. All delivered surfaces and geometry were built for this reconstruction.

## Supplied images

| Key | Evidence used | Configuration decision |
| --- | --- | --- |
| P1 | Stack silhouette, windward finish, position of the two flap pairs and location of the separation plane | Use the Ship above the truss. The silver lower barrel, fins and tower belong to separate assemblies. |
| P2 | Colleen Liedtke / NSF nose close-up. Tip rounding, curved rows, hexagonal tiles with cut returns, swept leading edges, forward trailing edges and contact fairings | Primary shape and tile study. Compare the eight radial samples in [stage 3](Validation.json) with the [forward view](Review/Forward_flaps.png). |
| P3 | Split engine photograph. Three large pale mouths, three smaller dark bells and circumferential ribs in the lower image | The upper image depicts Super Heavy. The lower image contributes relative sizes and visual arrangement. V3 engine photos govern the bell finish. |
| P4 | Printed assembly diagram. Barrel pitch, rough side elevation, four flap planforms and relative position of raceways | Used as a silhouette guide. The printing instructions, artificial part divisions and color labels do not define a flight vehicle. |
| P5 | Static firing view. Windward coverage, rows across the cylinder, taper near the crown and changes in specular reflection | The stand, ambient steam, sky and plume are excluded from the asset. |

## Dated evidence and dimensions

| Key | Evidence | What it controls |
| --- | --- | --- |
| M | [SpaceX presentation, slide 20](https://www.nationalacademies.org/cdn/materials/a1f3af75-9ea8-40f0-a966-3ae70c7112e0#page=20) and [Starship overview](https://www.spacex.com/vehicles/starship/) | V3 nominal height of 52.1 m, 9 m barrel and three vacuum plus three sea-level engines. |
| F1 | [SpaceX · Flight 16 rollout and stacking](https://x.com/SpaceX/status/2134363928826159404) | Check Ship identity, silhouette, finish, lower edges, exposed steel and tower orientation. |
| F2 | [Max Evans / NSF · December 19, 2026](https://x.com/_MaxQ_/status/2134193019335159890) | [Aft patch](https://pbs.twimg.com/media/HZ4q2zvXoAE4994?format=jpg&name=large), [rotated stencil](https://pbs.twimg.com/media/HZ4q4DsWwAAsU-A?format=jpg&name=large), [service face](https://pbs.twimg.com/media/HZ4q6OoWsAAvCd9?format=jpg&name=large), [nose and door](https://pbs.twimg.com/media/HZ4q6OxW0AAHQEH?format=jpg&name=large), [panel detail](https://pbs.twimg.com/media/HZ4q6PUWoAAmPc4?format=jpg&name=large) and [full side](https://pbs.twimg.com/media/HZ4sZPxWoAAy5Av?format=jpg&name=large). These views control the leeward equipment and asymmetry. |
| F3 | [SpaceX Ship catch](https://x.com/SpaceX/status/2135462114399494413), [flight coverage with SpaceX images](https://www.space.com/space-exploration/launches-spacecraft/spacex-starship-flight-16-ship-landing-holy-grail-of-rocketry-success) | Closed arm position, paired support regions below the nose and width of the heat shield near the shoulders. |
| E1 | [Earlier V3 side view](https://www.ixbt.com/img/n1/news/2026/4/3/HItp8fZWkAAycsk_large.jpg) and [root fairing detail](https://www.ixbt.com/img/n1/news/2026/1/5/HCHcEXHXEAA8cqm_large.jpg) | Relative flap span and fairing taper. The S39 experimental projecting fixtures have been excluded. |
| E2 | [V3 comparison and engine bay photographs](https://theweeklyspaceman.wordpress.com/2026/10/01/whats-new-on-starship-v3/) | Recess, open skirt, engine array, longitudinal details and contrast between the two bell types. |
| E3 | [Independent photographic dimension study](https://github.com/spacecraft-models/starship/blob/main/dimensions.md) | Secondary check on the barrel pitch and course count. Its older measurements apply only where consistent with F1 and F2. |
| R1 | [SpaceX Raptor 3 at McGregor](https://content.spacex.com/cms-assets/assets/Raptor_V3_Mc_G_20240802_1w3a8289_daa3a51ef3.jpg) | Exterior neck, lip shape, stepped collars and machined metal finish. |

## Accuracy limits

- **Profile.** A circular ogive, tangent to the barrel at 38.43 m, closes into a rounded crown. The largest difference from the trace of P2 at the eight sampled rows is 49 mm at the adopted scale. Camera position, lens distortion and skin thickness limit the precision of that comparison.
- **Thermal protection.** The 18,324 closed islands include partial tiles at seams. The count describes the mesh. The layout matches the visible stagger and cut pattern. It does not identify individual serials or provide an as-flown tile inventory.
- **Mechanical details.** Flap shaft lines, catch contact faces, connector planes, bell recess, ring thickness, fairing seams, raised hardware and weld spacing were fitted from photographs. Hidden pipework, flight-specific internal mechanisms and exact gimbal limits remain unknown. No internal engineering model is implied.
- **Breakup.** Tear patterns borrow the visible steel, ceramic, channel and nozzle shapes. The way they fold, separate and fall was authored for the fictional simulation. Flight 16 recovered both vehicles.

