"""Is every working copy (small stills, working clips) newer than the picture or clip it was made from? Prints what is out of date. (28 Dec 2026: 7 stills were old copies, the film showed pictures that had been replaced hours ago.)
  python checks/fresh.py            from the folder silent_test"""
import sys, os, re, glob, time, importlib
sys.path.insert(0, os.getcwd()); V6 = importlib.import_module(os.environ.get("MOD", "silent_test_v6")); B, N, T3 = V6.V5.B, V6.V5.N, V6.V5.T3; import build_silent_test_v1 as B1
ts = lambda t: time.strftime("%d %b %H:%M", time.localtime(t)); bad = 0; seen = set()
def newest(p):
    if isinstance(p, (list, tuple)): return max([newest(q) for q in p] or [0])
    if not isinstance(p, str): return 0
    if p.startswith("2:"): p = p[2:]
    if os.path.isdir(p): return max([os.path.getmtime(q) for q in glob.glob(p + "/*.png")] or [0])
    return os.path.getmtime(p) if os.path.exists(p) else 0
for k, rows in B.X.PIC.items():
    for r in rows:
        p = r[1]; m = T3.parse(p)
        if m:
            n = m[0]
            if (n,) in seen: continue
            seen.add((n,)); src = getattr(V6, "NEW6", {}).get(n) or V6.V5.NEWF.get(n) or N.MOV.get(n) or B.X.CLIP.get(n); w = T3.wc(n)
            if not src: print("no source known:", k, n); continue
            a = newest(src)
            if os.path.exists(w) and a > os.path.getmtime(w): bad += 1; print("OLD CLIP ", k, n, "made", ts(os.path.getmtime(w)), " source", ts(a), str(src)[-90:])
            continue
        if p[:2] == "T:" or p == "K" or p[:2] == "G:": continue
        o = B1.key(p); n = re.split(r"[~^=]", p[2:])[0] if p[:2] == "S:" else p.split("@")[0]; src = [B.X.STILL.get(n)] if p[:2] == "S:" else (B.X.CLIP.get(n) or [])
        if os.path.exists(o) and newest(src) > os.path.getmtime(o): bad += 1; print("OLD STILL", k, p, "made", ts(os.path.getmtime(o)), " source", ts(newest(src)), o)
for k in B.X.PIC:      # and every finished chapter must be newer than all its clips
    q = V6.O6 + f"parts/{k}.mp4"
    if not os.path.exists(q): continue
    c = [T3.wc(T3.parse(r[1])[0]) for r in B.X.PIC[k] if T3.parse(r[1])]; a = max([os.path.getmtime(x) for x in c if os.path.exists(x)] or [0])
    if a > os.path.getmtime(q): bad += 1; print("OLD PART ", k, "made", ts(os.path.getmtime(q)), " newest clip", ts(a), os.path.basename(next(x for x in c if os.path.exists(x) and os.path.getmtime(x) == a)))
print("out of date:", bad)
