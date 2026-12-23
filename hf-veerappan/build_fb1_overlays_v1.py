"""Veerappan Flashback 1 ("A village on the Kaveri"): the OVERLAYS, on transparent pages, for Premiere (2026-12-20, PC).

User, 20 Dec 16:17: "lets keep the overlays separate. We can comp that in premiere pro"; 22:15 "Share with MAC" (the
PC took the FB1 overlays). Final card system: neon gold dates and counters with a grainy glow (no box), place names in
one box tag, red ripple dots for places on record ("You said we are using red dot pulsing for pins. Use that. Same theme
everywhere"). One thing on screen at a time; everything inside 1.2-14.8 s, since each push clip has 1 s handles.

  FB1_S01_mettur_dam_1934_overlay_v1     over FB1_S01_mettur_dam_1934_push_v2 (16 s): 1934; red dot + "Mettur Dam" on
                                         the crest; then "Villages under the lake" at the drowned temple
  FB1_S03_zoom_gopinatham_overlay_v1     over FB1_S03_zoom_gopinatham_twotone_v1 (5 s): red dot + "Gopinatham, Karnataka"
                                         on the Blender-tracked point (tracks/CH01_S03_zoom_gopinatham_track.json)
  FB1_S05_gopinatham_dusk_overlay_v1     over FB1_S05_gopinatham_dusk_push_v1 (16 s): 18 JANUARY 1952, then 1960s
  FB1_S07_tusks_overlay_v1               over FB1_S07_tusks_push_v1 (16 s): elephants counter 0 -> 500, then "500 - 2,000"
                                         and ACCOUNTS DIFFER (Frontline: about 500 of the region's 2,000-3,000; police and
                                         popular accounts: about 2,000, Research v1 + v2)
  FB1_S06_sandalwood_hideout_overlay_v1  over FB1_S06_sandalwood_hideout_push_v1 (16 s): 0 -> 65 TONNES, SEIZED IN 1990
                                         (Research v2: 1990, STF, his hideout at Marthahalli)

Points on the pushes are picked on the 4K still scaled to 1920 x 1080 and moved with acv_push's own crop (push_track).
  python -I build_fb1_overlays_v1.py [S01 S03 S05 S07 S06]  -> fb1-ov/<name>/index.html
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit"))
import acv_cards, acv_routes as R  # noqa: E402

OUT = os.path.join(HERE, "fb1-ov")
TRK = os.path.join(os.path.dirname(HERE), "blender", "veerappan", "tracks")
FPS = 24
N16 = 16 * FPS


def push_track(x, y, to, zoom, n=N16):
    """screen position per frame of a point (x, y) on the still (1920 x 1080) under acv_push.push(to=, zoom=)."""
    u, v = x / 1920, y / 1080
    out = []
    for i in range(n):
        z = zoom ** (i / max(1, n - 1))
        cx = to[0] + (0.5 - to[0]) / z; cy = to[1] + (0.5 - to[1]) / z
        out.append([((u - cx) * z + 0.5) * 1920, ((v - cy) * z + 0.5) * 1080, 1])
    return out


def blender_track(shot, name):
    tr = json.load(open(os.path.join(TRK, shot + "_track.json")))
    return [tr["pos"][str(f)][name] for f in range(1, tr["frames"] + 1)], tr["frames"]


CSS = """
.fbn { position: absolute; left: 70px; top: 52px; font-family: "Courier Prime"; font-weight: 700; font-size: 50px; line-height: 1;
       letter-spacing: .06em; text-transform: uppercase; white-space: nowrap; color: #FFD49A; -webkit-text-stroke: 1.3px #FFA238;
       filter: url(#acvGlowDate); will-change: opacity; }
.fbs { position: absolute; left: 73px; font-family: "Courier Prime"; font-weight: 700; font-size: 30px; letter-spacing: .12em;
       text-transform: uppercase; white-space: nowrap; color: #FFD49A; -webkit-text-stroke: 0.9px #FFA238; filter: url(#acvGlowDay); }
"""


def dates(gid, seq):
    """gold dates in the date slot, one after the other: seq = [(text, t_in, t_out or None)] (t_in 0 = there from the start)."""
    def lay(sid, t0, fps):
        g = f"{sid}{gid}"
        html = '<div class="dateback"></div>' + "".join(
            f'<div class="fbn" id="{g}{i}" style="opacity:{1 if tin == 0 else 0}{";text-transform:none" if any(c.islower() for c in text) else ""}">{text}</div>' for i, (text, tin, _) in enumerate(seq))
        js = []
        for i, (text, tin, tout) in enumerate(seq):
            if tin:
                js.append(f'tl.to("#{g}{i}", {{opacity: 1, duration: 0.6, ease: "power1.out"}}, {t0 + tin:.4f});')
            if tout:
                js.append(f'tl.to("#{g}{i}", {{opacity: 0, duration: 0.5, ease: "power1.in"}}, {t0 + tout:.4f});')
        return html, js
    return lay


def counter(gid, n, keys, fmt, subs, t_in=1.2):
    """a gold counter in the date slot. keys = [(t, a, b)]: from time t the number runs (eased, 2.2 s) to b, starting at a;
    fmt(values) -> text, values = the list of numbers so far (each key adds one). subs = [(text, t)]: small gold lines
    under it, one under the other."""
    def lay(sid, t0, fps):
        g = f"{sid}{gid}"
        texts = []
        for f in range(n):
            t = f / fps; vals = []
            for kt, a, b in keys:
                if t < kt and vals:
                    break
                u = min(max((t - kt) / 2.2, 0.0), 1.0); u = u * u * (3 - 2 * u)
                vals.append(int(round(a + (b - a) * u)))
                if t < kt:
                    break
            texts.append(fmt(vals))
        html = f'<div class="dateback"></div><div class="fbn" id="{g}n" style="opacity:0"></div>' + "".join(
            f'<div class="fbs" id="{g}s{i}" style="top:{122 + 44 * i}px;opacity:0">{s}</div>' for i, (s, _) in enumerate(subs))
        js = [f'tl.to("#{g}n", {{opacity: 1, duration: 0.45, ease: "power1.out"}}, {t0 + t_in:.4f});',
              (f"{{ const V = {json.dumps(texts, separators=(',', ':'), ensure_ascii=False)}; const e = document.getElementById('{g}n'); "
               f"window.__acvT.push({{ t0: {t0:.4f}, n: V.length, fps: {fps}, draw: (k) => {{ e.textContent = V[k]; }} }}); }}")]
        js += [f'tl.fromTo("#{g}s{i}", {{opacity: 0, x: -6}}, {{opacity: 1, x: 0, duration: 0.45, ease: "power2.out"}}, {t0 + t:.4f});'
               for i, (_, t) in enumerate(subs)]
        return html, js
    return lay


# ---------- the overlays ----------
def ov_S01():
    to, zoom = (0.47, 0.40), 1.10                    # fb1_pushes.py
    dam = push_track(1320, 598, to, zoom)            # on the crest, between two parapet posts
    temple = push_track(928, 452, to, zoom)          # the drowned temple tower's right side
    sc = dict(shot="FB1_S01", date=False, pins=[],
              under=[R.track_runtime(), dates("dt", [("1934", 0, None)]),
                     R.tbeacon("bd", dam, start=1.6, until=8.4, out=8.2)],
              over=[R.tside_label("ld", dam, "Mettur Dam", side="left", start=2.0, out=8.2),
                    R.tside_label("lv", temple, "Villages under the lake", side="right", start=9.0, out=14.4, gap=14)],
              top=[R.track_kick()])
    return N16, [sc], ""


def ov_S03():
    trk, n = blender_track("CH01_S03_zoom_gopinatham", "Gopinatham")
    sc = dict(shot="FB1_S03", date=False, pins=[],
              under=[R.track_runtime(), R.tbeacon("bg", trk, start=2.9, until=5.0)],
              over=[R.tside_label("lg", trk, "Gopinatham, Karnataka", side="right", start=3.3)],
              top=[R.track_kick()])
    return n, [sc], ""


def ov_S05():
    sc = dict(shot="FB1_S05", date=False, pins=[],
              under=[dates("dt", [("18 JANUARY 1952", 0, 7.2), ("1960s", 7.9, None)])], over=[], top=[])
    return N16, [sc], ""


def ov_S07():
    fmt = lambda v: f"{v[0]:,}" if len(v) == 1 else f"{v[0]:,} \u2013 {v[1]:,}"
    sc = dict(shot="FB1_S07", date=False, pins=[],
              under=[R.track_runtime(),
                     counter("ct", N16, [(1.5, 0, 500), (6.0, 500, 2000)], fmt,
                             [("ELEPHANTS", 1.7)])],
              over=[], top=[R.track_kick()])
    return N16, [sc], ""


def ov_S06():
    fmt = lambda v: f"{v[0]} TONNES"
    sc = dict(shot="FB1_S06", date=False, pins=[],
              under=[R.track_runtime(), counter("ct", N16, [(1.5, 0, 65)], fmt, [("SANDALWOOD SEIZED IN 1990", 2.4)])],
              over=[], top=[R.track_kick()])
    return N16, [sc], ""



def ov_S01_move():
    """S01 on the Mac's camera-move dam (FB1_S01_dam_anim_v2.mp4, 21 Dec): same cards and times as v1, the two points
    now follow the moving camera (tracks/FB1_S01_dam_anim_v2_track.json from flashback/track_fb1_s01_dam_v2.py)."""
    dam, n = blender_track("FB1_S01_dam_anim_v2", "dam")
    temple, _ = blender_track("FB1_S01_dam_anim_v2", "temple")
    sc = dict(shot="FB1_S01", date=False, pins=[],
              under=[R.track_runtime(), dates("dt", [("1934", 0, None)]),
                     R.tbeacon("bd", dam, start=1.6, until=8.4, out=8.2)],
              over=[R.tside_label("ld", dam, "Mettur Dam", side="left", start=2.0, out=8.2),
                    R.tside_label("lv", temple, "Villages under the lake", side="right", start=9.0, out=14.4, gap=14)],
              top=[R.track_kick()])
    return n, [sc], ""


def ov_S01_reveal(layer):
    """S01, the dam reveal (24 s, 23 Dec): the drowned village first, then the whole dam. The date and the places are 2 files (user, 22 Dec)."""
    temple, n = blender_track("FB1_S01_dam-reveal_v5", "temple"); dam, _ = blender_track("FB1_S01_dam-reveal_v5", "dam")
    if layer == "dates": sc = dict(shot="FB1_S01", date=False, pins=[], under=[dates("dt", [("1934", 0, None)])], over=[], top=[])
    else: sc = dict(shot="FB1_S01", date=False, pins=[], under=[R.track_runtime(), R.tbeacon("bd", dam, start=18.4, until=23.0, out=None)],
                    over=[R.tside_label("lv", temple, "Villages under the lake", side="right", start=1.5, out=6.6, gap=16), R.tside_label("ld", dam, "Mettur Dam", side="left", start=18.8)], top=[R.track_kick()])
    return n, [sc], ""

OVERLAYS = {"S01": ("FB1_S01_mettur_dam_1934_overlay_v1", ov_S01), "S03": ("FB1_S03_zoom_gopinatham_overlay_v1", ov_S03),
            "S05": ("FB1_S05_gopinatham_dusk_overlay_v1", ov_S05), "S07": ("FB1_S07_tusks_overlay_v1", ov_S07),
            "S06": ("FB1_S06_sandalwood_hideout_overlay_v1", ov_S06),
            "S01move": ("FB1_S01_dam_anim_v2_overlay_v1", ov_S01_move),
            "S01revealP": ("FB1_S01_dam-reveal_v5_places", lambda: ov_S01_reveal("places")), "S01revealD": ("FB1_S01_dam-reveal_v5_dates", lambda: ov_S01_reveal("dates"))}

if __name__ == "__main__":
    for key in sys.argv[1:] or list(OVERLAYS):
        name, fn = OVERLAYS[key]
        proj = os.path.join(OUT, name)
        tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
        n, scenes, css = fn()
        for sc in scenes:
            json.dump({"frames": n, "pos": {}}, open(os.path.join(tracks, sc["shot"] + "_track.json"), "w"))
        path, total = acv_cards.build(scenes, tracks, proj, cards_only=True, date=None, fps=FPS,
                                      title=f"Veerappan Flashback 1 {name} (build_fb1_overlays_v1.py)",
                                      extra_css=R.CSS + R.theme_css("final") + CSS + css)
        print(name, "built", round(total, 2), "s")
