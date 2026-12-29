# read every master that hasn't been read yet from start to end (the 48 of 22:45 are kept, their files are unchanged)
import json, os, re, subprocess, cv2
from concurrent.futures import ThreadPoolExecutor
D = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/space/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; A = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Masters 10-bit"; G = os.path.dirname(A) + "/Graphics"
old = json.load(open(D + "masters_read.json")); have = {q[0].replace("\\", "/") for q in old}; clips = {f[:-4]: os.path.join(d, f) for d, ds, fs in os.walk(G) for f in fs if f.endswith(".mp4")}
L = [os.path.join(d, f).replace("\\", "/") for d, ds, fs in os.walk(A) for f in fs if f.endswith(".mov")]; new = [p for p in L if p not in have]
def one(p):
    n = int(cv2.VideoCapture(p).get(7)); q = subprocess.run([FF, "-hide_banner", "-threads", "3", "-i", p, "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True, errors="ignore", creationflags=0x4000); k = re.findall(r"frame=\s*(\d+)", q.stderr); bad = [l for l in q.stderr.splitlines() if re.search(r"error|invalid|corrupt|missing", l, re.I)]; b = os.path.basename(p)[:-4]; c = int(cv2.VideoCapture(clips[b]).get(7)) if b in clips else None
    print(b, "container", n, "decoded", k[-1] if k else "-", "finished clip", c, bad, flush=True); return [p, n, int(k[-1]) if k else -1, bad]
with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, new))
json.dump(old + R, open(D + "masters_read.json", "w"), indent=0); print("masters", len(L), "read before", len(have), "new", len(R))
