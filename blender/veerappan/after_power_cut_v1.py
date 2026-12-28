"""After a power cut: python -I after_power_cut_v1.py HH:MM HH:MM <folder> ... (today, or env DAY=2026-12-28): every file written in the last hour before it. Text with NUL bytes or empty, pictures that don't open, .blend files whose head or tail is zero."""
import os, sys, time, datetime as D, concurrent.futures as cf
import cv2, numpy as np
sys.stdout.reconfigure(encoding="utf8"); a = sys.argv; DAY = D.date.fromisoformat(os.environ["DAY"]) if os.environ.get("DAY") else D.date.today(); t0, t1 = [D.datetime(DAY.year, DAY.month, DAY.day, *map(int, x.split(":"))).timestamp() for x in a[1:3]]; print("day", DAY, a[1], "to", a[2])
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; M = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/"; F = "S:/ACViO/Veerappan - The Man The Forest Hid/"
roots = a[3:]
L = []
for r in roots:
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ("node_modules",) and not (x == "objects" and ".git" in d)]
        for f in fs:
            p = os.path.join(d, f)
            try: s = os.stat(p)
            except OSError: continue
            if t0 < s.st_mtime < t1: L.append((s.st_mtime, s.st_size, p.replace("\\", "/")))
def chk(x):
    t, n, p = x; e = os.path.splitext(p)[1].lower()
    if n == 0: return "EMPTY"
    if e in (".png", ".jpg"): return None if cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED) is not None else "PICTURE BROKEN"
    if e in (".mp4", ".mov"): c = cv2.VideoCapture(p); k = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.set(cv2.CAP_PROP_POS_FRAMES, max(0, k - 2)); return None if k > 0 and c.read()[0] else "CLIP BROKEN"
    with open(p, "rb") as f:
        a = f.read(4096); f.seek(max(0, n - 4096)); b = f.read()
        if not a.strip(b"\0") or not b.strip(b"\0"): return "ZEROS"
        if e in (".py", ".sh", ".md", ".txt", ".html", ".json", ".js", ".log", ".csv"): f.seek(0); return "NUL BYTES" if b"\0" in f.read(20_000_000) else None
with cf.ThreadPoolExecutor(10) as ex: R = list(zip(L, ex.map(chk, L)))
bad = sorted([(x[0], r, x[1], x[2]) for x, r in R if r]); print(len(L), "files checked,", len(bad), "bad; last one written", time.strftime("%H:%M:%S", time.localtime(max(L)[0])))
for t, r, n, p in bad[-60:]: print(time.strftime("%H:%M:%S", time.localtime(t)), r, n, p[-150:])
