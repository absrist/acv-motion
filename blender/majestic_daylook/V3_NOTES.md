# Majestic Blender v3: full notes

_Written 2026-12-15 on the Mac. Status: **parked**. The stills were shown to the user. The user said the 12 s video is "not required for now; keep note of it", so it has not been rendered. Everything needed to pick it up again is below._

## Where it came from
- **v2** (`CH01_majestic_blender_v2.blend`) was rendered on 2026-12-15 as `CH01_majestic_blender_test_v2.mp4`.
  - What the user liked: the vehicle motion, shadows, crispness, sharpness, quality, light and colours.
  - What they didn't like: the camera shake was too much. That led to the no-shake rule in Frame Rules section 13.
  - v2 is not used in the film; it is kept as the look reference.
- **What the user asked for in v3** (2026-12-15):
  - road colour, lanes, and a divider between the two directions of traffic;
  - street lights, electric poles and wires;
  - vehicle colours that match real streets;
  - a different texture for each building, not different colours ("I like the colours here");
  - denser trees.

## Files (all in this folder)
| File | What it does |
| --- | --- |
| `CH01_majestic_blender_v3.blend` | The built v3 scene. It is made from v2 by `v3_build.py`; v2 is never saved over. |
| `v3_build.py` | Opens v2, mutes the camera shake, runs the modules below, saves v3 and prints `V3REPORT {json}`. |
| `v3_common.py` | Helpers: `Graph` / `GN` node builders, `simple_mat`, `lin(hex)`, and `CENTRE = (100,184,0)`. |
| `v3_roads.py` | Road colour, the one-way split, medians, lane paint, footpaths, street lights, poles and wires, and the bus stand trim. |
| `v3_buildings.py` | Per-building texture and window style (`ACV_building` material), and roof water tanks. |
| `v3_trees.py` | Denser street-tree rows and clumps of trees (GN `ACV_v3_trees`). |
| `v3_vehicles.py` | Car and truck paint variants, and one-way-aware traffic (builds on `v2_traffic.py`). |
| `v3_stills.py` | Test or review stills; `detail` adds a road close-up and a close-up of the station. |
| `v2_*.py` | Still used: textures (`_img`, `_mean_lum`), traffic, the bus stand. |

## How to run (Mac, from `motion/blender`)
```
B=/Applications/Blender.app/Contents/MacOS/Blender
# rebuild v3 from v2 (~3-4 min)
$B -b majestic_daylook/CH01_majestic_blender_v2.blend --python majestic_daylook/v3_build.py
# stills: -- <out dir> <tag> <res %> <samples> <frames,comma> [detail]
cd majestic_daylook && $B -b CH01_majestic_blender_v3.blend --python v3_stills.py -- <out> v3 100 96 1,110,200,288 detail
```
**To render the video when the user asks:**
- Render the 288 frames like v2 (Metal GPU, 96 samples, 1080p) into `frames_v3/`.
  - Write a progress job file in `~/.claude/progress-jobs/` (`match ^f_\d+\.png$`, total 288).
  - v2 took about 10 s a frame on the M5 Pro. v3 has more geometry, so expect roughly 10-15 s a frame, about 50-70 min in all.
- Encode like v2: ffmpeg `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u`, then x264 crf 14 `-tune grain`.
  - Output: `CH01_majestic_blender_test_v3.mp4` in the film's `05 Videos/Graphics/Tests`.
  - Copy it to the PC as well.
- Show stills again first if anything has changed since.

## What v3 changed, in detail

### Roads (`v3_roads.py`)
- **Colour:** `ACV_road_main` #6e6a64 and `ACV_road_minor` #857f77. The texture layer is softened (Mix factor 0.45) so the asphalt doesn't look like gravel from the air.
- **One-way split:** most of Majestic's main roads are OSM one-way pairs (dual carriageways).
  - OSM counts: primary 217 ways one-way and 11 two-way; secondary 123 and 32; tertiary 91 and 122.
  - `split_oneway()` reads `majestic_big.osm` (`blender-addons/blosm-data/osm/`) and matches each way to a Blosm spline by its endpoints. The equirectangular projection matches to about 2 cm.
  - One-way splines move into `majestic_big.osm_roads_<cls>_oneway`, turned to face the direction of travel. Each new object gets its own profile copy in `ACV_road_profiles`.
  - Result: primary_oneway 207 splines, secondary_oneway 190, tertiary_oneway 89.
- **Road widths (half widths, m):**
  - primary 6.5, secondary 5.5, tertiary 3.5;
  - primary_oneway 5.0, secondary_oneway 3.8, tertiary_oneway 3.5.
- **Medians between the two halves** (`median_points()`):
  - It pairs opposite-direction samples every 4 m (search radius 45 m, gap up to 30 m), skips places where another road crosses, and writes the point cloud `ACV_v3_median_pts`.
  - Each median has kerbs, black and yellow striped sides, and soil and grass on top.
  - Two-way primary and secondary roads get a centre median (0.5 and 0.35 m).
  - **Gotcha:** the partner half was found on the *left* of the travel direction, not on the right as left-hand traffic would suggest. The data are mirrored, so the code takes whichever side the partner is on.
  - Count: 5,041 median pieces.
- **Street lights:**
  - Single-arm lamp posts (9.5 m) stand on the median edge every 8th sample, staggered between the two halves, with the arm over that carriageway.
  - Two-way roads get double-arm lights.
  - Count: 659.
- **Lane paint:** white dashes on every 2nd 4 m point (±3.5 two-way primary, ±2.95 secondary, ±1.67 primary_oneway), plus edge lines.
- **Footpaths:** brick pavers with a grey kerb.
  - There is none on the median side.
  - There is none where the next paved surface is closer than footpath width + 0.3 m. This uses a probe against the roads, the bus stand and the paved service and pedestrian areas.
- **Electric poles and wires:**
  - Concrete poles (9 m, with a cross-arm and a lamp arm) stand every 36 m on tertiary, residential, unclassified and service roads.
  - There are four wires per span with a 0.55 m sag.
  - There are no poles within 175 m of the bus stand yard (centre 96,122).
  - Road furniture only goes within 1,400 m of the station.
- **Bus stand trim:** v2's straight south platform ran from x -40 to 240 and crossed Dhanvanthari Road. `trim_busstand()` removes the parts outside x -15 to 207 (64 faces).

### Buildings (`v3_buildings.py`)
- **Colours kept from v2:** wall #EDE6DA, roof #E4DCCD, window #B8B0A3, glass #9FA6A8.
- **A random value per building** comes from GN `ACV_v3_bld_id` (Mesh Island, `bld_rand` / `bld_rand2`). It picks:
  - **one of 9 wall textures**, used as light and shade detail only, with the colour unchanged. The textures are plastered_wall_02, concrete_wall_008, painted_plaster_wall, beige_wall_001, concrete_wall_006, white_plaster_02, painted_concrete, concrete_panels and brick_wall_10. Detail is clamped to 0.62-1.3 so no dark patches appear.
  - **window bay** 2.4-4.5 m, **floor height** 3.0-3.6 m, window size, and one of three styles: ribbon, balcony slab line or punched windows.
  - **windows** with a frame, mullions every 1.2 m and a different shade of glass per pane. About 70% of buildings get a sunshade (chajja) shadow line over each window.
- Rain streaks, darker walls near the street, and the roof texture concrete_floor_worn_001.
- **Roof water tanks:** black cylinders on flat roofs higher than 5 m (GN `ACV_v3_roof_tanks`).

### Trees (`v3_trees.py`)
- Rows on both sides of the roads. Spacing and lateral offset (m):
  - primary 8 and 10.6; secondary 8 and 9.4; tertiary 8.5 and 6.4;
  - residential and unclassified 9.5 and 4.8.
- Positions have random jitter, and some spots are left empty.
- Clumps of trees: a grid with density 0.0022, clustered with noise, at least 3 m from roads.
- Trees are kept off buildings (and at least 2.6 m from them), the railway and the bus stand.
- Same 6-tree kit as v2 (`ACV_tree_kit`). There are about twice as many trees as in v2.

### Vehicles (`v3_vehicles.py`)
- **Car paints, by weight:** white 9, silver 5, grey 3, black 2.5, red 2, blue 1.5, beige 1.
- **Truck paints:** orange 3, blue 2, yellow 2, white 1.5.
- The paint variants are copies of the model hierarchy that share the meshes, with the body material linked per object.
  - Collections are named `ACV_v_car_<colour>` / `ACV_v_truck_<colour>`. **Keep the `ACV_v_` prefix:** the kit is ordered by name, and a different prefix shifts the indices (scooters turned into buses).
- One-way roads get traffic in one direction only, with lanes by signed offset. Count: 5,540 vehicles.

### Camera
- Same move as v2 (`ACV_cam`, 24 mm, Track-To `ACV_target`). The Camera Shakify COPY_ROTATION is muted, so there is no shake.

## Outputs
- **Stills** (Mac): `~/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics/Tests/`
  - `CH01_majestic_blender_test_v3_start.png`, `_f110.png`, `_f200.png`, `_end.png`, `_detail_road.png`, `_detail.png`, and `_sheet.jpg`.
  - All are 1080p at 96 samples.
  - Not yet copied to the PC: the PC was off.
- No video was rendered.

## Open points / ideas for later
- At aerial distance, the building texture variety is subtle. It shows clearly in close-ups; a lower or closer camera move would show it more.
- The pole and wire network covers only the smaller roads near the station (1.4 km).
- Credits for the YouTube description: Poly Haven (CC0) textures painted_plaster_wall, beige_wall_001, concrete_wall_006, white_plaster_02, painted_concrete, concrete_panels, brick_wall_10. The v2 ones are already listed. They still need adding to the film's Project Notes on the PC.
