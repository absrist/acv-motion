"""Build the HyperFrames finishing comp for the Veerappan CH01 Blender shots (Look V1 kit).

  python -I build_ch01_blender.py
Reads the Blender track files (motion/blender/veerappan/tracks/*_track.json) and the look kit CSS from
looktest/index.html, writes ch01-blender/index.html. Videos expected in ch01-blender/assets/media/<shot>_<ver>.mp4 (ver per scene, default v1; S02 and S05 are v2 since 2026-12-18).
Labels follow the tracked 3D points frame by frame; they fade out near the frame edge.
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = os.path.join(HERE, "looktest")
CARDS = "--cards" in sys.argv          # cards-only overlay (no footage, no grade/grain), transparent, for Premiere
OLDSNAP = "--oldsnap" in sys.argv      # without the GPU-layer change (will-change / force3D), only for comparing
PROJ = os.path.join(HERE, "ch01-blender-cards" if CARDS else "ch01-blender")
if OLDSNAP: PROJ += "-oldsnap"
TRK = os.path.join(os.path.dirname(HERE), "blender", "veerappan", "tracks")  # same folder on the PC and the Mac
FPS = 24

os.makedirs(os.path.join(PROJ, "assets", "media"), exist_ok=True)
for f in ("grain.png", "dust.png"):
    shutil.copy2(os.path.join(LOOK, "assets", f), os.path.join(PROJ, "assets", f))
if not os.path.exists(os.path.join(PROJ, "assets", "fonts")):
    shutil.copytree(os.path.join(LOOK, "assets", "fonts"), os.path.join(PROJ, "assets", "fonts"))
for f in ("hyperframes.json", "package.json"):
    shutil.copy2(os.path.join(LOOK, f), os.path.join(PROJ, f))

src = open(os.path.join(LOOK, "index.html"), encoding="utf-8").read()
css = src[src.index("<style>") + 7:src.index("</style>")]
svgdefs = src[src.index('<svg width="0"'):src.index("</svg>") + 6]

# ---------------- scenes ----------------
# pin kinds: "mk" = red neon marker + lead down to a tag; "state" = tag centred on the point;
# "ptr" = white dot + pointer line up-right to a tag. win = (first, last) frame the label may show.
SCENES = [
    dict(shot="CH01_S02_forest_push", ver="v2", date=True, pins=[
        dict(a="TAMIL NADU", kind="state", text="TAMIL NADU", win=(14, 288), dy=-120),
        dict(a="KARNATAKA", kind="state", text="KARNATAKA", win=(10, 288)),
        dict(a="Hogenakkal", kind="mk", small=True, text="Hogenakkal", win=(20, 288)),
        dict(a="Kaveri_c", kind="ptr", text="Kaveri river", win=(30, 288)),
        dict(a="Gopinatham", kind="mk", text="Gopinatham", win=(24, 288)),
    ]),
    dict(shot="CH01_S03_zoom_gopinatham", date=True, pins=[
        dict(a="KARNATAKA", kind="state", text="KARNATAKA", win=(1, 24)),
        dict(a="TAMIL NADU", kind="state", text="TAMIL NADU", win=(1, 24), dy=-120),
        dict(a="Gopinatham", kind="mk", text="Gopinatham, Karnataka", win=(86, 120)),
        dict(a="Kaveri_a", kind="ptr", text="Kaveri river", win=(94, 120)),
    ]),
    dict(shot="CH01_S04_gorge_golden", date=False, pins=[
        dict(a="Kaveri_b", kind="ptr", text="Kaveri river", sub="the state border", win=(20, 150)),
        dict(a="Kaveri_d", kind="ptr", text="towards Hogenakkal", win=(170, 288)),
    ]),
    dict(shot="CH01_S05_gopinatham_night", ver="v2", date=False, pins=[
        dict(a="Gopinatham", kind="mk", text="Gopinatham, Karnataka", win=(30, 240)),
    ]),
]

EDGE = 70
html_scenes, js, videos = [], [], []
t0 = 0.0
for si, sc in enumerate(SCENES):
    tr = json.load(open(os.path.join(TRK, sc["shot"] + "_track.json")))
    n = tr["frames"]; dur = n / FPS
    sid = f"s{si}"
    if not CARDS: videos.append(f'<video class="bg clip" id="{sid}v" src="assets/media/{sc["shot"]}_{sc.get("ver", "v1")}.mp4" muted playsinline '
                  f'data-start="{t0:.4f}" data-duration="{dur:.4f}" data-track-index="0"></video>')
    els = [] if CARDS else ['<div class="grade"></div><div class="vig"></div>']
    for pi, p in enumerate(sc["pins"]):
        pid = f"{sid}p{pi}"
        sub = f'<div class="row sub"><div class="edge"></div><span class="t">{p["sub"]}</span></div>' if p.get("sub") else ""
        if p["kind"] == "mk":
            small = " small" if p.get("small") else ""
            L = 64 if p.get("small") else 76
            els.append(f'<div class="pin" id="{pid}"><div class="mk{small}" style="left:0;top:0"></div>'
                       f'<div class="lead" style="left:-1px;top:{34 if not small else 10}px;height:{L}px"></div>'
                       f'<div class="tag{" small" if small else ""} ctr" style="top:{(34 if not small else 10) + L}px">'
                       f'<div class="row"><div class="edge"></div><span class="t">{p["text"]}</span></div>{sub}</div></div>')
        elif p["kind"] == "state":
            els.append(f'<div class="pin" id="{pid}"><div class="tag ctr mid" style="top:{p.get("dy", 0)}px">'
                       f'<div class="row"><div class="edge"></div><span class="t">{p["text"]}</span></div></div></div>')
        else:
            xs_ = [tr["pos"][str(f)][p["a"]][0] for f in range(p["win"][0], min(p["win"][1], n) + 1)]
            flip = sum(xs_) / max(len(xs_), 1) > 1300   # point left when the river point sits on the right
            if flip:
                els.append(f'<div class="pin" id="{pid}"><svg class="pp" style="left:-194px" width="200" height="120" viewBox="-194 -100 200 120">'
                           f'<polyline points="0,0 -100,-66 -150,-66"/><circle cx="0" cy="0" r="6"/></svg>'
                           f'<div class="tag small" style="right:150px;top:-92px"><div class="row"><div class="edge"></div>'
                           f'<span class="t">{p["text"]}</span></div>{sub}</div></div>')
            else:
                els.append(f'<div class="pin" id="{pid}"><svg class="pp" width="200" height="120" viewBox="-6 -100 200 120">'
                           f'<polyline points="0,0 100,-66 150,-66"/><circle cx="0" cy="0" r="6"/></svg>'
                           f'<div class="tag small" style="left:150px;top:-92px"><div class="row"><div class="edge"></div>'
                           f'<span class="t">{p["text"]}</span></div>{sub}</div></div>')
        # per-frame position + visibility window (inside the frame, away from the edges)
        pos = tr["pos"]
        ok = []
        for f in range(1, n + 1):
            x, y, v = pos[str(f)][p["a"]]
            ok.append(bool(v) and EDGE < x < 1920 - EDGE and EDGE < y < 1080 - EDGE and p["win"][0] <= f <= p["win"][1])
        js.append(f'tl.set("#{pid}", {{autoAlpha: 0}}, 0);')
        for f in range(1, n + 1):
            x, y, _ = pos[str(f)][p["a"]]
            # v2 fix (2026-12-18): each position is set half a frame BEFORE its frame. The first version set it at the frame time
            # rounded to 4 decimals, so on some frames it landed just after the capture and the card showed the previous
            # frame's spot: an irregular stutter, worse the faster the card moved (up to 4 px in S04).
            ts = t0 if f == 1 else t0 + (f - 1.5) / FPS
            js.append(f'tl.set("#{pid}", {{x: {x}, y: {y}{"" if OLDSNAP else ", force3D: true"}}}, {ts:.6f});')
        # fade in/out on each visible run
        f = 0
        while f < n:
            if ok[f]:
                g = f
                while g + 1 < n and ok[g + 1]:
                    g += 1
                if g - f > 12:
                    js.append(f'tl.to("#{pid}", {{autoAlpha: 1, duration: 0.45, ease: "power2.out"}}, {t0 + f / FPS:.4f});')
                    if g < n - 1:
                        js.append(f'tl.to("#{pid}", {{autoAlpha: 0, duration: 0.3, ease: "power1.in"}}, {t0 + max(f, g - 7) / FPS:.4f});')
                f = g + 1
            else:
                f += 1
    if sc["date"]:
        els.append('<div class="dateback"></div><div class="neon">18 January 1952</div>'
                   '<div class="tag small days"><div class="row"><div class="edge"></div><span class="t">19,267 days left</span></div></div>')
    if not CARDS: els.append(f'<div class="dust" id="{sid}d"></div><div class="grain" id="{sid}g"></div>')
    html_scenes.append(f'<div id="{sid}" class="scene clip" data-start="{t0:.4f}" data-duration="{dur:.4f}" data-track-index="1">\n  '
                       + "\n  ".join(els) + "\n</div>")
    # film dust and grain move every 2 frames (seeded, so every render is the same)
    if not CARDS: js.append(f'for (let f = 0; f < {n}; f += 2) {{ const r = rnd(); tl.set("#{sid}d", {{backgroundPosition: Math.floor(r*900)+"px "+Math.floor(rnd()*700)+"px", opacity: .32 + rnd()*.16}}, {t0:.4f} + f/{FPS}); '
              f'tl.set("#{sid}g", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, {t0:.4f} + f/{FPS}); }}')
    t0 += dur

TOTAL = t0
extra_css = """
.pin { position: absolute; left: 0; top: 0; width: 0; height: 0; }
.tag.ctr { transform: translateX(-50%); }
.tag.ctr.mid { transform: translate(-50%, -50%); }
.tag.ctr .row { margin-left: auto; margin-right: auto; }
.pp { position: absolute; left: -6px; top: -100px; overflow: visible; }
.pp polyline { stroke: #f2efe8; stroke-width: 2.5; fill: none; filter: drop-shadow(0 0 3px rgba(0,0,0,.9)); }
.pp circle { fill: #f2efe8; stroke: #000; stroke-width: 1.5; }
video.bg { position: absolute; inset: 0; width: 1920px; height: 1080px; object-fit: cover; }
.dust, .grain { background-repeat: repeat; }
"""
if not OLDSNAP:  # v2 fix (2026-12-18): cards moved in whole-pixel steps (shook against the smooth map); a GPU layer moves them in sub-pixel steps
    extra_css += ".pin { will-change: transform; }\n"
if CARDS:
    extra_css += "html, body, #root { background: transparent !important; }\n"  # the look kit paints #root black too
html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<!-- Veerappan film, CH01 Blender shots with the Look V1 kit (built by build_ch01_blender.py, 2026-12-18).
     Labels follow the 3D points tracked in Blender (tracks/*_track.json). -->
<style>{css}{extra_css}</style>
</head>
<body>
{svgdefs}
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{TOTAL:.4f}" data-layout-allow-overlap>
{chr(10).join(videos)}
{chr(10).join(html_scenes)}
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script>
  window.__timelines = window.__timelines || {{}};
  let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647;
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + j for j in js)}
  tl.set({{}}, {{}}, {TOTAL:.4f});
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open(os.path.join(PROJ, "index.html"), "w", encoding="utf-8").write(html)
print("wrote", os.path.join(PROJ, "index.html"), "duration", round(TOTAL, 2), "s")
