# biggest files and folders below a path: top.py PATH [n]
import os, sys, collections, time
r = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 12; F = []; D = collections.Counter(); X = collections.Counter()
for d, ds, fs in os.walk(r):
    for f in fs:
        p = os.path.join(d, f); s = os.path.getsize(p); F.append((s, os.path.relpath(p, r).replace("\\", "/"), os.path.getmtime(p))); D[os.path.relpath(d, r).replace("\\", "/")] += s; x = os.path.splitext(f)[1].lower(); X[x] += s
print("==", r[-50:], "%.2f GB" % (sum(s for s, _, _ in F) / 1e9), " ".join(f"{k}:{v / 1e9:.2f}" for k, v in X.most_common(6)))
print("  folders:", " | ".join(f"{k} {v / 1e9:.2f}" for k, v in D.most_common(n)))
print("  files:", " | ".join(f"{p} {s / 1e9:.2f} ({time.strftime('%d%b', time.localtime(t))})" for s, p, t in sorted(F, reverse=True)[:n]))
