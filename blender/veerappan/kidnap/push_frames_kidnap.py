"""Mac side of the kidnap-route render split (2026-12-19). Copies the Mac's finished frames to the PC's S: folder,
marks the frames the PC already has or is rendering (f_XXXX.png.pc) so the Mac lane skips them, and touches
MAC_HEARTBEAT.txt on the PC every round while render_mac_kidnap.sh runs (the PC's lane stops at its 30 % share while
the heartbeat is fresh). Ends when the Mac lane is done and everything is pushed. Run: python3 push_frames_kidnap.py"""
import os, subprocess, time, base64
HERE = os.path.dirname(os.path.abspath(__file__))
VER = os.environ.get("KIDNAP_VER", "v1")   # v2 = the CH10 redo plates (frames in <plate>_v2/frames), same variable as render_mac_kidnap.sh
PLATES = {"K01_descent_night": 480, "K02_walk_night": 840, "K03_drift_day": 840}
if os.environ.get("KIDNAP_PLATES"):   # e.g. "K06_erode_dusk:480 K07_release_night:720" (same variable as render_mac_kidnap.sh)
    PLATES = {a.split(":")[0]: int(a.split(":")[1]) for a in os.environ["KIDNAP_PLATES"].split()}
MAC = os.path.expanduser("~/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates")
PC = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates"
os.makedirs(os.path.join(HERE, "renders", "logs"), exist_ok=True)   # renders/ is not synced: a log in the synced folder blocked the motion sync (2026-12-19)
LOG = os.path.join(HERE, "renders", "logs", "push_frames_kidnap.log")
HEART = os.path.join(HERE, "renders", "logs", "MAC_HEARTBEAT.txt")


def log(*a):
    open(LOG, "a").write(time.strftime("%d %b %H:%M:%S ") + " ".join(map(str, a)) + "\n")


def pc_frames():
    ps = ("$r='%s'; foreach($s in @(%s)){ $d=Join-Path $r ($s+'_v1\\frames'); if(Test-Path -LiteralPath $d){ "
          "Get-ChildItem -LiteralPath $d -Filter 'f_*.png*' | Where-Object { ($_.Name -like '*.png' -and $_.Length -gt 1000) -or ($_.Name -like '*.png.claim' -and $_.LastWriteTime -gt (Get-Date).AddMinutes(-15)) } | ForEach-Object { $s+'|'+($_.Name -replace '\\.claim$','') } } }"
          % (PC.replace('/', '\\'), ",".join("'%s'" % s for s in PLATES)))
    ps = ps.replace("_v1\\frames", "_" + VER + "\\frames")
    enc = base64.b64encode(ps.encode("utf-16le")).decode()
    r = subprocess.run(["ssh", "-o", "ConnectTimeout=10", "acv-pc", "powershell -NoProfile -EncodedCommand " + enc],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-300:])
    have = {}
    for line in r.stdout.splitlines():
        if "|" in line and line.strip().endswith(".png"):
            s, n = line.strip().split("|"); have.setdefault(s, set()).add(n)
    return have


def mac_running():
    return subprocess.run(["pgrep", "-f", "render_mac_kidnap.sh"], capture_output=True).returncode == 0


while True:
    running = mac_running()
    if running:
        open(HEART, "w").write(time.strftime("%Y-%m-%d %H:%M:%S Mac lane running\n"))
        subprocess.run(["scp", "-q", HEART, "acv-pc:%s/MAC_HEARTBEAT.txt" % PC], capture_output=True)
    try:
        have = pc_frames()
    except Exception as e:
        log("PC list failed:", e); time.sleep(60); continue
    pending = 0
    for s, n in PLATES.items():
        d = os.path.join(MAC, s + "_" + VER, "frames"); os.makedirs(d, exist_ok=True)
        pcset = have.get(s, set())
        for name in pcset:
            p = os.path.join(d, name)
            if not (os.path.exists(p) and os.path.getsize(p) > 1000) and not os.path.exists(p + ".pc"):
                open(p + ".pc", "w").close()
        todo = []
        for f in range(1, n + 1):
            name = "f_%04d.png" % f; p = os.path.join(d, name)
            if name in pcset or not os.path.exists(p) or os.path.exists(p + ".claim"):
                continue
            if os.path.getsize(p) > 1000 and time.time() - os.path.getmtime(p) > 15:
                todo.append(p)
        pending += len(todo)
        for i in range(0, len(todo), 20):
            batch = todo[i:i + 20]
            r = subprocess.run(["scp", "-q"] + batch + ["acv-pc:%s/%s_%s/frames/" % (PC, s, VER)], capture_output=True, text=True)
            log("pushed" if r.returncode == 0 else "push FAILED " + r.stderr[-200:], s, len(batch),
                os.path.basename(batch[0]), "..", os.path.basename(batch[-1]))
    if not running and pending == 0:
        log("PUSHER DONE"); break
    time.sleep(45)
