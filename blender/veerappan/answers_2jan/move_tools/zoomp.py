"""zoomp.py OUT.jpg x0 y0 x1 y1 (share of the picture) file ... : the same piece of several pictures, enlarged, side by side"""
import cv2,sys,numpy as np,os
o=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); R=[]
for f in sys.argv[6:]:
    i=cv2.imread(f,cv2.IMREAD_UNCHANGED)[:,:,:3]; i=(i/257).astype(np.uint8) if i.dtype==np.uint16 else i; h,w=i.shape[:2]; i=i[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; i=cv2.resize(i,(int(i.shape[1]*560/i.shape[0]),560),interpolation=cv2.INTER_CUBIC).copy(); cv2.putText(i,os.path.basename(f)[:-4],(8,26),0,.7,(120,210,255),2); R.append(i)
w=max(i.shape[1] for i in R); cv2.imwrite(o,np.hstack([cv2.copyMakeBorder(i,0,0,0,w-i.shape[1]+6,cv2.BORDER_CONSTANT) for i in R]),[1,92])
