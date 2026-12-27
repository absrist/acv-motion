# strip.py OUT.png COLUMNS NAME frame,frame,... [NAME frames ...]   pictures of a small preview side by side, frame numbers on them
import cv2,sys,numpy as np
P="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/pv/"; out,n=sys.argv[1],int(sys.argv[2]); a=[]
for nm,fr in zip(sys.argv[3::2],sys.argv[4::2]):
    for f in fr.split(","):
        im=cv2.imread(f"{P}{nm}/f_{int(f):04d}.png"); 
        if im is None: print("missing",nm,f); im=np.zeros((360,640,3),np.uint8)
        cv2.putText(im,f"{nm} {f}",(8,20),cv2.FONT_HERSHEY_SIMPLEX,.5,(200,200,200),1,cv2.LINE_AA); a.append(im)
while len(a)%n: a.append(np.zeros_like(a[0]))
cv2.imwrite(out,np.vstack([np.hstack(a[i:i+n]) for i in range(0,len(a),n)]))
