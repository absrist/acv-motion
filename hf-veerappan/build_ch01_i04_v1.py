"""Veerappan Chapter I, I-04: the night drive, Gajanur to Bengaluru, 30-31 July 2000 (Mac, 2026-12-20).

Plate: blender/veerappan/chapter1/build_nightmap_v1.py (264 frames, 11 s); tracks from its "track" mode
(chapter1/tracks/I04_night_drive_track.json: the OSRM road every 250 m + every town, per frame).
Overlay in the kit's theme "final" (golden-orange neon date + counter + route, 16:15 approved): the drive drawn on
behind one golden headlight dot that the camera follows; red beacons + box-card names for four places only
(Gajanur, Chamarajanagar, Maddur, Bengaluru; Mysuru never comes into frame, so it is left out); one event card.
Overlays stay separate from the plate (user, 20 Dec 16:17: comp in Premiere): I04_PASS=overlay (default) writes a
transparent page, render it with --format mov; I04_PASS=comp puts it over the plate for review.

  python3 -I build_ch01_i04_v1.py        -> ch01-final/I04-overlay/index.html
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOTION = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOTION, "_kit"))
import acv_cards, acv_routes as R  # noqa: E402

TRK = os.path.join(MOTION, "blender", "veerappan", "chapter1", "tracks", "I04_night_drive_track.json")
FPS = 24
CARD = (1848, 132)
SHOT = "CH01_I04_night_drive"

HEAD_CSS = """
.headl { position:absolute; left:0; top:0; width:0; height:0; will-change:transform; }
.headl i { position:absolute; left:-5px; top:-5px; width:10px; height:10px; border-radius:50%;
  background:#FFE7C2; box-shadow:0 0 3px 1px #FFB04A, 0 0 10px 3px rgba(255,150,44,.75), 0 0 26px 8px rgba(236,112,12,.35); }
"""


def head_keys(route, t_start, t_end, aim=(930, 560)):
    """per frame, the route index the drawn line has reached: the visible route point nearest `aim` on screen
    (so the head stays in the middle of the moving frame), never going back, smoothed; 0 before t_start."""
    n, m = len(route), len(route[0])
    idx = []
    for fr in route:
        best, bi = 1e18, 0
        for i, p in enumerate(fr):
            if p[2]:
                d = (p[0] - aim[0]) ** 2 + (p[1] - aim[1]) ** 2
                if d < best: best, bi = d, i
        idx.append(bi)
    for k in range(1, n): idx[k] = max(idx[k], idx[k - 1])
    sm = []
    for k in range(n):
        w = idx[max(0, k - 6):k + 7]; sm.append(sum(w) / len(w))
    for k in range(1, n): sm[k] = max(sm[k], sm[k - 1])
    f0 = int(round(t_start * FPS)); f1 = int(round(t_end * FPS))
    out = []
    for k in range(n):                            # ease in from 0 at f0 to the tracked head by f0 + 30, end at m-1
        if k < f0: v = 0.0
        else:
            u = min(1.0, (k - f0) / 30.0); u = u * u * (3 - 2 * u); v = sm[k] * u
        if k >= f1: v = m - 1
        out.append(v)
    for k in range(1, n): out[k] = max(out[k], out[k - 1])
    return out


def headlight(hid, route, hk, start):
    def lay(sid, t0, fps):
        gid = f"{sid}{hid}"
        pts = []
        for k, fr in enumerate(route):
            i = hk[k]; a = int(math.floor(i)); b = min(a + 1, len(fr) - 1); u = i - a
            pa, pb = fr[a], fr[b]
            pts.append([pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u, 1 if (pa[2] or pb[2]) else 0])
        html = f'<div class="headl" id="{gid}" style="opacity:0"><i></i></div>'
        js = [R._follow(gid, pts, t0, fps), f'tl.to("#{gid}", {{opacity: 1, duration: 0.4}}, {t0 + start:.4f});']
        return html, js
    return lay


def scene():
    tk = json.load(open(TRK))
    n = tk["frames"]; P = tk["pins"]; route = tk["routes"]["drive"]; m = len(route[0])
    hk = head_keys(route, 0.5, 10.4)
    reveal = [(k / FPS, hk[k] / (m - 1)) for k in range(n)]
    sc = dict(shot=SHOT, ver="v1", date=True, pins=[],
              under=[R.track_runtime(),
                     R.troute("d", route, reveal=reveal, fade=0.0, step_m=250.0, glow_m=900.0)],
              over=[headlight("hl", route, hk, 0.5),
                    R.tbeacon("gb", P["Gajanur"], start=0.1, until=1.4),
                    R.tside_label("gl", P["Gajanur"], "Gajanur", side="right", start=0.2, out=1.25),
                    R.tbeacon("cb", P["Chamarajanagar"], start=1.0, until=2.9),
                    R.tside_label("cl", P["Chamarajanagar"], "Chamarajanagar", side="left", start=1.2, out=2.6),
                    R.tbeacon("mb", P["Maddur"], start=4.0, until=6.5),
                    R.tside_label("ml", P["Maddur"], "Maddur", side="right", start=4.2, out=6.2),
                    R.tbeacon("bb", P["Bengaluru"], start=7.4),
                    R.tside_label("bl", P["Bengaluru"], "Bengaluru", side="right", start=7.6)],
              top=[R.ecard("e1", *CARD, "Parvathamma drives to Bengaluru", "About 200 km &middot; the likely road",
                           kind="reading", start=2.8, out=7.2),
                   R.track_kick()])
    return n, sc


if __name__ == "__main__":
    PASS = os.environ.get("I04_PASS", "overlay")
    proj = os.path.join(HERE, "ch01-final", "I04-" + PASS)
    tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
    n, sc = scene()
    json.dump({"frames": n, "pos": {}}, open(os.path.join(tracks, SHOT + "_track.json"), "w"))
    path, total = acv_cards.build([sc], tracks, proj, date=("30&ndash;31 July 2000", "DAY 1 / 108"), fps=FPS,
                                  cards_only=(PASS == "overlay"), title="Veerappan CH01 I-04 night drive (build_ch01_i04_v1.py)",
                                  extra_css=R.CSS + R.theme_css("final") + HEAD_CSS)
    print("built", path, round(total, 2), "s")
