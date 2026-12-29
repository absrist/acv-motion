# renders/final: every packed scene, its state on the list, and whether S: has the same file (size + 3 samples of 2 MB)
import os, json
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; Q = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/"; R = V + "renders/final/"
L = {e["name"]: e for e in json.load(open(V + "render_queue_27dec.json", encoding="utf8"))}
def st(n):
    d = Q + "claims/" + n
    return "not on list" if n not in L else "done" if os.path.exists(d + "/done.txt") else "skipped" if os.path.exists(d + "/skip.txt") else "running" if os.path.isdir(d) else "open"
def same(a, b):
    s = os.path.getsize(a)
    if not os.path.exists(b) or os.path.getsize(b) != s: return False
    with open(a, "rb") as x, open(b, "rb") as y:
        for o in (0, s // 2, max(0, s - 2 << 20)): x.seek(o); y.seek(o); 
        for o in (0, s // 2, max(0, s - (2 << 20))):
            x.seek(o); y.seek(o)
            if x.read(2 << 20) != y.read(2 << 20): return False
    return True
T = {}
for e in os.scandir(R):
    if e.is_dir(): 
        g = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(e.path) for f in fs); print("folder", e.name, "%.2f GB" % (g / 1e9), len(os.listdir(e.path))); continue
    n = e.name; k = n.split(".blend")[0]; z = e.stat().st_size
    if n.endswith(".blend1"): c = "blend1 backup"
    elif not n.endswith(".blend"): c = "small side file"
    else: c = st(k) + (" | same on S:" if same(e.path, Q + "scenes/" + n) else " | ONLY HERE")
    q = T.setdefault(c, [0, 0, []]); q[0] += 1; q[1] += z; q[2].append((z, k))
for c, (n, z, x) in sorted(T.items()): print(f"{z / 1e9:6.2f} GB {n:4d}  {c}: " + (", ".join(k for _, k in sorted(x, reverse=True)[:14]) if "ONLY" in c or "blend1" in c or n < 6 else ""))
