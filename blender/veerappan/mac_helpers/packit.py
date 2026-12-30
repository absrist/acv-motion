# a packed COPY of a Mac scene: every picture and font inside, motion blur as the Mac renders it (.5, START). The scene file itself isn't touched.
import bpy,os,sys
out=sys.argv[sys.argv.index("--")+1]; n=os.path.basename(bpy.data.filepath); r=bpy.context.scene.render
r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="START"
bpy.ops.file.pack_all(); p=os.path.join(out,n); bpy.ops.wm.save_as_mainfile(filepath=p,copy=True,compress=True)
print("[pack] %s %.0f MB"%(n,os.path.getsize(p)/1048576),flush=True)
