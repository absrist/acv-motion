"""Veerappan cold open ("The Farmhouse", script v1): the OVERLAYS, on transparent pages, for Premiere (2026-12-20, PC).

User, 20 Dec 16:17: "lets keep the overlays separate. We can comp that in premiere pro"; 16:25: "Meanwhile develop the
next ones... Maybe get some overlays done." The cold-open cut v1 has orange notes where cards are missing; these fill
them, in the approved look (theme "final": neon golden-orange date and counter with a grainy glow, one-box cards).

  INTRO_S01_date_overlay_v1        over CH10_S01 (the night descent) or black: SUNDAY, 30 JULY 2000 / ABOUT 9 PM
  INTRO_S02_farm_overlay_v1        over INTRO_S02_gajanur_farm_push_v1 (40 s): the date; the village in a box card;
                                   "The old house"; then the armed men as small marks (not figures) walking out of the
                                   dark to the old house's porch, and the VERSION card "Armed men: 5 to 15 / Accounts differ"
  INTRO_S07_day_counter_overlay_v1 4.5 s: DAY 1 / 108, then it runs to 108 ("He would keep Rajkumar for 108 days")
  INTRO_S07_road_overlay_v1        over INTRO_S07_papparapatti_ambulance_road_v1 (2.5 s): 18 OCTOBER 2004

The farm marks follow the plate's push exactly: farm_motion.py --zoom 1.0 1.08 --focus 0.37 0.52, smoothstep over
960 frames (chain_coldopen_post.sh). Points are picked on the push's first frame (1920 x 1080).
  python -I build_coldopen_overlays_v1.py [S01 S02 C07 R07]  -> coldopen-ov/<name>/index.html
Facts: the cold-open script's notes (number of men: 5 to 15 across accounts; Frontline / The Hindu / the court record).
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit"))
import acv_cards, acv_routes as R  # noqa: E402

OUT = os.path.join(HERE, "coldopen-ov")
FPS = 24
CARD = (1848, 132)
DATE = ("SUNDAY, 30 JULY 2000", "ABOUT 9 PM")


# ---------- the farm push (farm_motion.py) ----------
def _ease(t):
    return t * t * (3 - 2 * t)


def push_xy(x, y, f, n=960, zoom=(1.0, 1.08), focus=(0.37, 0.52)):
    """screen position at frame f (0-based) of a point (x, y) picked on the push's first frame."""
    t = _ease(f / max(n - 1, 1)); z = zoom[0] + (zoom[1] - zoom[0]) * t
    cx = 0.5 + (focus[0] - 0.5) * t; cy = 0.5 + (focus[1] - 0.5) * t
    c = 1.0 / z
    x0 = min(max(cx - c / 2, 0.0), 1.0 - c); y0 = min(max(cy - c / 2, 0.0), 1.0 - c)
    return (x / 1920 - x0) * z * 1920, (y / 1080 - y0) * z * 1080


def held_track(x, y, n=960):
    return [[*push_xy(x, y, f, n), 1] for f in range(n)]


def tplace(lid, trk, title, sub="", start=1.0, out=None):
    """a place name as ONE box card (the title, then a smaller caps line), centred on a tracked point."""
    def lay(sid, t0, fps):
        gid = f"{sid}{lid}"
        sb = f'<div class="es">{sub}</div>' if sub else ""
        html = (f'<div class="tlay" id="{gid}" style="left:0;top:0;opacity:0;will-change:transform">'
                f'<div class="ecard place" style="left:0;top:0;transform:translate(-50%,-50%)"><div class="et">{title}</div>{sb}</div></div>')
        js = [R._follow(gid, trk, t0, fps), f'tl.to("#{gid}", {{opacity: 1, duration: 0.45, ease: "power1.out"}}, {t0 + start:.4f});'] + R._out(f"#{gid}", out, t0)
        return html, js
    return lay


MEN_CSS = """
.ecard.place { padding: 11px 18px 10px; white-space: nowrap; }
.ecard.place .et { font-size: 30px; }
.ecard.place .es { font-size: 18px; margin-top: 6px; }
.men { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; pointer-events: none; }
.men .m { position: absolute; left: -4px; top: -4px; width: 8px; height: 8px; border-radius: 50%; background: #FFD69A;
          box-shadow: 0 0 0 1px rgba(40,14,0,.55), 0 0 4px 1px rgba(255,150,44,.95), 0 0 11px 3px rgba(255,128,20,.45);
          will-change: transform, opacity; visibility: hidden; }
"""


def men(gid, groups, t_in, t_walk, t_out, n=960, fps=FPS, seed=5):
    """armed men as small marks (script: "Small marks, not figures, come out of the dark toward the houses").
    groups = [(count, [(x, y), ...] path on the push's first frame)]. Each mark walks its group's path a little behind
    the one before it, a few px to one side, with a small sway; they fade in at their start, walk from t_walk[0] to
    t_walk[1] (seconds), bunch at the porch and fade out at t_out. Positions follow the plate's push."""
    import random
    rnd = random.Random(seed)

    def along(path, s):   # point at distance s (px) along a polyline (clamped)
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            L = math.hypot(bx - ax, by - ay)
            if s <= L:
                u = s / L if L else 0; return ax + (bx - ax) * u, ay + (by - ay) * u, (bx - ax) / (L or 1), (by - ay) / (L or 1)
            s -= L
        (ax, ay), (bx, by) = path[-2], path[-1]; L = math.hypot(bx - ax, by - ay) or 1
        return bx, by, (bx - ax) / L, (by - ay) / L

    marks = []
    for count, path in groups:
        total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))
        for i in range(count):
            lag = 16.0 * i + rnd.uniform(-4, 4)           # px behind the leader
            side = rnd.uniform(-9, 9); ph = rnd.uniform(0, 6.28); sp = rnd.uniform(0.96, 1.04)
            stop = total - lag * 0.55                       # they bunch up at the porch
            fr = []
            for f in range(n):
                t = f / fps
                if t < t_in or t > t_out + 0.6:
                    fr.append(None); continue
                u = min(max((t - t_walk[0]) / (t_walk[1] - t_walk[0]), 0.0), 1.0)
                s = min(_ease(u) * total * sp - lag, stop)
                x, y, dx, dy = along(path, max(s, -lag * 0.0) if s > 0 else 0.0)
                if s < 0:                                   # not on the path yet: waiting in the dark behind the leader
                    x, y = x - dx * (-s), y - dy * (-s)
                walking = 0.02 < u < 0.98
                sway = (1.6 * math.sin(t * 5.2 + ph)) if walking else 0.0
                x += -dy * (side + sway); y += dx * (side + sway)
                a = min(1.0, (t - t_in) / 0.8) * (1.0 if t < t_out else max(0.0, 1 - (t - t_out) / 0.6))
                sx, sy = push_xy(x, y, f, n)
                fr.append((round(sx, 1), round(sy, 1), round(a, 3)))
            marks.append(fr)

    def lay(sid, t0, fps_):
        g = f"{sid}{gid}"
        html = f'<div class="men" id="{g}">' + "".join(f'<div class="m" id="{g}m{i}"></div>' for i in range(len(marks))) + "</div>"
        data = [[(-9999, -9999, 0) if p is None else p for p in m] for m in marks]
        D = json.dumps([[c for p in m for c in p] for m in data], separators=(",", ":"))
        js = [(f"{{ const D = {D}; const E = D.map((_, i) => document.getElementById('{g}m' + i)); "
               f"window.__acvT.push({{ t0: {t0:.4f}, n: {n}, fps: {fps_}, draw: (k) => {{ for (let i = 0; i < D.length; i++) {{ "
               "const x = D[i][3*k], y = D[i][3*k+1], a = D[i][3*k+2]; const e = E[i]; "
               "if (x < -9000 || a <= 0) { e.style.visibility = 'hidden'; continue; } e.style.visibility = 'visible'; "
               "e.style.opacity = a; e.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)'; } } }); }")]
        return html, js
    return lay


COUNTER_CSS = """
.dc { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; display: flex; flex-direction: column;
      align-items: center; justify-content: center; }
.dc .big { font-family: "Courier Prime"; font-weight: 700; font-size: 112px; line-height: 1; letter-spacing: .08em;
           color: #FFD49A; -webkit-text-stroke: 2px #FFA238; filter: url(#acvGlowDate); white-space: nowrap; }
.dc .of { font-family: "Courier Prime"; font-weight: 700; font-size: 34px; letter-spacing: .22em; margin-top: 22px;
          color: #FFD49A; -webkit-text-stroke: 1px #FFA238; filter: url(#acvGlowDay); }
"""


def day_counter(n_frames, hold=1.4, run=2.0):
    """DAY 1 in the middle of the frame, then it runs to 108 (ease in-out) and holds."""
    def lay(sid, t0, fps):
        g = f"{sid}dc"
        html = f'<div class="dc" id="{g}" style="opacity:0"><div class="big" id="{g}n">DAY 1</div><div class="of">OF 108 DAYS</div></div>'
        vals = []
        for f in range(n_frames):
            t = f / fps
            u = min(max((t - hold) / run, 0.0), 1.0); u = u * u * (3 - 2 * u)
            vals.append(1 + int(round(u * 107)))
        js = [f'tl.to("#{g}", {{opacity: 1, duration: 0.35, ease: "power1.out"}}, {t0 + 0.05:.4f});',
              (f"{{ const V = {json.dumps(vals, separators=(',', ':'))}; const e = document.getElementById('{g}n'); "
               f"window.__acvT.push({{ t0: {t0:.4f}, n: V.length, fps: {fps}, draw: (k) => {{ e.textContent = 'DAY ' + V[k]; }} }}); }}")]
        return html, js
    return lay


# ---------- the overlays ----------
def ov_S01():
    n = 20 * FPS   # CH10_S01 is 20 s; the editor trims
    return n, [dict(shot="INTRO_S01", date=True, pins=[], under=[], over=[], top=[])], DATE, ""


def ov_S02():
    n = 960        # the farm push, 40 s
    village = held_track(1010, 236, n)        # over the village roofs, above the two houses
    old_house = held_track(878, 486, n)       # the old house's east roof end (its label sits to the right)
    groups = [
        (5, [(470, 905), (560, 820), (640, 720), (712, 642)]),    # up the walkway from the road
        (4, [(150, 700), (300, 690), (470, 662), (640, 630)]),    # across the dark yard on the west
        (3, [(1080, 690), (960, 668), (860, 648), (792, 630)]),   # along the road from the east
    ]
    sc = dict(shot="INTRO_S02", date=True, pins=[],
              under=[R.track_runtime(), men("mn", groups, t_in=24.4, t_walk=(25.0, 34.0), t_out=38.4, n=n)],
              over=[tplace("vl", village, "Dodda Gajanur", "Tamil Nadu &middot; 4 km from Karnataka", start=1.6, out=9.0),
                    R.tside_label("oh", old_house, "The old house", side="right", start=17.0, out=23.4)],
              top=[R.ecard("ev", *CARD, "Armed men: 5 to 15", "Accounts differ", start=27.2, out=35.6),
                   R.track_kick()])
    return n, [sc], DATE, MEN_CSS


def ov_C07():
    n = int(4.5 * FPS)
    sc = dict(shot="INTRO_S07c", date=False, pins=[], under=[R.track_runtime(), day_counter(n)], over=[], top=[R.track_kick()])
    return n, [sc], None, COUNTER_CSS


def ov_R07():
    n = 60         # the ambulance road, 2.5 s
    return n, [dict(shot="INTRO_S07r", date=True, pins=[], under=[], over=[], top=[])], ("18 OCTOBER 2004", ""), ""


OVERLAYS = {"S01": ("INTRO_S01_date_overlay_v1", ov_S01), "S02": ("INTRO_S02_farm_overlay_v1", ov_S02),
            "C07": ("INTRO_S07_day_counter_overlay_v1", ov_C07), "R07": ("INTRO_S07_road_overlay_v1", ov_R07)}

if __name__ == "__main__":
    for key in sys.argv[1:] or list(OVERLAYS):
        name, fn = OVERLAYS[key]
        proj = os.path.join(OUT, name)
        tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
        n, scenes, date, css = fn()
        for sc in scenes:
            json.dump({"frames": n, "pos": {}}, open(os.path.join(tracks, sc["shot"] + "_track.json"), "w"))
        path, total = acv_cards.build(scenes, tracks, proj, cards_only=True, date=date, fps=FPS,
                                      title=f"Veerappan cold open {name} (build_coldopen_overlays_v1.py)",
                                      extra_css=R.CSS + R.theme_css("final") + css)
        print(name, "built", round(total, 2), "s")
