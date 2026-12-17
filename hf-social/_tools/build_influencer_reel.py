"""ACVIO reel: Influencers and the flu come from the same word (2026-12-17). First reel in the new style:
Apple-keynote look (no paper), Poppins Bold hero words, Liquid Glass captions, ready glass CTA, two versions.

Voice: VO\\Influencer_VO_user_v3.wav = "Influencer VO Original.wav" -> vo_clean.py -> vo_breaths_pauses.py; word times from
whisper large-v3 fitted to the spoken stretches (VO\\Influencer_VO_user_v3_words.json). Music: ACE-Step,
Music\\influencer_stars_score_v1.mp3 (solo piano + low strings, no drums, A minor, 64 BPM).
Footage: ComfyUI LTX portrait clips (output\\influencer\\t2v), Eleven Days look. Words behind objects where a matte exists.

Run:  python -I build_influencer_reel.py            -> hf-social/acvio-influencer  (then CTA + render, see bottom)
      python -I build_influencer_reel.py follow     -> also drops in the ready Follow button
      python -I build_influencer_reel.py subscribe  -> also drops in the ready Subscribe button
"""
import html, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import captions_apple2
import cta_glass

REEL = pathlib.Path(r"S:\ACViO\Reels\Influencer - Written In The Stars")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\influencer\t2v")
POP = pathlib.Path(r"S:\ACViO\Assets\_Channel Assets\Fonts\Poppins")
NAME = "acvio-influencer"
DUR = 57.8
END = 50.6           # end card starts
CTA_AT = END + 1.0   # ready glass button (6.1 s, tap at 1.7 s)


def clip(shot):
    fs = sorted(T2V.glob(f"IN_{shot}_takeA_raw_*.mp4"))
    assert fs, shot
    return fs[-1]


FOOT = {"sky": clip("night_sky_old_town"), "study": clip("astrologer_study"), "desk": clip("astrologer_desk_v2"),
        "street": clip("empty_street_fog_lantern"), "jars": clip("apothecary_shelves"), "window": clip("star_map_window_v2"),
        "school": clip("old_schoolroom_dusk"), "ring": clip("ring_light_empty_room"), "towers": clip("tower_windows_like_stars"),
        "phone": clip("phone_bedside_stars")}

S = dict
SCENES = [
    S(id="i01", kind="lockup", start=0.0, dur=8.8, media="sky"),
    S(id="i02", kind="chips", start=8.8, dur=3.5, media="study", kick="WRITTEN IN THE STARS",
      chips=[("Character", 0.55), ("Fate", 1.3), ("Health", 2.4)]),
    S(id="i03", kind="hero", start=12.3, dur=4.7, media="desk", kick="LATIN", big="influentia", big_top=470, big_size=124, t_big=1.25,
      pill="a flowing in", pill_top=680, t_pill=2.6),
    S(id="i04", kind="hero", start=17.0, dur=5.1, media="street", kick="ITALY", big="influenza", big_top=760, big_size=150, t_big=3.85),
    S(id="i05", kind="hero", start=22.1, dur=6.6, media="jars", kick="ITALY \u2192 EUROPE \u2192 ENGLAND", big="1743", big_top=520, big_size=280, t_big=0.25, nudge=1.5),
    S(id="i06", kind="flu", start=28.7, dur=2.6, media="window", kick="ENGLAND", big_top=560, big_size=132, t_word=0.15, t_drop=1.05, fl_dx=-103.86, nudge=-2),
    S(id="i07", kind="hero", start=31.3, dur=7.0, media="school", kick="THE FIRST MEANING", big="1600s", big_top=500, big_size=230, t_big=2.85,
      pill="a teacher", pill_top=770, t_pill=5.7),
    S(id="i08", kind="hero", start=38.3, dur=6.2, media="ring", kick="INFLUENCER \u00b7 TODAY"),
    S(id="i09", kind="hero", start=44.5, dur=2.95, media="towers"),
    S(id="i10", kind="hero", start=47.45, dur=3.15, media="phone"),
    S(id="i11", kind="endcard", start=END, dur=round(DUR - END, 2)),
]

FIXES = {39: "influentia,", 59: "1743,", 80: "flu.", 86: "word", 113: "influence"}
GROUPS = [0, 4, 9, 13, 16, 20, 25, 29, 34, 39, 40, 44, 50, 54, 58, 62, 65, 67, 70, 74, 78, 81, 87, 90, 92, 94, 98, 103, 107, 111, 113, 118, 122]

POP_CSS = """
    @font-face { font-family: "Poppins"; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf"); }
    @font-face { font-family: "Poppins"; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf"); }"""
HERO_CSS = dm.DEEP_CSS + """
    .pop { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Poppins", sans-serif; font-weight: 700; line-height: 1.02;
      letter-spacing: -0.02em; color: #ffffff; text-shadow: 0 0 60px rgba(0,0,0,0.45), 0 2px 8px rgba(0,0,0,0.35); transform-origin: 50% 60%; }
    .gl { background: linear-gradient(180deg, rgba(255,255,255,.08), rgba(255,255,255,.04)), rgba(18,20,24,.30); backdrop-filter: blur(22px) saturate(120%);
      -webkit-backdrop-filter: blur(22px) saturate(120%); border: 1px solid rgba(255,255,255,.16);
      box-shadow: 0 18px 50px rgba(0,0,0,.32); }   /* frosted, matte (user 2026-12-17: less glossy) */
    .pillw { position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; }
    .pill { padding: 0 40px; height: 92px; line-height: 92px; border-radius: 46px; font-family: "Poppins", sans-serif; font-weight: 600; font-size: 44px; color: #fff; }
    .kick { color: rgba(255,255,255,0.78); text-shadow: 0 0 14px rgba(0,0,0,0.7); }"""


def kick_html(sc):
    if not sc.get("kick"):
        return "", ""
    return (f'    <div id="{sc["id"]}-k" class="kick" style="z-index:5">{html.escape(sc["kick"])}</div>',
            nk.kick_in(f'#{sc["id"]}-k', 0.2))


def hero(sc):
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, f = dm.video_tags(sid, m, dur, sc.get("ms", 0.0))
    parts, js = [v, '    <div class="topshade" style="z-index:2"></div>'], []
    if sc.get("big"):
        parts.append(f'    <div id="{sid}-big" class="pop" style="top:{sc["big_top"]}px; left:{sc.get("nudge", 0)}px; font-size:{sc["big_size"]}px; z-index:2; opacity:0">{html.escape(sc["big"])}</div>')
        tb = sc["t_big"]
        js.append(f'tl.fromTo("#{sid}-big", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.9, ease: "power2.out" }}, {tb});')
        js.append(f'tl.fromTo("#{sid}-big", {{ scale: 1 }}, {{ scale: 1.04, duration: {dur - tb:.2f}, ease: "none" }}, {tb});')
    if f:
        parts.append(f)
    if sc.get("pill"):
        parts.append(f'    <div class="pillw" style="top:{sc["pill_top"]}px; z-index:4"><div id="{sid}-pill" class="pill gl" style="opacity:0">{html.escape(sc["pill"])}</div></div>')
        js.append(f'tl.fromTo("#{sid}-pill", {{ opacity: 0, y: 10, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }}, {sc["t_pill"]});')
    k, kj = kick_html(sc)
    if k:
        parts.append(k); js.append(kj)
    return nk.comp(sid, HERO_CSS, "\n".join(parts), "\n    ".join(js), dur)


def lockup(sc):
    """Hook: the opening frame of the sky clip holds 0.8 s under the two words, then the clip plays; words leave
    before 'Centuries ago' and a kicker takes over."""
    # left nudges: measured ink centres were +3 / +4.5 px off x 540 (2026-12-17, user: "Be very precise. Symmetrical.")
    sid, dur = sc["id"], sc["dur"]
    parts = [f'    <img src="assets/media/sky_first.jpg" style="position:absolute; left:-4px; top:0; width:1088px; height:1920px; z-index:0">',
             f'    <video id="{sid}-v" class="clip" src="assets/media/sky.mp4" data-hf-media-start-basis="local" data-start="0.8" data-duration="{dur - 0.8:.2f}" data-media-start="0" '
             f'data-track-index="0" muted playsinline style="position:absolute; left:-4px; top:0; width:1088px; height:1920px; z-index:1"></video>',
             '    <div class="topshade" style="z-index:2; height:900px; background: linear-gradient(to bottom, rgba(0,0,0,0.55), rgba(0,0,0,0))"></div>',
             f'    <div id="{sid}-k0" class="kick" style="z-index:5">TWO WORDS \u00b7 ONE ROOT</div>',
             f'    <div id="{sid}-w" style="position:absolute; inset:0; z-index:4">'
             f'<div class="pop" style="top:400px; left:-3px; font-size:132px">INFLU<span style="color:rgba(255,255,255,.38)">ENCER</span></div>'
             f'<div class="pop" style="top:540px; left:-4.5px; font-size:132px">INFLU<span style="color:rgba(255,255,255,.38)">ENZA</span></div></div>',
             f'    <div id="{sid}-k1" class="kick" style="z-index:5; opacity:0">CENTURIES AGO</div>']
    js = [f'tl.set(["#{sid}-k0", "#{sid}-w"], {{ opacity: 1 }}, 0);',
          f'tl.fromTo("#{sid}-w", {{ scale: 1 }}, {{ scale: 1.03, duration: 3.3, ease: "none" }}, 0);',
          f'tl.to(["#{sid}-w", "#{sid}-k0"], {{ opacity: 0, y: -10, duration: 0.45, ease: "power2.in" }}, 3.05);',
          f'tl.fromTo("#{sid}-k1", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 3.65);']
    return nk.comp(sid, HERO_CSS, "\n".join(parts), "\n    ".join(js), dur)


def chips(sc):
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, _ = dm.video_tags(sid, m, dur)
    cs = "".join(f'<div id="{sid}-c{i}" class="pill gl" style="opacity:0">{html.escape(w)}</div>' for i, (w, _) in enumerate(sc["chips"]))
    parts = [v, '    <div class="topshade" style="z-index:2"></div>',
             f'    <div class="pillw" style="top:600px; gap:22px; z-index:4">{cs}</div>']
    js = [f'tl.fromTo("#{sid}-c{i}", {{ opacity: 0, y: 12, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "power3.out" }}, {t});'
          for i, (_, t) in enumerate(sc["chips"])]
    k, kj = kick_html(sc)
    parts.append(k); js.append(kj)
    return nk.comp(sid, HERO_CSS, "\n".join(parts), "\n    ".join(js), dur)


def flu(sc):
    """INFLUENZA: the letters around FLU drop away, then FLU slides onto the centre line.
    2026-12-17 (user: "not correctly in the middle... Symmetrical"): FLU's final place is the layout centre itself
    (IN and ENZA hang off its sides), and it starts shifted by fl_dx so the whole word INFLUENZA is centred first.
    fl_dx = (width(IN) - width(ENZA)) / 2, measured with Poppins-Bold.ttf at big_size (no browser measuring)."""
    sid, m, dur = sc["id"], sc["media"], sc["dur"]
    v, _ = dm.video_tags(sid, m, dur)
    td, dx0, nud = sc["t_drop"], sc["fl_dx"], sc.get("nudge", 0)
    parts = [v, '    <div class="topshade" style="z-index:2"></div>',
             f'    <div id="{sid}-word" class="pop" style="top:{sc["big_top"]}px; left:{nud}px; font-size:{sc["big_size"]}px; z-index:4; opacity:0; white-space:nowrap">'
             f'<span id="{sid}-f" style="position:relative; display:inline-block">FLU'
             f'<span id="{sid}-a" style="position:absolute; right:100%; top:0; display:inline-block">IN</span>'
             f'<span id="{sid}-b" style="position:absolute; left:100%; top:0; display:inline-block">ENZA</span></span></div>']
    js = [f'tl.set("#{sid}-f", {{ x: {dx0} }}, 0);',
          f'tl.fromTo("#{sid}-word", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {sc["t_word"]});',
          f'tl.to(["#{sid}-a", "#{sid}-b"], {{ opacity: 0, y: 70, rotation: (i) => (i ? 8 : -8), duration: 0.55, ease: "power2.in" }}, {td});',
          f'tl.to("#{sid}-f", {{ x: 0, scale: 1.12, duration: 0.6, ease: "power3.inOut" }}, {td + 0.35:.2f});']
    k, kj = kick_html(sc)
    parts.append(k); js.append(kj)
    return nk.comp(sid, HERO_CSS, "\n".join(parts), "\n    ".join(js), dur)


def endcard(sc):
    sid, dur = sc["id"], sc["dur"]
    css = HERO_CSS + """
    .bgk { position: absolute; inset: 0; background: radial-gradient(ellipse 85% 55% at 50% 40%, #151a26 0%, #090b10 60%, #040506 100%); }
    .line { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Inter", sans-serif; font-weight: 500; font-size: 38px; color: rgba(255,255,255,.62); }"""
    stars = "".join(f'<circle cx="{(k * 397) % 1080}" cy="{(k * 211) % 1920}" r="{1 + (k % 3) * 0.5}" fill="#fff" opacity="{0.15 + (k % 5) * 0.08:.2f}"/>' for k in range(1, 140))
    parts = ['    <div class="bgk"></div>', f'    <svg width="1080" height="1920" style="position:absolute; left:0; top:0">{stars}</svg>',
             f'    <div id="{sid}-t" class="pop" style="top:600px; font-size:96px; opacity:0">Written in<br>the stars.</div>',
             f'    <div id="{sid}-l" class="line" style="top:1090px; opacity:0">Influencer \u00b7 influenza \u00b7 one root</div>']
    js = [f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 0.15);',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.6);']
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def build(cta=None):
    name = NAME + ("-short" if cta == "subscribe" else "")
    nk.NAME, nk.DUR = name, DUR
    nk.PROJ = nk.b.SOCIAL / name
    nk.FONTS = nk.b.FONTS + POP_CSS
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG.clear()
    nk.CFG.update(vo="Influencer_VO_user_v3", dur=DUR, vo_path=str(REEL / "VO" / "Influencer_VO_user_v3.wav"),
                  words_json=str(REEL / "VO" / "Influencer_VO_user_v3_words.json"),
                  music_path=str(REEL / "Music" / "influencer_stars_score_suno_v1.wav"), music_fade=2.0, fixes=FIXES, groups=GROUPS)
    nk.KINDS.update(hero=hero, lockup=lockup, chips=chips, flu=flu, endcard=endcard)
    nk.EXTRA_ASSETS.clear()
    nk.EXTRA_ASSETS += [(POP / "Poppins-Bold.ttf", "assets/fonts/Poppins-Bold.ttf"), (POP / "Poppins-SemiBold.ttf", "assets/fonts/Poppins-SemiBold.ttf")]
    nk.glass_captions = lambda: captions_apple2.html_for(nk.CFG, nk.b, top=1160, nudges=captions_apple2.load_nudges(NAME))
    first = nk.PROJ / "assets" / "media" / "sky_first.jpg"
    first.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([nk.b.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(FOOT["sky"]), "-frames:v", "1", "-q:v", "2", str(first)], check=True)
    nk.build()
    if cta:
        cta_glass.inject_ready(nk.PROJ, kind=cta, start=round(CTA_AT, 2))
        print("CTA", cta, "at", round(CTA_AT, 2))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
