# four.py CLIP NAME a b c d : 4 pictures of a clip in its own new folder, 1 sheet; never mixes with older crops (30 Dec)
import sys, os, subprocess, glob, shutil, cv2, numpy as np
clip, name, fr = sys.argv[1], sys.argv[2], sys.argv[3:]; d = "four_" + name
if os.path.isdir(d): shutil.rmtree(d)
os.makedirs(d); r = subprocess.run([sys.executable, "-I", "grab.py", clip, d + "/p"] + fr, capture_output=True, text=True); print(name, (r.stdout + r.stderr).strip().split("\n")[-1])
f = sorted(glob.glob(d + "/p_*.jpg")); assert len(f) == len(fr), f
t = [cv2.resize(cv2.imread(q), (960, 540), interpolation=cv2.INTER_AREA) for q in f]; cv2.imwrite(name + "_four.png", np.vstack([np.hstack(t[i:i + 2]) for i in range(0, len(t), 2)]))
