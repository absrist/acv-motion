"""How many hours are left? Plays the shared render list forward for both machines with measured seconds a picture (28 Dec 2026).
  python -I render_hours_v1.py [hours a day PC] [hours a day Mac]
Seconds: done.txt of finished scenes; half-size tests of glow/result1.txt (x 1.1, made beside a big render); else 10 + .13 x weight on the PC (fits 9 measured scenes); fire x 1.5. Mac: .85 x PC, scenes only the Mac has: its average."""
import sys, os, re, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]; sys.argv = ["x"]
import render_queue_v1 as R
G = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/glow/result1.txt"; half = {}
if os.path.exists(G):
    for l in open(G, encoding="utf8", errors="replace"):
        m = re.match(r"(\S+) \|.*\[([\d., ]+)\]", l)
        if m: v = [float(x) for x in m[2].split(",")]; half[m[1]] = sum(v) / len(v)
FIRE = ("fire", "camp-at-dusk", "firecrackers", "flame"); mac = [float(R.rd(R.D(e["name"]) + "/done.txt").split()[-1]) for e in R.L if R.state(e["name"]) == ("Mac", "done")]; MA = sum(mac) / len(mac)
OWN = json.load(open(R.HERE + "/mac_seconds_28dec.json")) if os.path.exists(R.HERE + "/mac_seconds_28dec.json") else {}      # what the Mac measured for its own scenes
def sec(e, m):
    n = e["name"]
    if m == "Mac" and n in OWN: return OWN[n] * 1.1
    if e["who"] == "Mac": return MA
    p = max(8, 1.1 * half[n]) if n in half else 10 + .13 * e["w"]
    if any(f in n for f in FIRE) and n not in half: p *= 1.5
    return p if m == "PC" else max(6, .85 * p)
def there(n):
    for d in (f"{R.HERE}/renders/{n}_frames",): 
        if os.path.isdir(d): return sum(1 for f in os.listdir(d) if f.startswith("f_"))
    return 0
MACHAS = {"CH09_S03_guest-house_v6": int(os.environ.get("GH", 100))}
def play(hp=24, hm=24):
    st = {e["name"]: R.state(e["name"]) for e in R.L}; free = {e["name"] for e in R.L if st[e["name"]][1] == ""}; t = {"PC": 0., "Mac": 0.}; end = {}; left = {"PC": 0, "Mac": 0}; pic = 0; busy = {"PC": 0., "Mac": 0.}
    run = {m: [e for e in R.L if st[e["name"]] == (m, "running")] for m in t}
    while True:
        m = min(t, key=lambda k: t[k]); e = run[m].pop(0) if run[m] else next((e for e in R.order(m) if e["name"] in free and (not e.get("byhand") or m == "PC" and "flame" in e["name"] and len(free) < 3)), None)
        if e is None:
            o = "Mac" if m == "PC" else "PC"
            if not run[o] and not any(x["name"] in free for x in R.order(o) if not x.get("byhand")): break
            t[m] = t[o] + .01; continue
        free.discard(e["name"]); k = e["frames"] - min(e["frames"], there(e["name"]) if m == "PC" else MACHAS.get(e["name"], 0)); h = (k * sec(e, m) + 90) / 3600; t[m] += h * 24 / (hp if m == "PC" else hm); busy[m] += h; end[e["name"]] = (t[m], m); pic += k
    return t, end, pic, busy
if __name__ == "__main__":
    a = [float(x) for x in A] or [24, 24]; t, end, pic, busy = play(*a); now = time.time(); f = lambda h: time.strftime("%a %d %b %H:%M", time.localtime(now + h * 3600))
    print(f"{pic} pictures open; Mac's average {MA:.1f} s; render hours: PC {busy['PC']:.0f}, Mac {busy['Mac']:.0f}, together {sum(busy.values()):.0f}; both finished {f(max(t.values()))} ({max(t.values()):.0f} hours from now)")
    for c in ("CH02", "CH06", "CH07", "CH08", "CH09", "CH10", "CH11", "CH12", "ENDING"):
        q = [end[n][0] for n in end if n.startswith(c)]; print(f"  {c:7s} {len(q):3d} scenes, last one {f(max(q))}" if q else f"  {c} nothing open")
    for n in ("CH02_S08_tent-in-white_v3", "CH06_S04_camp-at-dusk_v1", "CH06_S39_path-last-light_v5", "CH09_S04_camp-waits_v2", "CH10_S02_hills-at-night_v1", "CH12_S05_mirror_v2", "CH12_S03_village-edge_v2"): print("   ", n, end[n][1], f(end[n][0])) if n in end else None
