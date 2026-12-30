"""sheet_focus_v1.py (Mac, 31 Dec 2026): CH07_S08b_the-sheet_v1 -> v2. Only the focus changes: it follows the paper's front edge, f/4; camera path, lens and light stay. The typed text stays unreadable.
blender -b CH07_S08b_the-sheet_v1.blend -y --python sheet_focus_v1.py -- OUT.blend STILLFOLDER 1,130,384"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; c = s.camera; cd = c.data; d = cd.dof; o = bpy.data.objects["ACV_press_sheet"]
def curves(ad):
    act = ad.action
    try: return [(cb, fc) for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    except AttributeError: return [(act, fc) for fc in act.fcurves]
F = range(s.frame_start, s.frame_end + 1); Z = {}; before = {}
for f in F:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ce = c.evaluated_get(dg); m = ce.matrix_world.copy(); inv = m.inverted(); before[f] = (tuple(v for r in m for v in r), ce.data.lens)
    vs = [o.matrix_world @ v.co for v in o.evaluated_get(dg).data.vertices]; y0, y1 = min(v.y for v in vs), max(v.y for v in vs); yk = y0 + .04 * (y1 - y0)
    band = [-(inv @ v).z for v in vs if abs(v.y - yk) < .02]; Z[f] = sum(band) / len(band)
for own, fc in curves(cd.animation_data):
    print("CURVE", fc.data_path, len(fc.keyframe_points))
    if fc.data_path in ("dof.focus_distance", "dof.aperture_fstop"): own.fcurves.remove(fc)
d.aperture_fstop = 4.0
for f in F: d.focus_distance = Z[f]; d.keyframe_insert("focus_distance", frame=f)
worst = 0
for f in F:
    s.frame_set(f); ce = c.evaluated_get(bpy.context.evaluated_depsgraph_get()); n = tuple(v for r in ce.matrix_world for v in r); worst = max(worst, max(abs(x - y) for x, y in zip(n, before[f][0])), abs(ce.data.lens - before[f][1]), abs(ce.data.dof.focus_distance - Z[f]))
step = max(abs(Z[f + 1] - Z[f]) for f in list(F)[:-1]); print("CHECK camera/lens/focus differ at most %.6f | focus %.3f to %.3f, largest step %.4f m | f/%.1f" % (worst, Z[F[0]], Z[F[-1]], step, d.aperture_fstop))
s.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=a[0], copy=True, compress=True)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for v in p.devices: v.use = v.type == "METAL"
s.cycles.device = "GPU"; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100; s.render.image_settings.file_format = "PNG"
for f in map(int, a[2].split(",")): s.frame_set(f); s.render.filepath = "%s/v2_%04d.png" % (a[1], f); bpy.ops.render.render(write_still=True); print("STILL", f, flush=True)
