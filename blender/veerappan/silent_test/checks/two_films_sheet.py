"""The same moments of 2 versions of the test film, old | new.   python -I checks/two_films_sheet.py OUT.jpg COLS OLD.mp4 NEW.mp4 1:20 7:18.5 ...   (PC, 29 Dec 2026)"""
import subprocess, numpy as np, sys, cv2
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; out = sys.argv[1]; C = int(sys.argv[2]); A, Bf = sys.argv[3:5]; X = [sum(float(v) * 60 ** i for i, v in enumerate(reversed(x.split(":")))) for x in sys.argv[5:]]; W, H = 480, 270
def g(a): p, t = a; r = subprocess.run([FF, "-v", "error", "-ss", str(t), "-i", p, "-frames:v", "1", "-an", "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], capture_output=True, stdin=subprocess.DEVNULL).stdout; return np.frombuffer(r, np.uint8).reshape(H, W, 3).copy() if len(r) == W * H * 3 else np.zeros((H, W, 3), np.uint8)
with ThreadPoolExecutor(8) as ex: R = list(ex.map(g, [(p, t) for t in X for p in (A, Bf)]))
cells = []
for i, t in enumerate(X):
    c = np.hstack([R[2 * i], np.full((H, 4, 3), 255, np.uint8), R[2 * i + 1]]); cv2.putText(c, "%d:%02d:%04.1f  old | new" % (t // 3600, t // 60 % 60, t % 60), (6, 262), 0, .5, (0, 220, 255), 1, cv2.LINE_AA); cells.append(np.vstack([c, np.full((6, c.shape[1], 3), 60, np.uint8)]))
while len(cells) % C: cells.append(np.zeros_like(cells[0]))
im = np.vstack([np.hstack(cells[i:i + C]) for i in range(0, len(cells), C)]); cv2.imwrite(out, im, [1, 88]); print(im.shape)
