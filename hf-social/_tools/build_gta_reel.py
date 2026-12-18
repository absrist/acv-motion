"""ACVIO reel: GTA VI didn't just break records, it moved everyone else's calendar (2026-12-18).
Same look as build_influencer_reel.py: Apple-keynote style, Poppins Bold hero words, Liquid Glass captions, ready glass CTA.

Voice: VO\\GTA_VO_user_v1.wav = "GTA VI VO.wav" -> Adobe Enhance Speech -> vo_clean.py --nr 0 -> vo_breaths_pauses.py;
word times from whisper large-v3 (VO\\GTA_VO_user_v1_words.json).
Footage: ComfyUI LTX portrait clips (output\\gta\\t2v) + official Rockstar trailer pieces laid out 9:16 by prep_gta_footage.py
(Footage\\GTA_*_v1.mp4: real logo card, real "November 19, 2026" card, Vice City shots).

Shot list (tool per shot):
 g01 0.0  lockup  ComfyUI (store)        + HyperFrames title      "The game that moved the calendar"
 g02 5.4  band    Trailer (logo card)                              Grand Theft Auto VI
 g03 7.8  dates   Trailer (blurred city) + HyperFrames glass card  Fall 2025 -> May 26, 2026 -> Nov 19, 2026
 g04 13.3 hero    Trailer (aerial)                                 nobody launches next to it
 g05 17.9 hero    ComfyUI (boardroom)                              publishers wait
 g06 23.6 band    Trailer (Nov 19 card)  + glass pill              September: packed
 g07 28.7 hero    Trailer (sunset dock)                            the funny part
 g08 32.3 hero    ComfyUI (highway)      + Poppins hero            1 day
 g09 38.8 hero    Trailer (street)       + count-up                $3.79B
 g10 43.5 hero    Trailer (beach, bike)  + count-up                39M+
 g11 49.6 hero    ComfyUI (swamp)        + Poppins hero            PC / still waiting
 g12 55.0 hero    ComfyUI (beach night)                            the calendar line
 g13 61.5 endcard HyperFrames                                      + ready glass Follow / Subscribe

Run:  python -I build_gta_reel.py follow     -> hf-social/acvio-gta        (Instagram reel)
      python -I build_gta_reel.py subscribe  -> hf-social/acvio-gta-short  (YouTube Short)
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import build_influencer_reel as inf
import captions_apple2
import cta_glass

REEL = pathlib.Path(r"S:\ACViO\Reels\GTA VI - The Calendar")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\gta\t2v")
FTG = REEL / "Footage"
NAME = "acvio-gta"
DUR = 68.7
END = 61.5           # end card starts
CTA_AT = END + 1.0   # ready glass button (6.1 s, tap at 1.7 s)
PINK = "#ff8fbf"
MUSIC = REEL / "Music" / "GTA_score_level_v1.wav"   # user's Suno pick, levelled to about -18.8 LUFS
MUSIC_TMP = pathlib.Path(r"C:\Users\ACV\AppData\Local\Temp\claude\s\171988934443\scratchpad\silence75.wav")


def ltx(shot):
    fs = sorted(T2V.glob(f"GTA_{shot}_takeA_raw_*.mp4"))
    assert fs, shot
    return fs[-1]


FOOT = {"store": ltx("game_store_midnight"), "boardroom": ltx("empty_boardroom_city"), "highway": ltx("highway_dusk"),
        "swamp": ltx("swamp_dawn"), "vicenight": ltx("vice_beach_night"),
        **{k: FTG / f"GTA_{k}_v1.mp4" for k in ("logo", "cityblur", "island", "nov19", "sunset", "street", "beach")}}

S = dict
SCENES = [
    S(id="g01", kind="lockup", start=0.0, dur=5.4, media="store"),
    S(id="g02", kind="band", start=5.4, dur=2.4, media="logo", kick="ROCKSTAR GAMES"),
    S(id="g03", kind="dates", start=7.8, dur=5.5, media="cityblur", kick="THE DATE KEPT MOVING", t_rows=(0.3, 1.4, 3.2)),
    S(id="g04", kind="hero", start=13.3, dur=4.6, media="island", kick="NOBODY LAUNCHES NEXT TO IT"),
    S(id="g05", kind="hero", start=17.9, dur=5.7, media="boardroom", kick="PUBLISHERS \u00b7 WAITING"),
    S(id="g06", kind="band", start=23.6, dur=5.1, media="nov19", pill="September: packed", pill_top=988, t_pill=2.25),
    S(id="g07", kind="hero", start=28.7, dur=3.6, media="sunset", kick="THE FUNNY PART"),
    S(id="g08", kind="hero", start=32.3, dur=6.5, media="highway", kick="THE GAME AWARDS \u00b7 CUT-OFF 20 NOV", kick_nudge=-2.5,
      big="1 day", nudge=-5, big_top=520, big_size=230, t_big=1.15, pill="before the cut-off", pill_top=800, t_pill=2.45),
    S(id="g09", kind="hero", start=38.8, dur=4.7, media="street", kick="ROCKSTAR \u00b7 DAY 1",
      big="$3.79B", nudge=-3, big_top=540, big_size=220, t_big=1.75, count=(0, 3.79, "${:.2f}B"), pill="in sales, on day 1", pill_top=810, t_pill=3.0),
    S(id="g10", kind="hero", start=43.5, dur=6.1, media="beach", kick="SONY \u00b7 PS5",
      big="39M+", big_top=540, big_size=240, t_big=1.25, count=(0, 39, "{:.0f}M+"), pill="players in 4 days", pill_top=830, t_pill=3.0),
    S(id="g11", kind="hero", start=49.6, dur=5.4, media="swamp", kick="AND ON PC?",
      big="PC", nudge=-5, big_top=520, big_size=260, t_big=0.75, pill="still waiting", pill_top=830, t_pill=3.2),
    S(id="g12", kind="hero", start=55.0, dur=6.5, media="vicenight", kick="GTA VI \u00b7 19 NOV 2026"),
    S(id="g13", kind="endcard", start=END, dur=round(DUR - END, 2)),
]

FIXES = {3: "2", 16: "VI.", 82: "1", 92: "1", 101: "$3.79", 102: None, 103: "billion,", 106: "1.", 120: "4", 130: "VI"}
GROUPS = [0, 5, 9, 13, 17, 20, 23, 25, 29, 33, 39, 42, 45, 49, 52, 57, 61, 63, 65, 67, 72, 75, 79, 84, 87, 92, 94, 99, 101, 104,
          107, 111, 114, 118, 122, 125, 128, 131, 135, 137]

CSS = inf.HERO_CSS + f"""
    .accent {{ color: {PINK}; }}"""


def hero(sc):
    """inf.hero plus a count-up on the big number. nudge = left shift from the measured ink centre (2026-12-18: 1 day +5, $3.79B +3, PC +5 px)."""
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, f = dm.video_tags(sid, m, dur, sc.get("ms", 0.0))
    parts, js = [v, '    <div class="topshade" style="z-index:2"></div>'], []
    if sc.get("big"):
        first = sc["count"][2].format(sc["count"][0]) if sc.get("count") else sc["big"]
        parts.append(f'    <div id="{sid}-big" class="pop" style="top:{sc["big_top"]}px; left:{sc.get("nudge", 0)}px; font-size:{sc["big_size"]}px; '
                     f'z-index:2; opacity:0; font-variant-numeric: tabular-nums">{html.escape(first)}</div>')
        tb = sc["t_big"]
        js.append(f'tl.fromTo("#{sid}-big", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.9, ease: "power2.out" }}, {tb});')
        js.append(f'tl.fromTo("#{sid}-big", {{ scale: 1 }}, {{ scale: 1.04, duration: {dur - tb:.2f}, ease: "none" }}, {tb});')
        if sc.get("count"):
            a, c, fmt = sc["count"]
            js += dm.steps(f"#{sid}-big", a, c, fmt, tb, dur=1.3)
    if f:
        parts.append(f)
    if sc.get("pill"):
        parts.append(f'    <div class="pillw" style="top:{sc["pill_top"]}px; z-index:4"><div id="{sid}-pill" class="pill gl" style="opacity:0">{html.escape(sc["pill"])}</div></div>')
        js.append(f'tl.fromTo("#{sid}-pill", {{ opacity: 0, y: 10, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }}, {sc["t_pill"]});')
    k, kj = inf.kick_html(sc)
    if k:
        if sc.get("kick_nudge"):   # measured ink centre (2026-12-18)
            k = k.replace('class="kick" style="', f'class="kick" style="margin-left:{sc["kick_nudge"]}px; ')
        parts.append(k); js.append(kj)
    return nk.comp(sid, CSS, "\n".join(parts), "\n    ".join(js), dur)


def band(sc):
    """Official card (logo / date) as a sharp band over its blurred copy, laid out by prep_gta_footage.py; optional glass pill."""
    return hero(sc)


def lockup(sc):
    """Hook title over the midnight game shop, gone before 'Grand Theft Auto VI'."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur)
    lines = [("THE GAME", 430), ("THAT MOVED", 552), ("THE CALENDAR", 674)]
    words = "".join(f'<div class="pop" style="top:{y}px; font-size:116px">{"<span class=accent>CALENDAR</span>".join(html.escape(t).split("CALENDAR")) if "CALENDAR" in t else html.escape(t)}</div>'
                    for t, y in lines)
    parts = [v, '    <div class="topshade" style="z-index:2; height:960px; background: linear-gradient(to bottom, rgba(0,0,0,0.6), rgba(0,0,0,0))"></div>',
             f'    <div id="{sid}-k" class="kick" style="z-index:5">2 YEARS \u00b7 1 DATE</div>',
             f'    <div id="{sid}-w" style="position:absolute; inset:0; z-index:4">{words}</div>']
    js = [f'tl.set(["#{sid}-k", "#{sid}-w"], {{ opacity: 1 }}, 0);',
          f'tl.fromTo("#{sid}-w", {{ scale: 1 }}, {{ scale: 1.03, duration: 4.6, ease: "none" }}, 0);',
          f'tl.to(["#{sid}-w", "#{sid}-k"], {{ opacity: 0, y: -10, duration: 0.45, ease: "power2.in" }}, 4.6);']
    return nk.comp(sid, CSS, "\n".join(parts), "\n    ".join(js), dur)


def dates(sc):
    """Glass card: the release date moving twice (Rockstar: fall 2025 -> 26 May 2026 -> 19 Nov 2026)."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur)
    css = CSS + """
    .card { position: absolute; left: 160px; top: 470px; width: 760px; padding: 44px 0 40px; border-radius: 44px; text-align: center; }
    .ct { font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.2em; text-indent: 0.2em; color: rgba(255,255,255,.62); }
    .row { position: relative; margin: 26px auto 0; width: max-content; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 76px; line-height: 1.05; color: #fff; }
    .row .st { position: absolute; left: -8px; right: -8px; top: 52%; height: 6px; border-radius: 3px; background: rgba(255,255,255,.85); transform-origin: 0 50%; transform: scaleX(0); }"""
    rows = ["Fall 2025", "26 May 2026", "19 Nov 2026"]
    rh = "".join(f'<div id="{sid}-r{i}" class="row{" accent" if i == 2 else ""}" style="opacity:0">{t}{"<div class=st id=" + sid + "-s" + str(i) + "></div>" if i < 2 else ""}</div>'
                 for i, t in enumerate(rows))
    parts = [v, '    <div class="topshade" style="z-index:2"></div>',
             f'    <div id="{sid}-c" class="card gl" style="z-index:4; opacity:0"><div class="ct">GTA VI \u00b7 RELEASE DATE</div>{rh}</div>']
    t0, t1, t2 = sc["t_rows"]
    js = [f'tl.fromTo("#{sid}-c", {{ opacity: 0, y: 14, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "power3.out" }}, {t0 - 0.2:.2f});',
          f'tl.fromTo("#{sid}-r0", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {t0});',
          f'tl.to("#{sid}-s0", {{ scaleX: 1, duration: 0.35, ease: "power2.inOut" }}, {t1});',
          f'tl.to("#{sid}-r0", {{ opacity: 0.45, duration: 0.35 }}, {t1});',
          f'tl.fromTo("#{sid}-r1", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {t1 + 0.25:.2f});',
          f'tl.to("#{sid}-s1", {{ scaleX: 1, duration: 0.35, ease: "power2.inOut" }}, {t2});',
          f'tl.to("#{sid}-r1", {{ opacity: 0.45, duration: 0.35 }}, {t2});',
          f'tl.fromTo("#{sid}-r2", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {t2 + 0.25:.2f});']
    k, kj = inf.kick_html(sc)
    parts.append(k); js.append(kj)
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def endcard(sc):
    sid, dur = sc["id"], sc["dur"]
    css = CSS + """
    .bgk { position: absolute; inset: 0; background: radial-gradient(ellipse 90% 50% at 50% 38%, #2a1626 0%, #120a14 55%, #050406 100%); }
    .line { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Inter", sans-serif; font-weight: 500; font-size: 38px; color: rgba(255,255,255,.62); }"""
    parts = ['    <div class="bgk"></div>',
             f'    <div id="{sid}-t" class="pop" style="top:610px; font-size:84px; opacity:0"><div>The game that</div><div style="position:relative; left:-2px">moved the <span class="accent">calendar</span>.</div></div>',
             f'    <div id="{sid}-l" class="line" style="top:1090px; opacity:0">GTA VI \u00b7 19 November 2026</div>']
    js = [f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 0.15);',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.6);']
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def build(cta=None):
    name = NAME + ("-short" if cta == "subscribe" else "")
    nk.NAME, nk.DUR = name, DUR
    nk.PROJ = nk.b.SOCIAL / name
    nk.FONTS = nk.b.FONTS + inf.POP_CSS
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG.clear()
    music = MUSIC if MUSIC.exists() else MUSIC_TMP
    nk.CFG.update(vo="GTA_VO_user_v1", dur=DUR, vo_path=str(REEL / "VO" / "GTA_VO_user_v1.wav"),
                  words_json=str(REEL / "VO" / "GTA_VO_user_v1_words.json"),
                  music_path=str(music), music_fade=2.0, steady_music_db=-12, music_gap_lu=11, fixes=FIXES, groups=GROUPS)   # no ducking; music EQ + 11 LU under the voice (user, 2026-12-18)
    nk.KINDS.update(hero=hero, band=band, lockup=lockup, dates=dates, endcard=endcard)
    nk.EXTRA_ASSETS.clear()
    nk.EXTRA_ASSETS += [(inf.POP / "Poppins-Bold.ttf", "assets/fonts/Poppins-Bold.ttf"), (inf.POP / "Poppins-SemiBold.ttf", "assets/fonts/Poppins-SemiBold.ttf")]
    nk.glass_captions = lambda: captions_apple2.html_for(nk.CFG, nk.b, top=1160, nudges=captions_apple2.load_nudges(name.replace("-short", "")))
    nk.build()
    print("music:", music.name)
    if cta:
        cta_glass.inject_ready(nk.PROJ, kind=cta, start=round(CTA_AT, 2))
        print("CTA", cta, "at", round(CTA_AT, 2))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
