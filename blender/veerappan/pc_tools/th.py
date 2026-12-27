import cv2,numpy as np,sys
sys.stdout.reconfigure(encoding="utf8"); v=cv2.VideoCapture(sys.argv[1]); n=int(v.get(7)); print("frames",n,"fps",round(v.get(5),3),"size",int(v.get(3)),int(v.get(4))); keep={0:0,int(n*.25):0,int(n*.5):0,int(n*.75):0,n-1:0}; prev=None; D=[]; M=[]; i=0
while True:
    ok,f=v.read()
    if not ok: break
    if i in keep: keep[i]=f.copy()
    g=cv2.cvtColor(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32); M.append(g.mean())
    if prev is not None: D.append(np.abs(g-prev).mean())
    prev=g; i+=1
D=np.array(D); print("read",i,"mean brightness",round(np.mean(M),1),"min/max",round(min(M),1),round(max(M),1),"| change per frame median",round(float(np.median(D)),3),"max",round(float(D.max()),3),"at",int(D.argmax())+2,"| biggest against its neighbours",round(float(max(D[k]/max(1e-6,np.median(D[max(0,k-6):k+7])) for k in range(len(D)))),2))
P=[cv2.resize(k,(960,540),interpolation=cv2.INTER_AREA) for k in keep.values()]; P.append(np.zeros_like(P[0])); cv2.imwrite(sys.argv[2]+"_sheet.png",np.vstack([np.hstack(P[a:a+2]) for a in (0,2,4)])); cv2.imwrite(sys.argv[2]+"_full.png",list(keep.values())[2])
