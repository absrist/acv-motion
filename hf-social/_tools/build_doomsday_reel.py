"""ACVIO reel: Avengers: Doomsday, the big screen bet (2026-12-16).

Full-screen 9:16 (Frame Rules 1.8), glass captions (1.9), slow melancholic ComfyUI footage in the Eleven Days look (1.10),
hero numbers that sit behind objects in the footage (1.11: depth matte from MoGe -> make_fg.py -> <media>_fg.webm laid
over the text). No movie footage, no actors' faces, no logo.

Run: python -I build_doomsday_reel.py   -> hf-social/acvio-doomsday
"""
import html, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_blr_reels as b
import build_nokia_reel as nk
import captions_apple

NAME = "acvio-doomsday"
REEL = pathlib.Path(r"S:\ACViO\Reels\Avengers Doomsday - The Big Screen Bet")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\doomsday\t2v")
FGDIR = REEL / "Mattes"
DUR = 58.6
INK, RED = "#f3ede2", "#c44032"
CX = 540


def clip(shot, take="A"):
    fs = sorted(T2V.glob(f"{shot}_take{take}_raw_*.mp4"))
    return fs[-1] if fs else T2V / f"{shot}_take{take}_MISSING.mp4"


FOOT = {
    "cinema": clip("DM_empty_cinema_projector_beam", "B"),
    "ticket": clip("DM_ticket_window_night", "A"),
    "booth": clip("DM_projection_booth", "A"),
    "screen": clip("DM_giant_screen_back_row", "A"),
    "avtitle": REEL / "Footage" / "DM_av_title_v1.mp4",
    "avdoom": REEL / "Footage" / "DM_av_doom_v2.mp4",
    "dune": REEL / "Footage" / "DM_dune_v2.mp4",
    "theatre": clip("DM_single_screen_theatre_rain", "A"),
    "cinema2": clip("DM_empty_cinema_projector_beam", "A") if (T2V.glob("DM_empty_cinema_projector_beam_takeA_raw_*.mp4") and list(T2V.glob("DM_empty_cinema_projector_beam_takeA_raw_*.mp4"))) else clip("DM_empty_cinema_projector_beam", "B"),
    "screen2": clip("DM_giant_screen_back_row", "B"),
}

# deep = footage + big text behind the foreground matte (if <media>_fg.webm exists) ; t = scene-local seconds
SCENES = [
    dict(id="d01", kind="deep", start=0, dur=4.8, media="cinema", kick="INDIA \u00b7 BEFORE DAY ONE",
         big="12 lakh+", big_top=905, big_size=168, t_big=0.0, sub="1.2 million tickets sold", sub_top=790, t_sub=1.0),
    dict(id="d02", kind="trailer", start=4.8, dur=3.5, media="avtitle", kicks=[(0.0, "IN CINEMAS \u00b7 17 DECEMBER")]),
    dict(id="d03", kind="bars", start=8.3, dur=5.4, kick="FIRST WEEKEND IN AMERICA"),
    dict(id="d04", kind="deep", start=13.7, dur=6.3, media="booth", kick="REPORTED BUDGET",
         big="$400M", big_top=810, big_size=220, t_big=3.0, count=(0, 400, "${:.0f}M"), sub="to make, by most estimates", sub_top=720, t_sub=3.6),
    dict(id="d05", kind="trailer", start=20.0, dur=6.3, media="avdoom",
         kicks=[(0.0, "THE RUSSO BROTHERS \u00b7 ENDGAME"), (2.7, "ROBERT DOWNEY JR. \u00b7 DOCTOR DOOM")]),
    dict(id="d06", kind="num", start=26.3, dur=4.3, kick="AVENGERS: ENDGAME \u00b7 2019", big="$2.8 bn", count=(0, 2.8, "${:.1f} bn"),
         t_num=1.0, sub="worldwide"),
    dict(id="d07", kind="trailer", start=30.6, dur=6.8, media="dune",
         kicks=[(0.0, "18 DECEMBER \u00b7 SAME DAY"), (2.6, "IMAX SCREENS \u00b7 THREE WEEKS")]),
    dict(id="d08", kind="deep", start=37.4, dur=7.5, media="theatre", kick="IMAX \u00b7 2025",
         big="$1.28 bn", big_top=600, big_size=150, t_big=4.0, count=(0, 1.28, "${:.2f} bn"), sub="its biggest year ever", sub_top=1000, t_sub=5.4),
    dict(id="d09", kind="deep", start=44.9, dur=3.6, media="cinema2", kick="", big="one room", big_top=640, big_size=150, t_big=0.9),
    dict(id="d10", kind="deep", start=48.5, dur=5.5, media="screen2", kick=""),
    dict(id="d11", kind="end", start=54.0, dur=4.6, t1="AVENGERS: DOOMSDAY", t2="THE BIG SCREEN BET", cta="Follow for the next story"),
]

FIXES = {2: "1.2", 3: None, 12: "show.", 13: "Avengers:", 31: "$400", 32: "million.", 42: "$400", 63: "$2.8", 64: None, 65: "billion.",
         74: "Dune:", 76: "Three,", 93: "2025,", 106: "room."}
GROUPS = [0, 5, 9, 13, 15, 18, 20, 22, 25, 27, 31, 33, 38, 41, 44, 46, 50, 52, 55, 58, 61, 63, 66, 70, 74, 77, 80, 83, 86, 88, 92, 94, 97,
          100, 104, 107, 110, 116, 120, 125, 128]

CFG = dict(vo="Doomsday_VO_v1", dur=DUR, vo_path=str(REEL / "VO" / "Doomsday_VO_v1.wav"),
           words_json=str(REEL / "VO" / "Doomsday_VO_v1_words.json"),
           music_path=str(REEL / "Music" / "doomsday_suno_score_v1.mp3"),
           fixes=FIXES, groups=GROUPS)

DEEP_CSS = f"""
    .bigt {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Fraunces", serif; font-weight: 700; line-height: 1;
      color: #F2E9DA; letter-spacing: -0.015em; font-variant-numeric: lining-nums tabular-nums;
      text-shadow: 0 0 60px rgba(0,0,0,0.45), 0 2px 6px rgba(0,0,0,0.35); transform-origin: 50% 60%; }}
    .bigsplit {{ width: 0; height: 1em; transform-origin: 0 60%; }}
    .bigsplit span {{ position: absolute; top: 0; white-space: nowrap; }}
    .subt {{ position: absolute; left: 156px; width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500;
      font-size: 40px; line-height: 1.3; color: rgba(242,233,218,0.9); text-shadow: 0 1px 10px rgba(0,0,0,0.6); }}
    .topshade {{ position: absolute; left: 0; top: 0; width: 1080px; height: 520px; background: linear-gradient(to bottom, rgba(0,0,0,0.5), rgba(0,0,0,0)); }}
"""


def steps(sel, a, c, fmt, t0, dur=1.3, n=36):
    out = []
    for j in range(1, n + 1):
        u = j / n
        t = t0 + (1 - (1 - u) ** 0.5) * dur
        out.append(f'tl.set("{sel}", {{ textContent: "{fmt.format(a + (c - a) * u)}" }}, {t:.3f});')
    return out


def video_tags(sid, m, dur, ms=0.0, vx=None):
    """vx: the subject's x in the frame; when given, video and its matte are scaled 1.075 so the subject sits on the centre (x 540)."""
    fg = FGDIR / f"{m}_fg.webm"
    a = 1.075 if vx is not None else 1.0
    bx = 540 - vx * a if vx is not None else 0.0
    by = 960 - 960 * a
    v = (f'    <video id="{sid}-v" class="clip" src="assets/media/{m}.mp4" data-start="0" data-duration="{dur}" data-media-start="{ms}" '
         f'data-track-index="0" muted playsinline style="position:absolute; left:{-4 * a + bx:.1f}px; top:{by:.1f}px; width:{1088 * a:.1f}px; height:{1920 * a:.1f}px; z-index:1"></video>')
    f = ""
    if fg.exists():
        nk.EXTRA_ASSETS.append((fg, f"assets/media/{m}_fg.webm"))
        f = (f'    <video id="{sid}-fg" class="clip" src="assets/media/{m}_fg.webm" data-start="0" data-duration="{dur}" data-media-start="{ms}" '
             f'data-track-index="1" muted playsinline style="position:absolute; left:{bx:.1f}px; top:{by:.1f}px; width:{1080 * a:.1f}px; height:{1920 * a:.1f}px; z-index:3"></video>')
    return v, f


def deep(sc):
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, f = video_tags(sid, m, dur, sc.get("ms", 0.0), sc.get("vx"))
    parts = [v, '    <div class="topshade" style="z-index:2"></div>']
    js = []
    if sc.get("big"):
        first = nk.html.escape(sc["count"][2].format(sc["count"][0])) if sc.get("count") else html.escape(sc["big"])
        if sc.get("split"):   # word split around an object (chimney, mast): the object stands in the gap
            L, R, g = sc["split"]; x0 = sc["track"][0][1] if sc.get("track") else 540
            parts.append(f'    <div id="{sid}-big" class="bigt bigsplit" style="top:{sc["big_top"]}px; left:{x0}px; font-size:{sc["big_size"]}px; z-index:2; opacity:0">'
                         f'<span style="right:{g / 2:.0f}px">{html.escape(L)}</span><span style="left:{g / 2:.0f}px">{html.escape(R)}</span></div>')
            tr = sc.get("track") or []
            for (t1, c1), (t2, c2) in zip(tr, tr[1:]):
                js.append(f'tl.to("#{sid}-big", {{ x: {c2 - x0}, duration: {t2 - t1:.2f}, ease: "none" }}, {t1:.2f});')
        else:
            parts.append(f'    <div id="{sid}-big" class="bigt" style="top:{sc["big_top"]}px; font-size:{sc["big_size"]}px; z-index:2; opacity:0">{first}</div>')
        tb = sc.get("t_big", 0.3)
        if tb == 0:
            js.append(f'tl.set("#{sid}-big", {{ opacity: 0.95, y: 0 }}, 0);')
        else:
            js.append(f'tl.fromTo("#{sid}-big", {{ opacity: 0, y: 26 }}, {{ opacity: 0.95, y: 0, duration: 0.9, ease: "power2.out" }}, {tb});')
        js.append(f'tl.fromTo("#{sid}-big", {{ scale: 1 }}, {{ scale: 1.045, duration: {dur - tb:.2f}, ease: "none" }}, {tb});')
        if sc.get("t_out"):
            js.append(f'tl.to("#{sid}-big", {{ opacity: 0, duration: 0.8, ease: "power1.in" }}, {sc["t_out"]});')
        if sc.get("count"):
            a, c, fmt = sc["count"]
            js += steps(f"#{sid}-big", a, c, fmt, tb + 0.1)
    if f:
        parts.append(f)
    if sc.get("sub"):
        parts.append(f'    <div id="{sid}-sub" class="subt" style="top:{sc["sub_top"]}px; z-index:4; opacity:0">{html.escape(sc["sub"])}</div>')
        js.append(f'tl.fromTo("#{sid}-sub", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {sc.get("t_sub", 1.0)});')
        if sc.get("sub2"):
            t2, txt = sc["sub2"]
            js.append(f'tl.to("#{sid}-sub", {{ opacity: 0, duration: 0.2 }}, {t2 - 0.2:.2f});')
            js.append(f'tl.set("#{sid}-sub", {{ textContent: "{txt}" }}, {t2:.2f});')
            js.append(f'tl.to("#{sid}-sub", {{ opacity: 1, duration: 0.4 }}, {t2:.2f});')
    if sc.get("kick"):
        parts.append(f'    <div id="{sid}-k" class="kick" style="color:rgba(243,237,226,0.86); z-index:5">{html.escape(sc["kick"])}</div>')
        js.append(f'tl.set("#{sid}-k", {{ opacity: 1, y: 0 }}, 0);' if sc["start"] == 0 else nk.kick_in(f"#{sid}-k", 0.2))
    return nk.comp(sid, DEEP_CSS, "\n".join(parts), "\n    ".join(js), dur)


def onscreen(sc):
    """Names shown as if projected on the cinema screen (screen-blend, soft glow)."""
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, _ = video_tags(sid, m, dur)
    css = DEEP_CSS + f"""
    .proj {{ position: absolute; left: 156px; width: 768px; text-align: center; mix-blend-mode: screen; color: #DDE8F2; z-index: 2;
      text-shadow: 0 0 18px rgba(200,225,255,0.55); }}
    .proj .a {{ font-family: "IBM Plex Sans", sans-serif; font-weight: 600; font-size: 56px; letter-spacing: 0.14em; text-indent: 0.14em; }}
    .proj .b {{ font-family: "IBM Plex Sans", sans-serif; font-weight: 400; font-size: 36px; margin-top: 14px; opacity: 0.85; }}"""
    parts = [v, '    <div class="topshade" style="z-index:2"></div>']
    js = []
    for i, (t, a, bb) in enumerate(sc["lines"]):
        parts.append(f'    <div id="{sid}-l{i}" class="proj" style="top:{sc.get("proj_top", 640)}px; opacity:0"><div class="a">{html.escape(a)}</div><div class="b">{html.escape(bb)}</div></div>')
        js.append(f'tl.fromTo("#{sid}-l{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.7, ease: "power1.inOut" }}, {t});')
        nxt = sc["lines"][i + 1][0] if i + 1 < len(sc["lines"]) else None
        if nxt:
            js.append(f'tl.to("#{sid}-l{i}", {{ opacity: 0, duration: 0.4, ease: "power1.in" }}, {nxt - 0.45:.2f});')
    parts.append(f'    <div id="{sid}-k" class="kick" style="color:{sc.get("kick_ink", "rgba(243,237,226,0.86)")}; z-index:5">{html.escape(sc["kick"])}</div>')
    js.append(nk.kick_in(f"#{sid}-k", 0.2))
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def trailer(sc):
    """Official trailer piece, already laid out 9:16 by ffmpeg (sharp band over its own blurred copy); kicker lines swap."""
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, _ = video_tags(sid, m, dur)
    k0 = sc["kicks"][0][1]
    parts = [v, '    <div class="topshade" style="z-index:2; height:440px; background: linear-gradient(to bottom, rgba(0,0,0,0.62), rgba(0,0,0,0))"></div>',
             f'    <div id="{sid}-k" class="kick" style="color:rgba(243,237,226,0.94); text-shadow: 0 0 12px rgba(0,0,0,0.9); z-index:5">{html.escape(k0)}</div>']
    js = [nk.kick_in(f"#{sid}-k", 0.0 if sc["start"] == 0 else 0.15)]
    for t, txt in sc["kicks"][1:]:
        js += [f'tl.to("#{sid}-k", {{ opacity: 0, y: -4, duration: 0.2, ease: "power1.in" }}, {t - 0.2:.2f});',
               f'tl.set("#{sid}-k", {{ textContent: "{txt}", y: 6 }}, {t:.2f});',
               f'tl.to("#{sid}-k", {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, {t:.2f});']
    return nk.comp(sid, DEEP_CSS, "\n".join(parts), "\n    ".join(js), dur)


def bars(sc):
    """US opening weekends: Endgame 2019 $357M, Spider-Man: Brand New Day 2026 $355M, Doomsday forecast up to $400M."""
    sid = sc["id"]
    rows = [("Avengers: Endgame \u00b7 2019", 357, "$357M", False, 0.2),
            ("Spider-Man: Brand New Day \u00b7 2026", 355, "$355M", False, 0.9),
            ("Avengers: Doomsday \u00b7 forecast", 400, "up to $400M", True, 2.9)]
    x0, wmax, y0, gap = 156, 768, 690, 150
    body = [f'    <div class="paperbg"></div>',
            f'    <div id="{sid}-k" class="kick" style="color:#5E554B">{html.escape(sc["kick"])}</div>',
            f'    <div id="{sid}-n" class="num" style="top: 392px; font-size: 200px">$400M</div>',
            f'    <div id="{sid}-s" class="sub" style="top: 600px; font-size: 36px">the highest forecast, against the biggest openings</div>']
    js = [nk.kick_in(f"#{sid}-k"), f'tl.fromTo(["#{sid}-n", "#{sid}-s"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out", stagger: 0.12 }}, 3.0);']
    for i, (lab, v, val, dashed, t) in enumerate(rows):
        y = y0 + i * gap + 60
        w = wmax * v / 400
        style = (f"border: 3px dashed {RED}; background: rgba(196,64,50,0.10);" if dashed else f"background: {'#B4502F' if i == 0 else '#8C7F70'};")
        body.append(f'    <div id="{sid}-lab{i}" class="leg" style="top:{y - 44}px; text-align:left; left:{x0}px; color:#4A4239">{html.escape(lab)}</div>')
        body.append(f'    <div id="{sid}-bar{i}" style="position:absolute; left:{x0}px; top:{y}px; width:{w:.0f}px; height:44px; border-radius:4px; box-sizing:border-box; {style} transform-origin:0 50%"></div>')
        body.append(f'    <div id="{sid}-val{i}" class="leg" style="top:{y + 6}px; left:{x0}px; width:{w - 16:.0f}px; text-align:right; color:{"#F5EEE1" if not dashed else RED}; font-weight:600">{html.escape(val)}</div>')
        js.append(f'tl.fromTo("#{sid}-lab{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t});')
        js.append(f'tl.fromTo("#{sid}-bar{i}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power2.out" }}, {t + 0.1});')
        js.append(f'tl.fromTo("#{sid}-val{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t + 0.8});')
    # the top numbers start hidden until the forecast bar lands
    js.insert(1, f'tl.set(["#{sid}-n", "#{sid}-s"], {{ opacity: 0 }}, 0);')
    return nk.comp(sid, "", "\n".join(body), "\n    ".join(js), sc["dur"])


def num(sc):
    sid = sc["id"]
    a, c, fmt = sc["count"]
    body = f"""    <div class="paperbg"></div>
    <div id="{sid}-k" class="kick" style="color:#5E554B">{html.escape(sc['kick'])}</div>
    <div id="{sid}-n" class="num" style="top: 610px; font-size: 230px">{fmt.format(a)}</div>
    <div id="{sid}-s" class="sub" style="top: 880px">{html.escape(sc['sub'])}</div>"""
    js = [nk.kick_in(f"#{sid}-k"), f'tl.fromTo("#{sid}-n", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 0.3);',
          f'tl.fromTo("#{sid}-s", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {sc["t_num"] + 0.6});']
    js += steps(f"#{sid}-n", a, c, fmt, sc["t_num"])
    return nk.comp(sid, "", body, "\n    ".join(js), sc["dur"])


def end(sc):
    sid = sc["id"]
    css = f"""    .t {{ position: absolute; left: 156px; width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 44px; line-height: 1; letter-spacing: 0.26em; text-indent: 0.26em; color: {INK}; }}
    #{sid}-rule {{ position: absolute; left: {CX - 30}px; top: 842px; width: 60px; height: 2px; background: {RED}; }}
    #{sid}-cta {{ position: absolute; left: 156px; top: 882px; width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-size: 38px; color: rgba(243,237,226,0.62); }}"""
    body = f"""    <div class="darkbg"></div>
    <div id="{sid}-t1" class="t" style="top: 710px">{sc['t1']}</div>
    <div id="{sid}-t2" class="t" style="top: 770px">{sc['t2']}</div>
    <div id="{sid}-rule"></div>
    <div id="{sid}-cta">{sc['cta']}</div>"""
    js = f"""tl.fromTo(["#{sid}-t1", "#{sid}-t2"], {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out", stagger: 0.15 }}, 1.4);
    tl.fromTo("#{sid}-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out" }}, 2.0);
    tl.fromTo("#{sid}-cta", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 2.3);"""
    return nk.comp(sid, css, body, js, sc["dur"])


def main():
    nk.NAME, nk.REEL, nk.PROJ, nk.DUR = NAME, REEL, b.SOCIAL / NAME, DUR
    nk.SCENES, nk.CFG, nk.FOOT = SCENES, CFG, FOOT
    nk.KINDS.update(deep=deep, onscreen=onscreen, trailer=trailer, bars=bars, num=num, end=end)
    light = [(x["start"], x["start"] + x["dur"]) for x in SCENES if x["kind"] in ("bars", "num")]
    nk.glass_captions = lambda: captions_apple.html_for(CFG, nk.b, top=1160, light=light)
    nk.EXTRA_ASSETS.clear()
    nk.build()


if __name__ == "__main__":
    main()
