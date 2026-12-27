"""Makes the final version of a tested scene: 1920x1080, 96 samples, motion blur, every texture packed inside, so the PC and the Mac can both render it (PC, 27 Dec 2026).
  blender -b <tested.blend> -y --python final_prep_v1.py -- <out.blend> [shutter=.5]      shutter 0 = no blur
Prints one line: READY <name> <frames> <MB> LEFT [textures that couldn't be packed]"""
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; sh = float(a[1]) if len(a) > 1 else .5; s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100; s.cycles.samples = int(os.environ.get("SMP", "96")); s.cycles.use_denoising = True; s.render.use_persistent_data = True; s.render.fps = 24
s.render.use_motion_blur = sh > 0; s.render.motion_blur_shutter = sh or .5; s.render.motion_blur_position = "START"      # START: a thing that jumps on a frame is not smeared
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "16"; s.frame_set(1); bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
fire = [v for v in bpy.data.volumes if v.filepath]      # the real fire lives in VDB files beside the scene: FIRE=128 takes the finer ones; such a scene renders only where those files are (the PC)
for v in fire: v.filepath = os.path.normpath(bpy.path.abspath(v.filepath)).replace("/r64/", f"/r{os.environ.get('FIRE', '64')}/").replace("\\r64\\", f"\\r{os.environ.get('FIRE', '64')}\\")
left = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]; os.makedirs(os.path.dirname(out), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
print("READY", os.path.basename(out), s.frame_end, "%.0f MB" % (os.path.getsize(out) / 1e6), "LEFT", left, "FIRE", [v.filepath for v in fire] or "", flush=True)
