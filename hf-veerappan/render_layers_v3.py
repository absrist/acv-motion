"""Veerappan: every overlay again as separate layers, v3 (2026-12-22, user: dates on one layer, map routes on another, places /
name cards with the pointers on another; no "accounts differ" on screen; city glow on every night map).

  python -I render_layers_v3.py --list                 what there is, what is done
  python -I render_layers_v3.py fb1 [ch01 coldopen ch10 maps glow news switch]      render a group (nothing = all, in this order)
  options: --only S13   --root <other output folder>   --workers 4   --pc (low priority, for a small test on the PC)
On the Mac: uv run --with numpy --with pillow --with scipy --with opencv-python-headless python -I render_layers_v3.py <group>  (its python3 has no numpy).
The split pages are in git; to make them again: ACV_SPLIT=1 CH10_PASS=overlay python -I build_<...>.py
Output: 05 Videos/Graphics/<group>/Overlays v3/<shot>_<routes|places|counter|dates>_v3.mov  (ProRes 4444, alpha), the maps'
clean pictures as <map>_plate_v3.mp4. In the edit, bottom to top: plate, routes, places, counter, dates, all Normal.
Every file is checked after its render: frame count, 1920x1080, alpha. A file that exists is never made again or replaced.
"""
import argparse, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); MOTION = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOTION, "_kit")); import acv_grade as G  # noqa: E402
ROOT = "S:/ACViO" if os.name == "nt" else os.path.expanduser("~/ACViO")
GFX = os.path.join(ROOT, "Veerappan - The Man The Forest Hid", "05 Videos", "Graphics")
CLI = os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs")
if not os.path.exists(CLI):          # the Mac has no hyperframes skill: use the npx copy (made by: npx --yes hyperframes@0.10.33 --version)
    import glob
    _c = [p for p in glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules/hyperframes")) if '"version": "0.10.33"' in open(p + "/package.json").read()]
    if _c: CLI = _c[0] + "/bin/hyperframes.mjs"
REM = os.path.join(MOTION, "acv-remotion")
KINDS = ("routes", "places", "counter", "dates")
C10 = dict(S01="descent-to-gajanur", S03="first-night-walk", S04="stf-at-dimbam", S06="camps-drift", S07="gopal-walks-in", S10="nagappa-gets-out",
           S11a="govindaraj-freed", S11b="erode-night", S12="camps-drift-south", S13="release-night", S14="home-by-helicopter")
PAGES = {   # group: (output folder, [(page folder without the _<kind> ending, output name)])
    "fb1": ("Flashback 1 v2", [("fb1-ov/FB1_S01_dam_anim_v2_overlay_v1", "FB1_S01_dam"), ("fb1-ov/FB1_S03_zoom_gopinatham_overlay_v1", "FB1_S03_zoom-gopinatham"),
                               ("fb1-ov/FB1_S05_gopinatham_dusk_overlay_v1", "FB1_S05_gopinatham-dusk"), ("fb1-ov/FB1_S06_sandalwood_hideout_overlay_v1", "FB1_S06_sandalwood-hideout"),
                               ("fb1-ov/FB1_S07_tusks_overlay_v1", "FB1_S07_tusks")]),
    "ch01": ("CH01 final v2", [("ch01-i02-ov/CH01_I02_farm_from_above_overlay_v1", "CH01_I02_farm-from-above"), ("ch01-final/I04-overlay", "CH01_I04_night-drive"),
                               ("ch01-final/I05-overlay", "CH01_I05_city-night"), ("ch01-i08-ov/CH01_I08_talavadi_overlay_v1", "CH01_I08_talavadi")]),
    "coldopen": ("Cold open v1", [("coldopen-ov/INTRO_S01_date_overlay_v1", "INTRO_S01_descent"), ("coldopen-ov/INTRO_S02_farm_overlay_v1", "INTRO_S02_farm"),
                                  ("coldopen-ov/INTRO_S07_day_counter_overlay_v1", "INTRO_S07_day-counter"), ("coldopen-ov/INTRO_S07_road_overlay_v1", "INTRO_S07_road")]),
    "ch10": ("CH10 final v2", [(f"ch10-final/{k}-overlay", f"CH10_{k}_{v}") for k, v in C10.items()] + [("ch10-s08-v2", "CH10_S08_survey")]),
}
MAPS = [("fb1", "Flashback 1 v2/Full graphics", "VEER-FB1-S09-Killings-v3", "FB1_S09_killings-map", ("plate", "places", "dates"), 1200),
        ("maps", "CH01 final v2/I06", "VEER-CH01-I06-Chennai-v2", "CH01_I06_chennai-map", ("plate", "routes", "places", "dates"), 384),
        ("maps", "CH10 final v2/Full graphics", "VEER-CH10-S15-Heli-v3", "CH10_S15_helicopters-map", ("plate", "routes", "places", "dates"), 360)]
NEWS = [("I06-news", "CH01 final v2/I06/CH01_I06_news_v2.mp4", 240), ("I07-news", "CH01 final v2/I07/CH01_I07_riots_news_v2.mp4", 1128)]
# the flashback switch's icon + year (build_switch_counter_v1.py); Flashback 1's two are done on the PC
SWITCH = [(f"SWITCH_FB{n}_{w}_counter_v1", f) for n in range(2, 8) for w, f in (("in", 96), ("back", 90))]
ORDER = ("fb1", "maps", "glow", "ch01", "coldopen", "ch10", "news", "switch")


def jobs(root):
    out = []
    for g, d, comp, name, layers, n in MAPS:
        out += [(g, "remotion", comp + "-" + l, os.path.join(root, d, f"{name}_{l}_v3." + ("mp4" if l == "plate" else "mov")), n) for l in layers]
    for g, (d, pages) in PAGES.items():
        for page, name in pages:
            for k in KINDS:
                src = os.path.join(HERE, page + "_" + k)
                if os.path.isdir(src):
                    dur = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', open(os.path.join(src, "index.html"), encoding="utf-8").read()).group(1))
                    out.append((g, "hf", src, os.path.join(root, d, "Overlays v3", f"{name}_{k}_v3.mov"), int(round(dur * 24))))
    out += [("news", "hf", os.path.join(HERE, "ch01-final", s), os.path.join(root, d), n) for s, d, n in NEWS]
    out += [("switch", "hf", os.path.join(HERE, "switch-ov", s), os.path.join(root, "Flashback switch", "Flashback 2 to 7", s + ".mov"), n) for s, n in SWITCH]
    return sorted(out, key=lambda j: ORDER.index(j[0]))


def check(path, frames, alpha):
    r = subprocess.run([G._ffmpeg(), "-hide_banner", "-i", path, "-map", "0:v", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr
    n = int(re.findall(r"frame=\s*(\d+)", r)[-1]); bad = []
    if abs(n - frames) > 0: bad.append(f"{n} frames, not {frames}")
    if "1920x1080" not in r: bad.append("not 1920x1080")
    if alpha and "yuva444p" not in r: bad.append("no alpha")
    return bad


def missing(page):
    """pictures the page asks for that are not on this machine (jpg files are not in git: the riots page came out nearly black on the Mac, 22 Dec).
    card_bg.jpg is asked for by every kit page and exists nowhere; nothing on screen uses it."""
    h = open(os.path.join(page, "index.html"), encoding="utf-8").read()
    return [f for f in sorted(set(re.findall(r"assets/[\w./-]+\.(?:jpg|png|mp4|mov|woff2?|ttf|otf|js)", h)))
            if not f.endswith("card_bg.jpg") and not os.path.exists(os.path.join(page, f))]


def slim(path):
    """the same ProRes 4444 with alpha, about 2.6 times smaller (22 Dec: the drive fills up). Measured over a plate against the
    renderer's own file: mean difference 0.03 to 0.07 of 255, 99.9 % of the pixels within 3; the alpha within 1."""
    small = path[:-4] + "_s.mov"
    subprocess.run([G._ffmpeg(), "-v", "error", "-y", "-i", path, "-vf", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "8",
                    "-qscale:v", "6", "-vendor", "apl0", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", small], check=True)
    os.replace(small, path)


def run(cmd, cwd, env, pc):
    kw = dict(creationflags=0x4000) if pc and os.name == "nt" else {}          # below normal priority
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=False, **kw)
    if r.returncode: print((r.stdout + r.stderr)[-1500:])
    return r.returncode


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(); ap.add_argument("groups", nargs="*"); ap.add_argument("--only"); ap.add_argument("--root", default=GFX)
    ap.add_argument("--workers", default="4"); ap.add_argument("--list", action="store_true"); ap.add_argument("--pc", action="store_true"); ap.add_argument("--frames")
    a = ap.parse_args(); todo = [j for j in jobs(a.root) if (not a.groups or j[0] in a.groups) and (not a.only or a.only in os.path.basename(j[3]))]
    env = dict(os.environ, HYPERFRAMES_TELEMETRY_DISABLED="1"); node = shutil.which("node"); fails = 0
    if a.list:
        for g, kind, src, out, n in todo: print("done" if os.path.exists(out) else "    ", f"{g:9s} {n / 24:5.1f} s  {os.path.relpath(out, a.root)}")
        print(len(todo), "files,", round(sum(j[4] for j in todo) / 24 / 60, 1), "min of picture"); sys.exit()
    rcli = os.path.join(REM, "node_modules", "@remotion", "cli", "remotion-cli.js"); bundle = os.path.join(REM, "out", "bundle_layers_v3"); made = False
    for g, kind, src, out, n in todo:
        if os.path.exists(out): print("have", os.path.basename(out)); continue
        os.makedirs(os.path.dirname(out), exist_ok=True); t = time.time(); alpha = out.endswith(".mov")
        tmp = os.path.join(os.path.dirname(out), "_part_" + os.path.basename(out))
        if kind == "remotion":
            if not made: made = run([node, rcli, "bundle", "src/index.ts", "--out-dir", bundle, "--log=error"], REM, env, a.pc) == 0
            fmt = ["--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png"] if alpha else ["--codec=h264", "--crf=14", "--image-format=png", "--color-space=bt709"]
            rc = run([node, rcli, "render", bundle, src, tmp, "--concurrency=" + a.workers, "--log=error"] + fmt + ([f"--frames={a.frames}"] if a.frames else []), REM, env, a.pc)
            if a.frames: f0, f1 = map(int, a.frames.split("-")); n = f1 - f0 + 1
        else:
            lost = missing(src)
            if lost: fails += 1; print("BAD", os.path.basename(out), "pictures missing in", src, lost, flush=True); continue
            rc = run([node, CLI, "render", "-o", tmp, "--fps", "24", "--browser-gpu", "--workers", a.workers] + (["--format", "mov"] if alpha else ["--crf", "14"]), src, env, a.pc)       # a MOV takes no --crf
        if alpha and not rc and os.path.exists(tmp): slim(tmp)
        bad = ["render failed"] if rc or not os.path.exists(tmp) else check(tmp, n, alpha)
        if bad: fails += 1; print("BAD", os.path.basename(out), "; ".join(bad), flush=True); continue
        os.rename(tmp, out); print(f"ok   {os.path.basename(out)}  {n} frames  {os.path.getsize(out) / 1e6:.0f} MB  {time.time() - t:.0f} s", flush=True)
    if (not a.groups or "glow" in a.groups) and not a.frames:
        subprocess.run([sys.executable, "-I", os.path.join(MOTION, "blender", "veerappan", "kidnap", "glow_ch10_v3.py")] + ([a.only] if a.only else []))
    print("finished,", fails, "bad")
