"""realify_words.py: words standing inside the scene, lit by it and lighting it (user, 2 Jan 2027: "we can blend some texts or
words with the city"; "Don't stress much on the overlay components, like fonts, letters, styles ... lets set a base").

    RF_WORDS=<json>   {"words": [{"text": "17 km", "at": [x, y], "size": 45, "extrude": 2.0, "color": "#F4F1EA",
                                  "glow": "#FFF2DC", "emit_day": 0.6, "emit_night": 4.0, "face": "camera"}]}

Each word stands on the real ground at (x, y) in the view's metres, upright, turned to face the camera, with a small rounded
edge (Principles 02). Exec'd by realify.py (needs scn, NIGHT, lin from there). A base for the look: the font is Blender's own.
"""
import json as _jw
from mathutils import Vector as _V

_wj = _jw.load(open(os.environ["RF_WORDS"], encoding="utf-8"))
_dgw = bpy.context.evaluated_depsgraph_get()
_camw = scn.camera.matrix_world.translation.copy()


def _ground(x, y):
    o = _V((x, y, 900.0))
    for _ in range(6):
        h, loc, nor, idx, ob, mx = scn.ray_cast(_dgw, o, _V((0, 0, -1)))
        if not h: return 0.0
        if ob is not None and ("haze" in ob.name.lower() or ob.name.startswith("ACV_word")): o = loc + _V((0, 0, -0.05)); continue
        if ob is not None and ob.name != "ACV_terrain": o = loc + _V((0, 0, -0.05)); continue     # through roofs and trees: the ground
        return loc.z
    return 0.0


for _i, _w in enumerate(_wj.get("words", [])):
    cu = bpy.data.curves.new("ACV_word_%d" % _i, "FONT"); cu.body = _w["text"]
    cu.align_x = "CENTER"; cu.align_y = "BOTTOM_BASELINE"; cu.size = float(_w.get("size", 40))
    cu.extrude = float(_w.get("extrude", 1.5)); cu.bevel_depth = float(_w.get("bevel", 0.25)); cu.bevel_resolution = 2
    ob = bpy.data.objects.new("ACV_word_%d" % _i, cu); scn.collection.objects.link(ob)
    x, y = _w["at"]; z = _ground(x, y) + float(_w.get("lift", 0.0))
    f = _V((_camw.x - x, _camw.y - y, 0.0)).normalized()
    ob.rotation_euler = (math.radians(90.0 - float(_w.get("lean", 0.0))), 0.0, math.atan2(f.x, -f.y))
    ob.location = (x, y, z)
    m = bpy.data.materials.new("ACV_word_mat_%d" % _i); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(_w.get("color", "#F4F1EA"))[:3], 1.0); b.inputs["Roughness"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (*lin(_w.get("glow", "#FFF2DC"))[:3], 1.0)
    b.inputs["Emission Strength"].default_value = float(_w.get("emit_night", 4.0) if NIGHT else _w.get("emit_day", 0.6))
    cu.materials.append(m)
    print("realify_words: '%s' at (%.0f, %.0f, %.1f), %.0f m from the camera" % (_w["text"], x, y, z, (_V((x, y, z)) - _camw).length), flush=True)
