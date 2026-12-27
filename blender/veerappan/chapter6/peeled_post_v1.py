"""A hut post seen close is a peeled trunk with long fibres, not bark (28 Dec 2026: in VI S46 the bark picture, blown up, looked like crumpled foil). Changes the material of the posts in a finished, packed scene, nothing else.
  blender -b scene.blend -y --python peeled_post_v1.py -- <new.blend or -> <test picture without .png, or -> [material ...]        env LIGHT 1 (brighter, darker), FR = frame, BOX = x0,x1,y0,y1 of the test cut-out (0 to 1)"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; K = E("LIGHT", "1")
def peel(mat):
    nt = mat.node_tree; N, L = nt.nodes, nt.links; bs = N["Principled BSDF"]; hs = N["Hue/Saturation/Value"]; tc = N["Texture Coordinate"]; bump = N["Bump"]
    def noise(scale, detail, rough, dist): m = N.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = scale; L.new(tc.outputs["Object"], m.inputs["Vector"]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = dist; L.new(m.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Fac"]
    def math(op, x, y, clamp=False):
        m = N.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
        for i, v in ((0, x), (1, y)): (L.new(v, m.inputs[i]) if hasattr(v, "links") or hasattr(v, "is_output") else setattr(m.inputs[i], "default_value", v))
        return m.outputs[0]
    fib = noise((95, 95, 2.6), 5, .62, .25); wide = noise((26, 26, .9), 3, .55, .5); worn = noise((5, 5, 2.2), 2, .5, 0); h = math("ADD", math("MULTIPLY", fib, .55), math("MULTIPLY", wide, .45)); r = N.new("ShaderNodeValToRGB"); L.new(h, r.inputs["Fac"]); e = r.color_ramp.elements; e[0].position, e[1].position = .36, .66; e[0].color = (.020 * K, .0165 * K, .0125 * K, 1); e[1].color = (.150 * K, .126 * K, .096 * K, 1); q = e.new(.47); q.color = (.078 * K, .065 * K, .049 * K, 1)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; A, B_ = [i for i in mx.inputs if i.type == "RGBA"][:2]; L.new(r.outputs["Color"], A); w = N.new("ShaderNodeMapRange"); L.new(worn, w.inputs["Value"]); w.inputs["From Min"].default_value, w.inputs["From Max"].default_value, w.inputs["To Min"].default_value, w.inputs["To Max"].default_value = .3, .7, .72, 1.15; L.new(w.outputs["Result"], B_)
    hs.inputs["Saturation"].default_value = 1; hs.inputs["Value"].default_value = 1; L.new([o for o in mx.outputs if o.type == "RGBA"][0], hs.inputs["Color"]); L.new(h, bump.inputs["Height"]); bump.inputs["Strength"].default_value = .55; bump.inputs["Distance"].default_value = .004; bs.inputs["Specular IOR Level"].default_value = .15
    for l in list(bs.inputs["Roughness"].links): L.remove(l)
    bs.inputs["Roughness"].default_value = .88; print("[post]", mat.name)
for n in a[2:] or ["ACV_pole_light", "ACV_pole"]: peel(bpy.data.materials[n])
if a[1] != "-":
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sm, dp = sc.cycles.samples, sc.render.image_settings.color_depth; sc.cycles.samples = 64; r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [float(v) for v in os.environ.get("BOX", ".72,.97,.10,1").split(",")]; r.image_settings.color_depth = "8"; sc.frame_set(int(E("FR", "150"))); r.filepath = a[1] + ".png"; bpy.ops.render.render(write_still=True); r.use_border = r.use_crop_to_border = False; sc.cycles.samples = sm; r.image_settings.color_depth = dp
if a[0] != "-": sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=a[0], compress=True); print("[post] saved", a[0])
