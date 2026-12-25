import bpy,numpy as np,sys,glob,os
for p in sorted(glob.glob(sys.argv[-1]+"/flash_*.exr")):
    i=bpy.data.images.load(p); a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); np.save(p[:-4]+".npy",a.reshape(i.size[1],i.size[0],4)[::-1,:,:3].astype(np.float16)); print(os.path.basename(p),i.size[:],float(a.max()),float(np.percentile(a,99)))
