"""cut only, never change the speed: which shots are too short for their words? (30 Dec 2026)"""
import csv, json, glob, os, sys, cv2, collections
F = "S:/ACViO/Veerappan - The Man The Forest Hid/"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"
r = list(csv.DictReader(open(F + "08 Premiere Pro/Project Files/Veerappan_V8_timeline_v1_cut-list.csv", encoding="utf-8-sig")))
Q = {e["name"]: e["frames"] for e in json.load(open(V + "render_queue_27dec.json", encoding="utf-8"))}
idx = {}
for root in ("05 Videos/Graphics", "05 Videos/Blender", "05 Videos/Placeholders"):
    for d, _, fs in os.walk(F + root):
        if any(x in d for x in ("Queue VI", "frames", "PC work", "_Old")): continue
        for f in fs:
            if f.endswith(".mp4"): idx.setdefault(f, d + "/" + f)
def sec(f):
    n = f[:-4]
    if n in Q: return Q[n] / 24
    p = idx.get(f)
    if not p: return None
    c = cv2.VideoCapture(p); return c.get(7) / max(c.get(5), 1)
L = {}; none = set()
for x in r:
    f = x["file"]
    if f.endswith(".mp4") and x["state"] != "move over a still" and f not in L:
        L[f] = sec(f)
        if L[f] is None: none.add(f)
print("clips", len(L), "| not found", sorted(none)[:8])
runs = []
for x in r:                                     # neighbouring rows of the same clip = 1 use
    f = x["file"]
    if f not in L or L[f] is None: continue
    if runs and runs[-1][0] == f and runs[-1][4] == r.index(x) - 1: runs[-1][1] += float(x["seconds"]); runs[-1][4] = r.index(x)
    else: runs.append([f, float(x["seconds"]), x["chapter"], x["from"], r.index(x), x["first words"][:60], x["state"]])
for p in (1, 1.1, 1.2):
    b = [u for u in runs if u[1] * p > L[u[0]] + .05]; print(f"pace x {p}: {len(runs)} uses, {len(runs) - len(b)} long enough, {len(b)} too short")
for u in sorted(runs, key=lambda u: L[u[0]] / u[1]):
    k = L[u[0]] / u[1]
    if k < 1.2: print(f"{k:.2f} {u[2]:5s}{u[3]} needs {u[1]:5.1f} s, clip {L[u[0]]:5.1f} s  {u[6][:5]:5s} {u[0][:-4]:44s} {u[5]}")
