"""Shapes that only GLOW (bulbs, tubes, lit windows, embers) don't count as lamps any more. They stay visible, also in water and glass.
Why: Blender spends light samples on every glowing shape. Beside a real lamp they are wasted: people and wet ground blink from picture to picture
(28 Dec 2026, 5 men on the road: 25 times fewer sparks on the wet shirts than before, 10 times fewer than with 4 times the render time; and their reflections in the wet road came back).
Only for scenes where a REAL lamp stands beside every glowing shape. Where the glow itself is the light (a window that lights the room): test first with pc_tools/glow_ab.py.
  blender -b <packed scene.blend> -y --python glow_not_a_lamp_v1.py -- <new.blend> [part of a material name to leave alone ...]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; new, keep = a[0], a[1:]; done = []
for m in bpy.data.materials:
    if not m.node_tree or any(k in m.name for k in keep): continue
    if any(n.type == "EMISSION" or (n.type == "BSDF_PRINCIPLED" and (n.inputs["Emission Strength"].links or n.inputs["Emission Strength"].default_value > 0)) for n in m.node_tree.nodes) and m.cycles.emission_sampling != "NONE": m.cycles.emission_sampling = "NONE"; done.append(m.name)
bpy.ops.wm.save_as_mainfile(filepath=new, compress=True, copy=True); print("GLOW off as lamps:", len(done), done[:12]); print("SAVED", new)
