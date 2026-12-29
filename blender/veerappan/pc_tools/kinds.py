# scratch: for each top folder the bytes per file type, and its biggest subfolders
import os, collections, sys
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; lim = float(sys.argv[1])
for e in sorted(os.scandir(S), key=lambda e: e.name):
    if not e.is_dir(): continue
    K = collections.Counter(); D = collections.Counter()
    for d, ds, fs in os.walk(e.path):
        for f in fs:
            try: s = os.path.getsize(os.path.join(d, f))
            except OSError: continue
            x = os.path.splitext(f)[1].lower(); x = ".blend" if x.startswith(".blend") else x; K[x] += s; r = os.path.relpath(d, e.path).replace("\\", "/").split("/")[0]; D[r] += s
    t = sum(K.values()) / 1e9
    if t < lim: continue
    print(f"{t:6.2f} {e.name:10s} " + " ".join(f"{k}:{v / 1e9:.2f}" for k, v in K.most_common(4)) + "  ||  " + " ".join(f"{k}:{v / 1e9:.1f}" for k, v in D.most_common(9)))
