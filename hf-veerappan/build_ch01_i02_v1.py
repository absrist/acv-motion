"""Veerappan Chapter I, I-02 (0:06-0:40): the night again, minute by minute, in the version most witnesses gave in court.
OVERLAY on a transparent page for Premiere, over CH01_I02_farm_from_above_plate_v1.mp4 (36 s = 34 s + 1 s handles;
the PC's approved two-tone farm, seen from high above: chapter1/i02_farm_top_cam.py + kidnap/farm_motion.py,
push 1.0 -> 1.06 toward (0.42, 0.52)). The PC took I-02 from the Mac's list (user, 20 Dec 22:15: "Share with MAC").

Facts (kidnap research doc, steps 2-5; Madras High Court record; Frontline; The Hindu; Rediff):
  - most witnesses in court: about 8.30 to 9 pm, five men walking from the old house to sleep in the new one were
    stopped in front of the new house and asked where Rajkumar was; Frontline's early report: the gang stormed the new
    house itself -> version card A / B, no source names on screen (they go in the description)
  - the old house: "Ayya, polaam" ("Sir, let's go"); led out with his hands tied behind his back
  - three more taken: Govindaraj, Nagesh, Nagappa
The clock runs 8:30 -> 9:15 PM across the shot (the window the accounts give; the steps are not timed to the minute).
Look: the final card system (gold date and clock, one-box cards, red ripple dots for places on record, the amber route
for people moving). One thing at a time.

  python -I build_ch01_i02_v1.py   -> ch01-i02-ov/CH01_I02_farm_from_above_overlay_v1/index.html
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit")); sys.path.insert(0, HERE)
import acv_cards, acv_routes as R  # noqa: E402
from build_fb1_overlays_v1 import CSS as FB_CSS, dates  # noqa: E402

NAME = "CH01_I02_farm_from_above_overlay_v1"
OUT = os.path.join(HERE, "ch01-i02-ov", NAME)
FPS = 24
N = 36 * FPS
ZOOM, FOCUS = (1.0, 1.06), (0.42, 0.52)          # chain_i02_pc.sh -> farm_motion.py


def _ease(t):
    return t * t * (3 - 2 * t)


def push_xy(x, y, f, n=N):
    """farm_motion.py's push: screen position at frame f of a point picked on the still (1920 x 1080)."""
    t = _ease(f / max(n - 1, 1)); z = ZOOM[0] + (ZOOM[1] - ZOOM[0]) * t
    cx = 0.5 + (FOCUS[0] - 0.5) * t; cy = 0.5 + (FOCUS[1] - 0.5) * t
    c = 1.0 / z
    x0 = min(max(cx - c / 2, 0.0), 1.0 - c); y0 = min(max(cy - c / 2, 0.0), 1.0 - c)
    return (x / 1920 - x0) * z * 1920, (y / 1080 - y0) * z * 1080


def held(x, y):
    return [[*push_xy(x, y, f), 1] for f in range(N)]


def path_track(pts, spacing=22.0):
    rs, _ = R._resample(pts, spacing)
    return [[[*push_xy(p[0], p[1], f), 1] for p in rs] for f in range(N)]


CLOCK_CSS = """
.fbc { position: absolute; right: 72px; top: 58px; font-family: "Courier Prime"; font-weight: 700; font-size: 34px; letter-spacing: .10em;
       white-space: nowrap; color: #FFD49A; -webkit-text-stroke: 1.0px #FFA238; filter: url(#acvGlowDay); }
"""


def clock(gid, t_in=1.0, t_end=35.0, a=(20, 30), b=(21, 15)):
    """the night's clock in the day-line slot, a minute at a time from a to b (24 h) between t_in and t_end."""
    def lay(sid, t0, fps):
        g = f"{sid}{gid}"
        m0, m1 = a[0] * 60 + a[1], b[0] * 60 + b[1]
        texts = []
        for f in range(N):
            u = min(max((f / fps - t_in) / (t_end - t_in), 0.0), 1.0)
            m = int(m0 + (m1 - m0) * u)
            texts.append(f"{(m // 60) - 12}:{m % 60:02d} PM")
        html = f'<div class="fbc" id="{g}" style="opacity:0"></div>'
        js = [f'tl.to("#{g}", {{opacity: 1, duration: 0.45, ease: "power1.out"}}, {t0 + t_in:.4f});',
              (f"{{ const V = {json.dumps(texts, separators=(',', ':'))}; const e = document.getElementById('{g}'); "
               f"window.__acvT.push({{ t0: {t0:.4f}, n: V.length, fps: {fps}, draw: (k) => {{ e.textContent = V[k]; }} }}); }}")]
        return html, js
    return lay


def overlay():
    new_house = held(1300, 560)                   # the new house's flat roof, in its walled yard
    old_house = held(772, 628)                    # the old house's lit verandah, facing the road
    walk = path_track([(1112, 604), (1010, 640), (900, 664), (800, 646)])   # from the new house's front across the road
    CARD = (1848, 132)
    sc = dict(shot="CH01_I02", date=False, pins=[],
              under=[R.track_runtime(), dates("dt", [("SUNDAY, 30 JULY 2000", 0, None)]), clock("ck"),
                     R.troute("rw", walk, start=9.6, dur=2.6, step_m=2.0, glow_m=2.4, out=19.0),
                     R.tbeacon("bn", new_house, start=1.5, until=9.6, out=9.4),
                     R.tbeacon("bo", old_house, start=11.0, until=35.0, out=34.4)],
              over=[R.tside_label("ln", new_house, "The new house", side="right", start=1.9, out=9.4),
                    R.tside_label("lo", old_house, "The old house", side="left", start=11.4, out=34.4)],
              top=[R.vcard("vn", *CARD, [("A", "Stopped in front of it", None, False), ("B", "The house was stormed", None, False)],
                           head="ACCOUNTS DIFFER", start=2.8, out=6.6),
                   R.ecard("e1", *CARD, "\u201cWhere is he?\u201d", "Outside the new house", start=7.0, out=9.4),
                   R.ecard("e2", *CARD, "\u201cAyya, polaam\u201d", "\u201cSir, let\u2019s go\u201d", start=12.8, out=18.8),
                   R.ecard("e3", *CARD, "Hands tied", "Led out into the rain", start=19.4, out=25.8),
                   R.ecard("e4", *CARD, "Three more taken", "Govindaraj \u00b7 Nagesh \u00b7 Nagappa", start=26.4, out=34.4),
                   R.track_kick()])
    return [sc]


if __name__ == "__main__":
    tracks = os.path.join(OUT, "tracks"); os.makedirs(tracks, exist_ok=True)
    scenes = overlay()
    json.dump({"frames": N, "pos": {}}, open(os.path.join(tracks, "CH01_I02_track.json"), "w"))
    path, total = acv_cards.build(scenes, tracks, OUT, cards_only=True, date=None, fps=FPS,
                                  title=f"Veerappan Chapter I {NAME} (build_ch01_i02_v1.py)",
                                  extra_css=R.CSS + R.theme_css("final") + FB_CSS + CLOCK_CSS)
    print(NAME, "built", round(total, 2), "s")
