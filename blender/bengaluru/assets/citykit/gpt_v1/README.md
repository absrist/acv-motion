# Bengaluru City Dressing Pack — Blender 5.x / SVG

## Files
- `buildings_blender5.py` — `build_building(footprint, floors, kind, detail)`; low-poly shells, parapets, rooftop tank/stair-head, optional facade detail.
- `trees_blender5.py` — `build_tree(tree_type, size, location=(0,0,0), seed=1)`; 18 species/size combinations.
- `facade_tiles.svg` — six seamless facade bay tiles, one floor high (300 cm) and one bay wide (360 cm).
- `roof_tiles.svg` — terrace, tiled and office roof modules; each module is 500 × 500 cm.
- `ground_tiles.svg` — seven seamless 500 × 500 cm ground patterns.
- `road_markings.svg` — lane markings, arrows, bus bay, median and kerb paint.
- `trees_top.svg` — top-view tree crown silhouettes in centimetres.

## Conventions
- Blender: metres, Z up; footprint XY points are metres.
- SVG physical assets: 1 SVG user unit = 1 cm. Import SVG curves and scale by 0.01 if the importer treats one SVG unit as one Blender metre.
- All SVG artwork uses closed filled paths; no strokes and no gradients.
- Palette: land `#F2F0EA`, roads `#D3CEC4`, earth `#D6C1A0`, greens `#5E9E3F` / `#7DAE5C`, water `#4FA3D9`, terracotta `#C8613A`, glass `#3A3F42`, trim `#C9C5BC`.

## Blender building API
`build_building(footprint, floors, kind="apartment", detail=0)`
- `footprint`: closed XY polygon as a list of (x, y) metre pairs; first point need not be repeated.
- `floors`: integer; each floor is 3 m.
- `kind`: `apartment`, `independent_house`, `office_glass`, `highrise_tower`, `shop_row`, `old_tiled_house`.
- `detail=0`: shell + parapet + black rooftop tank + stair-head room. Shell topology is footprint-driven; no decorative facade instances.
- `detail=1`: adds shallow window recesses, chajjas and simple balcony slabs/rails on the footprint's bounding-box elevations.
- Material slots: `wall`, `wall_shade`, `glass`, `frame`, `railing`, `tank`, `roof`.

## Blender tree API
`build_tree(tree_type="rain_tree", size="medium", location=(0,0,0), seed=1)`
- Types: `rain_tree`, `gulmohar`, `neem`, `coconut_palm`, `ashoka`, `silver_oak`.
- Sizes: `small`, `medium`, `large`.
- Material slots: `crown`, `crown_shade`, `trunk`.

## SVG ID and size inventory

### facade_tiles.svg
Every group is a 360 × 300 cm bay tile (300 cm floor height). Group IDs:
- `apartment_bay` — 360 × 300 cm
- `independent_house_bay` — 360 × 300 cm
- `office_glass_bay` — 360 × 300 cm
- `highrise_tower_bay` — 360 × 300 cm
- `shop_row_bay` — 360 × 300 cm
- `old_tiled_house_bay` — 360 × 300 cm
Individual path IDs are named by group prefix and component (`*_wall`, `*_window_*`, `*_grille_*`, `*_balcony_*`, `*_chajja_*`, `*_shutter_*`, `*_tile_*`, etc.). Each path's `id` is unique.

### roof_tiles.svg
- `terrace_roof` — 500 × 500 cm; parts `terrace_slab`, `terrace_parapet_top`, `terrace_tank`, `terrace_stair_head`.
- `tiled_roof` — 500 × 500 cm; parts `tiled_roof_base`, `tiled_roof_plane_a`, `tiled_roof_plane_b`, `tile_ridge_a_0..9`, `tile_ridge_b_0..9`.
- `office_roof` — 500 × 500 cm; parts `office_roof_slab`, `office_ac_unit_0..2`, `office_ac_grille_0..2`, `office_solar_panel_0..5`.

### ground_tiles.svg
Each pattern tile is 500 × 500 cm:
- `lawn_tile` — lawn green with repeated tuft shapes (`lawn_base`, `lawn_tuft_0..24`).
- `bare_red_earth_tile` — bare earth (`bare_red_earth_base`, `earth_patch_0..21`).
- `farm_rows_tile` — farm rows (`farm_rows_base`, `farm_row_-500..980`).
- `dry_lake_bed_tile` — cracked dry bed (`dry_lake_bed_base`, `crack_0..14`).
- `asphalt_tile` — asphalt (`asphalt_base`, `asphalt_grain_0..35`).
- `paving_stones_tile` — paving stones (`paving_stones_base`, `paver_0_0` etc., 10 columns × 10 rows).
- `water_ripples_tile` — water (`water_ripples_base`, `ripple_0..11`).

### road_markings.svg
- `lane_dash` — `lane_dash_mark`, 300 × 12 cm
- `edge_line` — `edge_line_mark`, 500 × 10 cm
- `double_centre_line` — `centre_line_a`, `centre_line_b`, combined 500 × 34 cm
- `zebra_crossing` — `zebra_bar_0..7`, overall 493 × 220 cm
- `stop_line` — `stop_line_mark`, 500 × 28 cm
- `turn_arrow_left` — `turn_arrow_left_mark`, 210 × 240 cm
- `turn_arrow_straight` — `turn_arrow_straight_mark`, 240 × 290 cm
- `turn_arrow_right` — `turn_arrow_right_mark`, 210 × 240 cm
- `bus_bay_box` — `bus_bay_outline` and `bus_bay_inner`, 1200 × 350 cm
- `median_kerb` — `median_kerb_base`, 1000 × 35 cm
- `yellow_black_kerb_paint` — `kerb_yellow_0..9` and `kerb_light_0..9`, 1000 × 35 cm

### trees_top.svg
- `rain_tree_top` — crown diameter 200 cm
- `gulmohar_top` — crown diameter 164 cm
- `neem_top` — crown diameter 156 cm
- `coconut_palm_top` — frond spread 140 cm
- `ashoka_top` — crown diameter 76 cm
- `silver_oak_top` — crown diameter 124 cm

## Notes
- Facade tiles are repeatable modules, not photogrammetric elevations; they are designed for low-poly city dressing and atlas rasterisation.
- For concave or irregular footprints, the building shell follows the supplied polygon. Facade detail is distributed along the polygon's axis-aligned bounding box for predictable low-cost dressing; use detail 0 for irregular footprints and distant city blocks.
- The tree builder joins low-poly components into one object. It is intended for instancing via Geometry Nodes.
