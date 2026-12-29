# sizes of every folder (read only): walk with os.scandir in threads, keep per-folder totals for the first 3 levels, and every file over 200 MB
import os, json, sys, time
from concurrent.futures import ThreadPoolExecutor
ROOTS = {"scratch": "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad", "V": "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan", "hf": "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan"}
t0 = time.time()
def walk(p):
    n = s = 0; new = old = None; big = []; st = [p]
    while st:
        d = st.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_symlink(): continue
                        if e.is_dir(follow_symlinks=False): st.append(e.path)
                        else:
                            x = e.stat(follow_symlinks=False); n += 1; s += x.st_size; new = max(new or 0, x.st_mtime); old = min(old or 9e12, x.st_mtime)
                            if x.st_size > 2e8: big.append((x.st_size, e.path.replace("\\", "/")))
                    except OSError: pass
        except OSError: pass
    return n, s, old, new, big
out = {}
for k, r in ROOTS.items():
    jobs = []
    for e in os.scandir(r):
        if e.is_dir(follow_symlinks=False):
            sub = [x for x in os.scandir(e.path)]; ds = [x.path for x in sub if x.is_dir(follow_symlinks=False)]; fs = [x for x in sub if x.is_file(follow_symlinks=False)]
            jobs.append((e.name + "/(files)", None, fs)); jobs += [(e.name + "/" + os.path.basename(d), d, None) for d in ds]
        else: jobs.append(("(files)", None, [e]))
    def one(j):
        name, d, fs = j
        if d: return name, walk(d)
        st = [f.stat() for f in fs]; return name, (len(st), sum(x.st_size for x in st), min([x.st_mtime for x in st] or [0]), max([x.st_mtime for x in st] or [0]), [(x.st_size, f.path.replace("\\", "/")) for x, f in zip(st, fs) if x.st_size > 2e8])
    with ThreadPoolExecutor(12) as ex: res = list(ex.map(one, jobs))
    tot = {}
    for name, (n, s, o, w, big) in res:
        q = tot.setdefault(name, [0, 0, 9e12, 0, []]); q[0] += n; q[1] += s; q[2] = min(q[2], o or 9e12); q[3] = max(q[3], w or 0); q[4] += big
    out[k] = tot
    print(k, r, "| files", sum(v[0] for v in tot.values()), "| GB %.1f" % (sum(v[1] for v in tot.values()) / 1e9))
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + "/sizes.json", "w"), indent=0); print("%.0f s" % (time.time() - t0))
