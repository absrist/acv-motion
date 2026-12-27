import cv2,sys,numpy as np
o,c,*f=sys.argv[1:]; c=int(c); t=[]
for p in f:
    a=cv2.imread(p); a=np.zeros((540,960,3),np.uint8) if a is None else cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA); g=cv2.cvtColor(a,6); print(p,"mean %.0f p5 %.0f med %.0f p95 %.0f"%(g.mean(),*np.percentile(g,(5,50,95)))); cv2.putText(a,p.split("/")[-1],(8,22),0,.6,(80,220,255),2); t.append(a)
while len(t)%c: t.append(np.zeros((540,960,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(t[i:i+c]) for i in range(0,len(t),c)]))
