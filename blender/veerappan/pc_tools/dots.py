import cv2, numpy as np
G="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/"; row=[]
for n in ("CH11 v1/CH11_S13_three-ways_L1","CH11 v1/CH11_S13_three-ways_L3","CH11 v1/CH11_S17_black-wall_L1","CH08 v1/CH08_S21_farm-with-rifles"):
    im=cv2.imdecode(np.fromfile(G+n+"_4K_v1.png",np.uint8),cv2.IMREAD_UNCHANGED); im=np.clip(im[:,:,:3]/257.,0,255).astype(np.uint8); b=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); m=cv2.medianBlur(b,3); y,x=np.nonzero((b.astype(int)-m)>45); print(n.split("/")[1],[(int(a),int(c)) for a,c in zip(x,y)][:12]); k=len(x)//2; cx,cy=int(np.clip(x[k],150,3690)),int(np.clip(y[k],150,2010)); c=cv2.resize(im[cy-150:cy+150,cx-150:cx+150],(600,600),interpolation=cv2.INTER_NEAREST); row.append(c)
cv2.imwrite("C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/P.png",np.hstack(row))
