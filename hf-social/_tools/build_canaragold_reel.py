"""ACVIO story reel: The Night RCB Lost (Canara Bank gold, Managuli) (2026-12-25, PC).
Look (user, 25 Dec: "a bit in different style more intense", "With some background too please"): one huge object at a time,
hard light, black + deep crimson + gold, and a REAL PLACE behind it, dark and out of focus, never empty black.

Voice: VO\\CanaraGold_VO_user_final_v1.wav (Adobe Enhance -> vo_clean --nr 0 -> vo_breaths_pauses), words key "rcbgold" (201).
Plan: 03 Storyboard\\Visual plan_v2.md. Clips: Gemini from the approved ChatGPT stills; r08 bulb = our own 2.5D (light dies on
the word "streetlight"); map = own terrain map (scripts\\prep_rcb_map.py), checked on Google Maps.
Must hold: 59 kg is gross, so r14 shows 40.7 kg net; theories are labelled; no names, faces or logos.

Run:  python -I build_canaragold_reel.py follow     -> hf-social/acvio-canaragold        (Instagram reel)
      python -I build_canaragold_reel.py subscribe  -> hf-social/acvio-canaragold-short  (YouTube Short)
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import build_influencer_reel as inf
import build_gta_reel as gta
import captions_apple2
import cta_glass
import finish_layer

REEL = pathlib.Path(r"S:\ACViO\Reels\Canara Gold - The Night RCB Lost")
FTG = REEL / "Footage"
GPT = REEL / "03 Storyboard" / "GPT References" / "With backgrounds 2026-12-25"
NAME = "acvio-canaragold"
END = 74.9            # end card starts (last word ends 74.28)
DUR = round(END + 7.2, 2)
CTA_AT = END + 1.0
GOLD, RED = "#FFB84A", "#E0263A"
MUSIC = REEL / "Music" / "CanaraGold_score_level_v1.wav"

FOOT = {"ball": FTG / "r01_ball_v1.mp4", "gold": FTG / "r06_gold_v1.mp4", "bulb": FTG / "r08_bulb_v1.mp4",
        "doll": FTG / "r09_doll_v1.mp4", "keys": FTG / "r12_keys_v1.mp4", "mould": FTG / "r14_mould_v1.mp4",
        "necklace": FTG / "r15_necklace_v1.mp4", "cracker": FTG / "r18_cracker_v1.mp4"}
STILL = {"lock": GPT / "GPT_RCB_bank-lock_v1.png", "desk": GPT / "GPT_RCB_police-desk_v1.png",
         "dollstill": GPT / "GPT_RCB_doll-lockers_v2.png", "crackerstill": GPT / "GPT_RCB_cracker-lane_v2.png",
         "stadium": FTG / "plate_stadium_blur_v2.jpg", "map": FTG / "r07_map_karnataka_v2.jpg"}

S = dict
SCENES = [
    S(id="r01", kind="hook", start=0.0, dur=3.3),
    S(id="r02", kind="fuse", start=3.3, dur=2.6),
    S(id="r03", kind="lock", start=5.9, dur=5.3),
    S(id="r04", kind="flip", start=11.2, dur=2.9),
    S(id="r05", kind="flipdate", start=14.1, dur=2.5),
    S(id="r06", kind="gold", start=16.6, dur=3.15),
    S(id="r07a", kind="goldhang", start=19.75, dur=2.05),
    S(id="r07b", kind="mapshot", start=21.8, dur=3.55),
    S(id="r08", kind="bulb", start=25.35, dur=2.95),
    S(id="r09a", kind="doll", start=28.3, dur=3.45),
    S(id="r09b", kind="dollclose", start=31.75, dur=2.3),
    S(id="r10", kind="dollshadow", start=34.05, dur=3.5),
    S(id="r11", kind="oldkey", start=37.55, dur=5.15),
    S(id="r12", kind="twokeys", start=42.7, dur=4.8),
    S(id="r13", kind="discs", start=47.5, dur=5.4),
    S(id="r14", kind="mould", start=52.9, dur=4.1),
    S(id="r15", kind="necklace", start=57.0, dur=6.3),
    S(id="r16", kind="verdict", start=63.3, dur=4.4),
    S(id="r17", kind="runback", start=67.7, dur=3.4),
    S(id="r18", kind="cracker", start=71.1, dur=3.8),
    S(id="r19", kind="endcard", start=END, dur=round(DUR - END, 2)),
]

# whisper -> what was said (the script wins; numbers in digits)
FIXES = {12: "cup.", 13: "For", 19: "they\u2019re", 20: None, 26: "bank.", 27: "And", 35: "loses.", 36: "By", 39: "So", 43: "day.", 44: "And",
         47: "night,", 55: "people\u2019s", 67: "Managuli.", 73: "street light", 87: "a", 116: "theory?", 117: "He", 134: "key maker,",
         147: "gold.", 148: "Melted.", 153: "the customers.", 157: "mother\u2019s"}
GROUPS = [0, 4, 9, 13, 16, 19, 24, 27, 31, 34, 36, 39, 44, 48, 52, 53, 58, 63, 68, 72, 74, 79, 82, 86, 89, 94, 97, 99, 103, 108, 112,
          114, 117, 122, 125, 128, 133, 135, 137, 141, 144, 148, 149, 152, 154, 157, 159, 163, 167, 170, 173, 177, 181, 186, 189, 191, 195, 199]

CSS = inf.HERO_CSS + f"""
    .cam {{ position: absolute; inset: 0; transform-origin: 0 0; }}
    .full {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    .shade {{ position: absolute; inset: 0; }}
    .gold {{ background: linear-gradient(180deg, #FFF1C9 0%, #FFCF73 38%, {GOLD} 62%, #B66A16 100%); -webkit-background-clip: text; background-clip: text;
      color: transparent; text-shadow: none; padding-bottom: .25em; filter: drop-shadow(0 4px 18px rgba(0,0,0,.6)); }}
    .kb {{ display: inline-block; padding: 13px 20px 13px 26px; border-radius: 12px; background: rgba(10,7,8,.78); box-shadow: 0 0 0 1.5px rgba(255,184,74,.38); text-indent: 0; }}
    .kick {{ text-indent: 0; }}
    .lab {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Poppins", sans-serif; font-weight: 600; font-size: 40px; line-height: 1.2;
      color: #fff; text-shadow: 0 0 18px rgba(0,0,0,.9), 0 2px 6px rgba(0,0,0,.6); }}"""


def cam(sid, s0, fx0, fy0, s1, fx1, fy1, dur, at=0.0, tx=540, ty=760, ease="sine.inOut", first=True):
    """Move the picture so point (fx, fy) of it sits on (tx, ty) at zoom s, never showing an edge."""
    def pos(s, fx, fy):
        return (min(0, max(1080 - 1080 * s, tx - s * fx)), min(0, max(1920 - 1920 * s, ty - s * fy)))
    a, b = pos(s0, fx0, fy0), pos(s1, fx1, fy1)
    return (f'tl.fromTo("#{sid}-cam", {{ scale: {s0}, x: {a[0]:.1f}, y: {a[1]:.1f} }}, {{ scale: {s1}, x: {b[0]:.1f}, y: {b[1]:.1f}, '
            f'duration: {dur:.2f}, ease: "{ease}"{"" if first else ", immediateRender: false"} }}, {at});')


def vid(sid, m, dur, ms=0.0, extra=""):
    v, _ = dm.video_tags(sid, m, dur, ms)
    return f'    <div id="{sid}-cam" class="cam" style="z-index:1">\n{v}\n{extra}    </div>'


def still(sid, name):
    src = STILL[name]
    rel = f"assets/media/{src.name}"
    nk.EXTRA_ASSETS.append((src, rel))
    return f'<img class="full" src="{rel}" alt="">'


def pic(sid, name, extra=""):
    return f'    <div id="{sid}-cam" class="cam" style="z-index:1">{still(sid, name)}{extra}</div>'


def shade(css, z=2, sid=""):
    i = f'id="{sid}" ' if sid else ""
    return f'    <div {i}class="shade" style="z-index:{z}; {css}"></div>'


TOP = shade("background: linear-gradient(to bottom, rgba(0,0,0,.62) 0px, rgba(0,0,0,0) 620px)")


def kick(sid, text, t, out=None, nudge=0):
    js = [nk.kick_in(f"#{sid}-k", t)]
    if out:
        js.append(f'tl.to("#{sid}-k", {{ opacity: 0, duration: .25 }}, {out});')
    return f'    <div id="{sid}-k" class="kick" style="z-index:5; opacity:0; color:#fff; text-shadow:none"><span class="kb" style="position:relative; left:{nudge}px">{html.escape(text)}</span></div>', "\n    ".join(js)


def page(sid, parts, js, dur, css=""):
    return nk.comp(sid, CSS + css, "\n".join(parts), "\n    ".join(js), dur)


def hook(sc):
    sid, d = sc["id"], sc["dur"]
    parts = [vid(sid, "ball", d), shade("background: linear-gradient(to bottom, rgba(0,0,0,0) 700px, rgba(0,0,0,.72) 940px, rgba(0,0,0,.80) 1300px, rgba(0,0,0,.35) 1920px)"),
             f'    <div id="{sid}-t" style="position:absolute; inset:0; z-index:4"><div class="pop" style="top:868px; margin-left:-2px; font-size:124px">RCB must win</div>'
             f'<div class="pop" style="top:992px; font-size:124px">tonight.</div></div>']
    return page(sid, parts, [cam(sid, 1.0, 540, 800, 1.05, 540, 760, d), f'tl.fromTo("#{sid}-t", {{ scale: 1 }}, {{ scale: 1.025, duration: {d}, ease: "none", transformOrigin: "540px 990px" }}, 0);'], d)


def fuse(sc):
    sid, d = sc["id"], sc["dur"]
    parts = [vid(sid, "ball", d, 5.0), shade("background: radial-gradient(ellipse 75% 45% at 50% 40%, rgba(0,0,0,0) 40%, rgba(0,0,0,.55) 100%)"),
             shade(f"background: radial-gradient(circle at 540px 720px, rgba(255,190,90,.75) 0%, rgba(255,90,20,.28) 28%, rgba(0,0,0,0) 60%); mix-blend-mode: screen; opacity: 0", 3, f"{sid}-fl")]
    js = [cam(sid, 1.2, 672, 660, 1.62, 552, 765, d, ty=720, ease="power2.in"),
          f'tl.to("#{sid}-fl", {{ opacity: 1, duration: .34, ease: "power3.in" }}, {d - .36:.2f});']
    return page(sid, parts, js, d)


def lock(sc):
    """The firecracker noise as gold rings that spread over the bank's lock."""
    sid, d = sc["id"], sc["dur"]
    bursts = [0.05, 1.55, 3.12, 3.5, 3.85, 4.2, 4.5]           # 9.01 "and all that noise would cover them"
    rings, js = [], [cam(sid, 1.0, 536, 648, 1.16, 536, 648, d, ty=700)]
    for i, t in enumerate(bursts):
        big = i >= 2
        rings.append(f'<circle id="{sid}-c{i}" cx="540" cy="700" r="60" fill="none" stroke="{GOLD}" stroke-width="{5 if big else 3}" opacity="0"/>')
        js.append(f'tl.fromTo("#{sid}-c{i}", {{ attr: {{ r: 90 }}, opacity: {.85 if big else .4} }}, {{ attr: {{ r: 1150 }}, opacity: 0, duration: {1.25 if big else 1.6}, ease: "power2.out", immediateRender: false }}, {t});')
        js.append(f'tl.fromTo("#{sid}-fl", {{ opacity: {.95 if big else .5} }}, {{ opacity: .12, duration: .32, ease: "power2.out", immediateRender: false }}, {t});')
    k, kj = kick(sid, "ACCORDING TO POLICE", 0.15)
    parts = [pic(sid, "lock"), TOP,
             shade("background: radial-gradient(circle at 1010px 400px, rgba(255,196,96,.62) 0%, rgba(255,120,30,.22) 26%, rgba(0,0,0,0) 58%); mix-blend-mode: screen; opacity:.12", 3, f"{sid}-fl"),
             f'    <svg style="position:absolute; inset:0; z-index:3; mix-blend-mode:screen; filter: drop-shadow(0 0 14px rgba(255,150,40,.9))" width="1080" height="1920" viewBox="0 0 1080 1920">{"".join(rings)}</svg>', k]
    return page(sid, parts, js + [kj], d)


FLIP_CSS = f"""
    .tile {{ position: absolute; top: 470px; width: 400px; height: 560px; perspective: 1400px; }}
    .half {{ position: absolute; left: 0; width: 400px; height: 279px; overflow: hidden; background: linear-gradient(180deg, #26080c 0%, #14060a 100%);
      box-shadow: inset 0 0 0 2px rgba(224,38,58,.55), inset 0 0 60px rgba(224,38,58,.30); }}
    .hu {{ top: 0; border-radius: 34px 34px 0 0; transform-origin: 50% 100%; }}
    .hd {{ top: 281px; border-radius: 0 0 34px 34px; transform-origin: 50% 0; }}
    .dg {{ position: absolute; left: 0; width: 400px; height: 560px; line-height: 560px; text-align: center; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 440px;
      letter-spacing: 0; color: #fff; }}
    .hu .dg {{ top: 0; }} .hd .dg {{ top: -281px; }}"""


DGN = {"0": (0, 10), "2": (-2, 12), "3": (3, 9), "4": (-2, 4.5)}        # measured: puts each digit's ink on its tile's centre


def tile(tid, left, a, b, t):
    """Split-flap tile that turns from a to b at time t (b None = it doesn't turn)."""
    h = lambda cls, i, txt, z: f'<div id="{tid}-{i}" class="half {cls}" style="z-index:{z}"><div class="dg" style="margin:{DGN[txt][1]}px 0 0 {DGN[txt][0]}px">{txt}</div></div>'
    if b is None:
        return f'<div class="tile" style="left:{left}px">{h("hu", "a", a, 1)}{h("hd", "b", a, 1)}</div>', []
    m = (f'<div class="tile" style="left:{left}px">{h("hu", "a", b, 1)}{h("hd", "b", a, 1)}{h("hu", "c", a, 3)}{h("hd", "d", b, 3)}</div>')
    return m, [f'tl.set("#{tid}-d", {{ rotationX: 90, opacity: 0 }}, 0);',
               f'tl.to("#{tid}-c", {{ rotationX: -90, duration: .16, ease: "power2.in" }}, {t:.2f});',
               f'tl.set("#{tid}-c", {{ opacity: 0 }}, {t + .16:.2f});', f'tl.set("#{tid}-d", {{ opacity: 1 }}, {t + .16:.2f});',
               f'tl.to("#{tid}-d", {{ rotationX: 0, duration: .30, ease: "bounce.out" }}, {t + .16:.2f});']


def flip(sc):
    sid, d = sc["id"], sc["dur"]
    a, ja = tile(f"{sid}-t1", 120, "0", "4", 1.08)
    b, jb = tile(f"{sid}-t2", 560, "0", "2", 1.30)
    parts = [pic(sid, "stadium"), shade("background: radial-gradient(ellipse 95% 62% at 50% 42%, rgba(60,0,8,.12) 0%, rgba(0,0,0,.45) 100%)"),
             f'    <div class="lab" style="top:396px; margin-left:-1px; z-index:4">RCB lost by</div>', f'    <div id="{sid}-w" style="position:absolute; inset:0; z-index:4">{a}{b}</div>',
             f'    <div class="lab" style="top:1056px; z-index:4">runs</div>',
             shade(f"background: radial-gradient(circle at 540px 750px, rgba(224,38,58,.55), rgba(0,0,0,0) 62%); mix-blend-mode: screen; opacity:0", 3, f"{sid}-fl")]
    js = [cam(sid, 1.0, 540, 800, 1.06, 540, 800, d), *ja, *jb,
          f'tl.fromTo("#{sid}-fl", {{ opacity: 0 }}, {{ opacity: 1, duration: .08 }}, 1.52);', f'tl.to("#{sid}-fl", {{ opacity: .15, duration: .9, ease: "power2.out" }}, 1.60);']
    return page(sid, parts, js, d, FLIP_CSS)


def flipdate(sc):
    sid, d = sc["id"], sc["dur"]
    a, _ = tile(f"{sid}-t1", 120, "2", None, 0)
    b, jb = tile(f"{sid}-t2", 560, "3", "4", 1.80)
    parts = [pic(sid, "stadium"), shade("background: linear-gradient(180deg, rgba(4,8,20,.62), rgba(4,8,20,.48) 50%, rgba(0,0,0,.66))"),
             f'    <div style="position:absolute; inset:0; z-index:4">{a}{b}</div>', '    <div class="lab" style="top:1056px; z-index:4">May 2025</div>']
    return page(sid, parts, [cam(sid, 1.06, 540, 800, 1.1, 540, 800, d), *jb], d, FLIP_CSS)


def gold(sc):
    sid, d = sc["id"], sc["dur"]
    parts = [vid(sid, "gold", d, 0.0), shade("background: linear-gradient(to bottom, rgba(0,0,0,.72) 0px, rgba(0,0,0,.45) 520px, rgba(0,0,0,0) 820px)"),
             f'    <div id="{sid}-n" class="pop" style="top:300px; margin-left:-6.5px; font-size:290px; z-index:4; opacity:0">59 kg</div>']
    js = [cam(sid, 1.0, 540, 960, 1.08, 540, 1000, d), f'tl.fromTo("#{sid}-n", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, .02);',
          f'tl.fromTo("#{sid}-n", {{ scale: 1 }}, {{ scale: 1.04, duration: 1.9, ease: "none" }}, .02);',
          f'tl.to("#{sid}-n", {{ opacity: 0, y: -90, duration: .5, ease: "power2.in" }}, 2.14);']      # 18.76 "disappears"
    return page(sid, parts, js, d)


def goldhang(sc):
    sid, d = sc["id"], sc["dur"]
    return page(sid, [vid(sid, "gold", d, 6.6), shade("background: radial-gradient(ellipse 80% 50% at 50% 42%, rgba(0,0,0,0) 45%, rgba(0,0,0,.6) 100%)")],
                [cam(sid, 1.42, 560, 760, 1.5, 560, 700, d, ty=720, ease="none")], d)


def mapshot(sc):
    """Karnataka on real terrain, Managuli = the red pulsing dot; its name in a solid box card."""
    sid, d = sc["id"], sc["dur"]
    css = f"""
    .dot {{ position: absolute; left: 527px; top: 687px; width: 26px; height: 26px; border-radius: 50%; background: {RED}; box-shadow: 0 0 0 4px rgba(255,255,255,.92), 0 0 26px rgba(224,38,58,.95); }}
    .ring {{ position: absolute; left: 518px; top: 678px; width: 44px; height: 44px; border-radius: 50%; border: 3px solid {RED}; box-sizing: border-box; opacity: 0; }}
    .mc {{ padding: 22px 46px 24px; border-radius: 22px; background: #14100e; box-shadow: 0 0 0 2px rgba(255,184,74,.55), 0 24px 60px rgba(0,0,0,.6); text-align: center; }}
    .mn {{ font-family: "Poppins", sans-serif; font-weight: 700; font-size: 76px; line-height: 1.05; color: #fff; }}
    .ms {{ margin-top: 6px; font-family: "Poppins", sans-serif; font-weight: 600; font-size: 34px; color: {GOLD}; }}"""
    js = [cam(sid, 1.0, 540, 700, 1.75, 540, 700, d, ty=700, ease="power2.inOut"),
          f'tl.fromTo("#{sid}-d", {{ scale: 0 }}, {{ scale: 1, duration: .35, ease: "back.out(2)" }}, .75);']
    for i, t in enumerate((1.1, 2.3)):
        js.append(f'tl.fromTo("#{sid}-p{i}", {{ scale: .5, opacity: .9 }}, {{ scale: 2.2, opacity: 0, duration: 1.2, ease: "power1.out", immediateRender: false }}, {t});')
    js.append(f'tl.fromTo("#{sid}-c", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, 2.0);')   # 24.25 "Managuli"
    parts = [pic(sid, "map"), f'    <div style="position:absolute; inset:0; z-index:4"><div id="{sid}-p0" class="ring"></div><div id="{sid}-p1" class="ring"></div><div id="{sid}-d" class="dot"></div></div>',
             f'    <div class="pillw" style="top:772px; z-index:5"><div id="{sid}-c" class="mc" style="opacity:0"><div class="mn">Managuli</div><div class="ms">Karnataka</div></div></div>']
    return page(sid, parts, js, d, css)


def bulb(sc):
    sid, d = sc["id"], sc["dur"]
    css = f"""
    .rec {{ display: flex; align-items: center; gap: 20px; }} .rec i {{ width: 24px; height: 24px; border-radius: 50%; background: {RED}; box-shadow: 0 0 18px {RED}; }}"""
    parts = [vid(sid, "bulb", d), f'    <div class="pillw" style="top:1010px; z-index:4"><div id="{sid}-a" class="pill gl rec" style="opacity:0"><i></i>REC</div></div>',
             f'    <div class="pillw" style="top:1010px; z-index:4"><div id="{sid}-b" class="pill gl" style="opacity:0">No recording</div></div>']
    js = [f'tl.fromTo("#{sid}-cam", {{ scale: 1 }}, {{ scale: 1.0, duration: {d} }}, 0);',
          f'tl.fromTo("#{sid}-a", {{ opacity: 0 }}, {{ opacity: 1, duration: .3 }}, .3);', f'tl.to("#{sid}-a", {{ opacity: 0, duration: .12 }}, 2.28);',
          f'tl.fromTo("#{sid}-b", {{ opacity: 0 }}, {{ opacity: 1, duration: .15 }}, 2.38);']
    return page(sid, parts, js, d, css)


def doll(sc):
    sid, d = sc["id"], sc["dur"]
    return page(sid, [vid(sid, "doll", d)], [cam(sid, 1.22, 525, 1010, 1.12, 525, 1000, d, ty=850)], d)


def dollclose(sc):
    sid, d = sc["id"], sc["dur"]
    return page(sid, [pic(sid, "dollstill"), shade("background: radial-gradient(ellipse 75% 42% at 50% 40%, rgba(0,0,0,0) 45%, rgba(0,0,0,.62) 100%)")],
                [cam(sid, 1.75, 523, 1000, 1.86, 523, 995, d, ty=760, ease="none")], d)


def dollshadow(sc):
    sid, d = sc["id"], sc["dur"]
    k, kj = kick(sid, "POLICE THEORY", .25, nudge=-1)
    return page(sid, [vid(sid, "doll", d, 4.0), shade("background: linear-gradient(to bottom, rgba(0,0,0,.35) 0px, rgba(0,0,0,0) 420px)"), k],
                [cam(sid, 1.0, 540, 960, 1.12, 540, 640, d, ty=700), kj], d)


HALF = "background: linear-gradient(to right, rgba(0,0,0,0) 30%, rgba(0,0,0,.30) 42%, rgba(0,0,0,.74) 53%, rgba(0,0,0,.93) 64%, rgba(0,0,0,.97) 100%)"


def oldkey(sc):
    sid, d = sc["id"], sc["dur"]
    k, kj = kick(sid, "ARRESTED, NOT CONVICTED", 2.0)
    return page(sid, [vid(sid, "keys", d, 4.6), shade(HALF), TOP, k], [cam(sid, 1.0, 540, 700, 1.05, 540, 700, d), kj], d)


def twokeys(sc):
    """The second key comes out of the dark on "He got the keys copied" (43.53)."""
    sid, d = sc["id"], sc["dur"]
    k, kj = kick(sid, "THE POLICE THEORY", .15)
    return page(sid, [vid(sid, "keys", d, .9), shade(HALF, 2, f"{sid}-h"), TOP, k],
                [cam(sid, 1.0, 540, 700, 1.02, 540, 700, d), f'tl.to("#{sid}-h", {{ opacity: 0, duration: .9, ease: "power2.inOut" }}, .85);', kj], d)


ICON = {6: '<g transform="rotate(-45 50 50)"><circle cx="50" cy="28" r="14"/><path d="M50 42V80M50 66H62M50 78H60"/></g>',          # key
        7: '<path d="M56 18L32 54H50L44 82L68 46H50Z" stroke-linejoin="round"/>',                                                 # electricity
        8: '<path d="M50 32C42 25 30 25 22 28V74C30 71 42 71 50 78C58 71 70 71 78 74V28C70 25 58 25 50 32ZM50 32V78" stroke-linejoin="round"/>'}   # book


def discs(sc):
    """15 arrests = 15 discs; 3 light up as they are named."""
    sid, d = sc["id"], sc["dur"]
    css = f"""
    .disc {{ position: absolute; width: 132px; height: 132px; border-radius: 50%; background: radial-gradient(circle at 38% 30%, #8a6132 0%, #5b3a1b 45%, #2c1a0c 100%);
      box-shadow: 0 16px 26px rgba(0,0,0,.65), inset 0 0 0 3px rgba(255,200,120,.35), inset 0 0 0 12px rgba(0,0,0,.18); }}
    .lit {{ position: absolute; inset: 0; border-radius: 50%; opacity: 0; background: radial-gradient(circle at 38% 30%, #FFF0C0 0%, #FFC65C 42%, #C27A1E 100%);
      box-shadow: 0 0 60px rgba(255,170,60,.75), inset 0 0 0 4px rgba(255,255,255,.45); }}
    .disc svg {{ position: absolute; inset: 14px; width: 104px; height: 104px; fill: none; stroke: #2a1503; stroke-width: 6; stroke-linecap: round; opacity: 0; }}"""
    cells, js = [], [cam(sid, 1.0, 540, 700, 1.06, 540, 700, d)]
    for i in range(15):
        c, r = i % 5, i // 5
        x, y = 540 - (5 * 132 + 4 * 26) // 2 + c * 158, 664 + r * 154
        ic = f'<svg id="{sid}-i{i}" viewBox="0 0 100 100">{ICON[i]}</svg>' if i in ICON else ""
        cells.append(f'<div id="{sid}-d{i}" class="disc" style="left:{x}px; top:{y}px; opacity:0"><div id="{sid}-l{i}" class="lit"></div>{ic}</div>')
        js.append(f'tl.fromTo("#{sid}-d{i}", {{ opacity: 0, y: -170, scale: 1.25 }}, {{ opacity: 1, y: 0, scale: 1, duration: .28, ease: "power3.in" }}, {.10 + i * .075:.3f});')
    for i, t in ((6, 1.85), (7, 2.80), (8, 3.98)):          # key maker 49.32, electrician 50.27, guest lecturer 51.45
        js.append(f'tl.to("#{sid}-l{i}", {{ opacity: 1, duration: .22 }}, {t});'); js.append(f'tl.to("#{sid}-i{i}", {{ opacity: 1, duration: .22 }}, {t});')
        js.append(f'tl.fromTo("#{sid}-d{i}", {{ scale: 1 }}, {{ scale: 1.12, duration: .28, ease: "back.out(2)", immediateRender: false }}, {t});')
    parts = [pic(sid, "desk"), shade("background: linear-gradient(to bottom, rgba(0,0,0,.45), rgba(0,0,0,.30) 50%, rgba(0,0,0,.5))"),
             f'    <div id="{sid}-n" class="pop" style="top:318px; font-size:220px; z-index:4">15</div>', '    <div class="lab" style="top:552px; z-index:4">arrests</div>',
             f'    <div style="position:absolute; inset:0; z-index:4">{"".join(cells)}</div>']
    js.append(f'tl.fromTo("#{sid}-n", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, .1);')
    return page(sid, parts, js, d, css)


def mould(sc):
    sid, d = sc["id"], sc["dur"]
    parts = [vid(sid, "mould", d, 5.2), shade("background: linear-gradient(to bottom, rgba(0,0,0,.70) 0px, rgba(0,0,0,.45) 560px, rgba(0,0,0,0) 800px)"),
             f'    <div id="{sid}-n" style="position:absolute; inset:0; z-index:4; opacity:0"><div class="lab" style="top:300px">Found, melted</div>'
             f'<div class="pop gold" style="top:350px; font-size:230px">39 kg</div></div>',
             f'    <div id="{sid}-s" class="lab" style="top:614px; z-index:4; opacity:0">of 40.7 kg net weight stolen</div>']
    js = [cam(sid, 1.06, 540, 1100, 1.0, 540, 1100, d), f'tl.fromTo("#{sid}-n", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, 1.12);',
          f'tl.fromTo("#{sid}-s", {{ opacity: 0 }}, {{ opacity: 1, duration: .4 }}, 1.75);']
    return page(sid, parts, js, d)


def necklace(sc):
    """Close on the necklace; pulls back on "a gold bar" (61.36): its shadow is a bar."""
    sid, d = sc["id"], sc["dur"]
    js = [cam(sid, 1.42, 540, 560, 1.36, 540, 560, 3.7, ty=620, ease="none"), cam(sid, 1.36, 540, 560, 1.0, 540, 620, 1.5, at=3.7, ty=620, ease="power2.inOut", first=False)]
    return page(sid, [vid(sid, "necklace", d)], js, d)


def verdict(sc):
    sid, d = sc["id"], sc["dur"]
    parts = [vid(sid, "necklace", d, 5.4), shade("inset:auto; left:0; top:-1100px; width:1080px; height:3020px; background: linear-gradient(to top, rgba(0,0,0,.94) 0%, rgba(0,0,0,.90) 58%, rgba(0,0,0,.45) 76%, rgba(0,0,0,0) 100%)", 2, f"{sid}-b"),
             f'    <div id="{sid}-t" style="position:absolute; inset:0; z-index:4; opacity:0"><div class="pop" style="top:560px; margin-left:-2.5px; font-size:116px">No verdict</div>'
             f'<div class="pop" style="top:684px; font-size:116px">found yet</div></div>',
             f'    <div id="{sid}-s" class="lab" style="top:856px; z-index:4; opacity:0; color:{GOLD}">Still an allegation</div>']
    js = [f'tl.fromTo("#{sid}-b", {{ y: 1700 }}, {{ y: 0, duration: 1.0, ease: "power2.out" }}, 0);',
          f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: .5, ease: "power3.out" }}, .55);',
          f'tl.fromTo("#{sid}-s", {{ opacity: 0 }}, {{ opacity: 1, duration: .4 }}, 2.45);']
    return page(sid, parts, js, d)


def runback(sc):
    """The whole plan runs backwards: mould, two keys, doll, bulb, gold, ball."""
    sid, d = sc["id"], sc["dur"]
    cuts = [("mould", 0.0, .6, 1.0), ("keys", .6, .55, 1.0), ("doll", 1.15, .55, 1.0), ("bulb", 1.70, .55, .2), ("gold", 2.25, .55, 3.0), ("ball", 2.80, d - 2.80, 1.0)]
    vs, js = [], []
    for i, (m, a, du, ms) in enumerate(cuts):
        vs.append(f'<div id="{sid}-c{i}" class="cam" style="transform-origin:540px 760px"><video id="{sid}-v{i}" class="clip" src="assets/media/{m}.mp4" data-start="{a}" data-duration="{du:.2f}" data-media-start="{ms}" '
                  f'data-track-index="0" muted playsinline style="position:absolute; left:-4px; top:0; width:1088px; height:1920px"></video></div>')
        js.append(f'tl.fromTo("#{sid}-c{i}", {{ scale: 1.22 }}, {{ scale: 1.04, duration: {du:.2f}, ease: "power2.out", immediateRender: false }}, {a});')
        if i:
            js.append(f'tl.fromTo("#{sid}-fl", {{ opacity: .5 }}, {{ opacity: 0, duration: .18, ease: "power2.out", immediateRender: false }}, {a});')
    parts = ['    <div style="position:absolute; inset:0; z-index:1">' + "\n".join(vs) + "</div>", shade("background:#B3121D; mix-blend-mode: screen; opacity:0", 3, f"{sid}-fl")]
    return page(sid, parts, js, d)


def cracker(sc):
    sid, d = sc["id"], sc["dur"]
    return page(sid, [vid(sid, "cracker", d)], [f'tl.fromTo("#{sid}-cam", {{ scale: 1 }}, {{ scale: 1.0, duration: {d} }}, 0);'], d)


def endcard(sc):
    sid, d = sc["id"], sc["dur"]
    parts = [pic(sid, "crackerstill"), shade("background: linear-gradient(to bottom, rgba(0,0,0,.72), rgba(0,0,0,.80) 45%, rgba(0,0,0,.72))"),
             f'    <div id="{sid}-t" class="pop" style="top:590px; font-size:112px; z-index:4; opacity:0"><div>The night</div><div>RCB lost.</div></div>',
             f'    <div id="{sid}-l" class="lab" style="top:1070px; z-index:4; opacity:0; font-size:36px; color:rgba(255,255,255,.72)">Managuli, Karnataka \u00b7 May 2025</div>']
    js = [cam(sid, 1.04, 540, 960, 1.09, 540, 960, d), f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: .8, ease: "power2.out" }}, .15);',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0 }}, {{ opacity: 1, duration: .6 }}, .6);']
    return page(sid, parts, js, d)


def build(cta=None):
    name = NAME + ("-short" if cta == "subscribe" else "")
    gta.CSS = CSS
    nk.NAME, nk.DUR = name, DUR
    nk.PROJ = nk.b.SOCIAL / name
    nk.FONTS = nk.b.FONTS + inf.POP_CSS
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG.clear()
    music = MUSIC if MUSIC.exists() else gta.MUSIC_TMP
    nk.CFG.update(vo="rcbgold", dur=DUR, vo_path=str(REEL / "VO" / "CanaraGold_VO_user_final_v1.wav"),
                  words_json=str(REEL / "VO" / "CanaraGold_VO_user_final_v1_words.json"), music_path=str(music), music_fade=2.0,
                  steady_music_db=-12, fixes=FIXES, groups=GROUPS, music_eq_extra="highpass=f=75:poles=2,highpass=f=75:poles=2,equalizer=f=2000:t=q:w=1.2:g=-2",
                  **({"music_gap_lu": 11} if MUSIC.exists() else {}))
    nk.KINDS.update({k: globals()[k] for k in {s["kind"] for s in SCENES}})
    nk.EXTRA_ASSETS.clear()
    nk.EXTRA_ASSETS += [(inf.POP / "Poppins-Bold.ttf", "assets/fonts/Poppins-Bold.ttf"), (inf.POP / "Poppins-SemiBold.ttf", "assets/fonts/Poppins-SemiBold.ttf")]
    nk.glass_captions = lambda: captions_apple2.html_for(nk.CFG, nk.b, top=1160, nudges=captions_apple2.load_nudges(NAME))
    nk.build()
    print("music:", music.name)
    if cta:
        cta_glass.inject_ready(nk.PROJ, kind=cta, start=round(CTA_AT, 2))
    finish_layer.apply(nk.PROJ, SCENES, leak_cuts=[5.9, 16.6, 52.9], quiet=["r07b", "r16", "r18", "r19"])


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
