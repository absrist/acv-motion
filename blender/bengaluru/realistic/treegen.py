"""Bengaluru trees for the realistic shots (Mac, 2 Jan 2027): grown, not downloaded. Low-poly leaves, real crown shapes.

  blender -b --factory-startup --python treegen.py -- <trees.blend> [preview.png]

Rain tree (Samanea: wide flat umbrella crown, seen on the islands of Ulsoor), round mango / honge, tall silver oak, shrub.
Space colonisation: points fill the crown shape, branches grow towards them, leaf sprigs sit on the thin ends.
Mesh attributes: "lv" (random per sprig), "ch" (height inside the crown 0..1), material slots 0 = bark, 1 = leaf.
"""
import bpy, math, os, sys
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(argv[0])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)


def crown(kind, n, rng):
    if kind == "rain":                 # umbrella: a shallow dome, leaves only in its upper shell
        R, H = rng.uniform(11, 13.5), rng.uniform(14.5, 17.5)
        r = R * np.sqrt(rng.random(n)); a = rng.random(n) * 2 * np.pi
        lob = 1 + 0.16 * np.sin(3 * a + rng.random() * 6) + 0.10 * np.sin(5 * a + rng.random() * 6)
        top = H * (1 - 0.34 * (r / R) ** 2.2); z = top - rng.random(n) ** 1.3 * (0.20 + 0.10 * (1 - r / R)) * H
        return np.c_[r * lob * np.cos(a), r * lob * np.sin(a), z], H * 0.30
    if kind == "round":                # mango, honge: full dome down to 3 m
        R, H = rng.uniform(5, 6.5), rng.uniform(10.5, 13)
        v = rng.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v *= (0.55 + 0.45 * rng.random(n))[:, None]
        a = np.arctan2(v[:, 1], v[:, 0]); lob = 1 + 0.14 * np.sin(3 * a + rng.random() * 6) * np.cos(4 * v[:, 2] + rng.random() * 6)
        return np.c_[v[:, 0] * R * lob, v[:, 1] * R * lob, H * 0.58 + v[:, 2] * H * 0.41], H * 0.2
    if kind == "tall":                 # silver oak, eucalyptus: narrow, airy
        R, H = 3.6, rng.uniform(19, 23)
        z = rng.random(n) ** 0.8; r = R * (1 - z * 0.75) * np.sqrt(rng.random(n)) * (0.75 + 0.35 * np.sin(z * 22) ** 2); a = rng.random(n) * 2 * np.pi
        return np.c_[r * np.cos(a), r * np.sin(a), H * (0.22 + 0.78 * z)], H * 0.16


def grow(att, trunk, rng, step=0.62, infl=7.0, kill=1.25, it=90):
    P = [np.zeros(3)]; par = [-1]; lean = rng.normal(size=2) * 0.05
    while P[-1][2] < trunk:
        P.append(P[-1] + np.array([lean[0], lean[1], 1.0]) * step); par.append(len(P) - 2)
    P = np.array(P); par = list(par); alive = np.ones(len(att), bool)
    for _ in range(it):
        A = att[alive]
        if not len(A): break
        d = np.linalg.norm(A[:, None] - P[None], axis=2); k = d.argmin(1); dm = d[np.arange(len(A)), k]
        ok = dm < (infl if _ > 6 else 60); new, npar = [], []
        for i in np.unique(k[ok]):
            v = A[ok & (k == i)] - P[i]; v = (v / np.linalg.norm(v, axis=1)[:, None]).sum(0); v /= np.linalg.norm(v) + 1e-9
            v = v + rng.normal(size=3) * 0.16; v /= np.linalg.norm(v); new.append(P[i] + v * step); npar.append(int(i))
        if not new: break
        new = np.array(new); far = np.linalg.norm(new[:, None] - P[None], axis=2).min(1) > step * 0.35
        if not far.any(): break
        P = np.concatenate([P, new[far]]); par += [p for p, f in zip(npar, far) if f]
        idx = np.where(alive)[0]; d2 = np.linalg.norm(A[:, None] - P[-far.sum():][None], axis=2).min(1); alive[idx[d2 < kill]] = False
    return P, np.array(par)


def tree(name, kind, seed, natt, nleaf, lsize):
    rng = np.random.default_rng(seed); att, trunk = crown(kind, natt, rng); P, par = grow(att, trunk, rng)
    n = len(P); r = np.zeros(n); kids = np.bincount(par[par >= 0], minlength=n)
    acc = np.where(kids == 0, 0.028 ** 2.35, 0.0)
    for i in range(n - 1, 0, -1): acc[par[i]] += acc[i]
    r = acc ** (1 / 2.35); r *= {"rain": 0.48, "round": 0.28, "tall": 0.24}[kind] / r[0]; r[0] *= 1.5; r = np.maximum(r, 0.02)
    V, F, mat, lv, vo = [], [], [], [], 0
    for i in range(1, n):
        a, b = P[par[i]], P[i]; d = b - a; d /= np.linalg.norm(d) + 1e-9; s = 6 if r[i] > 0.12 else (4 if r[i] > 0.05 else 3)
        u = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < 0.95 else np.cross(d, [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
        t = np.arange(s) * 2 * np.pi / s; ring = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w
        V += [a + ring * r[par[i]] * (1 if kids[par[i]] < 3 else 0.9), b + ring * r[i]]
        for j in range(s): F.append((vo + j, vo + (j + 1) % s, vo + s + (j + 1) % s, vo + s + j)); mat.append(0); lv.append(0.5)
        vo += 2 * s
    ends = np.where((r < 0.075) & (P[:, 2] > trunk * 1.05))[0]; src = P[rng.choice(ends, nleaf)]
    c = src + rng.normal(size=(nleaf, 3)) * np.array([0.5, 0.5, 0.28]) * (1.15 if kind == "rain" else 0.9)
    nrm = rng.normal(size=(nleaf, 3)) * 0.62; nrm[:, 2] += 1.0
    if kind != "rain": o = c - np.array([0, 0, P[:, 2].max() * 0.5]); nrm = nrm * 0.8 + o / (np.linalg.norm(o, axis=1)[:, None] + 1e-6) * 1.1
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]; t = np.cross(nrm, rng.normal(size=(nleaf, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(nrm, t)
    L = lsize * rng.uniform(0.65, 1.35, nleaf)[:, None]; W = L * 0.34; fold = nrm * L * 0.10
    lvv = rng.random(nleaf)
    q = np.stack([c - t * L * 0.5, c + b * W - fold, c + t * L * 0.5, c - b * W - fold], 1).reshape(-1, 3)
    Vt = np.concatenate([np.concatenate(V), q]); k = np.arange(nleaf) * 4 + vo
    loops = np.concatenate([np.array(F).ravel(), np.c_[k, k + 1, k + 2, k + 3].ravel()]).astype(np.int32)
    nf = len(F) + nleaf; me = bpy.data.meshes.new(name); me.vertices.add(len(Vt)); me.vertices.foreach_set("co", Vt.ravel().astype(np.float32))
    me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops); me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(nf, dtype=np.int32) * 4)
    me.materials.append(BARK); me.materials.append(LEAF)
    me.polygons.foreach_set("material_index", np.concatenate([np.zeros(len(F)), np.ones(nleaf)]).astype(np.int32))
    me.update(calc_edges=True); me.validate()
    f = me.attributes.new("lv", "FLOAT", "FACE"); f.data.foreach_set("value", np.concatenate([lv, lvv]).astype(np.float32))
    zc = np.concatenate([np.zeros(len(F)), (c[:, 2] - c[:, 2].min()) / (np.ptp(c[:, 2]) + 1e-6)])
    f = me.attributes.new("ch", "FLOAT", "FACE"); f.data.foreach_set("value", zc.astype(np.float32))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    print("TREE", name, "nodes", n, "faces", nf, "size", np.ptp(Vt, axis=0).round(1), flush=True); return ob


def mat(name, a, b, rough, leaf):
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "lv"; oi = nt.nodes.new("ShaderNodeObjectInfo")
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = a; rp.color_ramp.elements[1].color = b; nt.links.new(at.outputs["Fac"], rp.inputs[0])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); nt.links.new(rp.outputs[0], hs.inputs["Color"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.72; mr.inputs["To Max"].default_value = 1.25; nt.links.new(oi.outputs["Random"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], hs.inputs["Value"])
    nt.links.new(hs.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough; p.inputs["Specular IOR Level"].default_value = 0.3
    if leaf:
        mh = nt.nodes.new("ShaderNodeMapRange"); mh.inputs["To Min"].default_value = 0.474; mh.inputs["To Max"].default_value = 0.512; nt.links.new(oi.outputs["Random"], mh.inputs["Value"]); nt.links.new(mh.outputs[0], hs.inputs["Hue"])
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tc = nt.nodes.new("ShaderNodeMix"); tc.data_type = "RGBA"; tc.blend_type = "MULTIPLY"; tc.inputs[0].default_value = 1
        nt.links.new(hs.outputs[0], tc.inputs[6]); tc.inputs[7].default_value = (1.5, 1.35, 0.5, 1); nt.links.new(tc.outputs[2], tr.inputs["Color"])
        mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.38; nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    else: nt.links.new(p.outputs[0], out.inputs[0])
    return m


BARK = mat("BARK", (0.055, 0.040, 0.028, 1), (0.13, 0.10, 0.075, 1), 0.85, False)
LEAF = mat("LEAF", (0.020, 0.050, 0.012, 1), (0.085, 0.140, 0.030, 1), 0.60, True)
T = [tree("T_rain_a", "rain", 1, 620, 24000, .62), tree("T_rain_b", "rain", 2, 560, 22000, .62), tree("T_rain_c", "rain", 3, 680, 26000, .60),
     tree("T_round_a", "round", 4, 420, 11000, .50), tree("T_round_b", "round", 5, 380, 10000, .52), tree("T_tall_a", "tall", 6, 380, 8000, .48)]
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
if len(argv) > 1:
    sc = bpy.context.scene; x = 0
    for o in T: w = max(o.dimensions.x, 9); o.location.x = x + w / 2; x += w + 2
    me = bpy.data.meshes.new("g"); me.from_pydata([(-50, -80, 0), (x + 50, -80, 0), (x + 50, 90, 0), (-50, 90, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("g", me); sc.collection.objects.link(g)
    cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co; cd.type = "ORTHO"; cd.ortho_scale = x + 4; co.location = (x / 2, -60, 18); co.rotation_euler = (math.radians(81), 0, 0)
    s = bpy.data.lights.new("s", "SUN"); s.energy = 4; s.color = (1, .8, .6); so = bpy.data.objects.new("s", s); so.rotation_euler = (math.radians(20), math.radians(-62), 0); sc.collection.objects.link(so)
    w = bpy.data.worlds.new("w"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .55, .7, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    sc.render.engine = "CYCLES"; pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "METAL"; pf.get_devices(); [setattr(d, "use", True) for d in pf.devices]
    sc.cycles.device = "GPU"; sc.cycles.samples = 48; sc.render.resolution_x = 2000; sc.render.resolution_y = 640; sc.render.filepath = os.path.abspath(argv[1]); sc.view_settings.view_transform = "AgX"; bpy.ops.render.render(write_still=True)
