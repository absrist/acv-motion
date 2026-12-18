"""Overnight render runner for the Veerappan Blender shots (2026-12-18).

  python -I render_night.py cpu   -> renders the shots on the CPU now (low priority)
  python -I render_night.py gpu   -> waits until the ComfyUI queue is empty, then renders on the GPU
  Mac (from 2026-12-18 the Blender renders run there): python3 render_night.py gpu   -> Metal GPU, no ComfyUI wait
Both lanes claim frames, so they share the work. Each lane encodes a shot's MP4 when all its frames exist.
"""
import json, os, subprocess, sys, time, urllib.request

LANE = sys.argv[1]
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
ORDER = {"cpu": ["CH01_S05_gopinatham_night", "CH01_S03_zoom_gopinatham", "CH01_S04_gorge_golden", "CH01_S02_forest_push"],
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
if LANE == "cpu":
    env["VEER_CPU"] = "1"
for shot in ORDER:
    if done(shot):
        encode(shot); continue
    out = os.path.join(FILM, shot + "_v1", "frames"); os.makedirs(out, exist_ok=True)
    log("render", shot)
    flags = (0x00004000 if LANE == "cpu" else 0) if not MAC else 0  # BELOW_NORMAL_PRIORITY_CLASS for the CPU lane
    r = subprocess.run([BLENDER, "-b", os.path.join(HERE, "veer_clay_forest_v1.blend"), "--python", os.path.join(HERE, "shots.py"),
                        "--", shot, out, "48", "100", "all"], env=env, creationflags=flags,
                       stdout=open(os.path.join(HERE, f"blender_{LANE}.log"), "a"), stderr=subprocess.STDOUT)
    log("blender exit", r.returncode, shot)
    if done(shot):
        encode(shot)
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
