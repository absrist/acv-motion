"""flashcheck.py folder step : light-sensitive viewers (WCAG 2.3.1 / Ofcom): a flash = a pair of opposing changes of relative luminance of 10 % or more where the darker one is under .80, over at least 25 % of a 10-degree field (about 341 x 256 of 1024 x 768 = 1/9 of the picture's area x .25).
Measured here per picture: what share of the picture jumps by .10 or more against the picture before; and the same for saturated red (R/(R+G+B) >= .8). Needs every picture: with a step it can only warn."""
import cv2,sys,glob,numpy as np
F=sorted(glob.glob(sys.argv[1]+"/f_*.png")); p=None; out=[]
for f in F:
    i=cv2.imread(f,cv2.IMREAD_UNCHANGED)[:,:,:3]; i=i.astype(np.float32)/(65535 if i.dtype==np.uint16 else 255); i=cv2.resize(i,(480,270),interpolation=cv2.INTER_AREA); l=i**2.2; y=l@np.float32([.0722,.7152,.2126]); s=i.sum(2)+1e-6; red=(i[:,:,2]/s>=.8)&(i[:,:,2]>.2)
    if p is not None: d=np.abs(y-p[0]); hit=((d>=.10)&(np.minimum(y,p[0])<.8)).mean(); rr=(red^p[1]).mean(); out.append((int(f[-8:-4]),hit,rr,float(y.mean())))
    p=(y,red)
lim=.25*341*256/(1024*768); print("limit %.4f of the picture"%lim); B=sorted(out,key=lambda q:-max(q[1],q[2]))[:10]; [print("picture %4d: %.4f of the picture jumps by 10 %% or more, red share change %.4f, mean %.4f"%q) for q in B]; print("over the limit:",[q[0] for q in out if max(q[1],q[2])>lim])
