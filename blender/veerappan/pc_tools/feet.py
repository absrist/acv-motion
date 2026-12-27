import bpy, numpy as np, sys
o=[c for c in bpy.data.objects["ACV_fig_0"].children if c.name.endswith("_body")][0]; K=o.data.shape_keys; print("KEYS",len(K.key_blocks),[round(k.frame,1) for k in K.key_blocks][:4],round(K.key_blocks[-1].frame,1),"act",[(c.data_path,len(c.keyframe_points),c.extrapolation,[(round(k.co[0],1),round(k.co[1],1)) for k in c.keyframe_points][:3]) for c in __import__("walk3d").curves(K.animation_data.action)] if False else "")
n=len(o.data.vertices)
for i,k in enumerate(K.key_blocks):
    c=np.empty(n*3,np.float32); k.data.foreach_get("co",c); c=c.reshape(-1,3); H=c[:,2].max(); low=c[c[:,2]<.30*H]; L=c[(c[:,0]<-.01)&(c[:,2]<.35*H)]; R=c[(c[:,0]>.01)&(c[:,2]<.35*H)]
    print("POSE",i,k.name,"L z %.3f y %.2f  R z %.3f y %.2f"%(L[:,2].min(),L[L[:,2]<L[:,2].min()+.03,1].mean(),R[:,2].min(),R[R[:,2]<R[:,2].min()+.03,1].mean()),"H %.2f"%H) if i in (0,1,2,3,4,6,8,10,12,14,16,18,20,24) else None
for f in (1,150,204,205,206,212,218):
    bpy.context.scene.frame_set(f); print("FRAME",f,"eval",round(K.eval_time,1))
