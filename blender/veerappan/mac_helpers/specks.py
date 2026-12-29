import sys,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor as X
def one(p):
    c=cv2.VideoCapture(p); n=int(c.get(7)); best=(0,0,[]); 
    for k in (.03,.25,.5,.75,.97):
        c.set(1,int(n*k)); ok,f=c.read()
        if not ok: continue
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); g=cv2.medianBlur(g,3); bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,np.ones((19,19),np.uint8)); m=((bh>45)).astype(np.uint8); N,_,st,ce=cv2.connectedComponentsWithStats(m); L=[]
        for i in range(1,N):
            x,y,w,h,a=st[i]
            if a>90 or a<4 or max(w,h)>18: continue
            r=g[max(0,y-14):y+h+14,max(0,x-14):x+w+14]
            if np.median(r)>70 and np.percentile(r,75)-np.percentile(r,25)<14: L.append((int(x),int(y),int(a)))
        if len(L)>best[0]: best=(len(L),int(n*k),L[:4])
    return p,best
if __name__=="__main__":
    with X(6) as e:
        for p,b in e.map(one,sys.argv[1:]):
            if b[0]: print(p.split("/")[-1],b)
    print("clips",len(sys.argv)-1)
