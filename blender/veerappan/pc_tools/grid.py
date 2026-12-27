import cv2, numpy as np, sys, os
c=int(sys.argv[2]); w=int(sys.argv[3]); a=[]
for n in sys.argv[4:]:
    im=cv2.imread(n); im=np.zeros((540,960,3),np.uint8) if im is None else im; im=cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(im,os.path.basename(n)[:-4],(8,im.shape[0]-10),0,.55,(120,220,255),1,cv2.LINE_AA); a.append(im)
h=max(i.shape[0] for i in a); a=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,0,cv2.BORDER_CONSTANT) for i in a]
while len(a)%c: a.append(np.zeros_like(a[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[i:i+c]) for i in range(0,len(a),c)]))
