"""blind_sheet.py OUTFOLDER      1 picture of every scene that waits for its render, numbered, without a word (sheets of 24; names in blind.json).
Show them to somebody who knows nothing about the film (a fresh helper, ChatGPT): for every number what they see in 8 words, C = clear, U = unsure, X = can't tell; what looks like a mistake.
Where 2 strangers fail, look at that scene again, with its words. 29 Dec 2026: 3 of 102 scenes got better this way before they were rendered."""
import cv2, os, sys, json, glob, numpy as np
from concurrent.futures import ThreadPoolExecutor
P = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Placeholders/Scenes still rendering/"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"
D = json.load(open(V + "render_queue_27dec.json", encoding="utf8")); L = D["scenes"] if isinstance(D, dict) else D
F = {f[:-4]: os.path.join(d, f) for d, _, fs in os.walk(P) for f in fs if f.endswith(".mp4")}
import subprocess
t = subprocess.run([sys.executable, "-I", V + "render_queue_v1.py", "list"], cwd=V, capture_output=True, text=True, encoding="utf8", stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONUTF8="1")).stdout.splitlines()
O = [x.split()[0] for x in t if x[:2] in ("CH", "IN", "EN") and (" free" in x or "running" in x or "claimed" in x)]
print(len(O), "open;", "without a preview:", [n for n in O if n not in F]); O = [n for n in O if n in F]; os.makedirs(sys.argv[1], exist_ok=True); json.dump(O, open(os.path.join(sys.argv[1], "blind.json"), "w"))
def one(a):
    i, n = a; c = cv2.VideoCapture(F[n]); k = int(c.get(7)); c.set(1, int(k * .5)); ok, f = c.read(); f = cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA); cv2.rectangle(f, (0, 0), (46, 26), (0, 0, 0), -1); cv2.putText(f, str(i + 1), (6, 20), 0, .65, (255, 255, 255), 1, cv2.LINE_AA); return f
with ThreadPoolExecutor(6) as e: R = list(e.map(one, enumerate(O)))
for s in range(0, len(R), 24):
    q = R[s:s + 24]; q += [np.zeros_like(R[0])] * (-len(q) % 4); cv2.imwrite(os.path.join(sys.argv[1], "blind_%d.jpg" % (s // 24 + 1)), np.vstack([np.hstack(q[i:i + 4]) for i in range(0, len(q), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
print("sheets", (len(R) + 23) // 24)
