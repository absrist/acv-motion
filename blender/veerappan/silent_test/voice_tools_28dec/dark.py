"""every black stretch over 1.2 s inside a picture that isn't meant to be black (code K), in the built parts"""
import sys, os, subprocess, numpy as np; W = sys.argv[1]; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); os.chdir(sys.path[0]); sys.argv = ["x", "none"]
import silent_test_v8 as V8; from concurrent.futures import ThreadPoolExecutor; B = V8.B; FF = B.FF
D = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/" + ("v8/parts/" if W == "V8" else "v7/parts/")
if W == "V7": B.timed = V8.T7; SEG = {k: V8.segs7(k) for k in B.ORDER}; TM = {k: V8.T7(k) for k in B.ORDER}; ST = V8.start7
else: SEG = {k: V8.segs8(k) for k in B.ORDER}; TM = {k: V8.timed8(k) for k in B.ORDER}; ST = B.start
def go(k):
    r = subprocess.run([FF, "-v", "error", "-i", D + k + ".mp4", "-vf", "fps=6,crop=1040:585:120:0,scale=52:29,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout; a = np.frombuffer(r, np.uint8).reshape(-1, 29 * 52); m = np.sort(a, 1)[:, -15]; o = []; i = 0; dk = m < 24
    while i < len(dk):
        if dk[i]:
            j = i
            while j < len(dk) and dk[j]: j += 1
            if j - i >= 8: o.append((i / 6, j / 6))
            i = j
        else: i += 1
    return k, o
with ThreadPoolExecutor(5) as ex: R = list(ex.map(go, B.ORDER))
f = lambda t: "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)
for k, o in R:
    for a, b in o:
        s = next((z for z in SEG[k] if z[0] - .05 <= (a + b) / 2 < z[1]), None)
        if s and s[2].rstrip("^") == "K": continue
        x = [B.clean(q[2]) for q in TM[k] if q[2] and q[0] < b - .1 and q[1] > a + .1]; print(f"{k:4} {f(ST(k) + a)} {b - a:4.1f} s black | {s[2] if s else '-'} | {' / '.join(x)[:120]}")
