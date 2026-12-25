"""Makes the land data for build_intro_s08_title_v2.py: where every tree stands (pos) and which way it faces (nrm), 3840x2160, from the home view of our 3D map.
  blender -b --factory-startup -y ../kidnap/plates_v2/K05_home_night.blend --python build_intro_s08_land_data_v1.py      (30 s; writes to C:/tmp_title/, then copy the .npy files to "land data" on S:)
  plate.png = the first frame of CH10_S01_descent-to-gajanur_plate_v3.mp4 (the same camera)."""
import bpy,sys
s=bpy.context.scene; c=s.camera; c.data.dof.use_dof=False
print("CAM",[list(r) for r in c.matrix_world],c.data.lens,c.data.sensor_width,c.data.sensor_fit)
for o in bpy.data.objects:
    if o.type in('MESH','VOLUME'): print(o.type,o.name,tuple(round(x,2) for x in o.dimensions),tuple(round(x,2) for x in o.location),len(o.data.vertices) if o.type=='MESH' else '',[m.type for m in o.modifiers],o.hide_render)
print("world",[n.type for n in s.world.node_tree.nodes] if s.world and s.world.node_tree else None)
for o in bpy.data.objects:
    if o.type=='VOLUME' : o.hide_render=True
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
s.render.engine='CYCLES'; s.cycles.device='GPU'; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01
s.render.use_motion_blur=False; s.render.use_compositing=False; s.render.use_sequencer=False
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=3840,2160,100
W=bpy.data.worlds.new('w0'); s.world=W; W.use_nodes=True
for n in W.node_tree.nodes:
    if n.type=='BACKGROUND': n.inputs[0].default_value=(0,0,0,1); n.inputs[1].default_value=0
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='32'
def go(kind):
    m=bpy.data.materials.new(kind); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); g=t.nodes.new('ShaderNodeNewGeometry'); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial')
    if kind=='pos': t.links.new(g.outputs['Position'],e.inputs[0])
    else:
        a=t.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=(.5,)*3; a.inputs[2].default_value=(.5,)*3; t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
    if kind=='pos':                       # emission can't be negative: move everything up by 100
        a=t.nodes.new('ShaderNodeVectorMath'); a.operation='ADD'; a.inputs[1].default_value=(100,)*3; t.links.new(g.outputs['Position'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
    t.links.new(e.outputs[0],o.inputs[0]); s.view_layers[0].material_override=m; s.render.filepath='C:/tmp_title/'+kind+'_4k.exr'; bpy.ops.render.render(write_still=True)
for l in s.view_layers: print("layer",l.name,l.use)
go('pos'); go('nrm')

import numpy as np
D="C:/tmp_title/"
for k in ("pos","nrm"):
    i=bpy.data.images.load(D+k+"_4k.exr"); i.colorspace_settings.name="Non-Color"; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]; a=a-100 if k=="pos" else a*2-1; np.save(D+k+"_4k.npy",a.astype(np.float32)); print(k,a.shape,a.min(),a.max())
