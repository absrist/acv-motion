import cv2,sys,numpy as np
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/"; a=[]
for k in sys.argv[2:]: a.append(cv2.imread(S+k+".png"))
n=int(sys.argv[1]); 
while len(a)%n: a.append(np.zeros_like(a[0]))
cv2.imwrite(S+"P.png",np.vstack([np.hstack(a[i:i+n]) for i in range(0,len(a),n)]))
