"""Overnight render runner for the Veerappan Blender shots (2026-12-18).

  python -I render_night.py cpu   -> renders the shots on the CPU now (low priority)
  python -I render_night.py gpu   -> waits until the ComfyUI queue is empty, then renders on the GPU
  Mac (from 2026-12-18 the Blender renders run there): python3 render_night.py gpu   -> Metal GPU, no ComfyUI wait
Both lanes claim frames, so they share the work. Each lane encodes a shot's MP4 when all its frames exist.
"""
import json, os, subprocess, sys, time, urllib.request

LANE = sys.argv[1]  # gpu | cpu | pcshare (PC CPU renders S05 backwards while the Mac renders the rest)
HERE = os.path.dirname(os.path.abspath(__file__))
MAC = sys.platform == "darwin"
if MAC:  # Mac: Blender from Homebrew, ffmpeg on PATH, the ~/ACViO copy (send finished shots back to the PC with scp)
    BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
    FFMPEG = "ffmpeg"
    FILM = os.path.expanduser("~/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender")
else:
    BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
    FFMPEG = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
    FILM = r"S:\ACViO\Veerappan - The Man The Forest Hid\05 Videos\Blender"
SHOTS = {"CH01_S02_forest_push": 288, "CH01_S03_zoom_gopinatham": 120,
         "CH01_S04_gorge_golden": 288, "CH01_S05_gopinatham_night": 240}
ORDER_PCSHARE = ["CH01_S05_gopinatham_night"]
PC_FILM = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"  # as seen over SSH from the Mac
ORDER = {"pcshare": ORDER_PCSHARE,
         "cpu": ["CH01_S05_gopinatham_night", "CH01_S03_zoom_gopinatham", "CH01_S04_gorge_golden", "CH01_S02_forest_push"],
         "gpu": ["CH01_S02_forest_push", "CH01_S04_gorge_golden", "CH01_S03_zoom_gopinatham", "CH01_S05_gopinatham_night"]}[LANE]
LOG = os.path.join(HERE, f"render_{LANE}.log")


def log(*a):
    line = time.strftime("%d %b %H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True); open(LOG, "a", encoding="utf-8").write(line + "\n")


def comfy_busy():
    try:
        q = json.load(urllib.request.urlopen("http://127.0.0.1:8188/queue", timeout=10))
        return len(q["queue_running"]) + len(q["queue_pending"])
    except Exception:
        return 0  # ComfyUI not running = GPU free (the watchdog restarts it if it died mid-batch; re-check below)


def done(shot):
    d = os.path.join(FILM, shot + "_v1", "frames")
    return all(os.path.exists(os.path.join(d, f"f_{f:04d}.png")) for f in range(1, SHOTS[shot] + 1))


def encode(shot):
    d = os.path.join(FILM, shot + "_v1"); out = os.path.join(d, shot + "_v1.mp4")
    if os.path.exists(out):
        return
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(d, "frames", "f_%04d.png"),
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-tune", "grain", "-movflags", "+faststart", out])
    log("encoded", out)


if LANE == "gpu" and not MAC:
    quiet = 0
    while quiet < 1:  # three empty checks in a row, 2 min apart
        n = comfy_busy(); quiet = quiet + 1 if n == 0 else 0
        log("waiting for ComfyUI, jobs left:", n); time.sleep(120)
    log("GPU free, starting")

env = dict(os.environ)
if LANE in ("cpu", "pcshare"):
    env["VEER_CPU"] = "1"


def take_over_from_pc(shot):
    """Mac only: stop the PC's CPU share on this shot, wait for its last frame, copy its frames here."""
    flag = PC_FILM.replace("/", "\\") + "\\" + shot + "_v1\\frames\\STOP_PC.flag"
    r = subprocess.run(["ssh", "acv-pc", f"New-Item -ItemType File -Force -Path '{flag}' | Out-Null"], capture_output=True, text=True)
    log("asked the PC to stop", shot, "ok" if r.returncode == 0 else r.stderr.strip()[:200])
    if r.returncode != 0:
        return
    if shot in ORDER_PCSHARE:  # the PC may be mid-frame: wait until its claim file is gone (max 4 min)
        d = flag.rsplit("\\", 1)[0]
        for _ in range(16):
            time.sleep(15)
            c = subprocess.run(["ssh", "acv-pc", f"(Get-ChildItem -Path '{d}' -Filter *.claim | Measure-Object).Count"],
                               capture_output=True, text=True).stdout.strip()
            if c == "0":
                break
    tmp = os.path.join(HERE, "_from_pc", shot); os.makedirs(tmp, exist_ok=True)
    r = subprocess.run(["scp", "-r", "-q", f"acv-pc:{PC_FILM}/{shot}_v1/frames", tmp], capture_output=True, text=True)
    src = os.path.join(tmp, "frames"); dst = os.path.join(FILM, shot + "_v1", "frames"); n = 0
    if os.path.isdir(src):
        for fn in os.listdir(src):
            s = os.path.join(src, fn)
            if fn.endswith(".png") and os.path.getsize(s) > 1000 and not os.path.exists(os.path.join(dst, fn)):
                os.replace(s, os.path.join(dst, fn)); n += 1
    log("copied", n, "PC frames of", shot, "" if r.returncode == 0 else r.stderr.strip()[:200])
for shot in ORDER:
    if done(shot):
        encode(shot); continue
    out = os.path.join(FILM, shot + "_v1", "frames"); os.makedirs(out, exist_ok=True)
    if MAC:
        take_over_from_pc(shot)
        if done(shot):
            encode(shot); continue
    log("render", shot)
    flags = (0x00004000 if LANE in ("cpu", "pcshare") else 0) if not MAC else 0  # BELOW_NORMAL_PRIORITY_CLASS for the CPU lane
    r = subprocess.run([BLENDER, "-b", os.path.join(HERE, "veer_clay_forest_v1.blend"), "--python", os.path.join(HERE, "shots.py"),
                        "--", shot, out, "48", "100", "rev" if LANE == "pcshare" else "all"], env=env, creationflags=flags,
                       stdout=open(os.path.join(HERE, f"blender_{LANE}.log"), "a"), stderr=subprocess.STDOUT)
    log("blender exit", r.returncode, shot)
    if done(shot):
        encode(shot)
if LANE == "pcshare":
    log("LANE DONE", LANE); sys.exit(0)
# second pass: pick up anything the other lane left (a crash, or frames it was still on)
for shot in ORDER:
    if not done(shot):
        out = os.path.join(FILM, shot + "_v1", "frames")
        subprocess.run([BLENDER, "-b", os.path.join(HERE, "veer_clay_forest_v1.blend"), "--python", os.path.join(HERE, "shots.py"),
                        "--", shot, out, "48", "100", "all"], env=env, stdout=open(os.path.join(HERE, f"blender_{LANE}.log"), "a"),
                       stderr=subprocess.STDOUT)
    if done(shot):
        encode(shot)
log("LANE DONE", LANE, {s: done(s) for s in SHOTS})
