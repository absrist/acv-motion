"""clipsheet.py OUT.jpg code:t,t,t ... : moments (seconds) of working clips of the version 9 film"""
import os,sys,cv2,numpy as np
A=sys.argv[1:]; sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
R=[]
for a in A[1:]:
    c,t=a.split(":"); F.T3.make(c); v=cv2.VideoCapture(F.T3.wc(c)); r=[]
    for x in t.split(","): v.set(cv2.CAP_PROP_POS_FRAMES,int(float(x)*24)); ok,i=v.read(); i=i if ok else np.zeros((586,1040,3),np.uint8); i=cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA).copy(); cv2.putText(i,c+" "+x,(8,350),0,.5,(120,210,255),1); r.append(i)
    R+=r
n=3; R+=[np.zeros_like(R[0])]*((-len(R))%n); cv2.imwrite(A[0],np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,90])
