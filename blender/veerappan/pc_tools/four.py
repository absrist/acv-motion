import cv2, numpy as np, sys
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/"; a=[cv2.resize(cv2.imread(S+"o/full/"+n+".png"),(1280,720),interpolation=cv2.INTER_AREA) for n in sys.argv[2:]]; c=int(sys.argv[1])
while len(a)%c: a.append(np.zeros_like(a[0]))
cv2.imwrite(S+"P.png",np.vstack([np.hstack(a[i:i+c]) for i in range(0,len(a),c)]))
