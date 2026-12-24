"""python -I check_silent_test.py <joined.mp4>: length, each chapter's start card, a frame every ~4 minutes, and long black stretches."""
import sys,os,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import build_silent_test_v2 as V; B=V.B
from concurrent.futures import ThreadPoolExecutor
f=sys.argv[1]; c=cv2.VideoCapture(f); n=int(c.get(7)); fps=c.get(5); exp=round((B.start("End")+B.F.length("End"))*24); print("frames",n,"expected",exp,"fps",fps,"length",B.F.c.mm(n/fps),"PASS" if n==exp and fps==24 else "FAIL")
def fr(t):
    c=cv2.VideoCapture(f); c.set(1,int(t*fps)); ok,a=c.read(); c.release(); return a if ok else np.zeros((720,1280,3),np.uint8)
ts=[B.start(k)+1.6 for k in B.ORDER]+list(np.linspace(100,n/fps-3,16)); im=list(ThreadPoolExecutor(6).map(fr,ts)); im=[cv2.resize(i,(426,240),interpolation=cv2.INTER_AREA) for i in im]
cv2.imwrite(B.SHEETS+"/joined_check.jpg",np.vstack([np.hstack(im[i:i+5]) for i in range(0,30,5)]),[1,85])
tt=np.arange(1,n/fps,4.); v=list(ThreadPoolExecutor(8).map(lambda t:fr(t)[:585,120:1160].mean(),tt)); bl=[B.F.c.mm(t) for t,x in zip(tt,v) if x<1.2]; print("black picture at (4 s steps):",bl)
