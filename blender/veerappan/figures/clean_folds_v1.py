"""Our people came from a picture (TRELLIS). Beside its colours every model has a picture for the fine folds (a normal map), and where arm and body touch, that picture points the wrong way:
black patches inside the sleeves, a torn-looking side seam on the shirt, black holes in the hands. Seen 28 Dec 2026 on the man closest to the lens in VII S01. The shape itself is clean.
Here the fold picture only counts where it agrees with the shape; where it points away, the smooth shape is used. Good folds stay.
    import clean_folds_v1 as CF; CF.clean(material)                     people3d.look() does it by itself since 28 Dec
    blender -b <scene.blend> -y --python figures/clean_folds_v1.py -- <new.blend>       repairs a finished, packed scene (every material of our people in it)"""
import bpy, sys


def clean(m, lo=.90, hi=.97):
    """lo, hi = how far a fold may point away from the shape (cosine): under lo it is thrown away, over hi it stays as it is"""
    if not m or not m.node_tree: return 0
    N, L = m.node_tree.nodes, m.node_tree.links; done = 0
    for B in [n for n in N if n.type == "BSDF_PRINCIPLED"]:
        s = B.inputs["Normal"]
        if not s.links or s.links[0].from_node.type != "NORMAL_MAP": continue
        nm = s.links[0].from_socket; g = N.new("ShaderNodeNewGeometry"); g.name = "ACV_clean_folds"; d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; L.new(nm, d.inputs[0]); L.new(g.outputs["Normal"], d.inputs[1])
        r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; L.new(d.outputs["Value"], r.inputs[0])
        x = N.new("ShaderNodeMix"); x.data_type = "VECTOR"; L.new(r.outputs[0], x.inputs[0]); L.new(g.outputs["Normal"], x.inputs[4]); L.new(nm, x.inputs[5]); L.new(x.outputs[1], s); done += 1
    return done


def ours(m):
    """a material of one of our people: its picture nodes are the ones the .glb brought (Image_0, Image_1, Image_2, also with .001 behind)"""
    if not m or not m.node_tree: return False
    return any(n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("Image_") for n in m.node_tree.nodes) and any(n.type == "NORMAL_MAP" for n in m.node_tree.nodes)


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; M = [m for m in bpy.data.materials if ours(m)]; n = sum(clean(m) for m in M)
    print("CLEAN", n, "of", len(M), "materials of our people:", [m.name for m in M][:8])
    if a and a[0].endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=a[0], copy=True, compress=True); print("SAVED", a[0])
