"""ACVIO reel: LEGO, the brick that nearly sank (2026-12-18).
Same look as build_gta_reel.py: Apple-keynote style, Poppins Bold hero words, Liquid Glass captions, ready glass CTA,
music at one steady level (no ducking).

Voice: VO\\Lego_VO_user_v1.wav = "LEGO VO.wav" -> Adobe Enhance Speech -> vo_clean.py --nr 0 -> vo_breaths_pauses.py;
word times from whisper large-v3 (VO\\Lego_VO_user_v1_words.json).
Footage: ComfyUI LTX portrait clips (output\\lego\\t2v). Logo: LEGO_logo.svg (Wikimedia Commons, public domain), from the Library.

Shot list (tool per shot):
 l01 0.0  lockup  ComfyUI (factory)  + real LEGO logo + HyperFrames title  "The brick that nearly sank"
 l02 3.3  hero    ComfyUI (factory)  + count-up           -$300M lost in 2004
 l03 7.4  hero    ComfyUI (Billund winter)                bankruptcy
 l04 11.3 hero    ComfyUI (one brick)                     the brick was never the problem
 l05 15.5 card    ComfyUI (closed park) + glass list      theme parks / video games / clothes / TV shows
 l06 21.1 hero    ComfyUI (brick pile) + count-up         12,900 different pieces
 l07 27.6 hero    ComfyUI (drawers)  + Poppins hero       1 set
 l08 31.9 hero    ComfyUI (Billund)  + Poppins hero       35, the new boss
 l09 36.3 card    ComfyUI (drawers)  + glass card         12,900 struck -> under 7,000
 l10 38.6 hero    ComfyUI (closed park) + pill            theme parks: sold
 l11 40.5 hero    ComfyUI (brick pile)                    back to the box of bricks
 l12 44.9 hero    ComfyUI (Billund)  + Poppins hero       No. 1 toy company
 l13 51.9 hero    ComfyUI (one brick)                     what it did best
 l14 58.0 endcard HyperFrames                             + ready glass Follow / Subscribe

Run:  python -I build_lego_reel.py follow     -> hf-social/acvio-lego        (Instagram reel)
      python -I build_lego_reel.py subscribe  -> hf-social/acvio-lego-short  (YouTube Short)
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import build_influencer_reel as inf
import build_gta_reel as gta
import captions_apple2
import cta_glass

REEL = pathlib.Path(r"S:\ACViO\Reels\Lego - The Brick That Nearly Sank")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\lego\t2v")
LOGO = pathlib.Path(r"S:\ACViO\Assets\_Channel Assets\Library\04 Vectors and Icons\Brand logos (Wikimedia)\LEGO_logo.svg")
NAME = "acvio-lego"
END = 58.0           # end card starts (last word ends 57.53)
DUR = round(END + 7.2, 2)
CTA_AT = END + 1.0   # ready glass button (6.1 s, tap at 1.7 s)
RED = "#ff6b5e"      # LEGO red, lifted to read on dark footage
MUSIC = REEL / "Music" / "Lego_score_level_v1.wav"   # user's Suno pick, levelled to about -18.8 LUFS
MUSIC_TMP = gta.MUSIC_TMP


def ltx(shot):
    fs = sorted(T2V.glob(f"LG_{shot}_takeA_raw_*.mp4"))
    assert fs, shot
    return fs[-1]


FOOT = {"factory": ltx("empty_factory_night"), "billund": ltx("billund_winter_dusk"), "brick": ltx("single_brick_spotlight"),
        "park": ltx("closed_miniature_park"), "pile": ltx("brick_mountain_macro"), "drawers": ltx("too_many_drawers")}

S = dict
SCENES = [
    S(id="l01", kind="lockup", start=0.0, dur=3.3, media="factory"),
    S(id="l02", kind="hero", start=3.3, dur=4.1, media="factory", ms=3.3, kick="LEGO \u00b7 2004",
      big="-$300M", nudge=-1.5, big_top=540, big_size=220, t_big=0.3, count=(0, 300, "-${:.0f}M"), pill="lost in one year", pill_top=810, t_pill=1.6),
    S(id="l03", kind="hero", start=7.4, dur=3.9, media="billund", ms=4.0, kick="HEADING FOR BANKRUPTCY"),
    S(id="l04", kind="hero", start=11.3, dur=4.2, media="brick", vy=-200, kick="THE BRICK WAS NEVER THE PROBLEM"),
    S(id="l05", kind="card", start=15.5, dur=5.6, media="park", title="LEGO WAS DOING IT ALL",
      rows=["Theme parks", "Video games", "Clothes", "TV shows"], rnudge=(0, 1.5, 0, 0), t_rows=(0.15, 0.9, 1.7, 2.4)),
    S(id="l06", kind="hero", start=21.1, dur=6.5, media="pile", kick="EVEN THE BRICKS",
      big="12,900", big_top=540, big_size=220, t_big=4.2, count=(0, 12900, "{:,.0f}"), pill="different pieces", pill_top=810, t_pill=5.3),
    S(id="l07", kind="hero", start=27.6, dur=4.3, media="drawers", kick="MANY PIECES, ONE SET",
      big="1 set", nudge=-2, big_top=540, big_size=230, t_big=1.6),
    S(id="l08", kind="hero", start=31.9, dur=4.4, media="billund", ms=0.0, kick="2004 \u00b7 NEW BOSS",
      big="35", nudge=-1.5, big_top=520, big_size=280, t_big=2.0, pill="years old", pill_top=840, t_pill=2.6),
    S(id="l09", kind="card", start=36.3, dur=2.3, media="drawers", ms=4.4, title="LEGO PIECES",
      rows=["12,900", "under 7,000"], t_rows=(0.1, 1.35), strike=(1.3,)),
    S(id="l10", kind="hero", start=38.6, dur=1.9, media="park", ms=5.8,
      pill="Theme parks: sold", pill_top=840, t_pill=0.6),
    S(id="l11", kind="hero", start=40.5, dur=4.4, media="pile", ms=0.0, kick="BACK TO THE BOX OF BRICKS"),
    S(id="l12", kind="hero", start=44.9, dur=7.0, media="billund", ms=0.6, kick="A YEAR LATER \u00b7 PROFIT",
      big="No. 1", nudge=-1.5, big_top=530, big_size=230, t_big=4.1, pill="toy company in the world", pill_top=820, t_pill=4.9),
    S(id="l13", kind="hero", start=51.9, dur=6.1, media="brick", ms=1.8, vy=-200, kick="WHAT IT DID BEST"),
    S(id="l14", kind="endcard", start=END, dur=round(DUR - END, 2)),
]

# whisper -> what was said (the script wins; numbers as written)
FIXES = {17: "favourite", 20: "staring", 21: "down", 60: "13,000", 61: None, 128: "sank"}
GROUPS = [0, 5, 9, 12, 15, 19, 23, 27, 30, 33, 37, 41, 44, 49, 52, 56, 59, 62, 64, 68, 72, 73, 79, 82, 85, 88, 92, 97, 100,
          103, 106, 110, 113, 119, 123, 126, 129, 134, 139]

CSS = inf.HERO_CSS + f"""
    .accent {{ color: {RED}; }}"""


def hero(sc):
    """gta.hero; vy lifts the footage (the single brick sits where the caption pill is, so it goes up 200 px)."""
    out = gta.hero(sc)
    if sc.get("vy"):
        out = out.replace(f'id="{sc["id"]}-v"', f'id="{sc["id"]}-v" data-vy', 1)
        i = out.index(f'id="{sc["id"]}-v"'); j = out.index("top:0.0px", i)
        out = out[:j] + f'top:{sc["vy"]:.1f}px' + out[j + len("top:0.0px"):]
    return out


def lockup(sc):
    """Hook title over the empty factory, real LEGO logo above it; gone before '$300 million'."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur)
    lines = [("THE BRICK", 470, -1.5), ("THAT NEARLY", 592, -2.0), ("SANK", 714, -2.5)]   # x nudges: measured ink centre (2026-12-18)
    words = "".join(f'<div class="pop" style="top:{y}px; left:{nx}px; font-size:116px">{"<span class=accent>SANK</span>" if t == "SANK" else html.escape(t)}</div>'
                    for t, y, nx in lines)
    parts = [v, '    <div class="topshade" style="z-index:2; height:960px; background: linear-gradient(to bottom, rgba(0,0,0,0.6), rgba(0,0,0,0))"></div>',
             f'    <div id="{sid}-logo" style="position:absolute; left:474px; top:300px; width:132px; height:132px; color:#e3000b; z-index:5; opacity:0">'
             + LOGO.read_text(encoding="utf-8").replace("<svg ", '<svg width="132" height="132" ', 1) + '</div>',
             f'    <div id="{sid}-w" style="position:absolute; inset:0; z-index:4; opacity:0">{words}</div>']
    js = [f'tl.fromTo("#{sid}-logo", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 0.1);',
          f'tl.fromTo("#{sid}-w", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, 0.2);',
          f'tl.fromTo("#{sid}-w", {{ scale: 1 }}, {{ scale: 1.03, duration: 2.6, ease: "none" }}, 0.2);',
          f'tl.to(["#{sid}-w", "#{sid}-logo"], {{ opacity: 0, y: -10, duration: 0.4, ease: "power2.in" }}, 2.85);']
    return nk.comp(sid, CSS, "\n".join(parts), "\n    ".join(js), dur)


def card(sc):
    """Glass card: title + rows that appear on the spoken word; optional strike-through on row i at strike[i]."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur, sc.get("ms", 0.0))
    css = CSS + """
    .card { position: absolute; left: 160px; top: 440px; width: 760px; padding: 44px 0 44px; border-radius: 44px; text-align: center; }
    .ct { font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.2em; text-indent: 0.2em; color: rgba(255,255,255,.62); }
    .row { position: relative; margin: 24px auto 0; width: max-content; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 76px; line-height: 1.05; color: #fff; }
    .row .st { position: absolute; left: -8px; right: -8px; top: 52%; height: 6px; border-radius: 3px; background: rgba(255,255,255,.85); transform-origin: 0 50%; transform: scaleX(0); }"""
    strike = sc.get("strike", ())
    last = len(sc["rows"]) - 1
    rh = "".join(f'<div id="{sid}-r{i}" class="row{" accent" if strike and i == last else ""}" style="opacity:0; left:{sc.get("rnudge", [0] * 9)[i]}px">{html.escape(t)}'
                 f'{"<div class=st id=" + sid + "-s" + str(i) + "></div>" if i < len(strike) else ""}</div>'
                 for i, t in enumerate(sc["rows"]))
    parts = [v, '    <div class="topshade" style="z-index:2"></div>',
             f'    <div id="{sid}-c" class="card gl" style="z-index:4; opacity:0"><div class="ct">{html.escape(sc["title"])}</div>{rh}</div>']
    t0 = sc["t_rows"][0]
    js = [f'tl.fromTo("#{sid}-c", {{ opacity: 0, y: 14, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }}, {max(0.0, t0 - 0.15):.2f});']
    for i, t in enumerate(sc["t_rows"]):
        js.append(f'tl.fromTo("#{sid}-r{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }}, {t});')
    for i, t in enumerate(strike):
        js.append(f'tl.to("#{sid}-s{i}", {{ scaleX: 1, duration: 0.3, ease: "power2.inOut" }}, {t});')
        js.append(f'tl.to("#{sid}-r{i}", {{ opacity: 0.45, duration: 0.3 }}, {t});')
    k, kj = inf.kick_html(sc)
    if k:
        parts.append(k); js.append(kj)
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def endcard(sc):
    sid, dur = sc["id"], sc["dur"]
    css = CSS + """
    .bgk { position: absolute; inset: 0; background: radial-gradient(ellipse 90% 50% at 50% 38%, #2a1414 0%, #140a0a 55%, #060404 100%); }
    .line { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Inter", sans-serif; font-weight: 500; font-size: 38px; color: rgba(255,255,255,.62); }"""
    parts = ['    <div class="bgk"></div>',
             f'    <div id="{sid}-t" class="pop" style="top:610px; font-size:92px; opacity:0"><div>The brick that</div><div style="position:relative; left:-2px">nearly <span class="accent">sank</span>.</div></div>',
             f'    <div id="{sid}-l" class="line" style="top:1090px; opacity:0">LEGO \u00b7 2004 to today</div>']
    js = [f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 0.15);',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.6);']
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def build(cta=None):
    name = NAME + ("-short" if cta == "subscribe" else "")
    gta.CSS = CSS          # gta.hero styles with its module CSS: use the LEGO red accent
    nk.NAME, nk.DUR = name, DUR
    nk.PROJ = nk.b.SOCIAL / name
    nk.FONTS = nk.b.FONTS + inf.POP_CSS
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG.clear()
    music = MUSIC if MUSIC.exists() else MUSIC_TMP
    nk.CFG.update(vo="Lego_VO_user_v1", dur=DUR, vo_path=str(REEL / "VO" / "Lego_VO_user_v1.wav"),
                  words_json=str(REEL / "VO" / "Lego_VO_user_v1_words.json"),
                  music_path=str(music), music_fade=2.0, steady_music_db=-12, music_gap_lu=11, fixes=FIXES, groups=GROUPS)   # no ducking; music EQ + 11 LU under the voice (user, 2026-12-18)
    nk.KINDS.update(hero=hero, lockup=lockup, card=card, endcard=endcard)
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
