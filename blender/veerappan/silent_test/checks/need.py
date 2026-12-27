"""need.py : every open scene of the render list: how many pictures it has, which stretch the silent film really shows, and what nobody would ever see"""
import sys, os, re, json, subprocess, importlib
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); V5 = importlib.import_module(os.environ.get("MOD", "silent_test_v6"))
wc6 = V5.T3.wc; O5C = V5.S + 'am/film7/'; V5.T3.wc = lambda n: O5C + n + '.mp4' if n in ('ygroup', 'yout') and not os.path.exists(wc6(n)) else wc6(n)
T3, B, N = V5.T3, V5.B, V5.N; mm = lambda t: f"{int(t // 60)}:{t % 60:02.0f}"
L = json.load(open(V + "render_queue_27dec.json", encoding="utf8")); os.chdir(V)
st = {}
for l in subprocess.run([sys.executable, "-I", "render_queue_v1.py", "list"], capture_output=True, text=True, encoding="utf8").stdout.splitlines():
    m = re.match(r"(\S+)\s+(\d+)\s+(free|PC|Mac|\s)\s*,?\s*(\S*)", l)
    if m and m[1].startswith(("CH", "END")): st[m[1]] = "skip" if " skip" in l else "done" if " done" in l else "running" if "running" in l else "free"
base = lambda n: re.sub(r"_v\d+$", "", n); live = {base(e["name"]): e for e in L if st.get(e["name"]) not in ("skip",)}
HAND = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/need_map.json", encoding="utf8")) if os.path.exists(os.path.dirname(os.path.abspath(__file__)) + "/need_map.json") else {}
def scene(code):
    if code in HAND: return HAND[code]
    for p in N.MOV.get(code, []):
        m = re.search(r"/((?:CH\d\d|ENDING)_[A-Za-z0-9]+_[^/]*?)(?:_move_preview)?_v\d+\.mp4$", p)
        if m and m[1] in live: return m[1]
    return None
U, un = {}, {}
for k in B.ORDER:
    prev = None
    for a, b, c, w, *_ in T3.segs(k):
        if c[:2] in ("S:", "T:", "G:") or c in ("K", ""): prev = None; continue
        n = T3.parse(c)[0]; m = T3.Mov(c, b - a, prev); prev = m; s = scene(n)
        (U.setdefault(s, []) if s else un.setdefault(n, [])).append((m.a, min(m.D, m.a + (b - a) * m.sp), k, a, b - a))
if __name__ == "__main__":
    tot = cut = 0; R = []
    for bn, e in live.items():
        if st.get(e["name"]) in ("done",): continue
        u = U.get(bn, []); D = e["frames"] / 24; last = max([x[1] for x in u], default=0); first = min([x[0] for x in u], default=0); R.append((D - last, e, u, D, first, last)); tot += e["frames"]
    for d, e, u, D, f, l in sorted(R, key=lambda x: -x[0]): print(f"{e['name']:46s} {e['frames']:5d} = {D:4.1f} s  seen {f:4.1f}-{l:4.1f}  over {d:5.1f} s  {st.get(e['name'])}  " + ", ".join(f"{k} {mm(a)} {s:.0f}s" for _, _, k, a, s in u))
    print(tot, "pictures open;", "not matched:", {n: [f"{x[2]} {mm(x[3])}" for x in v] for n, v in un.items() if n.isupper() or n in V5.V5.NEWF or n in V5.V5.OLDF})
