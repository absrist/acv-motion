import cv2, numpy as np, glob, sys, os
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/full2/"
order = [l.split()[1] for l in open(sys.argv[1], encoding="utf8", errors="replace") if l.startswith("LOOK")]
names = []; [names.append(o[:-9]) for o in order if o[:-9] not in names]
names = [n for n in names if len(glob.glob(S + "o/" + n + "_0*.jpg") + glob.glob(S + "o/" + n + "_1*.jpg")) >= 2]
a, b = int(sys.argv[2]), int(sys.argv[3]); rows = []
for n in names[a:b]:
    p = sorted(glob.glob(S + "o/" + n + "_*.jpg"))[:2]; q = [cv2.resize(cv2.imread(x), (960, 540), interpolation=cv2.INTER_AREA) for x in p]; cv2.putText(q[0], os.path.basename(p[0])[:-4], (8, 528), 0, .6, (90, 220, 255), 2); rows.append(np.hstack(q))
cv2.imwrite(S + f"s{a:02d}.jpg", np.vstack(rows), [1, 90]); print(names[a:b], "of", len(names))
