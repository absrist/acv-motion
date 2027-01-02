"""realify_cars.py: headlights that light the road, run from realify_plus.py (RF_CARS=1, night only).

The junction's vehicles are point clouds (one point per vehicle per frame: position, "fr" = frame, "ang" = heading,
the template's front along +X). For every vehicle in the rendered frame within RF_CARS_R metres of the aim point,
one spot light sits at its front bumper, aimed along its heading and 12 degrees down, so each car throws a warm
pool of light on the wet asphalt (and its reflection), and a small red point light sits at its rear bumper: the red
glow of the tail lights on the road behind it, and their red streaks in the wet road.
Uses names defined in realify.py: bpy, scn, Vector, math, os, c0.
"""
import numpy as np

_fr = scn.frame_current
_R = float(os.environ.get("RF_CARS_R", "700"))
_tilt = math.radians(12)
_data = {}


def _light(kind_en):
    if kind_en not in _data:
        ld = bpy.data.lights.new("headlight_%.1f" % kind_en, "SPOT"); ld.energy = 150.0 * kind_en
        ld.color = (1.0, 0.93, 0.82); ld.spot_size = math.radians(55); ld.spot_blend = 0.5; ld.shadow_soft_size = 0.15
        try: ld.use_shadow = True
        except Exception: pass
        _data[kind_en] = ld
    return _data[kind_en]


def _tail(kind_en):
    k = ("tail", kind_en)
    if k not in _data:
        ld = bpy.data.lights.new("taillight_%.1f" % kind_en, "POINT"); ld.energy = float(os.environ.get("RF_TAIL_W", "7")) * kind_en
        ld.color = (1.0, 0.05, 0.025); ld.shadow_soft_size = 0.12
        _data[k] = ld
    return _data[k]


_coll = bpy.data.collections.new("RF_headlights"); scn.collection.children.link(_coll)
_n = 0
for o in list(bpy.data.objects):
    if not o.name.startswith("ACV_junction_") or o.type != "MESH" or not o.modifiers: continue
    me = o.data
    if "fr" not in me.attributes or "ang" not in me.attributes: continue
    nv = len(me.vertices)
    if nv == 0: continue
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    fr = np.empty(nv, np.float32); me.attributes["fr"].data.foreach_get("value", fr)
    an = np.empty(nv, np.float32); me.attributes["ang"].data.foreach_get("value", an)
    sel = np.abs(fr - _fr) < 0.5
    kind = o.name[len("ACV_junction_"):]
    tpl = bpy.data.objects.get("GPT_veh_" + kind)
    half = (tpl.dimensions.x / 2 if tpl else 2.2) + 0.08
    hz = (tpl.dimensions.z * 0.42 if tpl else 0.7)
    en = {"motorbike": 0.35, "scooter": 0.3, "auto": 0.45, "bus": 1.4, "truck": 1.3}.get(kind, 1.0)
    ld = _light(en)
    mw = o.matrix_world
    for p, a in zip(co[sel], an[sel]):
        wp = mw @ Vector((float(p[0]), float(p[1]), float(p[2])))
        if (wp - c0).length > _R: continue
        f = Vector((math.cos(a), math.sin(a), 0.0))
        lo = bpy.data.objects.new("hl_%05d" % _n, ld); _coll.objects.link(lo)
        lo.location = wp + f * half + Vector((0, 0, hz))
        d = Vector((f.x * math.cos(_tilt), f.y * math.cos(_tilt), -math.sin(_tilt)))
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        lt = bpy.data.objects.new("tl_%05d" % _n, _tail(en)); _coll.objects.link(lt)
        lt.location = wp - f * half + Vector((0, 0, hz * 1.05))
        _n += 1
print("realify_cars: headlights", _n, "frame", _fr, flush=True)
