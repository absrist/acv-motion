"""Finds frames where the page's background shows at the edges (picture shrunk or pushed aside).
python edgecheck.py <video> <background hex, e.g. 0b1a22> [share of the height to look at, 1 = all; 0.5 for a Short with a text area below]
Prints the times. Nothing after "bad:" = clean. About 15 s for a 4-minute video."""
import subprocess, sys, numpy as np
f, bg = sys.argv[1], np.array([int(sys.argv[2][i:i + 2], 16) for i in (0, 2, 4)]); part = float(sys.argv[3]) if len(sys.argv) > 3 else 1
W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], text=True).strip().split(",")[:2])
w, h = (480, 270) if W > H else (270, 480); q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps=30,scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n, bad, t = 0, [], int(h * part)
while True:
    b = q.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    a = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(int); e = [a[0], a[:t, 0], a[:t, -1]] + ([a[-1]] if part == 1 else [])
    if sum(np.abs(x - bg).max(1).mean() < 9 for x in e) >= 2: bad.append(round(n / 30, 2))
    n += 1
print(n, "frames, bad:", *bad)
