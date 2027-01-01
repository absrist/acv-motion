"""sudden local changes in the finished clips (a lamp goes out, a door, a flash, something falls) that lie OUTSIDE the part the Premiere timeline uses: a planned moment that is cut away (1 Jan 2027: XII S12's small lamp, XII S10's chair).
   missed_moments.py OUT.jpg [NAME ...]     about 2 to 4 minutes for all. Every find is shown before / after, with its picture number and the used part. A slow move never shows up here, only something that changes faster than its surroundings"""
import sys, os, subprocess, urllib.parse, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
cv2.setNumThreads(1); FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; P = "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/Veerappan_V8_timeline_v1.xml"
t = ET.parse(P).getroot(); fl = {f.get("id"): urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in t.iter("file") if f.find("pathurl") is not None}; U = {}
for k in t.find(".//sequence").find("media/video").findall("track")[0].findall("clipitem"):
    p = fl[k.find("file").get("id")]
    if k.find("labels/label2").text != "Forest" or not p.endswith(".mp4") or "_page_" in p or "_black_" in p or "_plate_" in p or (sys.argv[2:] and not any(n in p for n in sys.argv[2:])): continue
    a, b, i = (int(k.find(x).text) for x in ("start", "end", "in")); sp = k.find("filter/effect/parameter[parameterid='speed']/value"); s = float(sp.text) / 100 if sp is not None else 1.; U.setdefault(p, []).append((round(i * s), round((i + b - a) * s), a / 24))
LIM = float(os.environ.get("LIM", 30)); W, H, B = 480, 270, 6        # fields of 24 pixels in the full picture: finds a lamp of 12 pixels
def one(p):
    r = subprocess.run([FF, "-v", "error", "-threads", "2", "-i", p, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; n = len(r) // (W * H * 3); x = np.frombuffer(r, np.uint8)[:n * W * H * 3].reshape(n, H // B, B, W // B, B, 3).astype(np.float32).mean((2, 4))
    if n < 40: return p, n, []
    a, b = x[:-4], x[4:]; r1 = r2 = None                             # change over 4 pictures, per small field; a field that only moved (its colour is still there within 2 fields) doesn't count
    pa, pb = (np.pad(q, ((0, 0), (2, 2), (2, 2), (0, 0)), mode="edge") for q in (a, b)); h, w = a.shape[1:3]
    for j in range(5):
        for i in range(5):
            e1 = np.abs(b - pa[:, j:j + h, i:i + w]).max(3); e2 = np.abs(a - pb[:, j:j + h, i:i + w]).max(3); r1 = e1 if r1 is None else np.minimum(r1, e1); r2 = e2 if r2 is None else np.minimum(r2, e2)
    d = np.maximum(r1, r2)[:, 2:-2, 2:-2]; E = []
    for q in range(len(d)):
        near = [d[j] for j in (q - 16, q - 10, q + 10, q + 16) if 0 <= j < len(d)]; e = d[q] - 2.2 * np.max(near, 0); k = np.unravel_index(e.argmax(), e.shape); E.append((float(e.max()), k[0] + 2, k[1] + 2))
    v = np.array([e[0] for e in E]); out = []
    while v.max() > LIM and len(out) < 14: q = int(v.argmax()); out.append((q + 3, float(v[q]), int(E[q][1]), int(E[q][2]))); v[max(0, q - 20):q + 21] = -9
    out = [o for o in out if not any(a - 2 <= o[0] <= b - 6 for a, b, _ in U[p])]; first, last = min(u[0] for u in U[p]), max(u[1] for u in U[p])
    return p, n, sorted((o for o in out if last - 6 < o[0] < n - 4), key=lambda o: -o[1])[:2] + sorted((o for o in out if o[0] < first), key=lambda o: -o[0])[:1] + [o for o in out if first <= o[0] <= last - 6][:2]
T = []
with ThreadPoolExecutor(int(os.environ.get("JOBS", 6))) as ex:
    for p, n, o in sorted(ex.map(one, U), key=lambda r: -max([o[1] for o in r[2]] + [0])):
        for q, v, by, bx in o:
            lab = f"{p.split('/')[-1]}  picture {q} of {n} ({v:.0f})  used " + ", ".join(f"{a}-{b}" for a, b, _ in U[p]); print(lab, flush=True); c = cv2.VideoCapture(p); I = []
            for f in (max(1, q - 8), min(n, q + 8)): c.set(1, f - 1); I.append(cv2.resize(c.read()[1], (640, 360), interpolation=cv2.INTER_AREA))
            for i in I: cv2.circle(i, (bx * 8 + 4, by * 8 + 4), 20, (80, 220, 255), 1, cv2.LINE_AA)
            i = np.hstack(I); cv2.putText(i, lab, (8, 352), 0, .5, (90, 220, 255), 1, cv2.LINE_AA); T.append(i)
print(len(U), "finished clips,", len(T), "sudden changes outside the used part")
if T: T += [np.zeros_like(T[0])] * (-len(T) % 2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(T[j:j + 2]) for j in range(0, len(T), 2)]), [1, 86])
