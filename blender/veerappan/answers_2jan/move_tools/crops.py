import cv2, numpy as np, sys
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/mv/full/"; o=[]
for n in sys.argv[2:]:
    x=cv2.imread(S+n+".png",cv2.IMREAD_UNCHANGED)[:,:,:3]; x=(x/257).astype(np.uint8) if x.dtype==np.uint16 else x; h,w=x.shape[:2]; k=min(960/w,520/h); x=cv2.resize(x,(int(w*k),int(h*k)),interpolation=cv2.INTER_CUBIC); c=np.zeros((520,960,3),np.uint8); c[:x.shape[0],:x.shape[1]]=x; cv2.putText(c,n,(8,24),0,.7,(120,200,255),2); o.append(c)
if len(o)%2: o.append(o[0]*0)
cv2.imwrite(S+sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,92])
