"""look.py OUT.jpg COLS CH@t CH@t ...: pictures out of the built parts, with their time"""
import sys, subprocess, numpy as np, cv2
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v8/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; out, cols = sys.argv[1], int(sys.argv[2]); T = []
from concurrent.futures import ThreadPoolExecutor
def g(a):
    k, t = a.split("@"); r = subprocess.run([FF, "-v", "error", "-ss", t, "-i", S + f"parts/{k}.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    if len(r) != 1280 * 720 * 3: return np.zeros((360, 640, 3), np.uint8)
    im = cv2.resize(np.frombuffer(r, np.uint8).reshape(720, 1280, 3), (640, 360), interpolation=cv2.INTER_AREA).copy(); cv2.putText(im, a, (8, 20), 0, .55, (80, 200, 255), 1, cv2.LINE_AA); return im
with ThreadPoolExecutor(4) as ex: T = list(ex.map(g, sys.argv[3:]))
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(out)
