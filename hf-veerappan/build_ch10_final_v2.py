"""Veerappan CH10 (the kidnap): FINAL comps on the land v2 plates (2026-12-20, PC; user: "CH10 final comps").

What changed from the v1 comps (build_ch10_gpt_v1.py / build_ch10_east_v1.py / build_ch10_s10_v2.py), from the
user's notes on first cut v1 (CH10 redo brief v2, sections 1, 4, 5.4) and the rules made since:
  - plates: the v2 renders (land v2 formula, dense thick forest), each through kidnap/../_kit/acv_alive.py first
    (glow grade, clouds pinned to the land with their shadows, breathing town lights, light grain):
    Graded v2/<plate>_alive_v3.mp4. Stills (S10, S12): the 4K v2 stills, glow-graded. No clouds anywhere (user, 20 Dec 15:16).
  - cards: kit theme "final" (acv_routes.FINAL_EXTRA): the date with NO box, DAY n / 108 top-right with no box,
    ONE box per event card (title + a smaller date / place line), versions one line each in one box, OUR READING in
    an orange outline, map titles in a box card, people's routes neon red with a hot core and a soft halo (20 Dec
    12:10), zones teal, version C grey and dashed. The film's palette (20 Dec 00:05). Fewer words (brief 5.4).
  - tracks: renders/tracks_v2 (render_plate.py track mode on the v2 .blend files).

  python -I build_ch10_final_v2.py [S01 S03 ...]   -> ch10-final/<shot>/index.html (+ the shot's plate video)
Then from ch10-final/<shot>/: snapshot, then render (see render_ch10_final_v2.sh).
Facts: "Rajkumar Kidnap - How It Happened v1"; disputed facts as versions, then OUR READING. Footnote numbers are
placeholders until the film's source list is numbered. Muzhiyanur: a zone, never a pin; the host is "a local leader".
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOTION = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOTION, "_kit"))
sys.path.insert(0, HERE)
import acv_cards, acv_routes as R, acv_grade as G, acv_clouds as C  # noqa: E402

KID = os.path.join(MOTION, "blender", "veerappan", "kidnap")
TRK = os.path.join(KID, "renders", "tracks_v2")
PLATES = os.path.join("S:/ACViO" if os.name == "nt" else os.path.expanduser("~/ACViO"), "Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates")
GRADED = os.path.join(PLATES, "Graded v2")
STILLS = os.path.join(PLATES, "S10 S12 stills v2 (4K)")
OUT = os.path.join(HERE, "ch10-final")
FPS = 24
CARD = (1848, 132)            # event cards: right edge 72 px in, under the DAY counter (top right)
DAY_CSS = """
.zone .zsoft { fill: rgba(57,127,120,.20); }
.zone .hl { stroke: rgba(176,238,224,.55); stroke-width: 1.4px; }
.zone .zedge { stroke: #9fe6d8; stroke-width: 2.2px; filter: drop-shadow(0 0 2px rgba(0,0,0,.55)) drop-shadow(0 0 5px rgba(120,220,200,.45)); }
"""
NIGHT_ZONE = """
.zone .zsoft { fill: rgba(57,127,120,.10); }
.zone .hl { stroke: rgba(120,200,188,.45); stroke-width: 1.3px; }
.zone .zedge { stroke: #6fc9bb; stroke-width: 2.0px; filter: drop-shadow(0 0 2px rgba(0,0,0,.6)) drop-shadow(0 0 6px rgba(90,200,185,.55)); }
"""

_tracks = {}


def track(plate):
    if plate not in _tracks:
        _tracks[plate] = json.load(open(os.path.join(TRK, f"{plate}_track.json")))
    return _tracks[plate]


MUZHIYANUR = (11.6147, 77.6915)      # Google Maps "Mulianur", 1.9 km west of Boothapadi (24 Dec; 45.0 km from Erode through Ammapettai)


def place_track(plate, latlon, near):
    """[x, y, 1] per frame for a point the plate's track file doesn't have: fitted from the tracked pins around it
    (flat land: worst error 0.3 px on K07, 2026-12-24). near = {pin name: (lat, lon)}, 4 or more."""
    import cv2, math, numpy as np
    xy = lambda q: ((q[1] - latlon[1]) * 111.32 * math.cos(math.radians(latlon[0])), (q[0] - latlon[0]) * 110.6)
    pins, A, out = track(plate)["pins"], np.array([xy(v) for v in near.values()], np.float64), []
    for k in range(len(next(iter(pins.values())))):
        H, _ = cv2.findHomography(A, np.array([pins[n][k][:2] for n in near], np.float64))
        v = H @ np.array([0.0, 0.0, 1.0]); out.append([round(v[0] / v[2], 2), round(v[1] / v[2], 2), 1])
    return out


def cut(seq, f0, f1):
    return seq[f0 - 1:f1]


def thin(trk, k):
    out = []
    for fr in trk:
        last = len(fr) - 1
        out.append([fr[i] for i in range(0, len(fr), k)] + ([fr[last]] if last % k else []))
    return out


def trim(trk):
    """drop a route's ends that never show on screen in any frame (keeps the page small)."""
    on = [i for fr in trk for i, p in enumerate(fr) if p[2] and -200 < p[0] < 2120 and -200 < p[1] < 1280]
    if not on:
        return trk
    a, b = max(0, min(on) - 1), max(on) + 2
    return [fr[a:b] for fr in trk]


def held(pt, n):
    return [pt] * n


def ffmpeg():
    return G._ffmpeg()


def plate_cut(proj, shot, src_mp4, f0, f1):
    """frames f0..f1 (1-based) of a graded plate video, frame exact, as the shot's video."""
    out = os.path.join(proj, "assets", "media", f"{shot}_v2.mp4")
    if not os.path.exists(src_mp4):
        print(f"  {shot}: {os.path.basename(src_mp4)} not made yet"); return False
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src_mp4):
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", src_mp4, "-vf",
                        f"trim=start_frame={f0 - 1}:end_frame={f1},setpts=PTS-STARTPTS",
                        "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an", out], check=True)
    return True


def still_video(proj, shot, png4k, look, seconds, name=None):
    """a 4K v2 still, downscaled to 1920 x 1080, graded (glow), held for `seconds`."""
    from PIL import Image
    media = os.path.join(proj, "assets", "media")
    out = os.path.join(media, name or f"{shot}_v2.mp4")
    if not os.path.exists(out):
        small = os.path.join(media, "_" + os.path.splitext(os.path.basename(png4k))[0] + "_1080.png")
        if not os.path.exists(small):
            Image.open(png4k).convert("RGB").resize((1920, 1080), Image.LANCZOS).save(small)
        G.encode_still(small, out, look, seconds, fps=FPS, crf=10)
    return out


def tlabel(lid, trk, text, start=1.0, out=None):
    """an area's name in a box card, centred on a tracked point (no marker)."""
    base = R.label(lid, 0, 0, text, start=start, out=out)

    def lay(sid, t0, fps):
        html, js = base(sid, t0, fps)
        gid = f"{sid}{lid}"
        html = html.replace('style="transform:translate(0.0px,0.0px);opacity:0"', 'style="left:0;top:0;opacity:0;will-change:transform"', 1)
        return html, js + [R._follow(gid, trk, t0, fps)]
    return lay


def clouds(proj, spots, n, tag, start=0.0):
    """HyperFrames clouds over a still (S10 golden, S12 day): spots = (cloud no, x, y, width, opacity)."""
    media = os.path.join(proj, "assets", "media"); os.makedirs(media, exist_ok=True)
    lays = []
    for i, (no, x, y, w, op) in enumerate(spots):
        cl = C.cloud_rgba(no, w, op); sh, pad = C.shadow_of(cl)
        cf, sf = f"cloud_{tag}{i}.png", f"cloud_{tag}{i}_shadow.png"
        cl.save(os.path.join(media, cf)); sh.save(os.path.join(media, sf))
        lays.append(R.tcloud(f"c{tag}{i}", [(x, y, 1.0)] * n, f"assets/media/{cf}", f"assets/media/{sf}", cl.width, cl.height,
                             sh.width, sh.height, drift=(3.0, -0.6), fade=1.6, start=start))
    return lays


def zone_centre(ring_trk, k):
    pts = [p for p in ring_trk[k] if p[2]]
    if not pts:
        return None
    return [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), 1]


# ---------------- the shots ----------------
def S01(proj):
    """30 Jul 2000, night: from the whole forest down to the Talavadi plateau, to Gajanur (K01, 20 s)."""
    pl, f0, f1 = "K01_descent_night", 1, 480
    ok = plate_cut(proj, "CH10_S01", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    farm = cut(tk["pins"]["farm"], f0, f1)
    sc = dict(shot="CH10_S01", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=1.4, dur=1.2, out=(9.0, 0.4))],
              over=[tlabel("zl", cut(tk["pins"]["zone_label"], f0, f1), "Thalamalai&ndash;Bannari forests", start=2.2, out=8.6),
                    R.tbeacon("fb", farm, start=11.2),
                    R.tside_label("fl", farm, "Gajanur", side="left", start=11.8)],
              top=[R.ecard("e1", *CARD, "Rajkumar is taken", "Night &middot; his farmhouse", start=13.2),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("30 July 2000", "DAY 1 / 108"), NIGHT_ZONE


def S03(proj):
    """The first night: on foot south into the forest, about 10 km in about 4 hours; we lose them (K02 1-456, 19 s)."""
    pl, f0, f1 = "K02_walk_night", 1, 456
    ok = plate_cut(proj, "CH10_S03", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    farm = cut(tk["pins"]["farm"], f0, f1)
    walk = cut(tk["routes"]["walk"], f0, f1)
    sc = dict(shot="CH10_S03", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.0, dur=0.6),
                     R.troute("w", walk, start=1.4, dur=15.6, fade=0.0, fade_end=0.3, party=(6, 4, 6),
                              party_label="4 hostages, 5 to 15 armed men", party_label_at=(3.0, 9.5))],
              over=[R.tbeacon("fb", farm, start=0.0),
                    R.tside_label("fl", farm, "Gajanur", side="left", start=0.2, out=3.0),
                    R.tside_label("we", cut(tk["pins"]["walk_end"], f0, f1), "about 10 km, about 4 hours", side="right", start=14.6)],
              top=[R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("30 July 2000", "DAY 1 / 108"), NIGHT_ZONE


def S04(proj):
    """Both STF chiefs at Dimbam, about 33 km away by road (Google Maps, 24 Dec; Frontline printed 55), on a tip; planted? no record says (K02 504-840, 14 s)."""
    pl, f0, f1 = "K02_walk_night", 504, 840
    ok = plate_cut(proj, "CH10_S04", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    walk = cut(tk["routes"]["walk"], f0, f1)
    dim = cut(tk["pins"]["Dimbam"], f0, f1)
    sc = dict(shot="CH10_S04", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.0, dur=0.3),
                     R.troute("w", walk, reveal=[(0.0, 1.0), (1.0, 1.0)], fade=0.0, fade_end=0.3)],
              over=[R.tbeacon("db", dim, start=7.6),       # Dimbam is well inside the frame from 7.4 s
                    R.tside_label("dl", dim, "Dimbam", side="right", start=8.0)],
              top=[R.ecard("e1", *CARD, "Both STF chiefs at Dimbam", "about 33 km away &middot; on a tip", start=8.4, out=11.0),
                   R.ecard("e2", *CARD, "Was the tip planted?", "No record says", start=11.2),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("30 July 2000", "DAY 1 / 108"), NIGHT_ZONE


def S06(proj):
    """Held: an area, never a pin; the camps moved 50 to 80 times, accounts differ (K03 1-480, 20 s, overcast day)."""
    pl, f0, f1 = "K03_drift_day", 1, 480
    ok = plate_cut(proj, "CH10_S06", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    sc = dict(shot="CH10_S06", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=1.0, dur=1.4, hatch=18, angle=-45)],
              over=[tlabel("zl", cut(tk["pins"]["zone_label"], f0, f1), "Thalamalai&ndash;Bannari forests", start=2.0, out=8.8)],
              top=[R.ecard("e1", *CARD, "The camps moved 50 to 80 times", start=9.6),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("2 August 2000", "DAY 4 / 108"), DAY_CSS


def S07(proj):
    """2 Aug, 6.30 am: Gopal walks in from Talavadi, mission 1 of 6; a fine dotted line (K03 481-840, 15 s)."""
    pl, f0, f1 = "K03_drift_day", 481, 840
    ok = plate_cut(proj, "CH10_S07", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    zone = [cut(r, f0, f1) for r in tk["zone"]]
    tv = cut(tk["pins"]["Talavadi"], f0, f1)
    sc = dict(shot="CH10_S07", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.0, dur=0.3, hatch=18, angle=-45, out=(2.0, 0.5)),
                     R.troute("g", cut(tk["routes"]["gopal"], f0, f1), style="dots", step=1, r=2.3, start=3.0, dur=8.0,
                              fade=0.0, fade_end=0.4)],
              over=[R.tbeacon("tb", tv, start=0.8), R.tside_label("tl", tv, "Talavadi", side="right", start=1.3, out=6.0)],
              top=[R.ecard("e1", *CARD, "Gopal's first mission", "6.30 am &middot; from Talavadi", start=6.6),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("2 August 2000", "DAY 4 / 108"), DAY_CSS


def S10(proj):
    """27-28 Sep: Nagappa gets out. The moonless night (K05 still), a dissolve to 5 pm the next day (K04 golden
    still): two versions of his walk out, A and B (25 s)."""
    n = 25 * FPS
    media = os.path.join(proj, "assets", "media"); os.makedirs(media, exist_ok=True)
    out = os.path.join(media, "CH10_S10_v2.mp4")
    if not os.path.exists(out):
        a = still_video(proj, "CH10_S10", os.path.join(STILLS, "CH10_S10_K05_night_4k_v2.png"), "night_glow", 11.5, "_s10_night.mp4")
        b = still_video(proj, "CH10_S10", os.path.join(STILLS, "CH10_S10_K04g_golden_4k_v2.png"), "golden_glow", 15.0, "_s10_golden.mp4")
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", a, "-i", b, "-filter_complex",
                        "[0:v][1:v]xfade=transition=fade:duration=1.5:offset=10.0,format=yuv420p[v]", "-map", "[v]",
                        "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709",
                        "-color_trc", "bt709", out], check=True)
    tk = track("K04_home_day")                                 # K04, K04 golden and K05 share the home view
    P = {k: v[0] for k, v in tk["pins"].items()}
    A, B = tk["routes"]["A"][0], tk["routes"]["B"][0]
    zone = [[ring[0]] * n for ring in tk["zone"]]
    gx, gy = P["farm"][:2]; tx, ty = P["Talavadi"][:2]; bx, by = P["Bannari"][:2]
    sc = dict(shot="CH10_S10", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=1.2, dur=1.2, out=(10.0, 0.35))]
              + []                                                 # no clouds (user, 20 Dec 15:16: "Just remove the clouds overall. Lets keep it simple")
              + [R.route("ra", [tuple(p[:2]) for p in A if p[2]], start=13.0, dur=2.4, fade=0.3, letter="A", letter_at=0.42,
                         out=(19.0, 0.4), party=(0, 1, 0)),
                 R.route("rb", [tuple(p[:2]) for p in B if p[2]], start=19.2, dur=2.4, fade=0.3, letter="B", letter_at=0.47,
                         party=(0, 1, 0))],
              over=[R.beacon("gb", gx, gy, start=0.8, until=n / FPS),
                    R.side_label("gn", gx - 22, gy, "Gajanur", side="left", start=1.3, out=5.0),
                    R.label("zl", *P["zone_label"][:2], "Thalamalai&ndash;Bannari forests", start=2.2, out=9.6),
                    R.side_label("tv", tx + 4, ty, "Talavadi", side="right", start=15.4, out=19.0),
                    R.side_label("bn", bx + 4, by, "Bannari", side="right", start=21.6)],
              top=[R.ecard("e0", *CARD, "Nagappa gets out", "Night of 27 Sep", start=4.0, out=9.8),
                   R.vcard("v1", *CARD, [("A", "His first account: about 15 hours on foot", None, False),
                                         ("B", "His second: more than 10 hours, to Bannari", None, False)],
                           start=13.4, at=[0.0, 6.0]),
                   R.track_kick()])
    return True, n, [sc], ("28 September 2000", "DAY 61 / 108"), DAY_CSS


def S11a(proj):
    """16 Oct 2000, 5 pm: Govindaraj is freed; Sathyamangalam with the dense forest behind it (K06 golden, 10 s)."""
    pl, f0, f1 = "K06_forest_edge_golden", 1, 240
    ok = plate_cut(proj, "CH10_S11a", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    sat = cut(tk["pins"]["Sathyamangalam"], f0, f1)
    gov = trim(cut(tk["routes"]["gov"], f0, f1))
    sc = dict(shot="CH10_S11a", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.troute("rg", thin(gov, 2), step_m=120.0, start=3.0, dur=6.5, fade=0.15)],
              over=[tlabel("sl", sat, "Sathyamangalam", start=1.6)],
              top=[R.ecard("e1", *CARD, "Govindaraj is freed", "For his health &middot; about 5 pm", start=4.2),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("16 October 2000", "DAY 79 / 108"), ""


def S11b(proj):
    """16 Oct 2000, 7.30 pm: Erode; who came out with him, A and B, then OUR READING (K06 night, 10 s)."""
    pl, f0, f1 = "K06_erode_night", 1, 240
    ok = plate_cut(proj, "CH10_S11b", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    er = cut(tk["pins"]["Erode"], f0, f1)
    gov = trim(cut(tk["routes"]["gov"], f0, f1))
    sc = dict(shot="CH10_S11b", ver="v2", date=True, pins=[],
              under=[R.track_runtime(), R.troute("rg", thin(gov, 2), step_m=120.0, start=0.2, dur=2.6, fade=0.2)],
              over=[R.tbeacon("eb", er, start=2.4), R.tside_label("el", er, "Erode, 7.30 pm", side="right", start=2.8)],
              top=[R.vcard("v1", *CARD, [("A", "He came out with Gopal", None, False),
                                         ("B", "With all 4 emissaries", None, False)], start=3.4, at=[0.0, 1.4], out=7.0),
                   R.ecard("e2", *CARD, "Version B: his own account", "He was there", kind="reading", start=7.2),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("16 October 2000", "DAY 79 / 108"), NIGHT_ZONE


def S12(proj):
    """OUR READING: the camps drifted south, near roads; three clues mark one by one (K04 day still, 20 s)."""
    secs = 20.0; n = int(secs * FPS)
    still_video(proj, "CH10_S12", os.path.join(STILLS, "CH10_S12_K04_day_4k_v2.png"), "day_glow", secs)
    tk = track("K04_home_day")
    P = {k: v[0] for k, v in tk["pins"].items()}
    zone = [[ring[0]] * n for ring in tk["zone"]]
    vec = json.load(open(os.path.join(KID, "data", "region_vectors.json"))); g = vec["grid"]
    lat = []
    for ring in vec["zone"]:
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            k = max(1, int(math.hypot(x1 - x0, y1 - y0) / 250))
            lat += [g["clat"] + (y0 + (y1 - y0) * i / k) / g["my"] for i in range(k)]
    zp = tk["zone"][0][0]
    south = [(p[0], p[1]) for p, la in zip(zp, lat) if la < 11.652] if len(zp) == len(lat) else []
    B = tk["routes"]["B"][0]
    gov = [B[int(len(B) * 0.55)], P["erode_dir"] if "erode_dir" in P else B[-1]]
    rel = [B[int(len(B) * 0.72)], P["Bannari"]]
    import build_ch10_gpt_v1 as V1
    sc = dict(shot="CH10_S12", ver="v2", date=False, pins=[],
              under=[R.track_runtime(), R.tzone("z", zone, start=0.4, dur=1.0, hatch=18, angle=-45, out=(15.6, 0.35))]
              + []                                                 # no clouds (user, 20 Dec 15:16)
              + [R.route("rg", [tuple(p[:2]) for p in gov], start=7.0, dur=2.0, fade=0.0, out=(11.0, 0.0)),
                 R.route("rr", [tuple(p[:2]) for p in rel], start=11.4, dur=1.4, fade=0.0, out=(15.6, 0.0))]
              + ([V1.outline("os", south, start=15.8, dur=1.6)] if south else []),
              over=[R.beacon("tb", *P["Talavadi"][:2], start=1.6, out=(6.4, 0.0)),
                    R.side_label("tl", P["Talavadi"][0] + 4, P["Talavadi"][1], "Talavadi", side="right", start=2.0, out=6.4),
                    R.beacon("bb", *P["Bannari"][:2], start=2.6),
                    R.side_label("bl", P["Bannari"][0] + 4, P["Bannari"][1], "Bannari", side="right", start=3.0, out=15.6)],
              top=[R.ecard("c1", *CARD, "Nagappa walks out", "27&ndash;28 Sep &middot; one long day", start=2.4, out=6.4),
                   R.ecard("c2", *CARD, "Govindaraj freed", "16 Oct &middot; Erode by 7.30 pm", start=7.4, out=11.0),
                   R.ecard("c3", *CARD, "The release, version B", "14 Nov &middot; 5 km to the road", start=11.8, out=15.6),
                   R.ecard("c4", *CARD, "The camps drifted south", "Near the roads", kind="reading", start=16.6),
                   R.track_kick()])
    return True, n, [sc], None, DAY_CSS


def S13(proj):
    """14 Nov 2000, day 108: three versions of one night (K07, 30 s; brief 4.1). 0-4 s date and moonlit land; 4-11 s
    A draws; 11-18 s B; 18-25 s C in grey (unconfirmed); 25-30 s all three stay and Muzhiyanur, where A and B both end, lights up (its real place since 24 Dec)."""
    pl, f0, f1 = "K07_release_night", 1, 720
    ok = plate_cut(proj, "CH10_S13", os.path.join(GRADED, f"{pl}_alive_v3.mp4"), f0, f1)
    tk = track(pl)
    rt = lambda k: cut(tk["routes"][k], f0, f1)
    P = lambda k: cut(tk["pins"][k], f0, f1)
    rc = thin(trim(rt("relC")), 6)
    mz = cut(place_track(pl, MUZHIYANUR, {"Anthiyur": (11.5753, 77.5886), "Boothapadi": (11.6102, 77.7080), "Singampettai": (11.5922, 77.7286),
                                             "Ammapettai": (11.6198, 77.7426), "Nerunjipettai": (11.6543, 77.7585), "Bhavani": (11.4406, 77.6824),
                                             "Gobichettipalayam": (11.4552, 77.4351), "Erode": (11.3306, 77.7277)}), f0, f1)
    sc = dict(shot="CH10_S13", ver="v2", date=True, pins=[],
              under=[R.track_runtime(),
                     R.troute("ra", thin(rt("relA"), 2), step_m=120.0, start=4.0, dur=3.4, fade=0.6, letter="A", out=(25.0, 0.75)),
                     R.troute("rb", thin(rt("relB"), 3), step_m=180.0, start=11.0, dur=4.0, fade=0.12, fade_end=0.2, letter="B", out=(25.0, 0.75)),
                     R.troute("rc", rc, step_m=360.0, start=18.0, dur=4.6, grey=True, letter="C")],
              over=[R.tbeacon("ab", P("Anthiyur"), start=7.2),
                    R.tside_label("al", P("Anthiyur"), "Anthiyur", side="right", start=7.6, out=(25.0, 0.0)),
                    R.tbeacon("bb", P("Bannari"), start=14.8),
                    R.tside_label("bl", P("Bannari"), "Bannari", side="right", start=15.2, out=(25.0, 0.0)),
                    R.tbeacon("mb", mz, start=25.6),
                    R.tside_label("ml", mz, "Muzhiyanur", side="left", start=26.0)],
              top=[R.vcard("v1", 110, 806, [("A", "Anthiyur &middot; 9 pm", None, False),
                                           ("B", "Bannari &middot; midnight", None, False),
                                           ("C", "Dimbam &rarr; Erode &rarr; Coimbatore &middot; unconfirmed", None, True)],
                           start=4.0, at=[0.4, 7.4, 14.4], anchor="left"),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("14 November 2000", "DAY 108 / 108"), NIGHT_ZONE


def S14(proj):
    """15-16 Nov 2000 (v4, 24 Dec): from Muzhiyanur, the village of the last night, to the helicopter: one slow move to Singampettai
    and the Kaveri (K08b with moving water, 20 s, morning). The road is Google's main way by Ammapettai, 10.9 km; no source says
    which road they took (a 7.5 km way skips Ammapettai): OUR READING, said in the notes, not on screen. Nothing points at one house."""
    pl, f0, f1 = "K08b_muzhiyanur", 1, 480
    ok = plate_cut(proj, "CH10_S14", os.path.join(GRADED, "CH10_S14_muzhiyanur_water_v4.mp4"), f0, f1)
    tk = track(pl)
    rt = lambda k: cut(tk["routes"][k], f0, f1)
    P = lambda k: cut(tk["pins"][k], f0, f1)
    up = lambda k, dx: [[p[0] + dx, p[1] - 44, p[2]] for p in P(k)]       # the names sit above their dots, so the villages stay in sight
    sc = dict(shot="CH10_S14", ver="v2", date=True, pins=[],
              under=[R.track_runtime(),                        # Ammapettai comes into the frame at 7.5 s: the line gets there after that
                     R.troute("rk", rt("muzh_v2"), step_m=60.0, start=2.4, dur=11.0, reveal=[(2.4, 0.0), (8.8, 0.6), (13.4, 1.0)], glow=0.4)],
              over=[R.tbeacon("mb", P("Muzhiyanur"), start=0.6, until=8.6),            # leaves the frame at 12 s: gone before
                    R.tside_label("ml", up("Muzhiyanur", -30), "Muzhiyanur", side="right", start=0.8, out=8.4),
                    R.tbeacon("pb", P("Boothapadi"), start=4.6, until=13.4),
                    R.tside_label("pl", up("Boothapadi", -30), "Boothapadi", side="right", start=4.8, out=13.2),
                    R.tbeacon("sb", P("Singampettai_school"), start=13.2),
                    R.tside_label("sl", up("Singampettai_school", 30), "Singampettai", side="left", start=13.4)],
              top=[R.ecard("e1", *CARD, "A local leader's house", "Muzhiyanur", start=1.4, out=6.9),
                   R.ecard("e2", *CARD, "Home by helicopter", "16 Nov &middot; from Singampettai", start=14.4),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("15 November 2000", "FREE"), DAY_CSS


SHOTS = {"S01": S01, "S03": S03, "S04": S04, "S06": S06, "S07": S07, "S10": S10, "S11a": S11a, "S11b": S11b,
         "S12": S12, "S13": S13, "S14": S14}

if __name__ == "__main__":
    want = sys.argv[1:] or list(SHOTS)
    # CH10_PASS (user, 20 Dec 16:17: "lets keep the overlays separate. We can comp that in premiere pro. Just get the
    # blender comps"): comp = all in one (as before); plate = the Blender plate with the grade, vignette and grain only;
    # overlay = date, counter, routes, labels and cards on a transparent page (render it as MOV, ProRes 4444).
    PASS = os.environ.get("CH10_PASS", "comp")
    for name in want:
        proj = os.path.join(OUT, name if PASS == "comp" else f"{name}-{PASS}")
        tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
        os.makedirs(os.path.join(proj, "assets", "media"), exist_ok=True)
        ok, n, scenes, date, css = SHOTS[name](proj)
        for sc in scenes:
            json.dump({"frames": n, "pos": {}}, open(os.path.join(tracks, sc["shot"] + "_track.json"), "w"))
        if PASS == "plate":
            for sc in scenes:
                sc["under"], sc["over"], sc["top"], sc["pins"], sc["date"] = [], [], [], [], False
        path, total = acv_cards.build(scenes, tracks, proj, date=date, fps=FPS, cards_only=(PASS == "overlay"),
                                      title=f"Veerappan {scenes[0]['shot']} final v2 (build_ch10_final_v2.py)",
                                      extra_css=R.CSS + R.theme_css("final") + css)
        print(name, "built", round(total, 2), "s", "" if ok else "(plate video not ready yet)")
