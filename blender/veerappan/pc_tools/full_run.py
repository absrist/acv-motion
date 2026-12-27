# run.py : 2 full-size pictures (at 20% and 80% of its length) of every scene that still waits on the big render list, in render order. Stops when S/pv/STOP_PC exists; waits while a music or editing app is open or the graphics card is full.
import json, os, subprocess, time
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; Q = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/"
SEEN = {"CH06_S24_march-1982_v1", "CH06_S13_shadow-that-dances_v2", "CH06_S19_camp-before-dawn_v2", "CH06_S48_tape-on-her-shawl_v1", "CH06_S55_car-behind-the-gate_v2", "CH06_S57_car-drives-off_v2", "CH07_S06a_firecrackers_v3", "CH07_S06b_boxes-of-sweets_v3", "CH09_S02b_bus-stop_v1", "CH09_S02c_in-the-bus_v1", "CH09_S02d_past-the-inspector_v1", "CH09_S04b_six-cassettes_v1", "CH09_S04c_four-of-six_v1", "CH09_S04d_the-6th-cassette_v1", "ENDING_S06_footprints_v2"}      # built and checked tonight
out = subprocess.run(["python", "-I", V + "render_queue_v1.py", "list"], capture_output=True, text=True, cwd=V).stdout.splitlines(); L = [(x.split()[0], int(x.split()[1])) for x in out if "free" in x and x.split()[1].isdigit()]; L = [x for x in L if x[0] not in SEEN]; print(len(L), "scenes", flush=True)
def busy():
    t = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    if any(a in t for a in ("fl64", "adobe premiere", "audacity", "afterfx", "photoshop.exe")): return True
    m = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0]); return m > 9000
for n, fr in L:
    F = [max(1, round(fr * .2)), round(fr * .8)]
    if all(os.path.exists(S + f"full/{n}_{f:04d}.jpg") for f in F): continue
    while busy():
        if os.path.exists(S + "pv/STOP_PC"): raise SystemExit("STOP")
        time.sleep(6)
    if os.path.exists(S + "pv/STOP_PC"): raise SystemExit("STOP")
    b = V + f"renders/final/{n}.blend"; b = b if os.path.exists(b) else Q + f"scenes/{n}.blend"; t = time.time()
    r = subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.3/blender.exe", "-b", b, "-y", "--python", S + "full/two.py", "--", S + "full/" + n] + [str(f) for f in F], capture_output=True, text=True, stdin=subprocess.DEVNULL, errors="replace"); print(n, r.stdout.count("[two]"), "pictures", round(time.time() - t), "s", "" if r.stdout.count("[two]") else [x for x in r.stdout.splitlines() if "rror" in x][-2:], flush=True)
print("ALL DONE")
