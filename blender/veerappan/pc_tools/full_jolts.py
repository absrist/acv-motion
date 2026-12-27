import subprocess, os
from concurrent.futures import ThreadPoolExecutor
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; Q = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/scenes/"
out = subprocess.run(["python", "-I", V + "render_queue_v1.py", "list"], capture_output=True, text=True, cwd=V).stdout.splitlines(); L = [x.split()[0] for x in out if len(x.split()) > 2 and x.split()[1].isdigit() and " skip" not in x]
def one(n):
    b = V + f"renders/final/{n}.blend"; b = b if os.path.exists(b) else Q + n + ".blend"
    if not os.path.exists(b): return f"[none] {n}"
    r = subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.3/blender.exe", "-b", b, "-y", "--python", V + "jolt_check_v1.py"], capture_output=True, text=True, stdin=subprocess.DEVNULL, errors="replace"); t = [x for x in r.stdout.splitlines() if x.startswith("[jolt]")]; return t[0] if t else f"[fail] {n} " + str([x for x in r.stdout.splitlines() + r.stderr.splitlines() if "Error" in x][-1:])
print(len(L), "scenes", flush=True)
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(one, L): print(x, flush=True)
print("ALL DONE")
