import cv2, numpy as np, subprocess
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; F = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v9c/film_silent.mp4"
M = [("play key 28:54.0", 1733.6, 1735.0), ("march 30:40-43", 1839.5, 1843.3), ("ring 33:18.3", 1998.1, 1999.2), ("kneel 36:57.9", 2215.5, 2218.0), ("bus 45:33.7", 2732.0, 2734.0), ("lamps 46:21.2-22.5", 2781.0, 2782.8), ("2 out 46:32.4", 2792.2, 2793.2), ("torch 50:53.3", 3053.0, 3054.0), ("forest back 50:54.6", 3054.3, 3055.4), ("doors 55:43.5", 3343.0, 3344.0), ("rifles 56:05.7-07.5", 3365.5, 3367.8), ("player 59:44.8-52.8", 3585.2, 3592.4), ("flame 1:02:59.1", 3778.8, 3781.0)]
def g(t): r = subprocess.run([FF, "-v", "error", "-ss", str(t), "-i", F, "-frames:v", "1", "-vf", "scale=420:-2", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout; return cv2.imdecode(np.frombuffer(r, np.uint8), 1)
with ThreadPoolExecutor(6) as e: I = list(e.map(g, [x for m in M for x in m[1:]]))
T = []
for i, m in enumerate(M): r = np.hstack([I[2 * i], I[2 * i + 1]]).copy(); cv2.putText(r, m[0], (6, 18), 0, .5, (80, 220, 255), 1); T.append(r)
if len(T) % 3: T += [np.zeros_like(T[0])] * (3 - len(T) % 3)
cv2.imwrite("see.jpg", np.vstack([np.hstack(T[i:i + 3]) for i in range(0, len(T), 3)]))
