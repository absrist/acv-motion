"""(16:50: frames the PC is rendering right now, a fresh .claim on S:, are marked too, so the Mac skips them.)
Copies the Mac's finished Veerappan frames to the PC's S: folder, and marks frames the PC already has (f_XXXX.png.pc)
so the Mac lane skips them. Runs until render_mac.sh is done and everything is pushed. (2026-12-18)"""
import os, subprocess, time, base64
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = {"CH01_S02_forest_push": 288, "CH01_S03_zoom_gopinatham": 120, "CH01_S04_gorge_golden": 288, "CH01_S05_gopinatham_night": 240}
MAC = os.path.expanduser("~/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender")
PC = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"
LOG = os.path.join(HERE, "push_frames.log")

def log(*a):
    open(LOG, "a").write(time.strftime("%d %b %H:%M:%S ") + " ".join(map(str, a)) + "\n")

def pc_frames():
    ps = ("$r='%s'; foreach($s in @(%s)){ $d=Join-Path $r ($s+'_v1\\frames'); if(Test-Path -LiteralPath $d){ "
          "Get-ChildItem -LiteralPath $d -Filter 'f_*.png*' | Where-Object { ($_.Name -like '*.png' -and $_.Length -gt 1000) -or ($_.Name -like '*.png.claim' -and $_.LastWriteTime -gt (Get-Date).AddMinutes(-15)) } | ForEach-Object { $s+'|'+($_.Name -replace '\.claim$','') } } }"
          % (PC.replace('/', '\\'), ",".join("'%s'" % s for s in SHOTS)))
    enc = base64.b64encode(ps.encode("utf-16le")).decode()
    r = subprocess.run(["ssh", "-o", "ConnectTimeout=10", "acv-pc", "powershell -NoProfile -EncodedCommand " + enc],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-300:])
    have = {}
    for line in r.stdout.splitlines():
        if "|" in line and line.endswith(".png"):
            s, n = line.strip().split("|"); have.setdefault(s, set()).add(n)
    return have

def mac_running():
    return subprocess.run(["pgrep", "-f", "render_mac.sh"], capture_output=True).returncode == 0

while True:
    running = mac_running()
    try:
        have = pc_frames()
    except Exception as e:
        log("PC list failed:", e); time.sleep(60); continue
    pending = 0
    for s, n in SHOTS.items():
        d = os.path.join(MAC, s + "_v1", "frames"); os.makedirs(d, exist_ok=True)
        pcset = have.get(s, set())
        for name in pcset:  # PC has it: tell the Mac lane to skip it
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
            r = subprocess.run(["scp", "-q"] + batch + ["acv-pc:%s/%s_v1/frames/" % (PC, s)], capture_output=True, text=True)
            log("pushed" if r.returncode == 0 else "push FAILED " + r.stderr[-200:], s, len(batch),
                os.path.basename(batch[0]), "..", os.path.basename(batch[-1]))
    if not running and pending == 0:
        log("PUSHER DONE"); break
    time.sleep(45)
