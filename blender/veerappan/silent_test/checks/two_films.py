"""Where do 2 versions of the test film differ? Pictures 2 a second, sound sample by sample. 1 hour takes about 40 seconds.   python -I checks/two_films.py OLD.mp4 NEW.mp4   (PC, 29 Dec 2026)"""
import subprocess, numpy as np, sys, os
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; A, Bf = sys.argv[1:3]; W, H = 260, 146
def pics(a):
    p, t0, n = a; r = subprocess.run([FF, "-v", "error", "-threads", "3", "-ss", str(t0), "-i", p, "-t", str(n), "-an", "-vf", f"fps=2,crop=1040:585:120:0,scale={W}:{H}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, stdin=subprocess.DEVNULL).stdout; return np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.int16)
def snd(p): return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, stdin=subprocess.DEVNULL).stdout, np.int16).astype(np.int32)
f = lambda t: "%d:%02d:%04.1f" % (t // 3600, t // 60 % 60, t % 60); ST = 300; import cv2; q = cv2.VideoCapture(Bf); LEN = int(q.get(7) / q.get(5)) + 2; J = [(p, t, ST) for t in range(0, LEN, ST) for p in (A, Bf)]
with ThreadPoolExecutor(5) as ex: a = ex.submit(snd, A); b = ex.submit(snd, Bf); R = list(ex.map(pics, J)); a, b = a.result(), b.result()
print("sound: v1 %.2f s, v2 %.2f s" % (len(a) / 16000, len(b) / 16000)); n = min(len(a), len(b)) or 1; a, b = (np.zeros(1, np.float32) if not len(x) else x for x in (a, b)); d = np.abs(a[:n] - b[:n]); print("sound differs by at most", int(d.max()), "of 32768, mean %.2f" % d.mean(), "loudest", int(np.abs(b).max()))
out = []
for i in range(0, len(J), 2):
    x, y = R[i], R[i + 1]; m = min(len(x), len(y)); t = J[i][1]; q = np.abs(x[:m] - y[:m]).mean((1, 2)); out += [(t + j / 2, float(v)) for j, v in enumerate(q)]
g = []
for t, v in out:
    if v > .9:
        if g and t - g[-1][1] <= 1.6: g[-1][1] = t; g[-1][2] = max(g[-1][2], v)
        else: g.append([t, t, v])
for x in g: print("%s to %s  %.1f" % (f(x[0]), f(x[1]), x[2]))
