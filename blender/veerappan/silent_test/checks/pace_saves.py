"""pace_saves.py [pace ...] : how many pictures and render hours fall away when the scenes still to be rendered are as long as the user's voice needs them (28 Dec 2026).
Pace 1 = as fast as the rough reading of 28 Dec (V8, 1:02:55), 1.1 = 10 % calmer. Only scenes nobody has started and the film uses once; each keeps 1.5 seconds spare. A list only: nothing is changed."""
import os, sys, time; os.environ["MOD"] = "silent_test_v8"; A = [float(x) for x in sys.argv[1:]] or [1., 1.1, 1.2]; sys.argv = ["x"]; H0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H0, H0 + "/..", H0 + "/../.."]
import need, render_hours_v1 as H; R = H.R; keep = {e["name"]: e["frames"] for e in R.L}; one = {}
for e in R.L:
    u = need.U.get(need.base(e["name"]), [])
    if R.state(e["name"])[1] == "" and len(u) == 1 and not e.get("byhand") and not H.there(e["name"]): one[e["name"]] = u[0][4]
f = lambda h: time.strftime("%a %d %b %H:%M", time.localtime(time.time() + h * 3600))
def run(p):
    n = 0
    for e in R.L:
        e["frames"] = keep[e["name"]]
        if p and e["name"] in one: e["frames"] = min(keep[e["name"]], round(24 * (one[e["name"]] * p + 1.5))); n += e["frames"] < keep[e["name"]]
    t, end, pic, busy = H.play(); return pic, sum(busy.values()), max(t.values()), n
if __name__ == "__main__":
    a = run(0); print(f"as listed   : {a[0]:6d} pictures, {a[1]:4.0f} render hours, both finished {f(a[2])}")
    for p in A: b = run(p); print(f"pace x {p:4.2f} : {b[0]:6d} pictures, {b[1]:4.0f} render hours, both finished {f(b[2])}   ({b[3]} scenes shorter, {a[1] - b[1]:.0f} hours less)")
    if os.environ.get("LIST"):
        run(1.1)
        for e in R.L:
            if e["name"] in one and e["frames"] < keep[e["name"]]: print(f"  {e['name']:46s} {keep[e['name']]:5d} -> {e['frames']:5d}")
