# is my AgX the same as Blender's own? the dim night picture: rendered as PNG by Blender against EXR + my transform
import bpy, os, sys, numpy as np, OpenImageIO as oiio, PyOpenColorIO as O
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/"
cfg=O.Config.CreateFromFile(os.path.join(bpy.utils.resource_path("LOCAL"),"datafiles","colormanagement","config.ocio"))
dv=O.LegacyViewingPipeline(); d=O.DisplayViewTransform(src="Linear Rec.709",display="sRGB",view="AgX"); dv.setDisplayViewTransform(d); dv.setLooksOverrideEnabled(True); dv.setLooksOverride("AgX - Medium High Contrast"); cpu=dv.getProcessor(cfg,cfg.getCurrentContext()).getDefaultCPUProcessor()
im=oiio.ImageBuf(S+"fl_s/A_sky.exr").get_pixels(oiio.FLOAT)[...,:3]*2**.9; im=np.ascontiguousarray(im,np.float32); cpu.apply(O.PackedImageDesc(im,im.shape[1],im.shape[0],3)); ref=oiio.ImageBuf(S+"fl_t/A_sky.png").get_pixels(oiio.FLOAT)[...,:3]
def cells(a,n=(18,32)): h,w=a.shape[:2]; return a[:h//n[0]*n[0],:w//n[1]*n[1]].reshape(n[0],h//n[0],n[1],w//n[1],3).mean((1,3))
A,B=cells(im)*255,cells(ref)*255; print("T mine",A.mean((0,1)).round(2),"blender",B.mean((0,1)).round(2),"biggest difference in a cell",np.abs(A-B).max().round(2),"mean",np.abs(A-B).mean().round(3)); print("T bright cell mine",A[A.sum(-1).argmax()//32,A.sum(-1).argmax()%32].round(1),"blender",B[A.sum(-1).argmax()//32,A.sum(-1).argmax()%32].round(1))
