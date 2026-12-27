import cv2, numpy as np, os, re
G="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/"; O=r"C:\Users\ACV\AppData\Local\Temp\claude\b25d33e7af735a72\a055b6da-3072-4bb1-a79d-49c156dfd29e\tasks\borg57u2b.output"
L=[l.split("on S:")[1].strip() for l in open(O,encoding="utf8",errors="ignore") if "on S:" in l][8:]; a=[]
for n in L:
    im=cv2.imdecode(np.fromfile(G+n,np.uint8),cv2.IMREAD_UNCHANGED); h,w=im.shape[:2]; g=(im[:,:,:3].astype(np.float32)/(257 if im.dtype==np.uint16 else 1)); b=cv2.cvtColor(np.clip(g,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    m=cv2.medianBlur(b,3); hot=int(((b.astype(int)-m)>45).sum()); print(os.path.basename(n),w,h,im.dtype,"mean %.1f"%b.mean(),"single bright dots",hot); t=cv2.resize(np.clip(g,0,255).astype(np.uint8),(800,450),interpolation=cv2.INTER_AREA); cv2.putText(t,os.path.basename(n)[:-9],(8,440),0,.5,(120,220,255),1,cv2.LINE_AA); a.append(t)
while len(a)%3: a.append(np.zeros_like(a[0]))
cv2.imwrite(S:="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/P.png",np.vstack([np.hstack(a[i:i+3]) for i in range(0,len(a),3)]))
