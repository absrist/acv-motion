"""ACVIO story reel: Two Deaths, 13 Days Apart (2026-12-19, PC). Stories strand: mystery / theory, told carefully.
Same look as build_ps5_reel.py (Apple-keynote style, Poppins Bold, Liquid Glass captions, ready glass CTA, music at one
steady level), with a cold night palette and one red accent (the line between the two dates).

Story rules (stories strand): a theory is called a theory; what's on record and what's claimed stay apart; no AI faces of
real people (real photos only); no fake documents; the ending asks, it doesn't decide.

Voice: VO\\TwoDeaths_VO_user_v1.wav = "13 Days Apart VO.wav" -> Adobe Enhance Speech -> vo_clean.py --nr 0 ->
vo_breaths_pauses.py; word times from whisper large-v3 (VO\\TwoDeaths_VO_user_v1_words.json, key "twodeaths").
Script: VO\\TwoDeaths_VO_timed_script_v1.txt (user's edit). Plan: 03 Storyboard\\Visual plan_v2.md.
Footage: ComfyUI LTX portrait clips (output\\twodeaths\\t2v), real photos (01 Research\\Images, licences in the file
names: GODL-India, public domain, CC BY-SA: credit them in the YouTube description), and the Mont Blanc contour map
(Remotion TD-MontBlancMap, Footage\\TD_S16_montblanc_map_v1.mp4; AWS Terrain Tiles + OpenStreetMap, checked on Google Maps).

Run:  python -I build_twodeaths_reel.py follow     -> hf-social/acvio-twodeaths        (Instagram reel)
      python -I build_twodeaths_reel.py subscribe  -> hf-social/acvio-twodeaths-short  (YouTube Short)
"""
import html, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import build_influencer_reel as inf
import build_gta_reel as gta
import build_lego_reel as lg
import captions_apple2
import cta_glass
import finish_layer

REEL = pathlib.Path(r"S:\ACViO\Reels\Two Deaths - 13 Days Apart")
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\twodeaths\t2v")
FTG = REEL / "Footage"
IMG = REEL / "01 Research" / "Images"
NAME = "acvio-twodeaths"
END = 96.7           # end card starts (last word ends 96.35)
DUR = round(END + 7.2, 2)
CTA_AT = END + 1.0   # ready glass button (6.1 s, tap at 1.7 s)
RED = "#ff5a52"      # the one accent: the line between two dates
MUSIC = REEL / "Music" / "TwoDeaths_score_level_v1.wav"   # user's Suno pick, levelled to about -18.8 LUFS
MUSIC_TMP = gta.MUSIC_TMP


def ltx(shot, take="A"):
    fs = sorted(T2V.glob(f"TD_{shot}_take{take}_raw_*.mp4"))
    if not fs and take == "A":
        fs = sorted(T2V.glob(f"TD_{shot}_takeB_raw_*.mp4"))
    return fs[-1] if fs else None


SHOTS = {"dacha": "S01_tashkent_dacha_night", "storm": "S03_montblanc_storm_night", "reactor": "S04_reactor_hall_1960s",
         "corridor": "S09_guesthouse_corridor", "highway": "S11_highway_rain_1977", "records": "S12_records_room",
         "glacier": "S14_bossons_glacier_dawn", "alps": "S16_alps_night_clouds", "frost": "BG_frost_window",
         "files": "BG_dark_files_desk"}
FOOT = {k: ltx(v) for k, v in SHOTS.items()}
FOOT = {k: (v if v else FOOT["dacha"]) for k, v in FOOT.items()}   # a clip not rendered yet stands in as the first one
FOOT["map"] = FTG / "TD_S16_montblanc_map_v1.mp4"
# Gemini clips (2026-12-19, Gemini first): replace the weak or repeated ComfyUI shots when they are on disk
GEM = {"highway": "TD_G1_ambassador_crash_v1.mp4",     # LTX truck had turning wheels; parked crashed Ambassador instead
       "hall": "TD_G2_tashkent_hall_v1.mp4",           # d07 Tashkent Declaration (was the frost window again)
       "dossier": "TD_G3_delhi_file_v1.mp4"}           # d19 A THEORY (was the files desk, used 3 times)
for k, f in GEM.items():
    FOOT[k] = FTG / f if (FTG / f).exists() else FOOT.get(k, FOOT["frost" if k == "hall" else "files"])
PHOTO = {"shastri": IMG / "REF_shastri_stamp_1966_GODL.jpg",
         "funeral": IMG / "REF_shastri_cremation_1966-01-12_GODL.jpg",
         "bhabha": IMG / "REF_bhabha_1960s_PD.jpg",
         "crash": IMG / "REF_AI101_crashsite_1966-01-24_CCBYSA_ETH_JulesVogt.jpg"}

S = dict
SCENES = [
    S(id="d01", kind="hero", start=0.0, dur=5.57, media="dacha", kick="TASHKENT \u00b7 10 JANUARY 1966"),
    S(id="d02", kind="photo", start=5.57, dur=3.6, media="frost", photo="shastri", pw=500, ph=615, ptop=380,
      label="LAL BAHADUR SHASTRI", sub="Prime Minister of India", t_in=0.3, t_label=1.1),
    S(id="d03", kind="hero", start=9.17, dur=1.6, media="storm", big="13 days", big_top=560, big_size=200, t_big=0.0),
    S(id="d04", kind="photo", start=10.77, dur=2.75, media="storm", ms=1.6, photo="bhabha", pw=470, ph=662, ptop=350,
      label="HOMI BHABHA", sub="Nuclear scientist", t_in=0.0, t_label=0.4),
    S(id="d05", kind="hero", start=13.52, dur=4.6, media="reactor", kick="INDIA'S NUCLEAR PROGRAMME",
      big="18 months", big_top=560, big_size=170, t_big=3.2, pill="to build a bomb", pill_top=800, t_pill=3.9),
    S(id="d06", kind="dates", start=18.12, dur=5.5, media="alps", t_a=0.1, t_b=0.85, t_line=0.85),
    S(id="d07", kind="pair", start=23.62, dur=3.7, media="hall", ms=0.5, title="HOURS EARLIER \u00b7 TASHKENT",
      boxes=[("TASHKENT DECLARATION", "Peace agreement with Pakistan", 1.6)]),
    S(id="d08", kind="pair", start=27.32, dur=2.5, media="files", title="THE OFFICIAL CAUSE",
      boxes=[("CAUSE OF DEATH", "Heart attack", 1.1)]),
    S(id="d09", kind="photo", start=29.82, dur=3.9, media="files", ms=2.5, photo="funeral", pw=600, ph=502, ptop=320,
      label="POST-MORTEM: NONE", t_in=0.0, t_label=0.1, lines=[("Not in Tashkent", 1.5), ("Not back home", 2.55)]),
    S(id="d10", kind="pair", start=33.72, dur=5.2, media="corridor", title="TWO ACCOUNTS",
      boxes=[("HIS FAMILY", "His body looked blue", 0.3), ("HIS BIOGRAPHER", "The colour came after embalming", 2.4)]),
    S(id="d11", kind="hero", start=38.92, dur=5.55, media="records", kick="THE INQUIRY",
      big="1977", big_top=560, big_size=220, t_big=0.15, pill="2 key witnesses", pill_top=820, t_pill=3.4),
    S(id="d12", kind="pair", start=44.47, dur=9.3, media="highway", title="THE 2 WITNESSES", top=470,
      boxes=[("WITNESS 1", "His doctor", 0.15), ("WITNESS 2", "His attendant", 1.0)],
      status={0: ("Died", 5.15), 1: ("Survived, badly hurt", 6.4)}),
    S(id="d13", kind="hero", start=53.77, dur=6.45, media="records", ms=1.5, kick="THE INQUIRY'S RECORDS",
      pill="Decades later: another search", pill_top=820, t_pill=2.6),
    S(id="d14", kind="photo", start=60.22, dur=3.7, media="alps", ms=1.0, photo="bhabha", pw=470, ph=662, ptop=350,
      label="24 JANUARY 1966", sub="Air India Flight 101", t_in=0.0, t_label=1.6),
    S(id="d15", kind="photo", start=63.92, dur=4.25, media="glacier", photo="crash", pw=800, ph=527, ptop=420,
      label="MONT BLANC \u00b7 1966", sub="Air India Flight 101 \u00b7 117 on board", t_in=0.0, t_label=0.4),
    S(id="d16", kind="pair", start=68.17, dur=4.85, media="glacier", ms=4.2, title="THE FRENCH INQUIRY",
      boxes=[("FOUND", "A position error", 1.1), ("AND", "A misunderstood message from air traffic control", 2.2)]),
    S(id="d17", kind="hero", start=73.02, dur=4.7, media="map"),
    S(id="d18", kind="hero", start=77.72, dur=1.95, media="alps", ms=3.0, big="Planned?", big_top=600, big_size=150, t_big=0.8),
    S(id="d19", kind="pair", start=79.67, dur=8.35, media="dossier", ms=0.0, title="A THEORY", red_title=True,
      boxes=[("THE CLAIM", "The CIA was behind both", 1.0), ("RESTS ON", "A book whose claims haven't been independently verified", 3.0)]),
    S(id="d20", kind="pair", start=88.02, dur=3.85, media="files", ms=4.0, title="WHAT WE HAVE",
      boxes=[("ON RECORD", "Limited", 0.3), ("CLAIMED", "Much further", 1.2)], grow=(1, 1.9), shrink=(0, 1.9)),
    S(id="d21", kind="dates", start=91.87, dur=round(END - 91.87, 2), media="frost", ms=3.0, t_a=0.0, t_b=0.0, t_line=1.1,
      pill_text="Coincidence?", t_pill2=2.05),
    S(id="d22", kind="endcard", start=END, dur=round(DUR - END, 2)),
]

# whisper -> what was said (the script wins; numbers in digits). 227 = "Hmm," (kept in the voice, not captioned)
FIXES = {47: "6", 62: "Official", 63: "cause?", 64: "A", 66: "attack.", 67: "No", 68: "post-mortem", 69: None, 71: "done.",
         72: "Not", 74: "Tashkent,", 77: "home.", 78: "His", 84: "blue.", 85: "His", 92: "embalming.", 93: "In", 94: "1977,",
         99: "up.", 100: "Reports", 108: "testify:", 112: "attendant.", 113: "Before", 115: "could,", 121: "accidents.",
         122: "The", 124: "died;", 125: "the", 130: "injuries.", 143: "search.", 146: "Bhabha.", 148: "24", 157: "Blanc.",
         159: "died.", 168: "and", 175: "control.", 187: "area.", 199: "both.", 210: "verified.", 214: "limited.",
         219: "further.", 225: "days.", 227: None, 230: "me."}
GROUPS = [0, 4, 5, 8, 11, 13, 16, 18, 21, 23, 25, 30, 34, 39, 42, 44, 47, 50, 52, 54, 57, 60, 62, 64, 67, 70, 72, 75, 78, 81,
          85, 88, 91, 93, 95, 100, 102, 105, 109, 113, 116, 119, 122, 125, 128, 131, 135, 137, 140, 144, 147, 151, 155, 158,
          160, 163, 168, 172, 176, 179, 183, 188, 189, 192, 195, 200, 205, 209, 211, 215, 220, 222, 226, 228]

CSS = inf.HERO_CSS + f"""
    .accent {{ color: {RED}; }}
    .dim {{ position: absolute; inset: 0; background: rgba(3,5,10,.5); }}"""


def hero(sc):
    return gta.hero(sc)


def photo(sc):
    """A real archive photo in a thin frame on dimmed footage (LEMMiNO style: never full frame, no zoom inside the box);
    a mono label under it, and optional glass lines that come in on the spoken words."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur, sc.get("ms", 0.0))
    src = PHOTO[sc["photo"]]
    nk.EXTRA_ASSETS.append((src, f"assets/media/{src.name}"))
    pw, ph, pt = sc["pw"], sc["ph"], sc["ptop"]
    css = CSS + f"""
    .pf {{ position: absolute; left: {(1080 - pw) // 2}px; top: {pt}px; width: {pw}px; height: {ph}px; border-radius: 22px; overflow: hidden;
      box-shadow: 0 30px 80px rgba(0,0,0,.65), 0 0 0 1px rgba(255,255,255,.18); background: #0b0e14; }}
    .pf img {{ width: 100%; height: 100%; object-fit: cover; display: block; filter: grayscale(1) contrast(1.06) brightness(.96); }}
    .pl {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: "IBM Plex Mono", monospace; font-size: 30px;
      letter-spacing: 0.2em; text-indent: 0.2em; color: rgba(255,255,255,.86); text-shadow: 0 0 14px rgba(0,0,0,.8); }}
    .ps {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Inter", sans-serif; font-weight: 500; font-size: 32px;
      color: rgba(255,255,255,.6); }}
    .lw {{ position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; }}"""
    ly = pt + ph + 34
    parts = [v, '    <div class="dim" style="z-index:2"></div>',
             f'    <div id="{sid}-f" class="pf" style="z-index:4; opacity:0"><img src="assets/media/{src.name}" alt=""></div>',
             f'    <div id="{sid}-l" class="pl" style="top:{ly}px; z-index:5; opacity:0">{html.escape(sc["label"])}</div>']
    js = [f'tl.fromTo("#{sid}-f", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, {sc["t_in"]});',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {sc["t_label"]});']
    if sc.get("sub"):
        parts.append(f'    <div id="{sid}-s" class="ps" style="top:{ly + 50}px; z-index:5; opacity:0">{html.escape(sc["sub"])}</div>')
        js.append(f'tl.fromTo("#{sid}-s", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45 }}, {sc["t_label"] + 0.3:.2f});')
    for i, (t, at) in enumerate(sc.get("lines", [])):
        y = ly + 62 + i * 108
        parts.append(f'    <div class="lw" style="top:{y}px; z-index:5"><div id="{sid}-x{i}" class="pill gl" style="opacity:0">{html.escape(t)}</div></div>')
        js.append(f'tl.fromTo("#{sid}-x{i}", {{ opacity: 0, y: 10, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "power3.out" }}, {at});')
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def pair(sc):
    """Glass boxes stacked on the centre line, each a mono label + a line in Poppins, coming in on the spoken words.
    status = {i: (text, t)} adds a red line under box i; grow/shrink = (i, t) resizes boxes (on record vs claimed)."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur, sc.get("ms", 0.0))
    css = CSS + f"""
    .pw {{ position: absolute; left: 0; width: 1080px; display: flex; flex-direction: column; align-items: center; }}
    .pt {{ font-family: "IBM Plex Mono", monospace; font-size: 30px; letter-spacing: 0.22em; text-indent: 0.22em; color: rgba(255,255,255,.72);
      margin-bottom: 30px; text-shadow: 0 0 14px rgba(0,0,0,.8); }}
    .pt.red {{ color: {RED}; }}
    .pc {{ width: 780px; box-sizing: border-box; padding: 30px 44px 34px; border-radius: 40px; text-align: center; margin-bottom: 26px; }}
    .pl {{ font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.2em; text-indent: 0.2em; color: rgba(255,255,255,.6); }}
    .px {{ margin-top: 12px; font-family: "Poppins", sans-serif; font-weight: 700; font-size: {sc.get("tsize", 56)}px; line-height: 1.14; color: #fff; }}
    .pst {{ margin-top: 12px; font-family: "Poppins", sans-serif; font-weight: 600; font-size: 40px; color: {RED}; }}"""
    top = sc.get("top", 420)
    boxes = "".join(f'<div id="{sid}-b{i}" class="pc gl" style="opacity:0"><div class="pl">{html.escape(lab)}</div>'
                    f'<div class="px">{html.escape(txt)}</div>'
                    + (f'<div id="{sid}-st{i}" class="pst" style="opacity:0">{html.escape(sc["status"][i][0])}</div>' if i in sc.get("status", {}) else "")
                    + '</div>'
                    for i, (lab, txt, _) in enumerate(sc["boxes"]))
    title = f'<div id="{sid}-t" class="pt{" red" if sc.get("red_title") else ""}" style="opacity:0">{html.escape(sc["title"])}</div>' if sc.get("title") else ""
    parts = [v, '    <div class="dim" style="z-index:2"></div>',
             f'    <div class="pw" style="top:{top - 64}px; z-index:4">{title}{boxes}</div>']
    t0 = sc["boxes"][0][2]
    js = []
    if title:
        js.append(f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {max(0.0, t0 - 0.35):.2f});')
    for i, (_, _, t) in enumerate(sc["boxes"]):
        js.append(f'tl.fromTo("#{sid}-b{i}", {{ opacity: 0, y: 14, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out" }}, {t});')
    for i, (_, t) in sc.get("status", {}).items():
        js.append(f'tl.fromTo("#{sid}-st{i}", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }}, {t});')
    if sc.get("grow"):
        i, t = sc["grow"]
        js.append(f'tl.to("#{sid}-b{i}", {{ scale: 1.14, duration: 0.7, ease: "power2.inOut" }}, {t});')
    if sc.get("shrink"):
        i, t = sc["shrink"]
        js.append(f'tl.to("#{sid}-b{i}", {{ scale: 0.84, opacity: 0.55, duration: 0.7, ease: "power2.inOut" }}, {t});')
    if sc.get("kick2"):
        k, t = sc["kick2"]
        parts.append(f'    <div id="{sid}-k" class="kick" style="z-index:5; opacity:0">{html.escape(k)}</div>')
        js.append(nk.kick_in(f"#{sid}-k", t))
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def dates(sc):
    """Two dates on the centre line joined by a red line and a '13 DAYS' pill (title moment, and the last beat)."""
    sid, dur = sc["id"], sc["dur"]
    v, _ = dm.video_tags(sid, sc["media"], dur, sc.get("ms", 0.0))
    css = CSS + f"""
    .dw {{ position: absolute; left: 0; top: 352px; width: 1080px; display: flex; flex-direction: column; align-items: center; }}
    .dc {{ width: 620px; box-sizing: border-box; padding: 26px 0 30px; border-radius: 38px; text-align: center; }}
    .dl {{ font-family: "IBM Plex Mono", monospace; font-size: 28px; letter-spacing: 0.2em; text-indent: 0.2em; color: rgba(255,255,255,.62); }}
    .dd {{ margin-top: 8px; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 76px; line-height: 1.0; color: #fff; }}
    .dln {{ width: 6px; height: 64px; border-radius: 3px; background: {RED}; transform-origin: 50% 0; transform: scaleY(0); box-shadow: 0 0 18px rgba(255,90,82,.6); }}
    .dp {{ padding: 0 34px; height: 76px; line-height: 76px; border-radius: 38px; font-family: "Poppins", sans-serif; font-weight: 700; font-size: 40px;
      letter-spacing: 0.04em; color: #fff; background: rgba(255,90,82,.20); box-shadow: inset 0 0 0 2px {RED}; }}"""
    card = lambda i, lab, d: (f'<div id="{sid}-c{i}" class="dc gl" style="opacity:0"><div class="dl">{lab}</div><div class="dd">{d}</div></div>')
    parts = [v, '    <div class="dim" style="z-index:2"></div>',
             f'    <div class="dw" style="z-index:4">{card(0, "LAL BAHADUR SHASTRI", "11 Jan 1966")}'
             f'<div id="{sid}-l0" class="dln"></div><div style="position:relative"><div id="{sid}-p" class="dp" style="opacity:0">13 DAYS</div>'
             + (f'<div style="position:absolute; left:50%; top:0; width:0; display:flex; justify-content:center"><div id="{sid}-q" class="dp" style="opacity:0; white-space:nowrap">{html.escape(sc["pill_text"])}</div></div>' if sc.get("pill_text") else "")
             + '</div>'
             f'<div id="{sid}-l1" class="dln"></div>{card(1, "HOMI BHABHA", "24 Jan 1966")}</div>']
    tl_ = sc["t_line"]
    js = [f'tl.fromTo("#{sid}-c0", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, {sc["t_a"]});',
          f'tl.fromTo("#{sid}-c1", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, {sc["t_b"]});',
          f'tl.to("#{sid}-l0", {{ scaleY: 1, duration: 0.35, ease: "power2.inOut" }}, {tl_});',
          f'tl.fromTo("#{sid}-p", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power3.out" }}, {tl_ + 0.25:.2f});',
          f'tl.to("#{sid}-l1", {{ scaleY: 1, duration: 0.35, ease: "power2.inOut" }}, {tl_ + 0.45:.2f});']
    if sc.get("pill_text"):   # the last beat: the pill turns into the question (two pills cross-fade; no text swaps)
        t2 = sc["t_pill2"]
        js.append(f'tl.to("#{sid}-p", {{ opacity: 0, duration: 0.25 }}, {t2 - 0.1:.2f});')
        js.append(f'tl.fromTo("#{sid}-q", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power3.out" }}, {t2:.2f});')
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def endcard(sc):
    sid, dur = sc["id"], sc["dur"]
    css = CSS + """
    .bgk { position: absolute; inset: 0; background: radial-gradient(ellipse 90% 50% at 50% 38%, #141c2c 0%, #0a0e18 55%, #030508 100%); }
    .line { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Inter", sans-serif; font-weight: 500; font-size: 38px; color: rgba(255,255,255,.62); }"""
    parts = ['    <div class="bgk"></div>',
             f'    <div id="{sid}-t" class="pop" style="top:610px; font-size:96px; opacity:0"><div>Two deaths.</div><div><span class="accent">13 days</span> apart.</div></div>',
             f'    <div id="{sid}-l" class="line" style="top:1090px; opacity:0">Shastri \u00b7 Bhabha \u00b7 January 1966</div>']
    js = [f'tl.fromTo("#{sid}-t", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 0.15);',
          f'tl.fromTo("#{sid}-l", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.6);']
    return nk.comp(sid, css, "\n".join(parts), "\n    ".join(js), dur)


def build(cta=None):
    name = NAME + ("-short" if cta == "subscribe" else "")
    gta.CSS = CSS
    lg.CSS = CSS
    nk.NAME, nk.DUR = name, DUR
    nk.PROJ = nk.b.SOCIAL / name
    nk.FONTS = nk.b.FONTS + inf.POP_CSS
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG.clear()
    music = MUSIC if MUSIC.exists() else MUSIC_TMP
    nk.CFG.update(vo="twodeaths", dur=DUR, vo_path=str(REEL / "VO" / "TwoDeaths_VO_user_v1.wav"),
                  words_json=str(REEL / "VO" / "TwoDeaths_VO_user_v1_words.json"),
                  music_path=str(music), music_fade=2.0, steady_music_db=-12, music_gap_lu=11, music_eq_extra="highpass=f=75:poles=2,highpass=f=75:poles=2,equalizer=f=2000:t=q:w=1.2:g=-2", fixes=FIXES, groups=GROUPS)
    nk.KINDS.update(hero=hero, photo=photo, pair=pair, dates=dates, endcard=endcard)
    nk.EXTRA_ASSETS.clear()
    nk.EXTRA_ASSETS += [(inf.POP / "Poppins-Bold.ttf", "assets/fonts/Poppins-Bold.ttf"), (inf.POP / "Poppins-SemiBold.ttf", "assets/fonts/Poppins-SemiBold.ttf")]
    nk.glass_captions = lambda: captions_apple2.html_for(nk.CFG, nk.b, top=1160, nudges=captions_apple2.load_nudges(name.replace("-short", "")))
    nk.build()
    print("music:", music.name, "| stand-ins:", [k for k, v in SHOTS.items() if ltx(v) is None])
    if cta:
        cta_glass.inject_ready(nk.PROJ, kind=cta, start=round(CTA_AT, 2))
        print("CTA", cta, "at", round(CTA_AT, 2))
    # finish layer (user, 2026-12-19): grain, drifting fog, light leaks on the story's turns, corner ticks
    finish_layer.apply(nk.PROJ, SCENES, leak_cuts=[9.17, 38.92, 60.22, 77.72], quiet=["d17", "d22"])


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
