# every source file or folder of pictures the rough film (V8/V9) and the Premiere timeline read, per code in use; which lie on C: (scratch or V)
import sys, os, re, collections; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); sys.argv = ["x", "none"]
import silent_test_v9 as V9, silent_test_v7 as V7, even_v1 as EV
T3, N, B = V9.T3, V9.N, V9.B; U = collections.defaultdict(set)
for k in B.ORDER:
    for z in EV.apply(T3, N, B, k, T3.segs(k)):
        p = T3.parse(z[2])
        if p: U[p[0]].add(k)
        if z[2].startswith("S:"): U["STILL " + z[2][2:].split("~")[0].split("=")[0]].add(k)
S = "scratchpad/"; out = collections.defaultdict(list); wc = collections.Counter()
for c in sorted(U):
    L = N.STILL.get(c[6:]) if c.startswith("STILL ") else N.MOV.get(c); L = L if isinstance(L, (list, tuple)) else [L]
    for x in L:
        if not isinstance(x, str): continue
        x = re.sub(r"^\d:", "", x).replace("\\", "/")
        if x.startswith(("C:", "c:")): out[x].append((c, sorted(U[c])))
    if not c.startswith("STILL "):
        try: wc[os.path.dirname(T3.wc(c)).replace("\\", "/").split("scratchpad/")[-1]] += 1
        except Exception as e: wc["? " + str(e)[:40]] += 1
print("codes", len(U), "| working clips lie in", dict(wc)); T = collections.Counter()
for x, u in sorted(out.items()):
    z = sum(os.path.getsize(os.path.join(x, f)) for f in os.listdir(x)) if os.path.isdir(x) else os.path.getsize(x) if os.path.exists(x) else -1; k = x.split("scratchpad/")[-1] if "scratchpad/" in x else x.split("veerappan/")[-1]; T["/".join(k.split("/")[:2])] += max(z, 0); print(f"{z / 1e6:8.1f} MB  {k[-95:]:95s} {u[0][0]} {','.join(u[0][1])}")
print("total %.2f GB" % (sum(T.values()) / 1e9), T.most_common(12))
