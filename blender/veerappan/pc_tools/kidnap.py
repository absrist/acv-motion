# which .blend files of V outside renders are named by a script, and which are Blender's own backups (.blend1)
import os, re, collections
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan"; H = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion"; txt = ""
for r in (V, H + "/hf-veerappan", H + "/_kit"):
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ("renders", "__pycache__", "node_modules", "assets", "out", "plates", "plates_v2")]
        for f in fs:
            if f.endswith((".py", ".sh", ".mjs", ".md", ".txt")) and os.path.getsize(os.path.join(d, f)) < 1e6: txt += open(os.path.join(d, f), encoding="utf8", errors="ignore").read() + "\n"
A = collections.defaultdict(lambda: [0, 0, 0, 0, []])
for d, ds, fs in os.walk(V):
    if os.path.relpath(d, V).replace("\\", "/").startswith("renders"): ds[:] = []; continue
    for f in fs:
        if re.search(r"\.blend\d*$", f):
            z = os.path.getsize(os.path.join(d, f)); k = os.path.relpath(d, V).replace("\\", "/"); t = A[k]; t[0] += z
            if re.search(r"\d$", f): t[1] += z
            elif f in txt or f[:-6] in txt: t[2] += z
            else: t[3] += z; t[4].append(f)
print("folder | all | .blend1 | named in a script | not named")
for k, t in sorted(A.items(), key=lambda x: -x[1][0]):
    if t[0] > 5e7: print(f"  {k[:30]:30s} " + " ".join(f"{x / 1e9:6.2f}" for x in t[:4]), t[4][:8])
for w in ("plates/", "plates_v2/"): print(w, len(re.findall(r"kidnap[/\\\"', ]+" + w.strip("/") + r"\b(?!_)", txt)), "mentions; build scripts:", sorted(set(re.findall(r"[\w\-]*plates?[\w\-]*\.py", txt)))[:12])
