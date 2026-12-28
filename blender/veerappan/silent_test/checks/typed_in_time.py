"""typed_in_time.py <timeline name> [least seconds=.6]      is every text layer of the Premiere timeline finished before its picture is cut away?
For every layer: when does its last letter (or line) appear in the film, and how long can it be read after that? (29 Dec 2026: the 3rd DENIED on the slips was cut away in the middle of its word)
Every file is measured once and kept in S/night/typed_cache.json (film scratchpad, env CACHE)."""
import json, os, subprocess, sys, urllib.parse, xml.etree.ElementTree as ET, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; PRJ = os.environ.get("PRJ", "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/"); CA = os.environ.get("CACHE", "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/night/typed_cache.json")
name = sys.argv[1]; LEAST = float(sys.argv[2]) if len(sys.argv) > 2 else .6; C = json.load(open(CA)) if os.path.exists(CA) else {}
t = ET.parse(PRJ + name + ".xml").getroot(); seq = t.find(".//sequence"); fl = {f.get("id"): urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in t.iter("file") if f.find("pathurl") is not None}; I = []
for j, tr in enumerate(seq.find("media/video").findall("track")):
    for c in tr.findall("clipitem"):
        if j == 0 or c.find("enabled").text == "FALSE": continue
        sp = c.find("filter/effect/parameter[parameterid='speed']/value"); I.append((int(c.find("start").text), int(c.find("end").text), int(c.find("in").text), float(sp.text) / 100 if sp is not None else 1., fl[c.find("file").get("id")]))
def grow(p):
    """pictures of the file at which something NEW appears (alpha grows somewhere), at 480x270"""
    k = "2|%s|%d" % (p, os.path.getmtime(p))
    if k in C: return C[k]
    o = subprocess.run([FF, "-v", "error", "-i", p, "-vf", "format=rgba,alphaextract,scale=480:270:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout; a = np.frombuffer(o, np.uint8).reshape(-1, 270, 480).astype(np.int16); r = []; n = len(a)
    for i in range(6, n):      # new and it stays (a pulsing dot's ring goes away again), and more than a line that grows on a map: 45 small squares inside a patch of 60 x 40
        d = (a[i] - a[i - 6] > 60) & (a[min(n - 1, i + 14)] > .8 * a[i])
        if d.sum() >= 40 and cv2.boxFilter(d.astype(np.float32), -1, (60, 40), normalize=False).max() >= 40: r.append(i)
    C[k] = [n, r]; return C[k]
with ThreadPoolExecutor(int(os.environ.get("JOBS", "5"))) as e: G = dict(zip({x[4] for x in I}, e.map(grow, {x[4] for x in I})))
json.dump(C, open(CA, "w")); tc = lambda n: "%d:%02d:%05.2f" % (n // 86400, n // 1440 % 60, n / 24 % 60); bad = 0
for a, b, i, sp, p in sorted(I):
    n, r = G[p]; q = [k for k in r if i <= k < i + (b - a) * sp]; later = [k for k in r if k >= i + (b - a) * sp]
    if not q: continue
    left = (b - a) / 24 - (q[-1] - i) / sp / 24
    if left < LEAST: bad += 1; print("%s  %-62s last thing appears %.2f s before the cut%s" % (tc(a), os.path.basename(p)[:62], left, ", and more would come" if later else ""))
print(len(I), "layers,", len(G), "files;", bad, "with less than %.1f s to read the last thing" % LEAST)
