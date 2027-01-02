"""One clean 1080p picture of the film (only the picture track of the Premiere timeline, no old overlays), or with the overlays (ALL=1).
  python -I clean.py <out folder> <m:ss.s> ..."""
import os, sys, subprocess, urllib.parse, xml.etree.ElementTree as ET, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; PRJ = "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/"; out = sys.argv[1]; os.makedirs(out, exist_ok=True); W, H = 1920, 1080; ALL = os.environ.get("ALL") == "1"
t = ET.parse(PRJ + "Veerappan_V8_timeline_v1.xml").getroot(); seq = t.find(".//sequence"); fl = {f.get("id"): urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in t.iter("file") if f.find("pathurl") is not None}; TR = []
for tr in seq.find("media/video").findall("track"):
    if tr.find("clipitem/enabled").text == "FALSE": continue
    L = []
    for c in tr.findall("clipitem"): sp = c.find("filter/effect/parameter[parameterid='speed']/value"); L.append((int(c.find("start").text), int(c.find("end").text), int(c.find("in").text), float(sp.text) / 100 if sp is not None else 1., fl[c.find("file").get("id")]))
    TR.append(L)
def grab(p, k, a):
    o = subprocess.run([FF, "-v", "error", "-ss", f"{max(0, k - .4) / 24:.5f}", "-i", p, "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos,format=" + ("rgba" if a else "rgb24"), "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(o, np.uint8).reshape(H, W, -1).astype(np.float32) if len(o) == W * H * (4 if a else 3) else None
def one(s):
    p = [float(x) for x in s.split(":")]; n = int(round(sum(x * 60 ** i for i, x in enumerate(reversed(p))) * 24)); im = np.zeros((H, W, 3), np.float32); w = []
    for j, L in enumerate(TR if ALL else TR[:1]):
        for a, b, i, sp, p in L:
            if a <= n < b:
                g = grab(p, int((i + n - a) * sp + 1e-6), j > 0); w.append(os.path.basename(p) + "#%d" % int((i + n - a) * sp + 1e-6))
                if g is None: w[-1] += " NO PICTURE"; continue
                if j == 0: im = g
                else: q = g[:, :, 3:] / 255; im = im * (1 - q) + g[:, :, :3] * q
    f = s.replace(":", "-").replace(".", "_") + ".png"; cv2.imwrite(out + "/" + f, np.clip(im + .5, 0, 255).astype(np.uint8)[:, :, ::-1]); return f + "  " + " + ".join(w)
with ThreadPoolExecutor(5) as ex: [print(r) for r in ex.map(one, sys.argv[2:])]
