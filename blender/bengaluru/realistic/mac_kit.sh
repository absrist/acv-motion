#!/bin/bash
# mac_kit.sh <work folder>: a private copy of the shared kit for this Mac (2 Jan 2027). Nothing in stages/ is changed.
# Takes the PC's newest stages/*.py over ssh (or this Mac's copies if the PC is off), points the textures at this Mac's folder, renders on UL_CPU processor cores,
# adds the Mac's own shots (shots_mac.json) and 2 hooks: RF_BLOCK=<py> runs before the render; MK_VIEWS="name:x,y,z,heading,pitch,lens;..." renders several cameras in one run.
set -e; K="$1"; R="$(cd "$(dirname "$0")" && pwd)"; B="$(dirname "$R")"; mkdir -p "$K/stages/lpcity/frames"
scp -q -o ConnectTimeout=8 "acv-pc:C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/*.py" "acv-pc:C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/*.json" "$K/stages/" || { echo "PC not reached: this Mac's copies"; cp "$B"/stages/*.py "$B"/stages/*.json "$K/stages/"; }
ln -sfn "$B/assets" "$K/assets"; ln -sfn "$B/stages/lpcity/data" "$K/stages/lpcity/data"; for f in "$B"/stages/lpcity/*.npz; do ln -sfn "$f" "$K/stages/lpcity/"; done
python3 - "$K/stages" "$R" <<'PY'
import sys, os, json
K, R = sys.argv[1:]; T = os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/textures/")
def ed(f, *ab):
    p = os.path.join(K, f); s = open(p, encoding="utf-8").read().replace("\r\n", "\n")
    for a, b in ab:
        if s.count(a) != 1: sys.exit(f"mac_kit: {f} has changed, found {s.count(a)} times: {a[:60]}")
        s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
TX = 'TEX = "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"'
ed("realify_plus.py", (TX, f"TEX = {T!r}")); ed("city_fill.py", (TX, f"TEX = {T!r}"))
VW = '''if os.environ.get("MK_VIEWS"):
    for _v in os.environ["MK_VIEWS"].split(";"):
        _n, _q = _v.split(":"); _x, _y, _z, _h, _p, _l = [float(x) for x in _q.split(",")]; _c = scn.camera
        for _k in list(_c.constraints): _c.constraints.remove(_k)
        _c.animation_data_clear(); _c.data.animation_data_clear(); _c.location = (_x, _y, _z); _c.rotation_euler = (math.pi / 2 - math.radians(_p), 0, -math.radians(_h)); _c.data.lens = _l; _c.data.clip_start = .1
        scn.render.filepath = os.path.splitext(OUT)[0] + "_" + _n + ".png"; bpy.ops.render.render(write_still=True); print("DONE view", _n, flush=True)
elif os.environ.get("RF_MOVE"):'''
ed("realify.py", ("# ---- render ----\n", 'if os.environ.get("RF_BLOCK"): exec(open(os.environ["RF_BLOCK"], encoding="utf-8").read())\n# ---- render ----\n'),
   ('scn.cycles.device = "GPU"; scn.render.engine = "CYCLES"', 'scn.cycles.device = "CPU"; scn.render.engine = "CYCLES"; scn.render.threads_mode = "FIXED"; scn.render.threads = int(os.environ.get("UL_CPU", "4"))'),
   ('if os.environ.get("RF_MOVE"):', VW))
j = json.load(open(os.path.join(K, "lpshots.json"), encoding="utf-8")); j.update(json.load(open(os.path.join(R, "shots_mac.json"), encoding="utf-8"))); json.dump(j, open(os.path.join(K, "lpshots.json"), "w"), indent=1)
print("mac_kit ready:", K, len(j) - 1, "shots")
PY
