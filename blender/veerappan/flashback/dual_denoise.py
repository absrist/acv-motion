"""1 render, 2 noise cleanings: colour only above a line (no grain in the blur), the normal way below it (keeps texture). setup(scene, y0, y1): from the top y0 .. y1 in 1080p pixels is the soft border.  (Mac, 24 Dec, S13)"""
import bpy
def setup(s, y0, y1):
    vl = s.view_layers[0]; vl.cycles.denoising_store_passes = True; assert s.compositing_node_group is None or not s.render.use_compositing or len(s.compositing_node_group.nodes) <= 3, "the scene has its own compositor"
    im = bpy.data.images.new("dual_mask", 1920, 1080, float_buffer=True, is_data=True); import numpy as np
    top = 1079 - np.arange(1080); t = np.clip((y1 - top) / (y1 - y0), 0, 1); t = t * t * (3 - 2 * t); a = np.ones((1080, 1920, 4), np.float32); a[:, :, :3] = t[:, None, None]; im.pixels.foreach_set(a.ravel()); im.pack()
    g = bpy.data.node_groups.new("dual_denoise", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); N, L = g.nodes, g.links
    r = N.new("CompositorNodeRLayers"); r.scene = s; r.layer = vl.name; d = N.new("CompositorNodeDenoise"); m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; i = N.new("CompositorNodeImage"); i.image = im; o = N.new("NodeGroupOutput")
    L.new(r.outputs["Noisy Image"], d.inputs["Image"]); F = next(k for k in m.inputs if k.name == "Factor" and k.enabled); A, B = [k for k in m.inputs if k.enabled and k.name in "AB"]
    L.new(i.outputs["Image"], F); L.new(r.outputs["Image"], A); L.new(d.outputs["Image"], B); L.new(next(k for k in m.outputs if k.enabled), o.inputs[0])
    s.compositing_node_group = g; s.render.use_compositing = True
