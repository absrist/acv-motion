# read every master of the SAFE group from start to end: pictures counted by decoding, any error reported (4 at a time, low priority)
import json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; D = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/frames.json")); L = {}
for r in D:
    if r.get("mov") and r["n"] == r.get("mov_n") and r["gap"] == 0 and all(x is not None and x < .7 for x in r["mov_diff"]): L[r["mov"]] = r["n"]
def one(x):
    p, n = x; q = subprocess.run([FF, "-hide_banner", "-threads", "3", "-i", p, "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True, errors="ignore", creationflags=0x4000); e = q.stderr; k = re.findall(r"frame=\s*(\d+)", e); bad = [l for l in e.splitlines() if re.search(r"error|invalid|corrupt|missing", l, re.I)]
    return p, n, int(k[-1]) if k else -1, bad, os.path.getsize(p)
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L.items()))
bad = [r for r in R if r[1] != r[2] or r[3]]
print("masters read", len(R), "| pictures", sum(r[2] for r in R), "| %.1f GB" % (sum(r[4] for r in R) / 1e9), "| problems", len(bad)); [print("  ", r[:4]) for r in bad]
json.dump([[r[0], r[1], r[2], r[3]] for r in R], open(os.path.dirname(os.path.abspath(__file__)) + "/masters_read.json", "w"), indent=0)
