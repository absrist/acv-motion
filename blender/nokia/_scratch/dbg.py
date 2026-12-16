import bpy
sc = bpy.context.scene; print("CTX", sc.name)
ld = bpy.data.lights["NK_f_pl0_0"]
ad = ld.animation_data
print("AD", ad, ad.action if ad else None, getattr(ad, "action_slot", None) if ad else None)
for f in (1, 10, 14, 70):
    sc.frame_set(f)
    print("F", f, ld.energy, bpy.data.materials["NK_f_lamp0"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value)
