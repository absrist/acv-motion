"""How many pictures is each moving clip of the timeline ahead of or behind the film? (PC, 28 Dec 2026)
  ComfyUI's python -I timeline_offset_v1.py <timeline name> <film.mp4> [AT,AT,...]      env ONLY=text in the file name, MIN=3 (print only offsets from so many pictures on)
For every shot and every place in it: the film's picture is searched in the clip, 45 pictures to each side. + = the film is further on than the timeline."""
import os, sys, subprocess, urllib.parse, xml.etree.ElementTree as ET, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; PRJ = os.environ.get("PRJ", "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/"); name, film = sys.argv[1:3]; ATS = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else ".12,.5,.88").split(",")]; ONLY = os.environ.get("ONLY", ""); MIN = float(os.environ.get("MIN", "3")); W, H, R = 260, 146, 45
t = ET.parse(PRJ + name + ".xml").getroot(); seq = t.find(".//sequence"); fl = {f.get("id"): urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in t.iter("file") if f.find("pathurl") is not None}; L = []
for c in seq.find("media/video/track").findall("clipitem"): sp = c.find("filter/effect/parameter[parameterid='speed']/value"); L.append((int(c.find("start").text), int(c.find("end").text), int(c.find("in").text), float(sp.text) / 100 if sp is not None else 1., fl[c.find("file").get("id")]))
def pics(p, k, n, vf): o = subprocess.run([FF, "-v", "error", "-ss", f"{max(0, k - .4) / 24:.5f}", "-i", p, "-frames:v", str(n), "-vf", vf + f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout; return np.frombuffer(o, np.uint8).reshape(-1, H, W).astype(np.float32)
norm = lambda a: (a - a.mean((-2, -1), keepdims=True)) / (a.std((-2, -1), keepdims=True) + 1e-3)
def one(q):
    s, at = q; a, b, i, sp, p = s; n = min(b - 9, max(a + 10, int(a + (b - a) * at)))
    if b - a < 24: return None
    k = int((i + n - a) * sp + 1e-6); k0 = max(0, k - R); g = pics(p, k0, k - k0 + R + 1, ""); f = pics(film, n, 1, "crop=1040:585:120:0,")
    if not len(g) or not len(f): return None
    cut = slice(18, 128); d = ((norm(g[:, cut, 20:240]) - norm(f[:, cut, 20:240])) ** 2).mean((1, 2)); j = int(d.argmin()); here = d[min(k - k0, len(d) - 1)]; return n, at, (k0 + j - k) / max(sp, .01), float(here), float(d[j]), float(d.max()), os.path.basename(p), sp
S = [(s, at) for s in L if ONLY in s[4] for at in ATS]
with ThreadPoolExecutor(int(os.environ.get("JOBS", "6"))) as ex: Z = [r for r in ex.map(one, S) if r]
tc = lambda n: "%d:%02d:%02d" % (n // 86400, n // 1440 % 60, n // 24 % 60); M = [r for r in Z if r[5] - r[4] > .02 and r[3] - r[4] > .15 * (r[5] - r[4]) ** .5 * .1 and abs(r[2]) >= MIN]; o = np.array([r[2] for r in Z if r[5] - r[4] > .02])
print("places", len(Z), "with movement", len(o), "| offset in pictures of the film: middle %.1f, 5 %% %.1f, 95 %% %.1f" % (np.median(o), *np.percentile(o, (5, 95))))
for n, at, off, here, best, mx, p, sp in sorted(M, key=lambda r: (r[6], r[0])): print(f"  {tc(n)} at {at:.2f} {off:+6.1f}  (match {here:.3f} -> {best:.3f}, far {mx:.3f}) speed {sp:.2f} {p}")
