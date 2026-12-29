# every folder of render pictures under V/renders: how many, any gap, is there a finished clip and a 10-bit master on S: with the same number of pictures, and do 4 pictures look the same (read only)
import os, re, json, glob, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
cv2.setNumThreads(1); V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders"; F = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos"
def files(root, ext):
    m = {}
    for d, ds, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith(ext): m.setdefault(f, []).append(os.path.join(d, f).replace("\\", "/"))
    return m
MOV = files(F + "/Masters 10-bit", ".mov"); MP4 = files(F + "/Graphics", ".mp4"); print("masters", len(MOV), "clips", len(MP4), flush=True)
DIR = []
for r in (V, V + "/from_mac"):
    for e in os.scandir(r):
        if e.is_dir() and e.name not in ("from_mac", "final", "logs", "fire_vdb", "masters second copy"): DIR.append(e.path.replace("\\", "/"))
def pic(p):
    x = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED); x = x[:, :, :3]; return (x / 257. if x.dtype == np.uint16 else x.astype(float)).astype(np.float32)
def frames(p):
    c = cv2.VideoCapture(p); return c, int(c.get(7))
def one(d):
    fs = [e for e in os.scandir(d) if e.is_file()]; P = sorted((e.name, e.stat().st_size) for e in fs if e.name.lower().endswith(".png")); gb = sum(e.stat().st_size for e in fs) / 1e9; sub = [e.name for e in os.scandir(d) if e.is_dir()]
    num = sorted(int(re.findall(r"(\d+)\.png$", n)[0]) for n, _ in P if re.search(r"\d+\.png$", n)); gap = (num[-1] - num[0] + 1 - len(num)) if num else 0; nm = os.path.basename(d); base = re.sub(r"_frames.*$", "", nm)
    r = dict(dir=d, name=nm, base=base, n=len(P), first=num[0] if num else 0, last=num[-1] if num else 0, gap=gap, gb=gb, sub=sub)
    for key, M, ext in (("mov", MOV, ".mov"), ("mp4", MP4, ".mp4")):
        q = M.get(base + ext); r[key] = q[0] if q else ""
        if not q: continue
        c, n = frames(q[0]); r[key + "_n"] = n; D = []
        if num and n:
            for t in (0., .33, .66, 1.):
                k = round(t * (n - 1)); pn = [x for x, _ in P if re.search(r"(?<!\d)0*%d\.png$" % (num[0] + k), x)]
                if not pn: D.append(None); continue
                c.set(1, k); ok, y = c.read()
                if not ok: D.append(None); continue
                x = pic(d + "/" + pn[0]); y = y.astype(np.float32)
                if x.shape != y.shape: x = cv2.resize(x, (y.shape[1], y.shape[0]), interpolation=cv2.INTER_AREA)
                D.append(round(float(np.abs(cv2.GaussianBlur(x, (0, 0), 2) - cv2.GaussianBlur(y, (0, 0), 2)).mean()), 2))
        r[key + "_diff"] = D
    return r
with ThreadPoolExecutor(5) as ex: R = list(ex.map(one, DIR))
json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/frames.json", "w"), indent=0)
for r in sorted(R, key=lambda r: -r["gb"]):
    if r["gb"] < .15: continue
    print(f"{r['gb']:6.2f} {'M' if 'from_mac' in r['dir'] else 'P'} {r['name'][:58]:58s} {r['n']:4d} [{r['first']}-{r['last']}] gap {r['gap']} | mov {r.get('mov_n', '-')} {r.get('mov_diff', '')} | mp4 {r.get('mp4_n', '-')} {r.get('mp4_diff', '')}")
print("small folders:", sum(r["gb"] < .15 for r in R), "%.2f GB" % sum(r["gb"] for r in R if r["gb"] < .15))
