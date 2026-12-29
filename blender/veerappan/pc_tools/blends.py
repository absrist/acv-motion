# every .blend of the scratch folder: same content on S: or in renders/final (size + 3 samples)? named in a script? per folder: GB that are copies, GB named, GB rest
import os, re, json, collections, hashlib, sys
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan"; F = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos"; LIB = "S:/ACViO/Assets/_Channel Assets/Library/06 3D"
def blends(r):
    for d, ds, fs in os.walk(r):
        for f in fs:
            if re.search(r"\.blend\d*$", f): p = os.path.join(d, f).replace("\\", "/"); yield p, os.path.getsize(p)
def key(p, z):
    h = hashlib.md5(str(z).encode())
    with open(p, "rb") as x:
        for o in (0, z // 3, z // 2, max(0, z - (1 << 20))): x.seek(o); h.update(x.read(1 << 20))
    return h.hexdigest()
A = [(p, z) for p, z in blends(S)]; SS = [(p, z) for r in (F, LIB) for p, z in blends(r)]; sizes = collections.defaultdict(list)
for p, z in SS: sizes[z].append(p)
txt = ""
for r in (V, S):
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ("renders", "__pycache__", "node_modules", "space")]
        for f in fs:
            if f.endswith((".py", ".sh")) and os.path.getsize(os.path.join(d, f)) < 2e6: txt += open(os.path.join(d, f), encoding="utf8", errors="ignore").read() + "\n"
words = set(re.findall(r"[\w\-]+\.blend", txt)); R = []
for p, z in A:
    c = next((q for q in sizes.get(z, []) if key(p, z) == key(q, z)), ""); n = os.path.basename(p); R.append(dict(p=p[len(S) + 1:], z=z, copy=c, named=n in words, b1=bool(re.search(r"blend\d$", n)), t=os.path.getmtime(p)))
json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/blends.json", "w"), indent=0)
T = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for r in R:
    t = T[r["p"].split("/")[0]]; t[0] += r["z"]; t[1 if r["copy"] else 2 if r["b1"] else 3 if r["named"] else 4] += r["z"]
print("folder        all   copy-on-S  .blend1  named-in-script  rest")
for k, t in sorted(T.items(), key=lambda x: -x[1][0]):
    if t[0] > 3e8: print(f"{k:10s} " + " ".join(f"{x / 1e9:8.2f}" for x in t))
print("ALL        " + " ".join(f"{sum(t[i] for t in T.values()) / 1e9:8.2f}" for i in range(5)), len(R), "files")
