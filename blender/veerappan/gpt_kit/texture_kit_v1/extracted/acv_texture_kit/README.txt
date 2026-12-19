ACV DOCUMENTARY TEXTURE KIT
===========================

Designed for Blender 5.x / Cycles and the ACV two-tone night look.
All surface maps are desaturated greys. Teal (#397F78) and orange (#F4A340)
belong in scene lighting/emission, not in these base textures.

PBR MAP CONVENTIONS
-------------------
*_BaseColor.png : RGB, sRGB
*_Roughness.png : 8-bit grayscale, Non-Color
*_Normal.png    : tangent-space RGB normal, OpenGL convention (+Y green), Non-Color
*_Height.png    : 16-bit grayscale, Non-Color
                 ACV_mud_lane_wet_Height.png is RGBA16; alpha stores the
                 puddle mask (white = puddle, black = non-puddle).

REAL-WORLD TILE SIZES
--------------------
Material                         Tile size
ACV_mud_farmland                 8 m x 8 m
ACV_mud_shoulder                 2 m x 6 m (rut direction along tile Y)
ACV_tarmac_village               7 m x 7 m
ACV_mud_lane_wet                 6 m x 6 m
ACV_bark_tamarind                 1 m x 2 m (limewash band represented in base colour)
ACV_tile_mangalore_wet           2 m x 2 m
ACV_wall_limewash                 3 m x 3 m
ACV_tarpaulin_canvas              2 m x 2 m
ACV_granite_hill                  4 m x 4 m
ACV_forest_floor                  3 m x 3 m
ACV_riverbank_sand                4 m x 4 m

PROCEDURAL BLENDER MATERIALS
----------------------------
Run:
  blender -b --factory-startup --python acv_texture_kit.py -- C:/out/acv_texture_kit.blend

The script creates 11 named node-based Principled BSDF materials with fake
users. Object coordinates are interpreted in Blender object space; keep
1 Blender unit = 1 metre. Exposed Value nodes are named:
  CTRL | Tile Size (m)
  CTRL | Clod Size (m)
  CTRL | Damp Amount
  CTRL | Gloss Amount
  CTRL | Base Grey

VEGETATION ATLASES
------------------
Each atlas is a 2048 x 2048 RGBA PNG with a true transparent background and
a 4 x 4 arrangement of 16 isolated side-view elements. Cells are not
outlined. Use the alpha channel for cards; rotate/scale individual UVs.

NOTES
-----
These are procedural/generated starting assets, not scanned photogrammetry.
They are intentionally low-contrast and desaturated for night scenes.
Use real scene lights, exposure and Cycles reflections for the teal/orange
lighting accents. The maps are seamless in their periodic procedural fields;
inspect seams at production scale before final delivery.
