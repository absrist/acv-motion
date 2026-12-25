"""light layers for the gun flashes (PC, 25 Dec 2026): the van-from-far scene with every lamp, the sky and the mist cards off, and 1 small warm light among the trees per picture. Mixed at 24 frames a second by black_flashes_test. blender -b <van-far lights0.blend> --python flash_layers_v2.py -- <out folder> 0,1,2,.. <samples>"""
import bpy,sys,os,math,time
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; ids=[int(x) for x in a[1].split(",")]; smp=int(a[2])
sc=bpy.context.scene
miss=[i.name for i in bpy.data.images if i.source=="FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
T=r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/textures"; fix=0
for i in bpy.data.images:
    if i.source=="FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)):
        for r in (T,"S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Village set (ChatGPT generated, ours)/ACV_bark_tamarind")+tuple(os.path.dirname(bpy.path.abspath(x.filepath)) for x in bpy.data.images if x.filepath and os.path.exists(bpy.path.abspath(x.filepath))):
            p=os.path.join(r,os.path.basename(i.filepath.replace("\\","/")))
            if os.path.exists(p): i.filepath=p; i.reload(); fix+=1; break
print("missing",len(miss),"fixed",fix,[i.name for i in bpy.data.images if i.source=="FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))][:6])
print([o.name for o in bpy.data.objects if o.type=="LIGHT"],[o.name for o in bpy.data.objects if "mist" in o.name or "haze" in o.name])
sc.frame_set(1)
for o in bpy.data.objects:
    if o.type=="LIGHT": o.hide_render=True
    if "ACV_mist" in o.name: o.hide_render=True
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=="EMISSION": n.inputs["Strength"].default_value=0
            if n.type=="BSDF_PRINCIPLED" and not n.inputs["Emission Strength"].links: n.inputs["Emission Strength"].default_value=0
POS=[(-9.5,30,1.3),(8.8,27,1.3),(-10.5,49,1.4),(9.5,45,1.3),(-9,74,1.3),(8.5,79,1.4),(-15,62,1.3),(14,64,1.3),(-7.5,98,1.4),(11.5,56,1.2),(-12.5,40,1.2),(7.5,102,1.5),(-19,82,1.4),(18,88,1.4)]      # left and right of the road, near and far: never at the van itself
cp=bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
sc.render.engine="CYCLES"; sc.cycles.device="GPU"; sc.cycles.samples=smp; sc.cycles.volume_biased=True; sc.cycles.use_denoising=True; sc.cycles.denoising_use_gpu=True
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1920,1080,100
sc.view_settings.view_transform="Raw" if False else sc.view_settings.view_transform; sc.render.image_settings.file_format="OPEN_EXR"; sc.render.image_settings.color_depth="16"
L=bpy.data.lights.new("flash","POINT"); L.color=(1,.80,.52); L.shadow_soft_size=.10; o=bpy.data.objects.new("flash",L); sc.collection.objects.link(o)
for i in ids:
    o.location=POS[i]; L.energy=2600; t=time.time(); sc.render.filepath=f"{out}/flash_{i}.exr"; bpy.ops.render.render(write_still=True); print("layer",i,round(time.time()-t,1))
