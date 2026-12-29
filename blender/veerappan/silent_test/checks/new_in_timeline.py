"""newly finished scenes, wherever the Premiere timeline uses them: left the film V8 v2 (what the user watched), right the timeline (finished clip), in the middle of each use. A mean difference under about 9 = the same moment.
   new_in_timeline.py OUT.jpg NAME [NAME ...]        (NAME = part of the clip's file name; 1 process, about 10 s)"""
import sys
import cv2, numpy as np, urllib.parse, xml.etree.ElementTree as ET
cv2.setNumThreads(1); P = "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/Veerappan_V8_timeline_v1.xml"; FILM = "S:/ACViO/Veerappan - The Man The Forest Hid/10 Exports/Review Drafts/Veerappan_V8_at-your-pace_v2.mp4"
NEW = tuple(sys.argv[2:]); t = ET.parse(P).getroot(); seq = t.find(".//sequence")
fl = {f.get("id"): urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in t.iter("file") if f.find("pathurl") is not None}; rows = []; film = cv2.VideoCapture(FILM); R = []
c = seq.find("media/video").findall("track")[0]
for k in c.findall("clipitem"):
    p = fl[k.find("file").get("id")]
    if not any(n in p for n in NEW): continue
    a, b, i = (int(k.find(x).text) for x in ("start", "end", "in")); sp = k.find("filter/effect/parameter[parameterid='speed']/value"); s = float(sp.text) / 100 if sp is not None else 1.; m = (a + b) // 2
    v = cv2.VideoCapture(p); n = int(v.get(7)); fr = int((i + (m - a)) * s); v.set(1, min(fr, n - 1)); ok, y = v.read(); film.set(1, m); ok2, x = film.read()
    x = x[:x.shape[0]]; h, w = x.shape[:2]; x = x[0:round(585 * h / 720), round(120 * w / 1280):round(1160 * w / 1280)]; x, y = (cv2.resize(q, (800, 450), interpolation=cv2.INTER_AREA) for q in (x, y))
    lab = f"{m / 24 // 60:.0f}:{m / 24 % 60:04.1f}  {p.split('/')[-1]}  picture {fr} of {n}  speed {s:.2f}  uses {round(i * s)}-{round((i + b - a) * s)}  {k.find('labels/label2').text}"; print(lab, "| mean diff %.1f" % np.abs(x.astype(int) - y).mean(), "| end ok" if (i + b - a) * s <= n else "| TOO LONG")
    r = np.hstack([x, y]); cv2.putText(r, lab, (10, 440), 0, .5, (90, 220, 255), 1, cv2.LINE_AA); R.append(r)
cv2.imwrite(sys.argv[1], np.vstack(R), [1, 86])
