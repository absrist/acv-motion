"""A real book on the film's desk (2 Jan 2027, user: "books - lets use the real image of the cover of the book"). Opens the packed desk scene with the plain book (BOOK.blend), takes the plain book away and
puts a paperback with the real cover in its place: front cover with the picture, spine and back in the cover's own edge colour, a block of pages.
  blender -b BOOK.blend -y --python book_cover_v1.py -- <cover.jpg> <out.png> [samples] [percent]
env: W H T (metres, the real size), K (bigger than real), ROT (degrees), BX BY (place of its middle on the desk), CAMP "x y z", LOOK "x y z", LENS, EXP, COAT, SAT, LAMPK, OUTB (save the blend)"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; cover, out = a[0], a[1]; smp = int(a[2]) if len(a) > 2 else 48; pct = int(a[3]) if len(a) > 3 else 100
E = lambda k, d: float(os.environ.get(k, d)); V3 = lambda k, d: Vector([float(v) for v in os.environ.get(k, d).split()]); sc = bpy.context.scene; D = bpy.data
for o in [o for o in D.objects if o.name.startswith("ACV_book_")]: o.hide_render = o.hide_viewport = True
k = E("K", "1.25"); W, H, T = E("W", ".14") * k, E("H", ".215") * k, E("T", ".018") * k; Z = .76; col = sc.collection
im = D.images.load(cover); px = list(im.pixels[:]); iw, ih = im.size; edge = [sum(px[(y * iw + x) * 4 + c] for y in range(0, ih, 7) for x in range(0, max(2, iw // 60))) / (len(range(0, ih, 7)) * max(2, iw // 60)) for c in range(3)]; lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def mat(name, color=None, img=None, rough=.34, coat=.35):
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .16
    if img:
        t = n.new("ShaderNodeTexImage"); t.image = img; t.extension = "EXTEND"; h = n.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = E("SAT", ".92"); h.inputs["Value"].default_value = E("VAL", ".92"); l.new(t.outputs[0], h.inputs["Color"]); l.new(h.outputs[0], p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value = (*color, 1)
    return m
mc = mat("ACV_cover_front", img=im, coat=E("COAT", ".35")); ms = mat("ACV_cover_spine", tuple(lin(v) * .85 for v in edge), coat=E("COAT", ".35")); mp = D.materials.get("ACV_page_edges")
root = D.objects.new("ACV_realbook", None); col.objects.link(root)
def mesh(name, verts, faces, mats, uv=None, smooth=False):
    me = D.meshes.new(name); me.from_pydata(verts, [], faces); o = D.objects.new(name, me); col.objects.link(o); o.parent = root
    for m in mats: me.materials.append(m)
    if uv:
        u = me.uv_layers.new(name="UV")
        for p in me.polygons:
            for li in p.loop_indices: u.data[li].uv = uv[me.loops[li].vertex_index]
    for p in me.polygons: p.use_smooth = smooth
    return o
# front cover: a grid that lifts a little towards the open side, with the picture on it; 0.5 mm thick
NX, NY = 24, 30; lift = E("LIFT", ".0035") * k; ct = .0005 * k; vs, uv = [], []
for j in range(NY + 1):
    for i in range(NX + 1):
        u, v = i / NX, j / NY; x = (u - .5) * W; y = (v - .5) * H; z = T + lift * max(0, (u - .12) / .88) ** 2.2 * (.75 + .25 * math.cos((v - .25) * 3.0)); vs.append((x, y, z)); uv.append((u, v))
fs = [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)]; f = mesh("ACV_rb_front", vs, fs, [mc], uv, True); s = f.modifiers.new("t", "SOLIDIFY"); s.thickness = ct; s.offset = -1; s.use_rim = True
b = mesh("ACV_rb_back", [(-W / 2, -H / 2, 0), (W / 2, -H / 2, 0), (W / 2, H / 2, 0), (-W / 2, H / 2, 0)], [(0, 1, 2, 3)], [ms]); s = b.modifiers.new("t", "SOLIDIFY"); s.thickness = ct; s.offset = 1
n = 10; r = .0016 * k; prof = [(-W / 2 + .0002, 0)] + [(-W / 2 - r * math.sin(math.pi * i / n) * .9, T * i / n) for i in range(1, n)] + [(-W / 2 + .0002, T)]; vs = [(x, y, z) for y in (-H / 2, H / 2) for x, z in prof]; m_ = len(prof); mesh("ACV_rb_spine", vs, [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)], [ms], None, True).modifiers.new("t", "SOLIDIFY").thickness = ct
q = .0012 * k; X0, X1, Y0, Y1 = -W / 2 + .0006, W / 2 - q, -H / 2 + q * .7, H / 2 - q * .7; ST = 40; vs, fs = [], []      # the pages: 40 thin sheets-blocks, each a hair different
import random; rs = random.Random(4)
for i in range(ST):
    z0, z1 = ct + (T - 2 * ct) * i / ST, ct + (T - 2 * ct) * (i + .86) / ST; d = rs.uniform(-.0004, .0004) * k; e = rs.uniform(-.0003, .0003) * k; o0 = len(vs); vs += [(X0, Y0 + e, z0), (X1 + d, Y0 + e, z0), (X1 + d, Y1 + e, z0), (X0, Y1 + e, z0), (X0, Y0 + e, z1), (X1 + d, Y0 + e, z1), (X1 + d, Y1 + e, z1), (X0, Y1 + e, z1)]; fs += [tuple(o0 + v for v in t) for t in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
mesh("ACV_rb_pages", vs, fs, [mp]); root.location = (E("BX", ".03"), E("BY", ".04"), Z + .0004); root.rotation_euler = (0, 0, math.radians(E("ROT", "-14")))
cam = sc.camera
for o in (cam,): o.animation_data_clear(); [o.constraints.remove(c) for c in list(o.constraints)]
P, L = V3("CAMP", "-.02 -.36 1.20"), V3("LOOK", "-.045 .035 .77"); cam.parent = None; cam.matrix_world = Matrix.Translation(P) @ (L - P).to_track_quat("-Z", "Y").to_matrix().to_4x4(); cam.data.lens = E("LENS", "44")
cam.data.dof.use_dof = True; fo = D.objects.new("rb_focus", None); col.objects.link(fo); fo.location = (root.location.x, root.location.y, Z + T); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = E("FSTOP", "5.6")
for o in D.objects:
    if o.type == "LIGHT" and "lamp_spot" in o.name: o.data.energy *= E("LAMPK", "1.0")
sc.view_settings.exposure = E("EXP", str(sc.view_settings.exposure)); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, pct; sc.cycles.samples = smp; sc.cycles.use_denoising = True
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
if os.environ.get("OUTB"): bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.environ["OUTB"], compress=True)
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("[book]", out, "edge", [round(v, 2) for v in edge], flush=True)
