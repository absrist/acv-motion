"""ACVIO reel: PS5 India, the console country (2026-12-18).
Same look as build_lego_reel.py: Apple-keynote style, Poppins Bold hero words, Liquid Glass captions, ready glass CTA,
music at one steady level (no ducking; MUSIC_EQ + 11 LU under the voice).

Voice: VO\\PS5_VO_user_v1.wav = "PS5 VO.wav" -> Adobe Enhance Speech -> vo_clean.py --nr 0 -> vo_breaths_pauses.py;
word times from whisper large-v3 (VO\\PS5_VO_user_v1_words.json). Script: VO\\PS5India_VO_timed_script_v3.txt.
Footage: official PlayStation pieces laid out 9:16 by prep_ps5_footage.py (Footage\\PS_*_v1.mp4), ComfyUI LTX portrait
clips (output\\ps5\\t2v), and a real PS5 photo (Unsplash, Martin Katler, Unsplash License) as a 2.5D parallax
(MoGe depth -> parallax.py, Footage\\PS_S09_ps5_parallax_v3.mp4). Logo: playstation5.svg (Simple Icons, from the Library).

Shot list (tool per shot):
 p01 0.0  lockup  Trailer (console reveal) + real PS5 logo + HyperFrames title  "The console country"
 p02 4.4  hero    Trailer (DualSense)  + count-up        3 sec / to sell out
 p03 8.7  hero    ComfyUI (phone on a bed) + count-up    a phone country / 99%+ play on phones
 p04 15.7 card    ComfyUI (market lane) + glass list     consoles were: expensive / imported / hard to find
 p05 20.2 card    Trailer (blue light)  + glass list     sold out. / again. / and again.
 p06 24.5 stat    PlayStation India store video + glass  95% of India's console market
 p07 29.9 hero    ComfyUI (indie studio) + pill          India Hero Project / games made in India
 p08 33.8 price   Trailer (PS5 line-up) + glass card     Rs 49,990 struck -> Rs 69,990
 p09 39.4 hero    Real photo (PS5) 2.5D parallax         a phone country making room for a console
 p10 44.6 endcard HyperFrames                            + ready glass Follow / Subscribe

Run:  python -I build_ps5_reel.py follow     -> hf-social/acvio-ps5        (Instagram reel)
      python -I build_ps5_reel.py subscribe  -> hf-social/acvio-ps5-short  (YouTube Short)
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import build_influencer_reel as inf
import build_gta_reel as gta
import build_lego_reel as lg
import captions_apple2
import cta_glass

REEL = pathlib.Path(r"S:\ACViO\Reels\PS5 India - The Console Country")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\ps5\t2v")
FTG = REEL / "Footage"
LOGO = pathlib.Path(r"S:\ACViO\Assets\_Channel Assets\Library\04 Vectors and Icons\Simple Icons (brand logos, CC0)\icons\playstation5.svg")
NAME = "acvio-ps5"
END = 44.6           # end card starts (last word ends 44.17 on the reel)
DUR = round(END + 7.2, 2)
CTA_AT = END + 1.0   # ready glass button (6.1 s, tap at 1.7 s)
BLUE = "#5aa9ff"     # PlayStation blue, lifted to read on dark footage
MUSIC = REEL / "Music" / "PS5_score_level_v1.wav"   # user's Suno pick, levelled to about -18.8 LUFS
MUSIC_TMP = gta.MUSIC_TMP


def ltx(shot):
    fs = sorted(T2V.glob(f"PS_{shot}_takeA_raw_*.mp4"))
    assert fs, shot
    return fs[-1]


FOOT = {"phone": ltx("phone_glow_bed_v2"), "market": ltx("market_game_shop_night"), "studio": ltx("indie_studio_india"),
        "photo": FTG / "PS_S09_ps5_parallax_v3.mp4",   # v3 (2026-12-19, centred): Martin Katler's photo; v1 had a dark smudge on the console's left edge
        **{k: FTG / f"PS_{k}_v1.mp4" for k in ("reveal", "dualsense", "bluelines", "store", "lineup")}}

S = dict
SCENES = [
    S(id="p01", kind="lockup", start=0.0, dur=4.4, media="reveal"),
    S(id="p02", kind="hero", start=4.4, dur=4.3, media="dualsense", kick="PS5 PRE-ORDERS \u00b7 12 JAN 2021",
      big="3 sec", nudge=-3.5, big_top=540, big_size=230, t_big=0.8, count=(0, 3, "{:.0f} sec"), pill="to sell out", pill_top=820, t_pill=2.5),
    S(id="p03", kind="hero", start=8.7, dur=7.0, media="phone", ms=0.6, zoom=1.104, kick="A PHONE COUNTRY",
      big="99%+", nudge=-2, big_top=560, big_size=230, t_big=2.73, count=(0, 99, "{:.0f}%+"), pill="of gamers play on phones", pill_top=840, t_pill=4.5),
    S(id="p04", kind="card", start=15.7, dur=4.5, media="market", ms=0.3, title="CONSOLES WERE",
      rows=["Expensive", "Imported", "Hard to find"], rnudge=(-1.5, 0, 0), t_rows=(0.76, 1.71, 3.13)),
    S(id="p05", kind="card", start=20.2, dur=4.3, media="bluelines", title="PS5 \u00b7 INDIA \u00b7 2021",
      rows=["Sold out.", "Again.", "And again."], t_rows=(1.25, 1.81, 3.01)),
    S(id="p06", kind="stat", start=24.5, dur=5.4, media="store",   # no kicker: the store's own CONSOLE sign sits there
      count=(0, 95, "{:.0f}%"), nudge=-4.5, t_big=0.6, sub="of India's console market", t_sub=2.4),
    S(id="p07", kind="hero", start=29.9, dur=3.9, media="studio", ms=0.5, kick="INDIA HERO PROJECT",
      pill="Games made in India", pill_top=840, t_pill=2.1),
    S(id="p08", kind="price", start=33.8, dur=5.6, media="lineup", title="PS5 PRICE IN INDIA",
      rows=[("\u20b949,990", "LAUNCH \u00b7 2021"), ("\u20b969,990", "NOW \u00b7 2026")], t_rows=(1.2, 3.83), t_strike=3.27),
    S(id="p09", kind="hero", start=39.4, dur=5.2, media="photo", ms=0.6),   # crop already puts the controller below the captions
    S(id="p10", kind="endcard", start=END, dur=round(DUR - END, 2)),
]

# whisper -> what was said (the script wins; numbers as written). 97 = "Hmm." (kept in the voice, not captioned)
FIXES = {6: "pre-order", 7: None, 12: "site,", 66: "95%", 67: None, 89: "50,000", 90: None, 95: "70,000.", 96: None, 97: None}
GROUPS = [0, 2, 5, 10, 13, 16, 19, 23, 26, 30, 33, 38, 41, 44, 47, 49, 53, 57, 60, 62, 65, 68, 72, 75, 78, 80, 85, 89, 93,
          98, 101, 104, 107]

CSS = inf.HERO_CSS + f"""
    .accent {{ color: {BLUE}; }}"""


def zoom_video(out, sid, s):
    """Scale the scene's footage by s from the top edge (keeps the frame filled, moves low subjects further down:
    the phone and the PS5's controller then sit below the captions at y 1100-1220)."""
    old = "left:-4.0px; top:0.0px; width:1088.0px; height:1920.0px"
    i = out.index(f'id="{sid}-v"')
    j = out.index(old, i)
    new = f"left:{540 - 544 * s:.1f}px; top:0.0px; width:{1088 * s:.1f}px; height:{1920 * s:.1f}px"
    return out[:j] + new + out[j + len(old):]


def hero(sc):
    out = gta.hero(sc)
    return zoom_video(out, sc["id"], sc["zoom"]) if sc.get("zoom") else out


def lockup(sc):
    """Hook title over the console coming out of the dark, real PS5 logo above it; gone before 'On one site'."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur)
    lines = [("THE CONSOLE", 470, 0.0), ("COUNTRY", 592, -2.5)]   # x nudges: measured ink centre (2026-12-18)
    words = "".join(f'<div class="pop" style="top:{y}px; left:{nx}px; font-size:116px">{"<span class=accent>COUNTRY</span>" if t == "COUNTRY" else html.escape(t)}</div>'
                    for t, y, nx in lines)
    svg = LOGO.read_text(encoding="utf-8").replace("<svg ", '<svg width="300" height="300" fill="#ffffff" ', 1)
    parts = [v, '    <div class="topshade" style="z-index:2; height:960px; background: linear-gradient(to bottom, rgba(0,0,0,0.6), rgba(0,0,0,0))"></div>',
             f'    <div id="{sid}-logo" style="position:absolute; left:390px; top:230px; width:300px; height:300px; z-index:5; opacity:0">{svg}</div>',
             f'    <div id="{sid}-w" style="position:absolute; inset:0; z-index:4; opacity:0">{words}</div>']
    js = [f'tl.fromTo("#{sid}-logo", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 0.1);',
          f'tl.fromTo("#{sid}-w", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, 0.2);',
          f'tl.fromTo("#{sid}-w", {{ scale: 1 }}, {{ scale: 1.03, duration: 3.3, ease: "none" }}, 0.2);',
          f'tl.to(["#{sid}-w", "#{sid}-logo"], {{ opacity: 0, y: -10, duration: 0.4, ease: "power2.in" }}, 3.75);']
    return nk.comp(sid, CSS, "\n".join(parts), "\n    ".join(js), dur)


def card(sc):
    lg.CSS = CSS
    return lg.card(sc)


def stat(sc):
    """Glass card on bright store footage: the share counting up, then what it is a share of."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur, sc.get("ms", 0.0))
    css = CSS + """
    .scard { position: absolute; left: 160px; top: 520px; width: 760px; padding: 34px 0 44px; border-radius: 44px; text-align: center;
      background: linear-gradient(180deg, rgba(255,255,255,.07), rgba(255,255,255,.03)), rgba(10,14,22,.52); }
    .snum { font-family: "Poppins", sans-serif; font-weight: 700; font-size: 220px; line-height: 1.0; letter-spacing: -0.02em; color: #fff;
      font-variant-numeric: tabular-nums; }
    .slab { margin-top: 6px; font-family: "Poppins", sans-serif; font-weight: 600; font-size: 44px; color: rgba(255,255,255,.9); }"""
    a, c, fmt = sc["count"]
    parts = [v, '    <div class="topshade" style="z-index:2"></div>',
             f'    <div id="{sid}-c" class="scard gl" style="z-index:4; opacity:0"><div id="{sid}-big" class="snum" style="position:relative; left:{sc.get("nudge", 0)}px">{html.escape(fmt.format(a))}</div>'
             f'<div id="{sid}-l" class="slab" style="opacity:0">{html.escape(sc["sub"])}</div></div>']
    tb = sc["t_big"]
    js = [f'tl.fromTo("#{sid}-c", {{ opacity: 0, y: 14, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }}, {tb - 0.3:.2f});']
    js += dm.steps(f"#{sid}-big", a, c, fmt, tb, dur=0.8)
    js.append(f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {sc["t_sub"]});')
    k, kj = inf.kick_html(sc)
    if k:
        parts.append(k); js.append(kj)
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def price(sc):
    """Glass card: launch price, struck as 'Now' is said, then today's price in PlayStation blue; a small date under each."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur, sc.get("ms", 0.0))
    css = CSS + """
    .card { position: absolute; left: 160px; top: 440px; width: 760px; padding: 44px 0 46px; border-radius: 44px; text-align: center;
      background: linear-gradient(180deg, rgba(255,255,255,.07), rgba(255,255,255,.03)), rgba(10,14,22,.52); }
    .ct { font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.2em; text-indent: 0.2em; color: rgba(255,255,255,.62); }
    .prow { margin-top: 34px; }
    .pv { position: relative; margin: 0 auto; width: max-content; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 96px; line-height: 1.0; color: #fff; }
    .pv.accent { color: #5aa9ff; }
    .pv .st { position: absolute; left: -10px; right: -10px; top: 50%; height: 7px; border-radius: 4px; background: rgba(255,255,255,.88); transform-origin: 0 50%; transform: scaleX(0); }
    .lab { margin-top: 12px; font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.16em; text-indent: 0.16em; color: rgba(255,255,255,.58); }"""
    (p0, l0), (p1, l1) = sc["rows"]
    rh = (f'<div id="{sid}-r0" class="prow" style="opacity:0"><div id="{sid}-p0" class="pv">{html.escape(p0)}<div class="st" id="{sid}-s0"></div></div>'
          f'<div class="lab">{html.escape(l0)}</div></div>'
          f'<div id="{sid}-r1" class="prow" style="opacity:0"><div class="pv accent">{html.escape(p1)}</div><div class="lab">{html.escape(l1)}</div></div>')
    parts = [v, '    <div class="topshade" style="z-index:2"></div>',
             f'    <div id="{sid}-c" class="card gl" style="z-index:4; opacity:0"><div class="ct">{html.escape(sc["title"])}</div>{rh}</div>']
    t0, t1 = sc["t_rows"]
    ts = sc["t_strike"]
    js = [f'tl.fromTo("#{sid}-c", {{ opacity: 0, y: 14, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }}, {t0 - 0.35:.2f});',
          f'tl.fromTo("#{sid}-r0", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {t0});',
          f'tl.to("#{sid}-s0", {{ scaleX: 1, duration: 0.35, ease: "power2.inOut" }}, {ts});',
          f'tl.to("#{sid}-p0", {{ opacity: 0.45, duration: 0.35 }}, {ts});',
          f'tl.fromTo("#{sid}-r1", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {t1});']
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def endcard(sc):
    sid, dur = sc["id"], sc["dur"]
    css = CSS + """
    .bgk { position: absolute; inset: 0; background: radial-gradient(ellipse 90% 50% at 50% 38%, #0f2142 0%, #08111f 55%, #03060c 100%); }
    .line { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Inter", sans-serif; font-weight: 500; font-size: 38px; color: rgba(255,255,255,.62); }"""
    parts = ['    <div class="bgk"></div>',
             f'    <div id="{sid}-t" class="pop" style="top:610px; font-size:96px; opacity:0"><div style="position:relative; left:-1px">The console</div><div><span class="accent">country</span>.</div></div>',
             f'    <div id="{sid}-l" class="line" style="top:1090px; left:-1px; opacity:0">PS5 in India \u00b7 2021 to today</div>']
    js = [f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 0.15);',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.6);']
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def build(cta=None):
    name = NAME + ("-short" if cta == "subscribe" else "")
    gta.CSS = CSS          # gta.hero styles with its module CSS: use the PlayStation blue accent
    lg.CSS = CSS
    nk.NAME, nk.DUR = name, DUR
    nk.PROJ = nk.b.SOCIAL / name
    nk.FONTS = nk.b.FONTS + inf.POP_CSS
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG.clear()
    music = MUSIC if MUSIC.exists() else MUSIC_TMP
    nk.CFG.update(vo="PS5_VO_user_v1", dur=DUR, vo_path=str(REEL / "VO" / "PS5_VO_user_v1.wav"),
                  words_json=str(REEL / "VO" / "PS5_VO_user_v1_words.json"),
                  music_path=str(music), music_fade=2.0, steady_music_db=-12, music_gap_lu=11, music_eq_extra="equalizer=f=2000:t=q:w=1.2:g=-2", fixes=FIXES, groups=GROUPS)   # no ducking; music EQ + 11 LU under the voice (user, 2026-12-18)
    nk.KINDS.update(hero=hero, lockup=lockup, card=card, stat=stat, price=price, endcard=endcard)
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
