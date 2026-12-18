"""Veerappan CH10 (the kidnap) route shots in ChatGPT's look (user, 2026-12-19: "lets build all these scenes with the
same visual approach"): the Blender plates get the colour pass (acv_grade: gpt_night for the night, gpt_overcast for
the monsoon day), day plates get small clouds that sit on the ground (E:/Overlays, acv_clouds + acv_routes.tcloud),
and the overlays use the "gpt" theme (amber route and date box, teal zone, white-hot red dot for places on record).

  python -I build_ch10_gpt_v1.py [S01 S03 ...]      grade the plates (once) and build ch10-gpt/<shot>/index.html
Then snapshot and render each from its folder. Shots and facts: "Rajkumar Kidnap - Route Sequence Plan v1" and the
research doc "Rajkumar Kidnap - How It Happened v1". One short thing to read at a time (user, 2026-12-18).
Footnote numbers are placeholders until the film's source list is numbered.
S10 is built by build_ch10_s10_v2.py (gpt:dot:gptnight).
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOTION = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOTION, "_kit"))
import acv_cards, acv_routes as R, acv_grade as G, acv_clouds as C  # noqa: E402

KID = os.path.join(MOTION, "blender", "veerappan", "kidnap")
TRK = os.path.join(KID, "renders", "tracks")
PLATES = r"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates"
FPS = 24
# day plates: ChatGPT's "brigand's rise" zone, a light teal fill with pale hatching (the night values vanish on green)
DAY_CSS = """
.zone .zsoft { fill: rgba(57,127,120,.22); }
.zone .hl { stroke: rgba(176,238,224,.62); stroke-width: 1.5px; }
.zone .zedge { stroke: #9fe6d8; stroke-width: 2.4px; filter: drop-shadow(0 0 2px rgba(0,0,0,.55)) drop-shadow(0 0 5px rgba(120,220,200,.5)); }
"""
DAY = {"S06", "S07", "S12"}

_tracks = {}


def track(plate):
    if plate not in _tracks:
        _tracks[plate] = json.load(open(os.path.join(TRK, f"{plate}_track.json")))
    return _tracks[plate]


def cut(seq, f0, f1):
    """frames f0..f1 (1-based, both in) of a per-frame list."""
    return seq[f0 - 1:f1]


def ground_pts(tk):
    """per frame, every tracked ground point (pins, route points, zone points), the same points in every frame."""
    n = len(next(iter(tk["pins"].values())))
    out = []
    for k in range(n):
        pts = [v[k] for v in tk["pins"].values()]
        for r in tk["routes"].values():
            pts += r[k]
        for ring in tk["zone"]:
            pts += ring[k]
        out.append(pts)
    return out


def clouds_for(proj, plate, spots, f0, f1, tag):
    """spots = (cloud no, x, y, width, opacity) on the plate's frame f0; returns tcloud layers for frames f0..f1.
    The motion is fitted on the whole plate, so a cloud carries on across a cut inside one plate."""
    tk = track(plate)
    gp = ground_pts(tk)
    media = os.path.join(proj, "assets", "media")
    os.makedirs(media, exist_ok=True)
    lays = []
    for i, (no, x, y, w, op) in enumerate(spots):
        cl = C.cloud_rgba(no, w, op); sh, pad = C.shadow_of(cl)
        cf, sf = f"cloud_{tag}{i}.png", f"cloud_{tag}{i}_shadow.png"
        cl.save(os.path.join(media, cf)); sh.save(os.path.join(media, sf))
        mo = R.ground_motion(cut(gp, f0, len(gp)), x, y)[: f1 - f0 + 1]
        lays.append(R.tcloud(f"c{tag}{i}", mo, f"assets/media/{cf}", f"assets/media/{sf}", cl.width, cl.height,
                             sh.width, sh.height, drift=(2.6, -0.5), fade=1.6))
    return lays


def plate_video(proj, shot, plate, look, f0, f1, hold=0):
    out = os.path.join(proj, "assets", "media", f"{shot}_v1.mp4")
    src = os.path.join(PLATES, f"{plate}_v1", "frames")
    have = {int(f[2:6]) for f in os.listdir(src) if f.startswith("f_")}
    miss = [f for f in range(f0, f1 + 1) if f not in have]
    if miss:
        print(f"  {shot}: {len(miss)} frames of {plate} not rendered yet ({miss[0]}-{miss[-1]}); video not made")
        return False
    if not os.path.exists(out):
        G.encode(src, out, look, first=f0, last=f1, hold=hold, fps=FPS)
    return True


def tlabel(lid, trk, text, start=1.0, out=None):
    """an area's name centred on a tracked point (no marker)."""
    base = R.label(lid, 0, 0, text, start=start, out=out)

    def lay(sid, t0, fps):
        html, js = base(sid, t0, fps)
        gid = f"{sid}{lid}"
        html = html.replace('style="transform:translate(0.0px,0.0px);opacity:0"', 'style="left:0;top:0;opacity:0;will-change:transform"', 1)
        return html, js + [R._follow(gid, trk, t0, fps)]
    return lay


def outline(oid, pts, start, dur=1.2, out=None):
    """A white dashed outline (our reading of an area), drawn on."""
    def lay(sid, t0, fps):
        gid = f"{sid}{oid}"
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
        L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1]))
        html = (f'<svg class="mapsvg" id="{gid}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0">'
                f'<path d="{d}" fill="rgba(232,229,220,.07)" stroke="none"/>'
                f'<path id="{gid}p" d="{d}" fill="none" stroke="#e8e5dc" stroke-width="2.6" stroke-dasharray="10 9" '
                f'style="filter:drop-shadow(0 0 3px rgba(0,0,0,.85)) drop-shadow(0 0 7px rgba(232,229,220,.35))"/></svg>')
        js = [f'tl.set("#{gid}", {{opacity: 1}}, {t0 + start:.4f});',
              f'tl.fromTo("#{gid}p", {{attr: {{"stroke-dashoffset": {L:.0f}, "stroke-dasharray": "{L:.0f} {L:.0f}"}}}}, '
              f'{{attr: {{"stroke-dashoffset": 0}}, duration: {dur}, ease: "sine.inOut"}}, {t0 + start:.4f});',
              f'tl.set("#{gid}p", {{attr: {{"stroke-dasharray": "10 9"}}}}, {t0 + start + dur:.4f});'] + R._out(f"#{gid}", out, t0)
        return html, js
    return lay


# ---------------- the shots ----------------
def S01(proj):
    """30 Jul 2000, night: from the whole forest down to the Talavadi plateau, where it happens (K01, 20 s)."""
    pl, f0, f1 = "K01_descent_night", 1, 480
    ok = plate_video(proj, "CH10_S01", pl, "gpt_night", f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    farm = cut(tk["pins"]["farm"], f0, f1)
    sc = dict(shot="CH10_S01", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=1.4, dur=1.2, out=(9.0, 0.45))],
              over=[tlabel("zl", cut(tk["pins"]["zone_label"], f0, f1), "Thalamalai&ndash;Bannari forests", start=2.2, out=8.6),
                    R.tbeacon("fb", farm, start=11.2),
                    R.tside_label("fl", farm, "Gajanur", side="left", start=11.8)],
              top=[R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("30 July 2000", "DAY 1 OF 108")


def S03(proj):
    """The first night: on foot south into the forest, about 10 km in about 4 hours; we lose them (K02 1-504, 21 s)."""
    pl, f0, f1 = "K02_walk_night", 1, 504
    ok = plate_video(proj, "CH10_S03", pl, "gpt_night", f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    farm = cut(tk["pins"]["farm"], f0, f1)
    walk = cut(tk["routes"]["walk"], f0, f1)
    sc = dict(shot="CH10_S03", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.0, dur=0.6),
                     R.troute("w", walk, start=1.4, dur=16.6, fade=0.0, fade_end=0.3, party=(6, 4, 6),
                              party_label="4 hostages, 5 to 15 armed men", party_label_at=(3.0, 9.5))],
              over=[R.tbeacon("fb", farm, start=0.0),
                    R.tside_label("fl", farm, "Gajanur", side="left", start=0.2, out=3.0),
                    R.tside_label("we", cut(tk["pins"]["walk_end"], f0, f1), "about 10 km, about 4 hours", side="right",
                                  start=15.2)],
              top=[R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("30 July 2000", "DAY 1 OF 108")


def S04(proj):
    """Both STF chiefs at Dimbam, 55 km away, on a tip; planted? no record says (K02 505-840, 14 s)."""
    pl, f0, f1 = "K02_walk_night", 505, 840
    ok = plate_video(proj, "CH10_S04", pl, "gpt_night", f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    walk = cut(tk["routes"]["walk"], f0, f1)
    dim = cut(tk["pins"]["Dimbam"], f0, f1)
    sc = dict(shot="CH10_S04", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.0, dur=0.3),
                     R.troute("w", walk, reveal=[(0.0, 1.0), (1.0, 1.0)], fade=0.0, fade_end=0.3)],
              over=[R.tbeacon("db", dim, start=6.6),   # Dimbam enters the frame at ~6.7 s
                    R.tside_label("dl", dim, "Dimbam", side="right", start=7.8)],
              top=[R.card("c1", 1180, 250, "Both STF chiefs were at Dimbam", ["55 km away, on a tip"], fn=3, start=8.0, out=10.8),
                   R.card("c2", 1180, 250, "Was the tip planted?", ["no record says"], start=11.1),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("30 July 2000", "DAY 1 OF 108")


K03_CLOUDS = [(1, 330, 250, 330, 0.55), (5, 1240, 170, 290, 0.5), (9, 1620, 520, 360, 0.5),
              (14, 760, 640, 300, 0.45), (1, 120, 820, 340, 0.45), (5, 1500, -60, 320, 0.5), (9, 520, -40, 300, 0.5)]


def S06(proj):
    """Held: an area, never a pin; the camps moved 50 to 80 times, accounts differ (K03 1-480, 20 s, overcast day)."""
    pl, f0, f1 = "K03_drift_day", 1, 480
    ok = plate_video(proj, "CH10_S06", pl, "gpt_overcast", f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    sc = dict(shot="CH10_S06", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=1.0, dur=1.4)],
              over=clouds_for(proj, pl, K03_CLOUDS, f0, f1, "a")
              + [tlabel("zl", cut(tk["pins"]["zone_label"], f0, f1), "Thalamalai&ndash;Bannari forests", start=2.0, out=8.8)],
              top=[R.card("c1", 1180, 250, "The camps moved 50 to 80 times", ["accounts differ"], fn=4, start=9.6),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("2 August 2000", "DAY 4 OF 108")


def S07(proj):
    """2 Aug, 6.30 am: Gopal walks in from Talavadi, mission 1 of 6; the line fades into the forests (K03 481-840, 15 s)."""
    pl, f0, f1 = "K03_drift_day", 481, 840
    ok = plate_video(proj, "CH10_S07", pl, "gpt_overcast", f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    tv = cut(tk["pins"]["Talavadi"], f0, f1)
    sc = dict(shot="CH10_S07", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.0, dur=0.3, out=(2.0, 0.55)),
                     R.troute("g", cut(tk["routes"]["gopal"], f0, f1), start=3.0, dur=8.0, fade=0.0, fade_end=0.4,
                              party=(0, 1, 0))],
              over=_k03_clouds_continued(proj, f0, f1)
              + [R.tbeacon("tb", tv, start=0.8), R.tside_label("tl", tv, "Talavadi", side="right", start=1.3, out=6.0)],
              top=[R.card("c1", 1180, 250, "Gopal walks in, mission 1 of 6", ["6.30 am, from Talavadi"], fn=5, start=6.6),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("2 August 2000", "DAY 4 OF 108")


def _k03_clouds_continued(proj, f0, f1):
    """S06's clouds carry on into S07 (one plate, one move): the same spots on frame 1, cut at f0."""
    tk = track("K03_drift_day"); gp = ground_pts(tk)
    media = os.path.join(proj, "assets", "media"); os.makedirs(media, exist_ok=True)
    lays = []
    for i, (no, x, y, w, op) in enumerate(K03_CLOUDS):
        cl = C.cloud_rgba(no, w, op); sh, pad = C.shadow_of(cl)
        cf, sf = f"cloud_a{i}.png", f"cloud_a{i}_shadow.png"
        cl.save(os.path.join(media, cf)); sh.save(os.path.join(media, sf))
        mo = R.ground_motion(gp, x, y)
        # the drift went on through S06: start S07's wind where S06's left off
        mo = [(px + 2.6 * (f0 - 1) / FPS * s, py - 0.5 * (f0 - 1) / FPS * s, s) for px, py, s in mo[f0 - 1:f1]]
        lays.append(R.tcloud(f"ca{i}", mo, f"assets/media/{cf}", f"assets/media/{sf}", cl.width, cl.height,
                             sh.width, sh.height, drift=(2.6, -0.5), fade=0.01))
    return lays


def S12(proj):
    """OUR READING: the camps drifted south, near roads; three clues mark one by one (K04 still, 21 s, day)."""
    secs = 21.0
    out = os.path.join(proj, "assets", "media", "CH10_S12_v1.mp4")
    if not os.path.exists(out):
        G.encode_still(os.path.join(PLATES, "K04_home_day_v1", "K04_home_day_v1.png"), out, "gpt_overcast", secs, fps=FPS)
    tk = track("K04_home_day")
    P = {k: v[0] for k, v in tk["pins"].items()}
    n = int(secs * FPS)
    zone = [[ring[0]] * n for ring in tk["zone"]]
    # the southern part of the forests: the zone's own edge south of 11.625 N, closed by a straight line (our reading)
    vec = json.load(open(os.path.join(KID, "data", "region_vectors.json"))); g = vec["grid"]
    lat = []
    for ring in vec["zone"]:
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            k = max(1, int(math.hypot(x1 - x0, y1 - y0) / 250))
            lat += [g["clat"] + (y0 + (y1 - y0) * i / k) / g["my"] for i in range(k)]
    zp = tk["zone"][0][0]
    assert len(zp) == len(lat), (len(zp), len(lat))
    south = [(p[0], p[1]) for p, la in zip(zp, lat) if la < 11.652]
    B = tk["routes"]["B"][0]
    gov = [B[int(len(B) * 0.55)], P["erode_dir"]]                      # 16 Oct: camp at 5 pm, Erode by 7.30 pm (direction only)
    rel = [B[int(len(B) * 0.72)], P["Bannari"]]
    (gx0, gy0), (gx1, gy1) = gov[0][:2], gov[1][:2]
    ey = gy0 + (gy1 - gy0) * (1700 - gx0) / (gx1 - gx0)               # where the Erode line passes x = 1700                        # 14 Nov, version B: about 5 km on foot to the highway
    sc = dict(shot="CH10_S12", date=False, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.4, dur=1.0, out=(16.4, 0.35)),
                     R.route("rg", [tuple(p[:2]) for p in gov], start=7.4, dur=2.2, fade=0.0, out=(11.6, 0.0)),
                     R.route("rr", [tuple(p[:2]) for p in rel], start=12.2, dur=1.4, fade=0.0, out=(16.4, 0.0)),
                     outline("os", south, start=16.6, dur=1.6)],
              over=[R.label("el", 1700, ey - 40, "towards Erode", start=8.8, out=11.6),
                    R.beacon("tb", *P["Talavadi"][:2], start=1.6, out=(6.6, 0.0)),
                    R.side_label("tl", P["Talavadi"][0] + 4, P["Talavadi"][1], "Talavadi", side="right", start=2.0, out=6.6),
                    R.beacon("bb", *P["Bannari"][:2], start=2.6),
                    R.side_label("bl", P["Bannari"][0] + 4, P["Bannari"][1], "Bannari", side="right", start=3.0, out=16.4)],
              top=[R.card("c1", 1180, 250, "27&ndash;28 Sep &middot; Nagappa", ["a long day's walk to Talavadi or Bannari"], fn=1, start=2.4, out=6.6),
                   R.card("c2", 1180, 250, "16 Oct &middot; Govindaraj", ["leaves at 5 pm, in Erode by 7.30 pm"], fn=2, start=7.8, out=11.6),
                   R.card("c3", 1180, 250, "14 Nov &middot; " + R.version("B", "the release"), ["about 5 km on foot to the highway"], fn=3, start=12.6, out=16.4),
                   R.card("c4", 1180, 250, "OUR READING", ["the camps drifted south, near the roads"], start=17.6),
                   R.track_kick()])
    clouds = [(9, 1500, 140, 300, 0.42), (1, 150, 700, 280, 0.40), (14, 980, 70, 260, 0.38)]
    media = os.path.join(proj, "assets", "media"); os.makedirs(media, exist_ok=True)
    for i, (no, x, y, w, op) in enumerate(clouds):
        cl = C.cloud_rgba(no, w, op); sh, pad = C.shadow_of(cl)
        cl.save(os.path.join(media, f"cloud_s{i}.png")); sh.save(os.path.join(media, f"cloud_s{i}_shadow.png"))
        sc["under"].insert(1, R.tcloud(f"cs{i}", [(x, y, 1.0)] * n, f"assets/media/cloud_s{i}.png",
                                       f"assets/media/cloud_s{i}_shadow.png", cl.width, cl.height, sh.width, sh.height,
                                       drift=(3.2, -0.6), fade=1.6))
    return True, n, [sc], None


SHOTS = {"S01": S01, "S03": S03, "S04": S04, "S06": S06, "S07": S07, "S12": S12}

if __name__ == "__main__":
    want = sys.argv[1:] or list(SHOTS)
    for name in want:
        proj = os.path.join(HERE, "ch10-gpt", name)
        tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
        os.makedirs(os.path.join(proj, "assets", "media"), exist_ok=True)
        ok, n, scenes, date = SHOTS[name](proj)
        for sc in scenes:
            json.dump({"frames": n, "pos": {}}, open(os.path.join(tracks, sc["shot"] + "_track.json"), "w"))
        path, total = acv_cards.build(scenes, tracks, proj, date=date, fps=FPS,
                                      title=f"Veerappan {scenes[0]['shot']} in ChatGPT's look (build_ch10_gpt_v1.py)",
                                      extra_css=R.CSS + R.theme_css("gpt") + (DAY_CSS if name in DAY else ""))
        print(name, "built", round(total, 2), "s", "" if ok else "(plate not ready: no video yet)")
