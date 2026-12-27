# sheet.py OUT_PREFIX [first scene] [count]: 3 scenes a sheet, 2 pictures each, 960x540, in the order they were made
import cv2, glob, os, sys, numpy as np
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/full/"; F = sorted(glob.glob(S + "CH*_*.jpg") + glob.glob(S + "ENDING*_*.jpg"), key=os.path.getmtime); N = []
for f in F:
    n = os.path.basename(f)[:-9]
    if n not in N: N.append(n)
a, c = int(sys.argv[2]), int(sys.argv[3]); N = N[a:a + c]; print(len(N), N)
for i in range(0, len(N), 3):
    R = []
    for n in N[i:i + 3]:
        p = sorted(f for f in F if os.path.basename(f)[:-9] == n)[:2]; r = [cv2.resize(cv2.imread(q), (960, 540), interpolation=cv2.INTER_AREA) for q in p]; r += [np.zeros((540, 960, 3), np.uint8)] * (2 - len(r))
        for im, q in zip(r, p): cv2.putText(im, os.path.basename(q)[:-4], (10, 528), cv2.FONT_HERSHEY_SIMPLEX, .5, (80, 220, 255), 1, cv2.LINE_AA)
        R.append(np.hstack(r))
    o = f"{sys.argv[1]}_{a + i:03d}.jpg"; cv2.imwrite(o, np.vstack(R), [cv2.IMWRITE_JPEG_QUALITY, 93]); print(o)
