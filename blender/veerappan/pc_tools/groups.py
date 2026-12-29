# scratch folder: for the big folders the names of what is inside, grouped (shows what each holds, so that "can go" is not a guess)
import os, re, collections, time, sys
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"
for top in sys.argv[1:]:
    G = collections.defaultdict(lambda: [0, 0, 0])
    for d, ds, fs in os.walk(S + "/" + top):
        r = os.path.relpath(d, S + "/" + top).replace("\\", "/")
        for f in fs:
            p = os.path.join(d, f); z = os.path.getsize(p); k = (r.split("/")[0] + "/" if r != "." else "") + (re.sub(r"[_\-]?\d+(?=\.\w+$)", "#", f) if r == "." else "*" + os.path.splitext(f)[1]); g = G[k]; g[0] += z; g[1] += 1; g[2] = max(g[2], os.path.getmtime(p))
    print(f"== {top}: " + " | ".join(f"{k} {z / 1e9:.2f}{' x' + str(n) if n > 1 else ''} {time.strftime('%d%b', time.localtime(t))}" for k, (z, n, t) in sorted(G.items(), key=lambda x: -x[1][0])[:22]))
