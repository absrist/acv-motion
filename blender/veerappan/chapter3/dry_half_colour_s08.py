import numpy as np, sys, os
from PIL import Image
D=os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter3/stills/"); im=np.asarray(Image.open(D+"s08_jail-wall_v4_still_4k_dry.png").convert("RGB")).astype(np.float32)/255
mx,mn=im.max(2),im.min(2); sat=(mx-mn)/np.maximum(mx,1e-4); warm=(im[...,0]>=im[...,1])&(im[...,1]>=im[...,2])
H,W=im.shape[:2]; k=W/1600; foot=np.interp(np.arange(W)/k,[0,165,340,715,1030,1300,1600],[738,713,687,611,557,508,461])*k
foot-=6*k; yy=np.arange(H)[:,None]; xs=np.arange(W)[None,:]/k; up=(900-(xs-670)*(352/930))*k; lo=(900-(xs-1385)*(163/215))*k      # the road's 2 edges
m=np.clip((yy-foot[None,:])/(6*k)+.5,0,1).astype(np.float32); m*=1-np.clip((yy-up)/(2*k)+.5,0,1)*np.clip((lo-yy)/(2*k)+.5,0,1)
m*=np.clip((sat-.11)/.05,0,1)*np.clip((im[...,0]-im[...,2])/.03,0,1)
Y=(im@np.array([.2126,.7152,.0722],np.float32))[...,None]; wc=im[int(im.shape[0]*.55):int(im.shape[0]*.62),1000:1500].mean((0,1)); wt=wc/(wc@np.array([.2126,.7152,.0722])); out=im+(Y*wt-im)*(.62*m[...,None]); o=D+"s08_jail-wall_v4_still_4k_dry_b.png"; assert not os.path.exists(o)
Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8)).save(o)
g=lambda a:a[int(H*.85):int(H*.95),200:900].mean((0,1)); w=lambda a:a[int(H*.55):int(H*.62),1000:1500].mean((0,1)); s=lambda c:(c.max()-c.min())/c.max()
print("ground sat",s(g(im)),"->",s(g(out)),"wall",s(w(im)),s(w(out)),"luma",g(im).mean(),g(out).mean())
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).resize((1600,900)).save("/private/tmp/claude-501/s/712565198575/scratchpad/dry_b.png")
