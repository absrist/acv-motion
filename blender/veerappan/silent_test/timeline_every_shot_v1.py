"""Every picture of the Premiere timeline against the film, 1 place each (its middle), looking for SMALL differences: a man on a path that was empty, a missing label (PC, 28 Dec 2026).
The random check of premiere_timeline_v1.py uses the mean of the whole picture and nearly missed the man on the path of Chapter IV (3.1).
  ComfyUI's python -I timeline_every_shot_v1.py <timeline name> <film.mp4> <out folder> [pictures per sheet=40]      env AT=.5 (where in the shot), FROM/TO (film seconds)
Prints the list sorted by the biggest local difference and writes sheets: left the film, right the timeline."""
import os, sys, subprocess, urllib.parse, xml.etree.ElementTree as ET, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; PRJ = os.environ.get("PRJ", "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/")
name, film, out = sys.argv[1:4]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 40; AT = float(os.environ.get("AT", ".5")); F0, F1 = float(os.environ.get("FROM", "0")) * 24, float(os.environ.get("TO", "1e6")) * 24; os.makedirs(out, exist_ok=True); W, H = 1040, 586
t = ET.parse(PRJ + name + ".xml").getroot(); seq = t.find(".//sequence"); fl = {f.get("id"): urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in t.iter("file") if f.find("pathurl") is not None}; TR = []
for tr in seq.find("media/video").findall("track"):
    if tr.find("clipitem/enabled").text == "FALSE": continue
    L = []
    for c in tr.findall("clipitem"): sp = c.find("filter/effect/parameter[parameterid='speed']/value"); L.append((int(c.find("start").text), int(c.find("end").text), int(c.find("in").text), float(sp.text) / 100 if sp is not None else 1., fl[c.find("file").get("id")], c.find("labels/label2").text))
    TR.append(L)
def run(a, n, *x): o = subprocess.run([FF, "-v", "error", *a, "-frames:v", "1", *x, "-f", "rawvideo", "-"], capture_output=True).stdout; return o if len(o) == n else None
def grab(p, k, a): o = run([*([] if p[-4:] == ".png" else ["-ss", f"{max(0, k - .4) / 24:.5f}"]), "-i", p], W * H * (4 if a else 3), "-vf", f"scale={W}:{H}:flags=bicubic,format=" + ("rgba" if a else "rgb24")); return np.frombuffer(o, np.uint8).reshape(H, W, -1).astype(np.float32) if o else None
def shot(s):
    n = min(s[1] - 3, max(s[0] + 3, int(s[0] + (s[1] - s[0]) * AT))); im = np.zeros((H, W, 3), np.float32); w = []
    for j, L in enumerate(TR):
        for a, b, i, sp, p, col in L:
            if a <= n < b:
                g = grab(p, int((i + n - a) * sp + 1e-6), j > 0); w.append(os.path.basename(p) + ("" if g is not None else " NO PICTURE"))
                if g is None: continue
                if j == 0: im = g
                else: q = g[:, :, 3:] / 255; im = im * (1 - q) + g[:, :, :3] * q
    o = run(["-ss", f"{(n - .4) / 24:.5f}", "-i", film], 1280 * 720 * 3, "-vf", "format=rgb24")
    if o is None: return n, 999., 0, im, im * 0, w
    f = np.frombuffer(o, np.uint8).reshape(720, 1280, 3)[:H, 120:1160].astype(np.float32); d = np.abs(cv2.GaussianBlur(f, (0, 0), 4) - cv2.GaussianBlur(im, (0, 0), 4)).mean(2); lo = cv2.GaussianBlur(f, (0, 0), 4).mean(2); m = float(np.percentile(d, 99)) / (6 + float(np.percentile(lo, 90)) * .25); return n, m, float(d.mean()), f, im, w      # the strongest 1 % of the picture, against how bright the picture is
S = [s for s in TR[0] if s[1] > F0 and s[0] < F1 and s[1] - s[0] > 8]
with ThreadPoolExecutor(int(os.environ.get("JOBS", "5"))) as ex: R = sorted(ex.map(shot, S), key=lambda r: -r[1])
tc = lambda n: "%d:%02d:%02d" % (n // 86400, n // 1440 % 60, n // 24 % 60)
for i in range(0, min(len(R), per * int(os.environ.get("SHEETS", "2"))), per):
    T = []
    for n, m, a, f, im, w in R[i:i + per]:
        q = cv2.resize(np.hstack([f, im]), (800, 225), interpolation=cv2.INTER_AREA); q = np.clip(q * 1.25, 0, 255).astype(np.uint8).copy(); cv2.putText(q, f"{tc(n)} {m:.2f} {w[0][:46] if w else ''}", (4, 14), 0, .42, (255, 220, 60), 1, cv2.LINE_AA); T.append(q)
    while len(T) % 3: T.append(np.zeros_like(T[0]))
    cv2.imwrite(f"{out}/every_{i // per + 1}.jpg", np.vstack([np.hstack(T[k:k + 3]) for k in range(0, len(T), 3)])[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
print("shots", len(R)); [print(f"  {m:5.2f} {a:5.1f} {tc(n)} {' + '.join(w)[:150]}") for n, m, a, f, im, w in R[:int(os.environ.get("LIST", "60"))]]
