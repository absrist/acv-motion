"""How much of every chapter is finished: seconds of the film whose scene is still open on the render list, against all the rest.
  final_share.py [LIST=1 names the open ones]      MOD=silent_test_v6"""
import sys, os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import need as D
from need import T3, B, N, scene, live, st
A = {"CH08_S21": "five"}; tot = [0, 0]; names = collections.Counter()
V5 = D.V5; NEWK = {**getattr(V5, "NEW6", {}), **V5.V5.NEWF}
OWN = dict(fivewalk="CH08_S03_5-men-on-the-road", fivesit="CH08_S04_made-to-sit", five0="VIII S21 (still, after the yes)", five1="VIII S21 (still, after the yes)")
for k in B.ORDER:
    L = op = 0; w = collections.Counter()
    for a, b, c, wd, *_ in T3.segs(k):
        L += b - a; n = c.split("~")[0].rstrip("=").split("@")[0]; n = n[2:] if n[:2] in ("M:", "S:") else n; s = OWN.get(n) or scene(n)
        if not s: continue
        e = live.get(s); 
        if e is None and n not in OWN: continue
        if e is not None and st.get(e["name"]) == "done": continue
        op += b - a; w[s] += b - a
    tot[0] += L; tot[1] += op; names.update(w); print(f"{k:5s} {L:5.0f} s, finished {1 - op / L:4.0%}, open {op:4.0f} s in {len(w)} scenes" + ("   " + ", ".join(f"{n} {v:.0f}" for n, v in w.most_common()) if os.environ.get("LIST") else ""))
print(f"ALL   {tot[0]:5.0f} s, finished {1 - tot[1] / tot[0]:.0%}, open {tot[1]:.0f} s"); miss = [n for n, e in live.items() if st.get(e["name"]) != "done" and n not in names]; print("open on the list, but not found in the film:", miss)
