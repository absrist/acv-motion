import cv2, numpy as np, sys
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/o/full/"
def c(n,x0,y0,x1,y1,g=1.0,H=560):
    im=cv2.imread(S+n+".png")[y0:y1,x0:x1].astype(np.float32)/255; im=np.clip(im**(1/g),0,1)*255; im=im.astype(np.uint8); s=H/im.shape[0]; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); cv2.putText(im,f"{n} x{g}",(8,22),0,.6,(120,220,255),1,cv2.LINE_AA); return im
R=[[c("CAMERA",640,90,920,330),c("STOP",430,370,680,620,1.8),c("STOP",690,370,1240,620,1.8)],[c("TORCH",780,220,1130,520,2.4),c("CROP",1400,380,1920,760,2.0),c("GUEST",480,530,1020,860,2.0)]]
w=max(sum(i.shape[1] for i in r) for r in R); cv2.imwrite(S+"../../P.png",np.vstack([cv2.copyMakeBorder(np.hstack(r),0,0,0,w-sum(i.shape[1] for i in r),cv2.BORDER_CONSTANT) for r in R]))
