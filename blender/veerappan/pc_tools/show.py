import json, sys, time, os
d = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/sizes.json")); k, lvl, lim = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); pre = sys.argv[4] if len(sys.argv) > 4 else ""
T = {}
for name, (n, s, o, w, big) in d[k].items():
    if pre and not name.startswith(pre): continue
    q = T.setdefault("/".join(name.split("/")[:lvl]), [0, 0, 9e12, 0]); q[0] += n; q[1] += s; q[2] = min(q[2], o); q[3] = max(q[3], w)
f = lambda t: time.strftime("%d%b %H:%M", time.localtime(t)) if 0 < t < 9e11 else "-"
rest = [0, 0]
for name, (n, s, o, w) in sorted(T.items(), key=lambda x: -x[1][1]):
    if s / 1e9 < lim: rest[0] += 1; rest[1] += s; continue
    print(f"{s / 1e9:7.2f} GB {n:6d} files  {f(o)} .. {f(w)}  {name}")
print(f"{rest[1] / 1e9:7.2f} GB in {rest[0]} smaller ones")
