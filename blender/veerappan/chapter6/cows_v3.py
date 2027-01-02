"""v3 of the cattle at the old checkpost (2 Jan 2027, user: "Correct the cattle's faces, a bit more realistic"): the same 5 walking cows, road, light and camera as v2, with a real-looking Hallikar cow on every rig (cow_real.py).
  blender -b ENDING_S12_checkpost-with-cows_v2.blend -y --python cows_v3.py -- <out.blend or -> <still.png or -> <samples> <percent> <frame,frame,...>"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cow_real import real_cow, dress
A = sys.argv[sys.argv.index("--") + 1:]; log = lambda *a: print("[cows3]", *a, flush=True); sc = bpy.context.scene; src = real_cow(log=log)
for i, k in enumerate(os.environ.get("COATS", "white,grey,brown,white,grey").split(",")): dress(bpy.data.objects["ACV_cow_%d_rig" % i], src, k, log)
if A[0] != "-": bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A[0], compress=True); log("saved", A[0])
if A[1] != "-":
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = int(A[2]); sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; sc.render.resolution_percentage = int(A[3]); sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
    for f in (int(x) for x in A[4].split(",")): sc.frame_set(f); sc.render.filepath = A[1].replace(".png", "_%03d.png" % f); bpy.ops.render.render(write_still=True); log("DONE", sc.render.filepath)
