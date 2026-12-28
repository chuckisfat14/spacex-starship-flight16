# Ship 43 in orbit

The orbital cameras show a short, continuous lap between the two tower catches. The real mission lasted about 22 hours in space. Its coast, satellite deployments, checkpoints and changing Earth rotation are compressed into a single illustrative circuit here. The path closes over Boca Chica so departure and return are visible on opposite horizons.

## Viewing the deployment

Choose **Scenes → Starlink deploy**. The door tips inward and slides up. A feed bar sends each satellite through the slot before the next moves down. The on-screen count goes from 0 to 24. A pair of blankets extends only after each vehicle clears Ship. [Hardware and deployment references](../StarlinkV3/Guide.md) identify the observed details, reconstructed dimensions and timing samples.

For a continuous external view, choose **Free cam**, select S43, drag around the stage and zoom in on the horizontal slot on the steel face. The clock still responds to **Space** while you move the camera. Choose **Recenter** if you pan away. The **Pad** view shows the sky from the tower instead.

## Camera and motion references

- The [SpaceX Flight 16 record](https://www.spacex.com/launches/starship-flight-16/) describes the orbital insertion, the long coast and the single sea-level engine used for deorbit.
- [Flight 16 clips indexed by Starship Desk](https://starshipdesk.com/media/?flight=F16) identify the [sunlit coast](https://x.com/SpaceX/status/2135127636913377552), [orbital insertion](https://x.com/SpaceX/status/2135128499014787518), [twilight crossing](https://x.com/SpaceX/status/2135137118473035847), [final checkpoint](https://x.com/SpaceX/status/2135431949602717767), [deorbit burn](https://x.com/SpaceX/status/2135448007923401142) and [entry](https://x.com/SpaceX/status/2135456917824696570). These views guide the steel-and-tile boundary, illuminated flap edge, curved horizon, thin atmosphere and blue-violet engine light.
- [SpaceX photographs in the December 21 launch report](https://www.space.com/space-exploration/launches-spacecraft/spacex-starship-flight-16-super-heavy-catch-starlink-satellites) show the nose camera angle and Ship from a deployed Starlink. The game uses a camera near the starboard forward flap and an external tracking view. Both render the painted vehicle geometry. The camera positions and framing are reconstructed.
- Three sea-level nozzles sit between the larger vacuum nozzles. The game lights one of the inner three during insertion and again after the vehicle has turned for deorbit. The half-turn approaching the burn takes roughly 31 game seconds. The opposite turn into entry starts after cutoff. Which nozzle fires, the attitude history, the star field and the timing of the half turns are visual choices. The external camera can see both the retrograde maneuver and the return to a banked, heat-shield-first entry attitude.
- The [SpaceX reentry frame at T+22:10:11](https://starshipdesk.com/media/videos/x-2135456917824696570-1-poster.jpg) shows a pink plasma layer streaming past the flank and aft flap at 82.5 km. Original textured geometry follows the Ship’s nose and sweeps aft along both sides during entry. The changing intensity and flow are visual approximations.

## Earth data

We acknowledge the imagery supplied by [NASA Global Imagery Browse Services (GIBS)](https://nasa-gibs.github.io/gibs-api-docs/), part of NASA’s Earth Science Data and Information System (ESDIS). The renderer uses geographic data from [NASA’s WMTS service](https://nasa-gibs.github.io/gibs-api-docs/access-basics/). The positions of continents, major weather systems and city lights come from these inputs.

| Coverage | Map layer | How it is used |
| --- | --- | --- |
| December 21, 2026 | NOAA-20 VIIRS corrected true-color reflectance, `VIIRS_NOAA20_CorrectedReflectance_TrueColor` | Cloud patterns, projected cloud shadows and the higher cloud shell |
| Global relief | [NASA Blue Marble](https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/), `BlueMarble_ShadedRelief` | Coastlines, daytime terrain and water colors |
| 2016 composite | [NASA Goddard VIIRS nighttime imagery](https://svs.gsfc.nasa.gov/30877), `VIIRS_Night_Lights` | City illumination on the night side. Credit to NASA GSFC, Miguel Román and Joshua Stevens |

The cloud field is a daily composite across many satellite passes. The weather at an exact webcast timestamp may differ. Near 46° N, 152° W, two North Pacific observations show the same front at different positions. The renderer aligns and blends the cloud edges locally to remove the rectangular join. Land and coastlines retain their geographic positions. Surface colors, sunlight, airglow, twilight, scattering and ocean brightness have been adapted for the game. The public map tiles are reprojected to a band along the flight path, split into 16 sectors and stored inside each place. They work offline.

Six additional NASA map tiles cover the 96 km square around Boca Chica using Blue Marble at 500 m and VIIRS at 250 m. They show the Gulf coastline, Laguna Madre, land, water and clouds while the camera climbs away from the modeled city. The same view returns on descent. The regional layer moves with the ground camera’s position relative to the launch site.

## Scale and implementation

The visual copy of Ship uses the original meshes and pivot. The planet uses a 6,371 km sphere. The simulated coast reaches approximately 275 km on the instruments. To show more black sky and a more distinct curve, the cameras increase the apparent distance smoothly between 45 and 240 km of altitude. During coast the image has the perspective of a 908 km orbit, with the horizon dipping about 29°. This leaves the flight path, speed, altitude readout and timing intact.

During the lower portions of ascent and descent the renderer gives the full-scale vehicle extra clearance, then rotates the planet around the camera to preserve the apparent horizon dip along the viewing direction. The view uses a fixed winter sun and a great circle from 25.996° N, 97.15° W at an illustrative 102° initial bearing. The simulated flight path and the two attitude changes do not reconstruct measured orbital elements.

The surrounding sky turns in the camera’s local orbital frame. The atmospheric edge is calculated from the observer’s position above the sphere. Insertion and deorbit use the fifth nozzle in the Ship assembly. All six exit locations are used for the preceding ascent. The original ground lighting, shadow and cloud settings return when the respective cameras close.

The four active ground and cloud map pairs use 20 MiB of editable images. Lighting, the stars, the exhaust, plasma and the regional transition add about 3.9 MiB. The CPU cache stores compressed strips and decodes the next sector incrementally as the flight progresses. A direct timeline jump can refresh up to four map pairs at once.
