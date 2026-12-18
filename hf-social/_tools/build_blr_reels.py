"""Builds the three Bengaluru Instagram reels as HyperFrames projects (1080x1920, 24 fps).

One layout system for every scene, all centred on the reels safe area (x 504):
  kicker line   y 312 (IBM Plex Mono, small caps, dim cream)
  picture panel x 120-888, y 368-1048 (footage window or paper card, 768 x 680)
  captions      y 1096-1246
No logo anywhere (user, 2026-12-16). No push or zoom inside footage (Frame Rules 5).

Run:  python -I build_blr_reels.py [reel-folder-name ...]   (all three if none given)
Writes hf-social/<reel>/ : index.html, compositions/*.html, assets (fonts, grain, media, mix.wav).
"""
import html, json, math, pathlib, random, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SOCIAL = HERE.parent
FILM = pathlib.Path(r"S:\ACViO\Bengaluru - The City Running Out Of Room")
V = FILM / "05 Videos"
VO_DIR = FILM / "11 Publish" / "Instagram" / "vo_lines"
MUSIC = FILM / "06 Music" / "Temp ACE-Step"
REMOTION_OUT = SOCIAL.parent / "acv-remotion" / "out" / "reels"
BUILTMAP = SOCIAL.parent.parent / "motion" / "hf-shots" / "ch03-s03-builtmap"
ED = SOCIAL / "eleven-days-reel1"
FFMPEG = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
_WJ = pathlib.Path(r"C:\Users\ACV\AppData\Local\Temp\claude\s\171988934443\scratchpad\words.json")
WORDS = json.loads(_WJ.read_text(encoding="utf-8")) if _WJ.exists() else {}   # old BLR reels only; newer reels load their own words_json
VO_OFFSET = 0.3
EXTRA_KINDS = {}  # other reel scripts add scene kinds here

# panel geometry
PX, PY, PW, PH = 120, 368, 768, 680
CX = PX + PW / 2  # 504

MEDIA = {  # short name -> (source file, width, height)
    "majestic_blender": (V / "Graphics/Tests/CH01_majestic_blender_test_v2.mp4", 1920, 1080),
    "lake_birds": (V / "AI Visuals/CH00_S02c_lake_birds_v1.mp4", 1920, 1080),
    "fort_tank": (V / "AI Visuals/CH01_S03_1537_fort_tank_dawn_v1.mp4", 1920, 1088),
    "majestic_3d": (REMOTION_OUT / "CH01-LakeToStation3D-Day-Bare.mp4", 1920, 1080),
    "sampangi_3d": (REMOTION_OUT / "CH01-Sampangi-Kanteerava-Day-Bare.mp4", 1920, 1080),
    "drone_city": (V / "AI Visuals/CH00_S01_drone_city_dawn_wide_v1.mp4", 1920, 1088),
    "flood_aerial": (V / "Archival Footage/CH07_S04_news_flood_aerial_sep2022_republic_v1.mp4", 1920, 1080),
    "cranes": (V / "AI Visuals/CH03_S07a_cranes_overcast_v1.mp4", 1920, 1080),
    "valley": (V / "AI Visuals/CH01_S03d_1537_valley_of_tanks_v1.mp4", 1920, 1080),
    "tower_dusk": (V / "AI Visuals/CH00_S05_tower_dusk_cranes_v3.mp4", 1920, 1088),
    "river_map": (V / "Graphics/CH01_S02_no_river_map_v1.mp4", 1920, 1080),
    "rooftops_rain": (V / "AI Visuals/CH08_S01_monsoon_rain_rooftops_v1.mp4", 1920, 1088),
    "water_road": (V / "Archival Footage/CH07_S04_news_flood_water_over_road_sep2022_ndtv_v1.mp4", 1920, 1080),
    "pots_tap": (V / "Archival Footage/CH07_S06_news_pots_at_tap_2024_indiacom_v1.mp4", 1920, 1080),
}

# ---------------------------------------------------------------- reels
# footage clip: (media, start_in_scene, duration, media_start, rate, cx, cy, scale or None=cover)
# kickers: [(time_in_scene, text)]
REELS = {
    "blr-reel1-eight-to-87": dict(
        vo="Reel1_eight_to_87_VO_v1", music="BLR_temp_coldopen_mystery_v1.mp3", dur=40.2,
        scenes=[
            dict(id="s01", kind="map", start=0, dur=14.9),
            dict(id="s02", kind="footage", start=14.9, dur=7.5,
                 kick=[(0, "BENGALURU"), (3.0, "FARMLAND"), (4.9, "WATER")],
                 clips=[("cranes", 0, 3.0, 0, 1, 840, 540, None), ("valley", 3.0, 1.9, 0.5, 1, 900, 540, None),
                        ("lake_birds", 4.9, 2.6, 1.5, 1, 960, 540, None)]),
            dict(id="s03", kind="dots", start=22.4, dur=8.8),
            dict(id="s04", kind="footage", start=31.2, dur=5.0, kick=[(0, "BENGALURU")],
                 clips=[("tower_dusk", 0, 5.0, 1.5, 1, 900, 544, None)]),
            dict(id="s05", kind="end", start=36.2, dur=4.0),
        ],
        fixes={3: "8%", 4: None, 12: "87%.", 13: None, 15: "nine-tenths", 16: None, 23: "tar,", 24: "in", 27: "fifty",
               54: "Thirty-odd", 55: None, 62: "A", 64: None, 66: "growing.", 67: "How"},
        groups=[0, 2, 7, 10, 12, 14, 20, 24, 29, 36, 41, 46, 48, 54, 58, 62, 67],
    ),
    "blr-reel2-standing-in-a-lake": dict(
        vo="Reel2_standing_in_a_lake_VO_v2", music="BLR_temp_warm_garden_v1.mp3", dur=39.2,
        scenes=[
            dict(id="s01", kind="footage", start=0, dur=6.6,
                 kick=[(0, "MAJESTIC \u00b7 BENGALURU"), (3.35, "THE SAME GROUND")],
                 clips=[("majestic_blender", 0, 3.35, 0, 1, 980, 540, None), ("lake_birds", 3.35, 3.25, 0.5, 1, 1000, 540, None)]),
            dict(id="s02", kind="footage", start=6.6, dur=16.0,
                 kick=[(0, "KEMPEGOWDA'S TANKS"), (4.4, "DHARMAMBUDHI TANK"), (12.9, "1969 \u00b7 KEMPEGOWDA BUS STATION")],
                 clips=[("fort_tank", 0, 4.4, 0, 1, 960, 544, None), ("majestic_3d", 4.4, 11.6, 0, 1, 1040, 540, None)]),
            dict(id="s03", kind="footage", start=22.6, dur=7.5,
                 kick=[(0, "SAMPANGI TANK"), (3.0, "KANTEERAVA STADIUM"), (4.4, "BENGALURU")],
                 clips=[("sampangi_3d", 0, 4.4, 4.6, 1.5, 880, 540, None), ("drone_city", 4.4, 3.1, 0, 1, 900, 544, None)]),
            dict(id="s04", kind="footage", start=30.1, dur=5.1, kick=[(0, "BENGALURU \u00b7 SEPTEMBER 2022")],
                 clips=[("flood_aerial", 0, 5.1, 6.0, 1, 960, 540, None)]),
            dict(id="s05", kind="end", start=35.2, dur=4.0),
        ],
        fixes={28: "dharma", 58: "under", 59: None},
        groups=[0, 4, 7, 13, 15, 18, 22, 26, 30, 33, 35, 38, 42, 45, 51, 55, 61, 67, 73],
    ),
    "blr-reel3-no-river": dict(
        vo="Reel3_no_river_VO_v2", music="BLR_temp_cool_thirst_v1.mp3", dur=44.7,
        scenes=[
            dict(id="s01", kind="rivers", start=0, dur=6.6),
            dict(id="s02", kind="footage", start=6.6, dur=10.1,
                 kick=[(0, "BENGALURU \u00b7 ABOUT 900 M UP"), (4.8, "THE NEAREST BIG RIVER")],
                 clips=[("drone_city", 0, 4.8, 0.5, 1, 900, 544, None), ("river_map", 4.8, 5.3, 20.5, 1, 990, 620, 0.706)]),
            dict(id="s03", kind="footage", start=16.7, dur=4.3, kick=[(0, "WHEN IT RAINS")],
                 clips=[("valley", 0, 4.3, 3.0, 1, 900, 540, None)]),
            dict(id="s04", kind="grid", start=21.0, dur=4.2),
            dict(id="s05", kind="footage", start=25.2, dur=5.4, kick=[(0, "ON CONCRETE")],
                 clips=[("rooftops_rain", 0, 2.7, 1.0, 1, 760, 544, None), ("water_road", 2.7, 2.7, 0, 1, 960, 540, None)]),
            dict(id="s06", kind="wells", start=30.6, dur=6.0),
            dict(id="s07", kind="footage", start=36.6, dur=4.1, kick=[(0, "BENGALURU \u00b7 MARCH 2024")],
                 clips=[("pots_tap", 0, 4.1, 0, 0.78, 1040, 540, None)]),
            dict(id="s08", kind="end", start=40.7, dur=4.0),
        ],
        fixes={20: "metres", 31: "kilometres", 41: "in,", 49: "nine-tenths", 50: None, 66: "drains,"},
        groups=[0, 4, 8, 11, 18, 22, 26, 28, 33, 39, 42, 47, 51, 54, 58, 60, 67, 70, 73, 77, 82, 89],
    ),
}

# ---------------------------------------------------------------- shared bits
INK, DIM, RED, PAPER, PINK = "#f3ede2", "rgba(243,237,226,0.62)", "#c44032", "#EFE6D6", "#1E1B18"
FONTS = """@font-face { font-family: "IBM Plex Sans"; src: url("assets/fonts/IBMPlexSans-latin-var.woff2") format("woff2"); font-weight: 100 700; }
    @font-face { font-family: "Fraunces"; src: url("assets/fonts/Fraunces-latin-var.woff2") format("woff2"); font-weight: 100 900; }"""

BASE_CSS = f"""
    #root {{ position: absolute; inset: 0; }}
    .kick {{ position: absolute; left: {PX}px; top: 312px; width: {PW}px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 28px; line-height: 34px; letter-spacing: 0.2em; text-indent: 0.2em; color: {DIM}; white-space: nowrap; }}
    .panel {{ position: absolute; left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; overflow: hidden; background: #050505; }}
    .paper {{ position: absolute; left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; overflow: hidden; background: radial-gradient(ellipse 85% 80% at 50% 45%, #F3EBDD 0%, {PAPER} 60%, #E2D6C2 100%); }}
    .frame {{ position: absolute; left: {PX - 14}px; top: {PY - 14}px; width: {PW + 28}px; height: {PH + 28}px; overflow: visible; }}
"""


def frame_svg(sid):
    w, h = PW + 28, PH + 28
    return (f'<svg id="{sid}-frame" class="frame" viewBox="0 0 {w} {h}">'
            f'<rect id="{sid}-rect" x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" fill="none" stroke="{INK}" stroke-opacity="0.4" stroke-width="1.5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="0" />'
            f'<g id="{sid}-corners" stroke="{INK}" stroke-width="3" fill="none"><path d="M0 22 V0 H22" /><path d="M{w - 22} 0 H{w} V22" />'
            f'<path d="M{w} {h - 22} V{h} H{w - 22}" /><path d="M22 {h} H0 V{h - 22}" /></g></svg>')


def kick_markup(sid, kicks):
    return "\n".join(f'    <div id="{sid}-k{i}" class="kick" style="opacity:0">{html.escape(t)}</div>' for i, (_, t) in enumerate(kicks))


def kick_js(sid, kicks, dur):
    out = []
    for i, (t, _) in enumerate(kicks):
        el = f"#{sid}-k{i}"
        if t == 0:
            out.append(f'tl.fromTo("{el}", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 0.15);')
        else:
            out.append(f'tl.to("#{sid}-k{i - 1}", {{ opacity: 0, duration: 0.2, ease: "power1.in" }}, {t - 0.2:.2f});')
            out.append(f'tl.fromTo("{el}", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out", immediateRender: false }}, {t + 0.02:.2f});')
    return "\n    ".join(out)


def scene_file(sid, css, body, js, dur):
    return f"""<template>
  <style>
    {FONTS}
{BASE_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    tl.to({{}}, {{ duration: 0.01 }}, {dur - 0.02:.2f});
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def cover(name, cx, cy, scale):
    _, w, h = MEDIA[name]
    s = scale or max(PW / w, PH / h)
    vw, vh = w * s, h * s
    left = PW / 2 - cx * s
    top = PH / 2 - cy * s
    left = min(0, max(PW - vw, left))
    top = min(0, max(PH - vh, top))
    return f"left:{left:.1f}px; top:{top:.1f}px; width:{vw:.1f}px; height:{vh:.1f}px"


def footage_scene(sc, used):
    sid = sc["id"]
    vids = []
    for i, (m, st, du, ms, rate, cx, cy, scale) in enumerate(sc["clips"]):
        used.add(m)
        extra = f' data-media-start="{ms}"' if ms else ""
        extra += f' data-playback-rate="{rate}"' if rate != 1 else ""
        vids.append(f'      <video id="{sid}-v{i}" class="clip" src="assets/media/{m}.mp4" data-start="{st}" data-duration="{du}"{extra} '
                    f'data-track-index="0" muted playsinline style="position:absolute; {cover(m, cx, cy, scale)}"></video>')
    body = f"""{kick_markup(sid, sc['kick'])}
    <div id="{sid}-pic" class="panel">
{chr(10).join(vids)}
    </div>
    {frame_svg(sid)}"""
    js = f"""tl.fromTo("#{sid}-rect", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.9, ease: "power2.inOut" }}, 0);
    tl.fromTo("#{sid}-corners", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power1.out" }}, 0.3);
    tl.fromTo("#{sid}-pic", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45, ease: "power1.out" }}, 0.05);
    {kick_js(sid, sc['kick'], sc['dur'])}
    // no push inside a footage box (Frame Rules 5)"""
    return scene_file(sid, "", body, js, sc["dur"])


def steps_js(el, values, t0, t1, fmt="int", ease_pow=2):
    """Number counter as discrete sets (deterministic on seek). values: (a, b)."""
    a, b = values
    n = int(abs(b - a))
    out = []
    step = 100 if n > 2000 else 1
    k = max(1, n // step)
    for j in range(1, k + 1):
        u = j / k
        # ease-out: time for value fraction u
        t = t0 + (1 - (1 - u) ** (1 / ease_pow)) * (t1 - t0)
        v = a + (b - a) * u
        txt = f"{round(v):,}" if fmt == "comma" else f"{round(v)}"
        out.append(f'tl.set("{el}", {{ textContent: "{txt}" }}, {t:.3f});')
    return "\n    ".join(out)


def dots_scene(sc):
    """Reel 1: 207 water bodies in 1973, 93 thirty-odd years later (23 x 9 dots)."""
    sid = sc["id"]
    cols, rows, sp, r = 23, 9, 30, 9
    gw = (cols - 1) * sp
    x0 = PW / 2 - gw / 2
    y0 = 340
    rnd = random.Random(207)
    gone = set(rnd.sample(range(207), 114))
    circles = []
    for i in range(207):
        x, y = x0 + (i % cols) * sp, y0 + (i // cols) * sp
        circles.append(f'<circle id="{sid}-d{i}" class="{"gone" if i in gone else "kept"}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#3F6E8C" stroke="#3F6E8C" stroke-width="2" />')
    css = f"""    .num {{ position: absolute; left: 0; width: {PW}px; text-align: center; font-family: "Fraunces", serif; font-weight: 700; font-size: 168px; line-height: 1; color: {PINK}; font-variant-numeric: lining-nums tabular-nums; }}
    .sub {{ position: absolute; left: 0; width: {PW}px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 34px; color: {PINK}; }}
    .leg {{ position: absolute; left: 0; top: 612px; width: {PW}px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.08em; color: #6B6257; }}
    .sw {{ display: inline-block; width: 20px; height: 20px; border-radius: 10px; vertical-align: -1px; margin: 0 10px 0 0; }}"""
    body = f"""{kick_markup(sid, [(0, 'WATER BODIES')])}
    <div id="{sid}-card" class="paper">
      <div id="{sid}-num" class="num" style="top: 58px">207</div>
      <div id="{sid}-s0" class="sub" style="top: 236px">counted in 1973</div>
      <div id="{sid}-s1" class="sub" style="top: 236px; opacity: 0">thirty-odd years later</div>
      <svg width="{PW}" height="{PH}" style="position:absolute; left:0; top:0">{''.join(circles)}</svg>
      <div class="leg"><span class="sw" style="background:#3F6E8C"></span>WATER BODY <span style="display:inline-block; width:40px"></span><span class="sw" style="border:2px solid #B4AA9C; box-sizing:border-box"></span>GONE</div>
    </div>"""
    t_gone0, t_gone1 = 27.0 - sc["start"], 29.4 - sc["start"]
    order = sorted(gone, key=lambda i: rnd.random())
    fades = "\n    ".join(
        f'tl.to("#{sid}-d{i}", {{ attr: {{ fill: "rgba(0,0,0,0)" }}, stroke: "#B4AA9C", duration: 0.35, ease: "power1.out" }}, {t_gone0 + (t_gone1 - t_gone0 - 0.35) * k / len(order):.3f});'
        for k, i in enumerate(order))
    js = f"""tl.fromTo("#{sid}-card", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45, ease: "power1.out" }}, 0.05);
    {kick_js(sid, [(0, 'WATER BODIES')], sc['dur'])}
    tl.fromTo("#{sid}-card circle", {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.4, ease: "back.out(2)", stagger: {{ each: 0.008, from: "random" }} }}, 0.4);
    tl.fromTo(["#{sid}-num", "#{sid}-s0"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out", stagger: 0.12 }}, 0.25);
    tl.to("#{sid}-s0", {{ opacity: 0, duration: 0.25 }}, {t_gone0 - 0.3:.2f});
    tl.fromTo("#{sid}-s1", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, immediateRender: false }}, {t_gone0:.2f});
    {fades}
    {steps_js(f'#{sid}-num', (207, 93), t_gone0, t_gone1)}"""
    return scene_file(sid, css, body, js, sc["dur"])


def grid_scene(sc):
    """Reel 3: nearly nine-tenths of the city built over (10 x 10, 87 cells)."""
    sid = sc["id"]
    n, cs, gap = 10, 40, 8
    gw = n * cs + (n - 1) * gap
    x0, y0 = (PW - gw) / 2, 34
    rnd = random.Random(87)
    cells = [(c, r) for r in range(n) for c in range(n)]
    order = sorted(cells, key=lambda p: math.hypot(p[0] - 4.5, p[1] - 4.8) + rnd.random() * 1.6)
    built = order[:87]
    rects = []
    for (c, r) in cells:
        k = built.index((c, r)) if (c, r) in built else -1
        rects.append(f'<rect id="{sid}-c{c}-{r}" data-k="{k}" x="{x0 + c * (cs + gap):.1f}" y="{y0 + r * (cs + gap):.1f}" width="{cs}" height="{cs}" fill="#B9C9A0" stroke="rgba(30,27,24,0.18)" stroke-width="1" />')
    css = f"""    .row {{ position: absolute; left: 0; top: {y0 + gw + 30}px; width: {PW}px; height: 100px; display: flex; justify-content: center; align-items: center; gap: 22px; color: {PINK}; }}
    .big {{ font-family: "Fraunces", serif; font-weight: 700; font-size: 96px; line-height: 1; font-variant-numeric: lining-nums tabular-nums; width: 196px; text-align: right; }}
    .lab {{ font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 32px; line-height: 1.25; }}"""
    t0, t1 = 21.4 - sc["start"], 24.0 - sc["start"]
    body = f"""{kick_markup(sid, [(0, 'BENGALURU \u00b7 2022')])}
    <div id="{sid}-card" class="paper">
      <svg width="{PW}" height="{PH}" style="position:absolute; left:0; top:0">{''.join(rects)}</svg>
      <div class="row"><div id="{sid}-num" class="big">0%</div><div class="lab">of the city<br>built over</div></div>
    </div>"""
    fills = "\n    ".join(
        f'tl.to("#{sid}-c{c}-{r}", {{ attr: {{ fill: "#8C857B" }}, duration: 0.25, ease: "power1.out" }}, {t0 + (t1 - t0 - 0.25) * k / 87:.3f});'
        for k, (c, r) in enumerate(built))
    counter = "\n    ".join(f'tl.set("#{sid}-num", {{ textContent: "{k + 1}%" }}, {t0 + (t1 - t0 - 0.25) * k / 87 + 0.12:.3f});' for k in range(87))
    js = f"""tl.fromTo("#{sid}-card", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45, ease: "power1.out" }}, 0.05);
    {kick_js(sid, [(0, 'BENGALURU · 2022')], sc['dur'])}
    {fills}
    {counter}"""
    return scene_file(sid, css, body, js, sc["dur"])


def wells_scene(sc):
    """Reel 3: March 2024, 6,900 of 13,900 bore wells counted had run dry (one dot = 100)."""
    sid = sc["id"]
    cols, sp, r = 20, 32, 10
    gw = (cols - 1) * sp
    x0, y0 = PW / 2 - gw / 2, 346
    rnd = random.Random(69)
    dry = set(rnd.sample(range(139), 69))
    circles = []
    for i in range(139):
        x, y = x0 + (i % cols) * sp, y0 + (i // cols) * sp
        circles.append(f'<circle id="{sid}-d{i}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#3F6E8C" stroke="#3F6E8C" stroke-width="2" />')
    css = f"""    .num {{ position: absolute; left: 0; top: 56px; width: {PW}px; text-align: center; font-family: "Fraunces", serif; font-weight: 700; font-size: 150px; line-height: 1; color: {PINK}; font-variant-numeric: lining-nums tabular-nums; }}
    .sub {{ position: absolute; left: 0; top: 224px; width: {PW}px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 32px; line-height: 1.3; color: {PINK}; }}
    .leg {{ position: absolute; left: 0; top: 594px; width: {PW}px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.08em; color: #6B6257; }}
    .sw {{ display: inline-block; width: 20px; height: 20px; border-radius: 10px; vertical-align: -1px; margin: 0 10px 0 0; box-sizing: border-box; }}"""
    t0, t1 = 33.0 - sc["start"], 35.4 - sc["start"]
    body = f"""{kick_markup(sid, [(0, 'BENGALURU \u00b7 MARCH 2024')])}
    <div id="{sid}-card" class="paper">
      <div id="{sid}-num" class="num">0</div>
      <div id="{sid}-sub" class="sub">of 13,900 bore wells counted<br>had run dry</div>
      <svg width="{PW}" height="{PH}" style="position:absolute; left:0; top:0">{''.join(circles)}</svg>
      <div class="leg"><span class="sw" style="background:#3F6E8C"></span>100 BORE WELLS <span style="display:inline-block; width:40px"></span><span class="sw" style="border:2px solid {RED}"></span>RUN DRY</div>
    </div>"""
    order = sorted(dry, key=lambda i: rnd.random())
    fades = "\n    ".join(
        f'tl.to("#{sid}-d{i}", {{ attr: {{ fill: "rgba(0,0,0,0)" }}, stroke: "{RED}", duration: 0.3, ease: "power1.out" }}, {t0 + (t1 - t0 - 0.3) * k / len(order):.3f});'
        for k, i in enumerate(order))
    js = f"""tl.fromTo("#{sid}-card", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45, ease: "power1.out" }}, 0.05);
    {kick_js(sid, [(0, 'BENGALURU · MARCH 2024')], sc['dur'])}
    tl.fromTo("#{sid}-card circle", {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.4, ease: "back.out(2)", stagger: {{ each: 0.008, from: "random" }} }}, 0.35);
    tl.fromTo(["#{sid}-num", "#{sid}-sub"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out", stagger: 0.1 }}, {t0 - 0.5:.2f});
    {fades}
    {steps_js(f'#{sid}-num', (0, 6900), t0, t1, fmt="comma")}"""
    return scene_file(sid, css, body, js, sc["dur"])


def rivers_scene(sc):
    """Reel 3 opening: Delhi - Yamuna, Kolkata - Hooghly, Bengaluru - no river."""
    sid = sc["id"]
    rows = [("DELHI", "YAMUNA", 0.3, 1.0), ("KOLKATA", "HOOGHLY", 2.2, 2.92), ("BENGALURU", "NO RIVER", 4.08, 4.82)]
    wave_w = 520
    xs = [i * wave_w / 64 for i in range(65)]
    def wave(amp, ph):
        pts = [f"{x:.1f},{18 + amp * math.sin(x / wave_w * math.pi * 4 + ph):.1f}" for x in xs]
        return "M" + " L".join(pts)
    body = [kick_markup(sid, [(0, "CITIES AND THEIR RIVERS")])]
    css = f"""    .city {{ position: absolute; left: {PX}px; width: {PW}px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 600; font-size: 64px; line-height: 1; letter-spacing: 0.12em; text-indent: 0.12em; color: {INK}; }}
    .rname {{ position: absolute; left: {PX}px; width: {PW}px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 26px; letter-spacing: 0.24em; text-indent: 0.24em; }}
    .wave {{ position: absolute; left: {CX - wave_w / 2}px; width: {wave_w}px; height: 36px; overflow: visible; }}"""
    js = [kick_js(sid, [(0, "CITIES AND THEIR RIVERS")], sc["dur"])]
    for i, (city, river, tc, tr) in enumerate(rows):
        yc = 420 + i * 220
        blue = i < 2
        col = "#6FA3C8" if blue else RED
        if blue:
            path = f'<path id="{sid}-w{i}" d="{wave(9, i * 1.3)}" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" opacity="0" />'
        else:
            path = f'<g id="{sid}-w{i}"><path d="M0,18 L{wave_w},18" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="10 12" stroke-linecap="round" /></g>'
        body.append(f'    <div id="{sid}-c{i}" class="city" style="top:{yc}px; opacity:0">{city}</div>')
        body.append(f'    <svg class="wave" style="top:{yc + 84}px" viewBox="0 0 {wave_w} 36">{path}</svg>')
        body.append(f'    <div id="{sid}-r{i}" class="rname" style="top:{yc + 140}px; color:{col}; opacity:0">{river}</div>')
        js.append(f'tl.fromTo("#{sid}-c{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {tc:.2f});')
        if blue:
            js.append(f'tl.set("#{sid}-w{i}", {{ attr: {{ opacity: 1 }} }}, {tr - 0.15:.2f});')
            js.append(f'tl.to("#{sid}-w{i}", {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 0.8, ease: "power2.inOut" }}, {tr - 0.15:.2f});')
        else:
            js.append(f'tl.fromTo("#{sid}-w{i}", {{ opacity: 0, scaleX: 0.2, transformOrigin: "50% 50%" }}, {{ opacity: 1, scaleX: 1, duration: 0.6, ease: "power2.out" }}, {tr - 0.15:.2f});')
        js.append(f'tl.fromTo("#{sid}-r{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power1.out" }}, {tr + 0.2:.2f});')
    return scene_file(sid, css, "\n".join(body), "\n    ".join(js), sc["dur"])


def end_scene(sc):
    sid = sc["id"]
    css = f"""    #{sid}-t1, #{sid}-t2 {{ position: absolute; left: {PX}px; width: {PW}px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 42px; line-height: 1; letter-spacing: 0.3em; text-indent: 0.3em; color: {INK}; }}
    #{sid}-rule {{ position: absolute; left: {CX - 30}px; top: 802px; width: 60px; height: 2px; background: {RED}; }}
    #{sid}-cta {{ position: absolute; left: {PX}px; top: 840px; width: {PW}px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 400; font-size: 38px; line-height: 1; color: {DIM}; }}"""
    body = f"""    <div id="{sid}-t1" style="top: 672px">{html.escape(sc.get("t1", "THE CITY"))}</div>
    <div id="{sid}-t2" style="top: 730px">{html.escape(sc.get("t2", "RUNNING OUT OF ROOM"))}</div>
    <div id="{sid}-rule"></div>
    <div id="{sid}-cta">{html.escape(sc.get("cta", "Full film soon on YouTube"))}</div>"""
    js = f"""tl.fromTo(["#{sid}-t1", "#{sid}-t2"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out", stagger: 0.15 }}, 0.25);
    tl.fromTo("#{sid}-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out" }}, 0.9);
    tl.fromTo("#{sid}-cta", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 1.15);"""
    return scene_file(sid, css, body, js, sc["dur"])


# ---------------------------------------------------------------- map scene (root level: draws on hf-seek)
def map_markup(sc):
    sid = sc["id"]
    return f"""      <!-- {sid}: built-up map, drawn on each frame from the OSM/Landsat timemap (same data as CH03-S03) -->
      <div id="{sid}" class="clip" data-start="{sc['start']}" data-duration="{sc['dur']}" data-track-index="0" data-track-kind="graphics" style="position:absolute; inset:0">
        <div id="m-kick" class="kick">BENGALURU \u00b7 1973</div>
        <div class="paper">
          <div id="m-row">
            <div id="m-num">8%</div>
            <div id="m-lab">of Bengaluru<br>built over</div>
          </div>
          <div id="m-map">
            <canvas id="land" width="1000" height="1000"></canvas>
            <canvas id="roads" width="1800" height="1800"></canvas>
            <canvas id="bld" width="1800" height="1800"></canvas>
            <svg id="ink" viewBox="0 0 1000 1000" fill="none" stroke-linecap="round" stroke-linejoin="round">
              <defs><clipPath id="cityclip"><path id="clip-d" d="" /></clipPath></defs>
              <g id="ink-in">
                <g clip-path="url(#cityclip)">
                  <g id="rad"></g>
                  <path id="nice" d="" stroke="#B4502F" stroke-width="4" opacity="0.75" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" />
                  <path id="orr-h" d="" stroke="#E3D9C5" stroke-width="9" opacity="0.7" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" />
                  <path id="orr" d="" stroke="#B4502F" stroke-width="5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" />
                </g>
                <g id="lakes"></g>
              </g>
              <path id="outline" d="" stroke="#1E1B18" stroke-width="5" />
            </svg>
          </div>
        </div>
      </div>"""


MAP_CSS = f"""
      #m-row {{ position: absolute; left: 0; top: 30px; width: {PW}px; display: flex; justify-content: center; align-items: center; gap: 26px; color: {PINK}; }}
      #m-num {{ width: 262px; text-align: right; font-family: "Fraunces", serif; font-weight: 700; font-size: 128px; line-height: 1; font-variant-numeric: lining-nums tabular-nums; }}
      #m-lab {{ font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 32px; line-height: 1.25; }}
      #m-map {{ position: absolute; left: {(PW - 500) / 2}px; top: 172px; width: 500px; height: 500px; }}
      #m-map canvas, #m-map svg {{ position: absolute; left: 0; top: 0; width: 500px; height: 500px; }}"""

MAP_JS = """
    <script type="module">
      import { prepTimemap, levelForShare, landImage, drawRoads, drawBuildings } from "./assets/js/growthDraw.js";
      // reel time: 8% in 1973 is on screen from frame 0; "By 2022" (4.7 s) the city fills to 87% by 6.4 s
      const STEPS = [[1973, 8.05], [1999, 35.51], [2005, 48.52], [2014, 69.42], [2022, 86.63]];
      const T0 = 4.75, T1 = 6.45;
      const io = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
      const SC = 0.9, R = 2;
      const $ = (id) => document.getElementById(id);
      $("clip-d").setAttribute("d", MAP.outline); $("outline").setAttribute("d", MAP.outline);
      $("orr").setAttribute("d", INK.orr); $("orr-h").setAttribute("d", INK.orr); $("nice").setAttribute("d", INK.nice);
      const NS = "http://www.w3.org/2000/svg";
      for (const d of INK.rad) { const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); p.setAttribute("stroke", "rgba(30,27,24,0.5)"); p.setAttribute("stroke-width", "2.4"); $("rad").appendChild(p); }
      const lakeEls = LAKES3.map((l) => {
        const g = document.createElementNS(NS, "g"), r = (5 + Math.min(6, Math.sqrt(l.ha) * 0.55)) / SC;
        g.innerHTML = `<circle cx="${l.x}" cy="${l.y}" r="${r}" fill="#3F6E8C" stroke="#274C63" stroke-width="${1.4 / SC}"/>`;
        $("lakes").appendChild(g); return { g, c: g.lastChild, r };
      });
      let tm = null, lakeLv = [], lastThr = -1;
      const land = $("land").getContext("2d"), rc = $("roads").getContext("2d"), bc = $("bld").getContext("2d");
      const clip = new Path2D(MAP.outline);
      const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
      const renderAt = (t) => {
        if (!tm) return;
        const pct = STEPS[0][1] + (STEPS[4][1] - STEPS[0][1]) * io(lin(t, T0, T1));
        let year = 1973;
        for (let i = 1; i < STEPS.length; i++) if (pct > STEPS[i - 1][1]) year = STEPS[i - 1][0] + ((Math.min(pct, STEPS[i][1]) - STEPS[i - 1][1]) / (STEPS[i][1] - STEPS[i - 1][1])) * (STEPS[i][0] - STEPS[i - 1][0]);
        year = Math.round(year);
        $("m-num").textContent = Math.round(pct) + "%";
        $("m-kick").textContent = "BENGALURU \\u00b7 " + year;
        const orr = lin(year, 1996, 2003), nice = lin(year, 2004, 2012);
        $("orr").setAttribute("stroke-dashoffset", 1 - orr); $("orr-h").setAttribute("stroke-dashoffset", 1 - orr); $("nice").setAttribute("stroke-dashoffset", 1 - nice);
        const thr = levelForShare(tm.cum, Math.max(0.0001, pct / 100));
        if (thr !== lastThr) {
          land.putImageData(landImage(tm, thr, land.createImageData(tm.n, tm.n)), 0, 0);
          const T = { s: SC * R, ox: 0, oy: 0, lw: R * 1.6, bs: R };
          rc.clearRect(0, 0, 1800, 1800); rc.save(); rc.setTransform(T.s, 0, 0, T.s, 0, 0); rc.clip(clip); rc.setTransform(1, 0, 0, 1, 0, 0);
          drawRoads(rc, GROWTH.roads, thr, T); rc.restore();
          bc.clearRect(0, 0, 1800, 1800); drawBuildings(bc, GROWTH.bld, thr, T, { px: 1.6 });
          lakeEls.forEach((L, i) => { const a = Math.max(0, Math.min(1, (thr - lakeLv[i]) / 6)); L.g.setAttribute("opacity", 1 - a); L.c.setAttribute("r", L.r * (1 - 0.3 * a)); });
          lastThr = thr;
        }
      };
      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      const img = new Image();
      img.onload = () => {
        tm = prepTimemap(img);
        const cap = levelForShare(tm.cum, 0.84);
        lakeLv = LAKES3.map((l) => (l.lost ? Math.min(tm.lvl[Math.round(l.y) * tm.n + Math.round(l.x)] || cap, cap) : 999));
        (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(() => {
          renderAt(0);
          window.__mapReady();
        });
      };
      img.src = "assets/timemap.png";
    </script>"""


# ---------------------------------------------------------------- captions
def caption_groups(cfg):
    words = WORDS[cfg["vo"]]
    disp = []
    for i, (w, a, b) in enumerate(words):
        f = cfg["fixes"].get(i, w)
        if i in cfg["fixes"] and cfg["fixes"][i] is None:
            continue
        disp.append((i, f, a, b))
    gs = cfg["groups"] + [len(words)]
    out = []
    for gi in range(len(gs) - 1):
        ws = [(f, a + VO_OFFSET, b + VO_OFFSET) for (i, f, a, b) in disp if gs[gi] <= i < gs[gi + 1]]
        out.append(ws)
    groups = []
    for gi, ws in enumerate(out):
        nxt = out[gi + 1][0][1] if gi + 1 < len(out) else 1e9
        end = min(nxt - 0.14, ws[-1][2] + 0.9)
        ends = [ws[k + 1][1] for k in range(len(ws) - 1)] + [min(end, ws[-1][2] + 0.3)]
        start = 0.0 if gi == 0 else max(0, round(ws[0][1] - 0.12, 2))
        groups.append((ws, ends, start, round(end, 2)))
    return groups


def captions_file(cfg):
    lines = []
    for gi, (ws, ends, start, end) in enumerate(caption_groups(cfg)):
        spans = " ".join(f'<span class="cw" data-t="{t:.2f}" data-e="{e:.2f}">{html.escape(w)}</span>' for (w, t, _), e in zip(ws, ends))
        lines.append(f'    <div id="cap-g{gi}" class="clip capgroup" data-start="{start}" data-duration="{round(end - start, 2)}" data-track-index="0"><div class="capline">{spans}</div></div>')
    return f"""<template>
  <style>
    @font-face {{ font-family: "IBM Plex Sans"; src: url("assets/fonts/IBMPlexSans-latin-var.woff2") format("woff2"); font-weight: 100 700; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .capgroup {{ position: absolute; left: {PX}px; width: {PW}px; top: 1096px; height: 150px; display: flex; align-items: flex-start; justify-content: center; overflow: visible; }}
    .capline {{ width: {PW}px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 600; font-size: 50px; line-height: 1.32; letter-spacing: -0.01em; color: {INK}; }}
    .cw {{ display: inline-block; padding: 0 6px; margin: 0 -2px; border-radius: 4px; opacity: 0.38; background: rgba(196, 64, 50, 0); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(lines)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll("#root .capgroup").forEach((g) => {{
      const s = parseFloat(g.dataset.start), d = parseFloat(g.dataset.duration), end = s + d;
      tl.fromTo(g, {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: s === 0 ? 0.01 : 0.18, ease: "power2.out" }}, s);
      g.querySelectorAll(".cw").forEach((w) => {{
        const t = parseFloat(w.dataset.t), e = parseFloat(w.dataset.e);
        tl.to(w, {{ opacity: 1, backgroundColor: "rgba(196, 64, 50, 1)", duration: 0.08, ease: "none" }}, t);
        tl.to(w, {{ backgroundColor: "rgba(196, 64, 50, 0)", duration: 0.1, ease: "none" }}, Math.max(t + 0.1, e - 0.02));
      }});
      tl.to(g, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, end - 0.12);
      tl.set(g, {{ opacity: 0, visibility: "hidden" }}, end);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- root
def index_file(name, cfg):
    dur = cfg["dur"]
    has_map = any(s["kind"] == "map" for s in cfg["scenes"])
    hosts = []
    for s in cfg["scenes"]:
        if s["kind"] == "map":
            hosts.append(map_markup(s))
        else:
            hosts.append(f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}-{s["kind"]}.html" '
                         f'data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
    sc = json.dumps([[s["id"], s["start"], s["dur"], 1 if s["kind"] == "footage" else 0] for s in cfg["scenes"]])
    head_scripts = '    <script src="assets/data/growth.js"></script>\n    <script src="assets/data/map.js"></script>\n' if has_map else ""
    ready = ('window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};\n'
             '      window.__hf.buildReady["map"] = new Promise((res) => (window.__mapReady = res));\n'
             '      window.__timelines["main"] = tl;') if has_map else 'window.__timelines["main"] = tl;'
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
{head_scripts}    <style>
      {FONTS.replace(chr(10) + '    ', chr(10) + '      ')}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
      #main {{ position: relative; width: 100%; height: 100%; background: radial-gradient(ellipse 80% 55% at 50% 40%, #181716 0%, #0d0d0d 60%, #080808 100%); }}
      #grain {{ position: absolute; inset: -64px; background: url("assets/grain.png"); opacity: 0.055; mix-blend-mode: overlay; z-index: 50; pointer-events: none; }}
      #vignette {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 60% at 50% 42%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 100%); z-index: 49; pointer-events: none; }}
      .kick {{ position: absolute; left: {PX}px; top: 312px; width: {PW}px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 28px; line-height: 34px; letter-spacing: 0.2em; text-indent: 0.2em; color: {DIM}; white-space: nowrap; }}
      .paper {{ position: absolute; left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; overflow: hidden; background: radial-gradient(ellipse 85% 80% at 50% 45%, #F3EBDD 0%, {PAPER} 60%, #E2D6C2 100%); }}{MAP_CSS if has_map else ''}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
{chr(10).join(hosts)}

      <!-- Captions -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{dur}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index: 45"></div>

      <!-- Sound: narration (Chatterbox clone, reference B) + temp ACE-Step score, mixed by build_blr_reels.py -->
      <audio id="mix" class="clip" src="assets/media/mix.wav" data-start="0" data-duration="{dur}" data-track-index="3" data-volume="1"></audio>

      <div id="vignette"></div>
      <div id="grain"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      for (let i = 0; i < {math.ceil(dur * 15)}; i++) {{
        const x = -((i * 137) % 64), y = -((i * 211) % 64);
        tl.set("#grain", {{ x, y }}, i / 15);
      }}
      // soft focus pull between scenes; footage scenes get the scale only (no blur over the picture)
      const SC = {sc};
      SC.forEach(([id, st, du, foot], i) => {{
        const el = "#" + id;
        if (st > 0) {{
          const a = foot ? {{ scale: 1.03 }} : {{ scale: 1.03, filter: "blur(10px)" }};
          const b = foot ? {{ scale: 1 }} : {{ scale: 1, filter: "blur(0px)" }};
          tl.fromTo(el, a, {{ ...b, duration: 0.55, ease: "power2.out", immediateRender: false }}, st);
        }}
        if (i < SC.length - 1) {{
          const a = foot ? {{ scale: 1 }} : {{ scale: 1, filter: "blur(0px)" }};
          const b = foot ? {{ scale: 0.985 }} : {{ scale: 0.985, filter: "blur(6px)" }};
          tl.fromTo(el, a, {{ ...b, duration: 0.3, ease: "power1.in", immediateRender: false }}, st + du - 0.3);
        }}
      }});
      // the map card breathes: a slow 5% drift-in over the scene (graphics only, never footage)
      {'tl.fromTo("#m-map", { scale: 1 }, { scale: 1.05, duration: 14.9, ease: "none" }, 0);' if has_map else ''}
      tl.to({{}}, {{ duration: 0.01 }}, {dur - 0.02});
      {ready}
    </script>{MAP_JS if has_map else ''}
  </body>
</html>
"""


def mix_audio(proj, cfg):
    vo = pathlib.Path(cfg.get("vo_path") or VO_DIR / f"{cfg['vo']}.wav")
    mus = pathlib.Path(cfg.get("music_path") or MUSIC / cfg["music"])
    dur = cfg["dur"]
    ms = int(VO_OFFSET * 1000)
    if cfg.get("steady_music_db") is not None:
        return mix_steady(proj, vo, mus, dur, ms, cfg)
    fc = (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},apad=whole_dur={dur},asplit[vo][key];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{dur},asetpts=N/SR/TB,volume=-11dB,"
          f"afade=t=in:st=0:d=0.8,afade=t=out:st={dur - cfg.get('music_fade', 3.2)}:d={cfg.get('music_fade', 3.2)}[m];"
          f"[m][key]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=450"
          + (f",volume='1+{10 ** (cfg['music_lift'][1] / 20) - 1:.3f}*clip((t-{cfg['music_lift'][0]})/0.8,0,1)':eval=frame" if cfg.get("music_lift") else "")
          + "[md];"
          f"[vo][md]amix=inputs=2:normalize=0,atrim=0:{dur},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(vo), "-i", str(mus),
                    "-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_s16le", str(proj / "assets/media/mix.wav")], check=True)


# Music bed EQ for every reel (user, 2026-12-18: "I see a bit of rumble on the music... Balance the volume of both,
# both should blend, just like in the movies, not over powering each other"). Static, never keyed from the voice:
#   - rumble out: 24 dB/oct high-pass at 60 Hz (Suno puts sub-bass lines at 40-50 Hz under piano cues; Lego's peaked at 49 Hz)
#   - less boom: low shelf -2 dB at 140 Hz
#   - a pocket for the voice: -2 dB at 300 Hz (the voice's body), -3 dB at 650 Hz (vowels, where a piano melody sits) and
#     -3 dB at 2.5 kHz (where words are understood). Tried on Lego against the user's own Eleven Days mix (score about
#     10 LU under the narration): this shape gave the voice the most room for the same bed level.
MUSIC_EQ = ("highpass=f=60:poles=2,highpass=f=60:poles=2,lowshelf=f=140:g=-2,"
            "equalizer=f=300:t=q:w=1.0:g=-2,equalizer=f=650:t=q:w=1.0:g=-3,equalizer=f=2500:t=q:w=1.0:g=-3")


def _lufs(path, af=None):
    cmd = [FFMPEG, "-hide_banner", "-i", str(path)] + (["-af", af + ",ebur128"] if af else ["-af", "ebur128"]) + ["-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return float(r.stderr.rsplit("I:", 1)[1].split("LUFS")[0])


def mix_steady(proj, vo, mus, dur, ms, cfg):
    """Music at one fixed level the whole way (user, 2026-12-18: "one level of volume, no up and down, dont side chain
    with vo"): no ducking, no dynamic loudnorm. The music goes through MUSIC_EQ (rumble out, a pocket for the voice), then
    one fixed gain puts it music_gap_lu below the narration (both measured in LUFS; 11 LU = a film-style bed that is heard
    but never covers a word). Older builders without music_gap_lu use steady_music_db as a fixed gain. Fade in 0.8 s, out
    over music_fade s; the mix is raised to -14 LUFS with one fixed gain and a peak limiter (-1.5 dBFS) only catches peaks.
    Stems _qc_vo.wav / _qc_music.wav are kept next to mix.wav for audio_qc.py."""
    fade = cfg.get("music_fade", 2.0)
    med = proj / "assets/media"
    qv, qm, tmp = med / "_qc_vo.wav", med / "_qc_music.wav", med / "_mix_pre.wav"
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(vo), "-af",
                    f"aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},apad=whole_dur={dur},atrim=0:{dur}",
                    "-c:a", "pcm_f32le", str(qv)], check=True)
    eq = (MUSIC_EQ + ("," + cfg["music_eq_extra"] if cfg.get("music_eq_extra") else "")) if cfg.get("music_eq", True) else "anull"   # music_eq_extra: per-reel extra cut (2026-12-19)
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(mus), "-af",
                    f"aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{dur},asetpts=N/SR/TB,{eq},"
                    f"afade=t=in:st=0:d=0.8,afade=t=out:st={dur - fade}:d={fade}", "-c:a", "pcm_f32le", str(qm)], check=True)
    if cfg.get("music_gap_lu") is not None:
        vi, mi = _lufs(qv), _lufs(qm)
        g = (vi - cfg["music_gap_lu"]) - mi
        how = f"music {mi:.1f} LUFS after EQ, narration {vi:.1f}: gain {g:+.1f} dB = {cfg['music_gap_lu']} LU under the voice"
    else:
        g = cfg["steady_music_db"]; how = f"music {g} dB (fixed)"
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(qv), "-i", str(qm), "-filter_complex",
                    f"[1:a]volume={g:.2f}dB[m];[0:a][m]amix=inputs=2:normalize=0,atrim=0:{dur}[out]",
                    "-map", "[out]", "-c:a", "pcm_f32le", str(tmp)], check=True)
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(qm), "-af", f"volume={g:.2f}dB",
                    "-c:a", "pcm_f32le", str(qm.with_suffix(".tmp.wav"))], check=True)
    qm.with_suffix(".tmp.wav").replace(qm)
    i = _lufs(tmp)
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp), "-af",
                    f"volume={-14 - i:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled",
                    "-c:a", "pcm_s16le", str(med / "mix.wav")], check=True)
    tmp.unlink()
    (med / "_qc_gain.txt").write_text(f"{-14 - i:.2f}\n", encoding="utf-8")   # the mix gain, so audio_qc.py can place the stems
    print(f"steady mix: {how}; mix {i:.1f} -> -14 LUFS")


def build(name):
    cfg = REELS[name]
    proj = SOCIAL / name
    (proj / "compositions").mkdir(parents=True, exist_ok=True)
    (proj / "assets/media").mkdir(parents=True, exist_ok=True)
    (proj / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for f in ("IBMPlexSans-latin-var.woff2", "Fraunces-latin-var.woff2"):
        shutil.copy2(BUILTMAP / "assets/fonts" / f, proj / "assets/fonts" / f)
    shutil.copy2(ED / "assets/grain.png", proj / "assets/grain.png")
    for f in ("hyperframes.json",):
        shutil.copy2(ED / f, proj / f)
    pkg = json.loads((ED / "package.json").read_text(encoding="utf-8")); pkg["name"] = name
    (proj / "package.json").write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
    meta = {"id": name, "name": name, "createdAt": "2026-12-16T21:00:00.000Z"}
    if not (proj / "meta.json").exists():
        (proj / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    used = set()
    for s in cfg["scenes"]:
        k = s["kind"]
        if k == "map":
            for sub in ("assets/js", "assets/data"):
                (proj / sub).mkdir(parents=True, exist_ok=True)
            shutil.copy2(BUILTMAP / "assets/js/growthDraw.js", proj / "assets/js/growthDraw.js")
            for f in ("growth.js", "map.js"):
                shutil.copy2(BUILTMAP / "assets/data" / f, proj / "assets/data" / f)
            shutil.copy2(BUILTMAP / "assets/timemap.png", proj / "assets/timemap.png")
            continue
        page = {"footage": lambda: footage_scene(s, used), "dots": lambda: dots_scene(s), "grid": lambda: grid_scene(s),
                "wells": lambda: wells_scene(s), "rivers": lambda: rivers_scene(s), "end": lambda: end_scene(s),
                **{kk: (lambda f=f: f(s)) for kk, f in EXTRA_KINDS.items()}}[k]()
        (proj / "compositions" / f"{s['id']}-{k}.html").write_text(page, encoding="utf-8")
    for m in used:
        dst = proj / "assets/media" / f"{m}.mp4"
        if not dst.exists():
            shutil.copy2(MEDIA[m][0], dst)
    (proj / "compositions/captions.html").write_text(captions_file(cfg), encoding="utf-8")
    (proj / "index.html").write_text(index_file(name, cfg), encoding="utf-8")
    mix_audio(proj, cfg)
    # timing sanity: scenes back to back
    t = 0
    for s in cfg["scenes"]:
        assert abs(s["start"] - t) < 1e-6, (name, s["id"], s["start"], t)
        t = s["start"] + s["dur"]
    assert abs(t - cfg["dur"]) < 1e-6, (name, t, cfg["dur"])
    print("built", name, f"{cfg['dur']} s", len(cfg["scenes"]), "scenes,", len(caption_groups(cfg)), "caption groups")


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(REELS)):
        build(n)
