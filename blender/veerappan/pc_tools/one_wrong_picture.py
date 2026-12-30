# oneblink.py: finds single pictures (1 to 3) that are suddenly much darker or brighter than the ones before and after, in every finished clip of the film
import subprocess, glob, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; G = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/"
L = sys.argv[1:] or [f for f in glob.glob(G + "CH*/*.mp4") + glob.glob(G + "ENDING*/*.mp4") + glob.glob(G + "Cold open v1/*.mp4") if "720p" not in f]
W, H = 48, 27
def one(f):
    r = subprocess.run([FF, "-v", "error", "-threads", "2", "-i", f, "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.float32); out = []
    for w in (1, 2, 3):
        if len(a) < w + 3: continue
        for i in range(1, len(a) - w):
            m = a[i:i + w].mean(0); b, c = a[i - 1], a[i + w]; s = np.abs(b - c).mean(); d = np.minimum(np.abs(m - b), np.abs(m - c)).mean()
            if d > 1.2 and d > 3 * s: out.append((round(float(d), 1), i + 1, w))
    return os.path.basename(f), len(a), sorted(out, reverse=True)[:4]
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L))
print("clips", len(R)); [print(n, k, o) for n, k, o in R if o]
