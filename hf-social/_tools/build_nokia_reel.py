"""ACVIO reel: Nokia, the phone left, the company stayed. Full-screen 9:16 layout with glass captions.

Frame Rules 1.8 / 1.9 (user, 2026-12-16): footage and graphics fill the whole 1080x1920 frame; words and key
action stay inside the buffer (x 120-960, y 288-1500, words inside Instagram's UI-safe area, centred on x 504);
captions on a frosted glass pill with a lighter glass lens that slides to the spoken word. No logo.

Run: python -I build_nokia_reel.py   -> hf-social/acvio-nokia
"""
import html, json, math, pathlib, random, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_blr_reels as b

NAME = "acvio-nokia"
REEL = pathlib.Path(r"D:\ACViO\Reels\Nokia - The Phone Left")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\nokia\t2v")
PROJ = b.SOCIAL / NAME
W, H = 1080, 1920
CX = 504                        # words centre (reels safe area)
INK, PAPER_INK, RED, BLUE = "#f3ede2", "#1E1B18", "#B4502F", "#3F6E8C"
DUR = 49.3


def pick(name, take):
    fs = sorted(T2V.glob(f"{name}_take{take}_raw_*.mp4"))
    return fs[-1] if fs else None


FOOT = {  # media name -> (shot, take)
    "factory": ("NK_S04_empty_factory_hall", "A"),
    "mill": ("NK_S06_paper_mill_rapids_1865", "A"),
    "tower": ("NK_S07_network_tower_dusk", "A"),
}

SCENES = [
    dict(id="s01", kind="phones", start=0, dur=4.0, kick="SMARTPHONES SHIPPED \u00b7 2007", mode="fill"),
    dict(id="s02", kind="twophones", start=4.0, dur=6.6, kick="JUNE 2007"),
    dict(id="s03", kind="price", start=10.6, dur=8.3, kick="SEPTEMBER 2013", year=2013, big0="2013", big="\u20ac5.44 bn",
         count=(0, 5.44, "\u20ac{:.2f} bn"), t_num=4.7, sub="Nokia's phone business,<br>sold to Microsoft", t_sub=1.6),
    dict(id="s04", kind="price", start=18.9, dur=5.1, kick="JULY 2015", year=2015, big0="2015", big="$7.6 bn",
         count=(0, 7.6, "${:.1f} bn"), t_num=2.7, sub="written down<br>by Microsoft", t_sub=1.9),
    dict(id="s05", kind="footage", start=24.0, dur=3.6, kick="UP TO 7,800 JOBS", media="factory", ms=0.6),
    dict(id="s06", kind="phones", start=27.6, dur=5.0, kick="2007 \u2192 2015", mode="empty"),
    dict(id="s07", kind="footage", start=32.6, dur=6.6, kick="FINLAND \u00b7 1865", media="mill", ms=0.8),
    dict(id="s08", kind="footage", start=39.2, dur=6.6, kick="TODAY \u00b7 MOBILE NETWORKS", media="tower", ms=0.6),
    dict(id="s09", kind="end", start=45.8, dur=3.5),
]

CFG = dict(vo="Nokia_VO_v1", dur=DUR,
           vo_path=str(REEL / "VO" / "Nokia_VO_v1.wav"),
           music_path=str(b.MUSIC / "BLR_temp_pulse_traffic_money_v1.mp3"),
           fixes={5: "smartphones", 8: "Earth", 10: "Nokias.", 18: "sale.", 22: "keyboard.", 32: "Microsoft.", 36: "5.44", 37: None,
                  39: "euros.", 47: "$7.6", 48: None, 49: "billion.", 54: "7,800", 55: None, 56: "jobs.", 63: "write-off,", 64: None,
                  67: "years.", 72: "disappear.", 76: "1865,", 82: "Finland.", 92: "on.", 95: "left.", 96: "The", 98: "stayed."},
           groups=[0, 2, 6, 11, 13, 16, 19, 23, 26, 31, 33, 36, 40, 44, 47, 50, 57, 61, 65, 68, 73, 77, 83, 86, 89, 93, 96])

FONTS = b.FONTS
BASE = f"""
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    .kick {{ position: absolute; left: 120px; top: 300px; width: 768px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 30px; line-height: 36px; letter-spacing: 0.2em; text-indent: 0.2em; white-space: nowrap; }}
    .paperbg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 90% 60% at 47% 38%, #F5EEE1 0%, #EFE6D6 55%, #DFD2BC 100%); }}
    .darkbg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 85% 55% at 47% 36%, #1b1a18 0%, #0e0e0d 60%, #070707 100%); }}
    .num {{ position: absolute; left: 0; width: 1008px; text-align: center; font-family: "Fraunces", serif; font-weight: 700; line-height: 1; color: {PAPER_INK}; font-variant-numeric: lining-nums tabular-nums; }}
    .sub {{ position: absolute; left: 120px; width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 40px; line-height: 1.3; color: {PAPER_INK}; }}
    .leg {{ position: absolute; left: 120px; width: 768px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.08em; color: #6B6257; }}
"""


def comp(sid, css, body, js, dur):
    return f"""<template>
  <style>
    {FONTS}
{BASE}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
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


def kick_in(sel, t=0.15):
    return f'tl.fromTo("{sel}", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {t});'


def phones(sc):
    """115 phone cells (1 = 1 million smartphones shipped in 2007); 60.5 were Nokias (Canalys)."""
    sid = sc["id"]
    cols, rows, cw, ch, sx, sy = 23, 5, 26, 44, 31, 54
    gw = (cols - 1) * sx + cw
    x0, y0 = CX - gw / 2, 800
    cells = []
    nokia = set()
    order = [(c, r) for c in range(cols) for r in range(rows)]     # column by column, left to right
    for k, (c, r) in enumerate(order):
        if k < 60:
            nokia.add((c, r))
    for (c, r) in order:
        x, y = x0 + c * sx, y0 + r * sy
        cells.append(f'<g id="{sid}-p{c}-{r}"><rect x="{x:.1f}" y="{y:.1f}" width="{cw}" height="{ch}" rx="5" fill="rgba(0,0,0,0)" stroke="#A79C8C" stroke-width="2" />'
                     f'<rect class="fillr" x="{x + 1:.1f}" y="{y + 1:.1f}" width="{cw - 2}" height="{ch - 2}" rx="4" fill="{RED}" opacity="0" /></g>')
    empty = sc["mode"] == "empty"
    big, sub = ("8 years", "from half the market<br>to a write-off") if empty else ("60.5 M", "of 115 million smartphones<br>shipped were Nokias")
    css = ""
    body = f"""    <div class="paperbg"></div>
    <div id="{sid}-k" class="kick" style="color:#5E554B">{html.escape(sc['kick'])}</div>
    <div id="{sid}-n" class="num" style="top: 430px; font-size: 200px">{big}</div>
    <div id="{sid}-s" class="sub" style="top: 664px">{sub}</div>
    <svg width="{W}" height="{H}" style="position:absolute; left:0; top:0">{''.join(cells)}</svg>
    <div class="leg" style="top: 1076px"><span style="display:inline-block; width:16px; height:28px; border-radius:4px; background:{RED}; vertical-align:-5px; margin-right:12px"></span>NOKIA<span style="display:inline-block; width:44px"></span><span style="display:inline-block; width:16px; height:28px; border-radius:4px; border:2px solid #A79C8C; box-sizing:border-box; vertical-align:-5px; margin-right:12px"></span>EVERYONE ELSE</div>"""
    js = [kick_in(f"#{sid}-k", 0.0 if not empty else 0.15)]
    nk = [p for p in order if p in nokia]
    if not empty:   # frame 0 is the hook: number and empty grid already on screen; Nokias fill column by column
        for k, (c, r) in enumerate(nk):
            js.append(f'tl.to("#{sid}-p{c}-{r} .fillr", {{ opacity: 1, duration: 0.12, ease: "none" }}, {0.25 + 2.4 * k / len(nk):.3f});')
    else:           # 2015: the Nokia half empties out, right to left
        for (c, r) in nk:
            js.append(f'tl.set("#{sid}-p{c}-{r} .fillr", {{ opacity: 1 }}, 0);')
        for k, (c, r) in enumerate(reversed(nk)):
            js.append(f'tl.to("#{sid}-p{c}-{r} .fillr", {{ opacity: 0, duration: 0.15, ease: "none" }}, {1.2 + 2.0 * k / len(nk):.3f});')
        js.append(f'tl.fromTo(["#{sid}-n", "#{sid}-s"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out", stagger: 0.12 }}, 0.25);')
    return comp(sid, css, body, "\n    ".join(js), sc["dur"])


def twophones(sc):
    """June 2007: a keypad phone and a phone with no keyboard (plain drawings, no brand)."""
    sid = sc["id"]
    pw, ph = 250, 480
    y0 = 560
    lx, rx = CX - 180 - pw / 2, CX + 180 - pw / 2
    keys = "".join(f'<rect class="key" x="{lx + 40 + c * 62:.0f}" y="{y0 + 250 + r * 52}" width="46" height="36" rx="10" fill="none" stroke="{INK}" stroke-opacity="0.8" stroke-width="2.5" />'
                   for r in range(4) for c in range(3))
    body = f"""    <div class="darkbg"></div>
    <div id="{sid}-k" class="kick" style="color:rgba(243,237,226,0.62)">{html.escape(sc['kick'])}</div>
    <svg width="{W}" height="{H}" style="position:absolute; left:0; top:0" fill="none">
      <g id="{sid}-L">
        <rect x="{lx}" y="{y0}" width="{pw}" height="{ph}" rx="34" stroke="{INK}" stroke-width="3" />
        <rect x="{lx + 30}" y="{y0 + 40}" width="{pw - 60}" height="170" rx="8" stroke="{INK}" stroke-opacity="0.7" stroke-width="2.5" fill="rgba(111,163,200,0.10)" />
        <g id="{sid}-keys">{keys}</g>
      </g>
      <g id="{sid}-R">
        <rect x="{rx}" y="{y0}" width="{pw}" height="{ph}" rx="38" stroke="{INK}" stroke-width="3" />
        <rect id="{sid}-glass" x="{rx + 16}" y="{y0 + 56}" width="{pw - 32}" height="{ph - 130}" rx="6" fill="url(#{sid}-gl)" stroke="{INK}" stroke-opacity="0.5" stroke-width="2" />
        <circle cx="{rx + pw / 2}" cy="{y0 + ph - 38}" r="17" stroke="{INK}" stroke-opacity="0.7" stroke-width="2.5" />
      </g>
      <defs><linearGradient id="{sid}-gl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6FA3C8" stop-opacity="0.55" /><stop offset="0.55" stop-color="#2a3a4a" stop-opacity="0.35" /><stop offset="1" stop-color="#111" stop-opacity="0.2" /></linearGradient></defs>
    </svg>
    <div id="{sid}-l1" class="leg" style="left:{CX - 180 - 200}px; width:400px; top:{y0 + ph + 36}px; color:rgba(243,237,226,0.7)">KEYPAD</div>
    <div id="{sid}-l2" class="leg" style="left:{CX + 180 - 200}px; width:400px; top:{y0 + ph + 36}px; color:rgba(243,237,226,0.7)">NO KEYBOARD</div>"""
    js = f"""{kick_in(f"#{sid}-k")}
    tl.fromTo(["#{sid}-L", "#{sid}-l1"], {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out", stagger: 0.1 }}, 0.2);
    tl.fromTo(["#{sid}-R", "#{sid}-l2"], {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out", stagger: 0.1 }}, 1.95);
    tl.fromTo("#{sid}-glass", {{ opacity: 0.35 }}, {{ opacity: 1, duration: 0.8, ease: "power1.inOut" }}, 3.9);
    tl.to("#{sid}-keys rect", {{ attr: {{ "stroke-opacity": 0.25 }}, duration: 0.6, ease: "power1.inOut", stagger: 0.03 }}, 4.6);
    tl.to("#{sid}-l2", {{ color: "{INK}", duration: 0.4 }}, 4.9);"""
    return comp(sid, "", body, js, sc["dur"])


def price(sc):
    """Timeline 2007 - 2013 - 2015 on paper; big year, then the money."""
    sid = sc["id"]
    x0, x1, ty = 224, 784, 470
    yrs = [(2007, x0), (2013, x0 + (x1 - x0) * 6 / 8), (2015, x1)]
    tx = dict(yrs)[sc["year"]]
    dots = "".join(f'<circle id="{sid}-d{y}" cx="{x}" cy="{ty}" r="9" fill="#EFE6D6" stroke="#A79C8C" stroke-width="3" />' for y, x in yrs)
    labs = "".join(f'<div id="{sid}-y{y}" class="leg" style="left:{x - 100}px; width:200px; top:{ty + 26}px">{y}</div>' for y, x in yrs)
    a, bb, fmt = sc["count"]
    body = f"""    <div class="paperbg"></div>
    <div id="{sid}-k" class="kick" style="color:#5E554B">{html.escape(sc['kick'])}</div>
    <svg width="{W}" height="{H}" style="position:absolute; left:0; top:0">
      <line x1="{x0}" y1="{ty}" x2="{x1}" y2="{ty}" stroke="#A79C8C" stroke-width="3" />
      <line id="{sid}-prog" x1="{x0}" y1="{ty}" x2="{x0}" y2="{ty}" stroke="{RED}" stroke-width="4" />
      {dots}
    </svg>
    {labs}
    <div id="{sid}-b0" class="num" style="top: 640px; font-size: 220px">{sc['big0']}</div>
    <div id="{sid}-b1" class="num" style="top: 640px; font-size: 200px; opacity: 0">{fmt.format(a)}</div>
    <div id="{sid}-s" class="sub" style="top: 900px; opacity: 0">{sc['sub']}</div>"""
    js = [kick_in(f"#{sid}-k"),
          f'tl.set("#{sid}-d2007", {{ attr: {{ fill: "{RED}", stroke: "{RED}" }} }}, 0);',
          f'tl.to("#{sid}-prog", {{ attr: {{ x2: {tx} }}, duration: 1.1, ease: "power2.inOut" }}, 0.25);',
          f'tl.to("#{sid}-d{sc["year"]}", {{ attr: {{ fill: "{RED}", stroke: "{RED}" }}, duration: 0.2 }}, 1.3);',
          f'tl.to("#{sid}-y{sc["year"]}", {{ color: "{PAPER_INK}", duration: 0.2 }}, 1.3);',
          f'tl.fromTo("#{sid}-b0", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 0.3);',
          f'tl.fromTo("#{sid}-s", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {sc["t_sub"]});',
          f'tl.to("#{sid}-b0", {{ opacity: 0, duration: 0.25 }}, {sc["t_num"] - 0.25:.2f});',
          f'tl.to("#{sid}-b1", {{ opacity: 1, duration: 0.2 }}, {sc["t_num"]:.2f});']
    steps = 36
    for j in range(1, steps + 1):
        u = j / steps
        t = sc["t_num"] + (1 - (1 - u) ** 0.5) * 1.3
        js.append(f'tl.set("#{sid}-b1", {{ textContent: "{fmt.format(a + (bb - a) * u)}" }}, {t:.3f});')
    return comp(sid, "", body, "\n    ".join(js), sc["dur"])


def footage(sc):
    sid = sc["id"]
    m = sc["media"]
    body = f"""    <video id="{sid}-v" class="clip" src="assets/media/{m}.mp4" data-start="0" data-duration="{sc['dur']}" data-media-start="{sc.get('ms', 0)}" data-track-index="0" muted playsinline style="position:absolute; left:-4px; top:0; width:1088px; height:1920px"></video>
    <div style="position:absolute; left:0; top:0; width:{W}px; height:640px; background:linear-gradient(to bottom, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.25) 45%, rgba(0,0,0,0) 100%)"></div>
    <div id="{sid}-k" class="kick" style="color:rgba(243,237,226,0.9)">{html.escape(sc['kick'])}</div>"""
    js = f"""{kick_in(f"#{sid}-k", 0.2)}
    // no push or zoom inside footage (Frame Rules 5); the camera move is the clip's own"""
    return comp(sid, "", body, js, sc["dur"])


def end(sc):
    sid = sc["id"]
    css = f"""    .t {{ position: absolute; left: 120px; width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 44px; line-height: 1; letter-spacing: 0.26em; text-indent: 0.26em; color: {INK}; }}
    #{sid}-rule {{ position: absolute; left: {CX - 30}px; top: 842px; width: 60px; height: 2px; background: {RED}; }}
    #{sid}-cta {{ position: absolute; left: 120px; top: 882px; width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-size: 38px; color: rgba(243,237,226,0.62); }}"""
    body = f"""    <div class="darkbg"></div>
    <div id="{sid}-t1" class="t" style="top: 710px">THE PHONE LEFT.</div>
    <div id="{sid}-t2" class="t" style="top: 770px">THE COMPANY STAYED.</div>
    <div id="{sid}-rule"></div>
    <div id="{sid}-cta">Follow for the next story</div>"""
    js = f"""tl.fromTo(["#{sid}-t1", "#{sid}-t2"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out", stagger: 0.15 }}, 0.2);
    tl.fromTo("#{sid}-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out" }}, 0.85);
    tl.fromTo("#{sid}-cta", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 1.1);"""
    return comp(sid, css, body, js, sc["dur"])


def glass_captions():
    """Frosted glass pill (Liquid Glass look); a lighter glass lens slides to each spoken word."""
    b.WORDS[CFG["vo"]] = json.loads((pathlib.Path(r"C:\Users\ACV\AppData\Local\Temp\claude\s\171988934443\scratchpad") / "Nokia_VO_v1_words.json").read_text())["Nokia_VO_v1"]
    groups = b.caption_groups(CFG)
    lines = []
    for gi, (ws, ends, start, endt) in enumerate(groups):
        spans = " ".join(f'<span class="cw" data-t="{t:.2f}">{html.escape(w)}</span>' for (w, t, _), e in zip(ws, ends))
        lines.append(f'    <div id="cap-g{gi}" class="clip capgroup" data-start="{start}" data-duration="{round(endt - start, 2)}" data-track-index="0">'
                     f'<div class="glass"><div class="lens"></div><div class="capline">{spans}</div></div></div>')
    return f"""<template>
  <style>
    @font-face {{ font-family: "IBM Plex Sans"; src: url("assets/fonts/IBMPlexSans-latin-var.woff2") format("woff2"); font-weight: 100 700; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .capgroup {{ position: absolute; left: 120px; width: 768px; top: 1110px; height: 140px; display: flex; align-items: flex-start; justify-content: center; overflow: visible; }}
    .glass {{ position: relative; max-width: 768px; padding: 12px 22px 14px; border-radius: 36px;
      background: linear-gradient(180deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.07) 55%, rgba(255,255,255,0.12) 100%), rgba(16,16,18,0.30);
      backdrop-filter: blur(24px) saturate(170%); -webkit-backdrop-filter: blur(24px) saturate(170%);
      border: 1.5px solid rgba(255,255,255,0.38);
      box-shadow: inset 0 1.5px 0 rgba(255,255,255,0.55), inset 0 -1px 0 rgba(255,255,255,0.15), 0 12px 34px rgba(0,0,0,0.28); }}
    .lens {{ position: absolute; left: 0; top: 0; width: 0; height: 0; border-radius: 22px; opacity: 0;
      background: linear-gradient(180deg, rgba(255,255,255,0.42) 0%, rgba(255,255,255,0.16) 100%);
      border: 1px solid rgba(255,255,255,0.7); box-shadow: inset 0 1px 0 rgba(255,255,255,0.8), 0 4px 14px rgba(0,0,0,0.18); }}
    .capline {{ position: relative; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 600; font-size: 48px; line-height: 1.34; letter-spacing: -0.005em; color: #ffffff; text-shadow: 0 1px 2px rgba(0,0,0,0.25); }}
    .cw {{ display: inline-block; padding: 0 7px; opacity: 0.6; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(lines)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll("#root .capgroup").forEach((g) => {{
      const s = parseFloat(g.dataset.start), d = parseFloat(g.dataset.duration), end = s + d;
      const lens = g.querySelector(".lens");
      tl.fromTo(g, {{ opacity: 0, y: 10, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: s === 0 ? 0.01 : 0.2, ease: "power2.out" }}, s);
      g.querySelectorAll(".cw").forEach((w, i) => {{
        const t = parseFloat(w.dataset.t);
        const box = {{ x: () => w.offsetLeft + 22 - 2, y: () => w.offsetTop + 12 + 4, width: () => w.offsetWidth + 4, height: () => w.offsetHeight - 6 }};
        if (i === 0) tl.set(lens, {{ ...box, opacity: 1 }}, Math.max(s, t - 0.04));
        else tl.to(lens, {{ ...box, duration: 0.14, ease: "power2.out" }}, t - 0.04);
        tl.to(w, {{ opacity: 1, duration: 0.1, ease: "none" }}, t);
      }});
      tl.to(g, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, end - 0.12);
      tl.set(g, {{ opacity: 0, visibility: "hidden" }}, end);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def index():
    hosts = "\n".join(f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}-{s["kind"]}.html" data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>' for s in SCENES)
    sc = json.dumps([[s["id"], s["start"], s["dur"]] for s in SCENES])
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #070707; }}
      #main {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #070707; }}
      #grain {{ position: absolute; inset: -64px; background: url("assets/grain.png"); opacity: 0.05; mix-blend-mode: overlay; z-index: 50; pointer-events: none; }}
      #vignette {{ position: absolute; inset: 0; background: radial-gradient(ellipse 80% 62% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.35) 100%); z-index: 49; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{hosts}

      <!-- Captions: glass pill -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index: 45"></div>

      <!-- Sound: narration (Chatterbox clone, reference B) + temp ACE-Step score -->
      <audio id="mix" class="clip" src="assets/media/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="3" data-volume="1"></audio>

      <div id="vignette"></div>
      <div id="grain"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      for (let i = 0; i < {math.ceil(DUR * 15)}; i++) {{
        const x = -((i * 137) % 64), y = -((i * 211) % 64);
        tl.set("#grain", {{ x, y }}, i / 15);
      }}
      // full-screen cuts: the next scene settles in from 4% larger with a short fade; the outgoing one fades its last 0.2 s
      const SC = {sc};
      SC.forEach(([id, st, du], i) => {{
        if (st > 0) tl.fromTo("#" + id, {{ scale: 1.04, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.5, ease: "power2.out", immediateRender: false }}, st);
        if (i < SC.length - 1) tl.fromTo("#" + id, {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, ease: "power1.in", immediateRender: false }}, st + du - 0.2);
      }});
      tl.to({{}}, {{ duration: 0.01 }}, {DUR - 0.02});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def build():
    (PROJ / "compositions").mkdir(parents=True, exist_ok=True)
    (PROJ / "assets/media").mkdir(parents=True, exist_ok=True)
    (PROJ / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for f in ("IBMPlexSans-latin-var.woff2", "Fraunces-latin-var.woff2"):
        shutil.copy2(b.BUILTMAP / "assets/fonts" / f, PROJ / "assets/fonts" / f)
    shutil.copy2(b.ED / "assets/grain.png", PROJ / "assets/grain.png")
    shutil.copy2(b.ED / "hyperframes.json", PROJ / "hyperframes.json")
    pkg = json.loads((b.ED / "package.json").read_text(encoding="utf-8")); pkg["name"] = NAME
    (PROJ / "package.json").write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
    if not (PROJ / "meta.json").exists():
        (PROJ / "meta.json").write_text(json.dumps({"id": NAME, "name": NAME, "createdAt": "2026-12-16T22:00:00.000Z"}, indent=2) + "\n", encoding="utf-8")
    missing = []
    for m, (shot, take) in FOOT.items():
        src = pick(shot, take)
        if src is None:
            missing.append(shot); continue
        shutil.copy2(src, PROJ / "assets/media" / f"{m}.mp4")
        dst = REEL / "AI Visuals" / f"{shot}_take{take}_v1.mp4"
        if not dst.exists():
            shutil.copy2(src, dst)
    fn = {"phones": phones, "twophones": twophones, "price": price, "footage": footage, "end": end}
    for s in SCENES:
        (PROJ / "compositions" / f"{s['id']}-{s['kind']}.html").write_text(fn[s["kind"]](s), encoding="utf-8")
    (PROJ / "compositions/captions.html").write_text(glass_captions(), encoding="utf-8")
    (PROJ / "index.html").write_text(index(), encoding="utf-8")
    b.mix_audio(PROJ, CFG)
    t = 0
    for s in SCENES:
        assert abs(s["start"] - t) < 1e-6, (s["id"], s["start"], t); t = s["start"] + s["dur"]
    assert abs(t - DUR) < 1e-6, t
    print("built", NAME, DUR, "s; missing AI clips:", missing or "none")


if __name__ == "__main__":
    build()
