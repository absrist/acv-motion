"""Veerappan CH10 (the kidnap), the east stage: S11 (16 Oct, Govindaraj out to Erode), S13 (14 Nov, the release
night, three versions) and S14 (15-16 Nov, the Kaveri side), in ChatGPT's look like build_ch10_gpt_v1.py
(overnight 2026-12-19). Plates K06_erode_dusk, K07_release_night, K08_kaveri_side (east stage: real roads from
OSRM, checked against Google Maps default / traffic / terrain / satellite and directions; the Muzhiyanur zone moved
to the Nerunjipettai stretch, 11.6745 N 77.765 E, per Frontline).

  python -I build_ch10_east_v1.py [S11 S13 S14]          build ch10-gpt/<shot>/index.html (+ the graded plate video)
  set VEER_PREVIEW=1 first to build with test stills when the plate is not rendered yet: the video is the first and
  the last test still (frame 1 for all frames but the last), so only snapshots at 0 s and at the very end match.
  A preview video is marked with a .preview file and replaced by the real plate on the next build.

Facts: "Rajkumar Kidnap - How It Happened v1" (sections "Govindaraj freed, 16 October" and "The release and the
way home"). Disputed facts are shown as versions, then OUR READING. The Muzhiyanur host stays "a local leader".
Footnote numbers are placeholders until the film's source list is numbered.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_ch10_gpt_v1 as B  # noqa: E402
from build_ch10_gpt_v1 import R, G, acv_cards, track, cut, clouds_for, FPS, PLATES, DAY_CSS  # noqa: E402

KID = B.KID
TESTS = [os.path.join(KID, "renders", d) for d in ("east_tests3", "east_tests2")]
PREVIEW = os.environ.get("VEER_PREVIEW") == "1"
CARD_TR = (1180, 250)          # cards, top right (as in the other CH10 shots)


def _test_still(plate, f):
    for d in TESTS:
        p = os.path.join(d, plate, f"f_{f:04d}.png")
        if os.path.exists(p):
            return p
    return None


def plate_video(proj, shot, plate, look, f0, f1):
    """The graded plate as the shot's video; with VEER_PREVIEW=1 and no frames yet, a stand-in from the test stills."""
    out = os.path.join(proj, "assets", "media", f"{shot}_v1.mp4")
    mark = out + ".preview"
    src = os.path.join(PLATES, f"{plate}_v1", "frames")
    have = {int(f[2:6]) for f in os.listdir(src) if f.startswith("f_") and f.endswith(".png")} if os.path.isdir(src) else set()
    miss = [f for f in range(f0, f1 + 1) if f not in have]
    if not miss:
        if os.path.exists(mark):
            os.remove(out); os.remove(mark)
        if not os.path.exists(out):
            G.encode(src, out, look, first=f0, last=f1, fps=FPS)
        return True
    print(f"  {shot}: {len(miss)} frames of {plate} not rendered yet")
    if not PREVIEW or (os.path.exists(out) and not os.path.exists(mark)):
        return False
    a, b = _test_still(plate, f0), _test_still(plate, f1) or _test_still(plate, f0)
    if not a:
        print(f"  {shot}: no test still either"); return False
    from PIL import Image
    tmp = os.path.join(proj, "assets", "media", "_prev")
    os.makedirs(tmp, exist_ok=True)
    parts = []
    for i, (png, n) in enumerate(((a, f1 - f0), (b, 1))):
        big = os.path.join(tmp, f"s{i}.png"); Image.open(png).resize((1920, 1080), Image.LANCZOS).save(big)
        mp = os.path.join(tmp, f"s{i}.mp4"); G.encode_still(big, mp, look, n / FPS, fps=FPS); parts.append(mp)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run([G._ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    open(mark, "w").write("test stills, not the plate\n")
    return True


def thin(trk, k):
    """every k-th route point (and the last), so the page stays under HyperFrames' 16 MB; pass step_m=60*k."""
    out = []
    for fr in trk:
        last = len(fr) - 1
        out.append([fr[i] for i in range(0, len(fr), k)] + ([fr[last]] if last % k else []))
    return out


def trim(trk):
    """drop the route's tail that never shows on screen in any frame."""
    m = max((i for fr in trk for i, p in enumerate(fr) if p[2]), default=len(trk[0]) - 1)
    return [fr[:m + 2] for fr in trk]


def shifted(trk, dx, dy):
    return [[p[0] + dx, p[1] + dy, p[2]] for p in trk]


def tlabel_rows(lid, trk, text, rows=(), start=1.0, out=None):
    """An area's name with rows under it, centred on a tracked point (no marker)."""
    base = R.label(lid, 0, 0, text, rows=rows, start=start, out=out)

    def lay(sid, t0, fps):
        html, js = base(sid, t0, fps)
        gid = f"{sid}{lid}"
        html = html.replace('style="transform:translate(0.0px,0.0px);opacity:0"', 'style="left:0;top:0;opacity:0;will-change:transform"', 1)
        return html, js + [R._follow(gid, trk, t0, fps)]
    return lay


def _exit_point(rtrk, frame_k):
    """the last on-screen point of a route on frame k (where it leaves the frame)."""
    pts = [p for p in rtrk[frame_k] if p[2] and 0 < p[0] < 1920 and 0 < p[1] < 1080]
    return pts[-1] if pts else None


# ---------------- the shots ----------------
def S11(proj):
    """16 Oct 2000, day 79: Govindaraj walks out at about 5 pm and is in Erode by 7.30 pm; who came out with him,
    versions A and B (K06, 20 s, golden dusk). The camera rides with the line east-south-east to Erode."""
    pl, f0, f1 = "K06_erode_dusk", 1, 480
    ok = plate_video(proj, "CH10_S11", pl, "gpt_day", f0, f1)
    tk = track(pl)
    gov = cut(tk["routes"]["gov"], f0, f1)
    P = lambda k: cut(tk["pins"][k], f0, f1)
    # the head of the line stays a little ahead of the frame's centre (fractions measured on the track)
    reveal = [(0.6, 0.0), (3.0, 0.14), (5.0, 0.21), (7.0, 0.33), (9.0, 0.42), (11.0, 0.56), (13.0, 0.67),
              (15.0, 0.80), (16.8, 1.0)]
    sc = dict(shot="CH10_S11", date=True, pins=[],
              under=[R.track_runtime(),
                     R.troute("rg", thin(gov, 2), reveal=reveal, fade=0.09, step_m=120.0)],
              over=clouds_for(proj, pl, [(1, 300, 170, 300, 0.42), (9, 1560, 150, 320, 0.42), (5, 1660, 720, 300, 0.38),
                                         (14, 230, 780, 280, 0.38)], f0, f1, "e")
              + [tlabel_rows("ysl", P("Sathyamangalam"), "Sathyamangalam", start=1.6, out=6.2),
                 tlabel_rows("ygl", P("Gobichettipalayam"), "Gobichettipalayam", start=8.0, out=10.8),
                 R.tbeacon("xeb", P("Erode"), start=16.4),
                 R.tside_label("yel", P("Erode"), "Erode, 7.30 pm", side="right", start=16.8)],
              top=[R.card("qc1", *CARD_TR, "16 Oct &middot; Govindaraj is freed", ["for his health", "leaves the camp at about 5 pm"], fn=6, start=1.2, out=5.8),
                   R.card("qc2", *CARD_TR, R.version("A", "the first report"), ["he came out with Gopal", "three emissaries stayed in the forest"], fn=7, start=6.2, out=9.6),
                   R.card("qc3", *CARD_TR, R.version("B", "Govindaraj"), ["he came out with all four emissaries"], fn=6, start=9.9, out=13.2),
                   R.card("qc4", *CARD_TR, "OUR READING", ["his own account: he was there", "the likely road, via Gobichettipalayam"], start=13.5, out=16.4),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("16 October 2000", "DAY 79 OF 108")


def S13(proj):
    """14 Nov 2000, day 108: three versions of one night (K07, 30 s, night, a near-still wide). A to Anthiyur, B on
    foot to the road past Bannari, both to Muzhiyanur the next night; C (first reports, grey): Dimbam, Erode,
    Coimbatore, no eyewitness report backs it."""
    pl, f0, f1 = "K07_release_night", 1, 720
    ok = plate_video(proj, "CH10_S13", pl, "gpt_night", f0, f1)
    tk = track(pl)
    rt = lambda k: cut(tk["routes"][k], f0, f1)
    P = lambda k: cut(tk["pins"][k], f0, f1)
    cpos = (110, 800)                                            # bottom left: the empty plains (the top right holds the places)
    ex = _exit_point(tk["routes"]["relC"], 0)                    # where version C's road leaves the frame for Coimbatore
    exit_trk = [[ex[0] - 80, ex[1] - 64, 1]] * (f1 - f0 + 1)
    rc = thin(trim(rt("relC")), 6)
    ep = P("Erode")[0]
    ei = min(range(len(rc[0])), key=lambda i: (rc[0][i][0] - ep[0]) ** 2 + (rc[0][i][1] - ep[1]) ** 2)
    C0, CD = 19.6, 4.2                                           # version C's line: start, draw time
    t_erode = round(C0 + CD * ei / (len(rc[0]) - 1), 2)          # when the line reaches Erode
    sc = dict(shot="CH10_S13", date=True, pins=[],
              under=[R.track_runtime(),
                     R.troute("ra", thin(rt("relA"), 2), step_m=120.0, start=4.0, dur=2.8, fade=1.0, letter="A", out=(9.8, 0.4)),
                     R.troute("rb", thin(rt("relB"), 3), step_m=180.0, start=9.8, dur=3.8, fade=0.12, fade_end=0.2, letter="B", out=(15.6, 0.4)),
                     R.tzone("zm", [rt("muzh_zone")], start=15.6, dur=1.0),
                     R.troute("rc", rc, step_m=360.0, start=C0, dur=CD, grey=True, letter="C", out=(26.0, 0.3))],
              over=[R.tbeacon("xab", P("Anthiyur"), start=6.6),
                    R.tside_label("yal", P("Anthiyur"), "Anthiyur, about 9 pm", side="right", start=7.0, out=15.6),
                    R.tbeacon("xbb", P("Bannari"), start=12.6),
                    R.tside_label("ybl", P("Bannari"), "Bannari, by midnight", side="right", start=13.0, out=19.4),
                    R.tside_label("yml", P("Muzhiyanur_zone"), "Muzhiyanur", side="left", start=16.2, gap=60),
                    R.tside_label("ycd", shifted(P("Dimbam"), 0, 24), "Dimbam", side="right", start=19.8, out=26.0),
                    R.tside_label("yce", P("Erode"), "Erode", side="left", start=t_erode, out=26.0, gap=40),
                    tlabel_rows("ycc", exit_trk, "to Coimbatore", start=C0 + CD, out=26.0)],
              top=[R.card("qc0", *cpos, "Day 108: three versions of one night", [], start=0.8, out=3.7),
                   R.card("qca", *cpos, R.version("A", "Frontline"), ["handed over at about 5 pm", "in Anthiyur by about 9 pm"], fn=8, start=4.0, out=9.6),
                   R.card("qcb", *cpos, R.version("B", "Frontline"), ["about 5 km on foot to a road", "past Bannari by midnight"], fn=8, start=9.8, out=15.4),
                   R.card("qcm", *cpos, "A and B: the next night", ["a house at Muzhiyanur, on no map"], fn=8, start=15.6, out=19.4),
                   R.card("qcc", *cpos, R.version("C", "first reports, 15 Nov"), ["a guesthouse at Dimbam, then Erode,", "then a hospital in Coimbatore",
                                                                                "no eyewitness report backs it"], fn=9, start=19.6, out=25.8),
                   R.card("qcr", *cpos, "OUR READING", ["out on the night of 14 Nov", "the next night at Muzhiyanur"], start=26.0),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("14 November 2000", "DAY 108 OF 108")


def S14(proj):
    """15-16 Nov 2000: the Kaveri side. A push north along the Erode-Mettur road: Singampettai, Boothapadi, then the
    Muzhiyanur zone (a hamlet on no map); 16 Nov, the press at the house, then the helicopter from the Singampettai
    school ground (K08, 20 s, morning)."""
    pl, f0, f1 = "K08_kaveri_side", 1, 480
    ok = plate_video(proj, "CH10_S14", pl, "gpt_day", f0, f1)
    tk = track(pl)
    rt = lambda k: cut(tk["routes"][k], f0, f1)
    P = lambda k: cut(tk["pins"][k], f0, f1)
    reveal = [(0.6, 0.0), (3.0, 0.38), (6.0, 0.45), (9.0, 0.55), (12.0, 0.64), (15.0, 0.72)]
    muzh = list(reversed_route(rt("muzh")))
    sc = dict(shot="CH10_S14", date=True, pins=[],
              under=[R.track_runtime(),
                     R.troute("rk", thin(rt("kaveri"), 2), step_m=120.0, reveal=reveal, glow=0.35, out=(15.6, 0.55)),
                     R.tzone("zm", [rt("muzh_zone")], start=15.4, dur=1.2),
                     R.troute("rm", thin(muzh, 2), step_m=120.0, start=16.4, dur=2.4)],
              over=clouds_for(proj, pl, [(1, 320, 300, 300, 0.42), (9, 1560, 230, 320, 0.42), (5, 1620, 820, 300, 0.38),
                                         (14, 300, 870, 280, 0.38)], f0, f1, "k")
              + [tlabel_rows("ybv", P("Bhavani"), "Bhavani", start=0.8, out=3.4),
                 tlabel_rows("yrd", shifted(P("Bhavani"), 150, -150), "the Erode&ndash;Mettur road", start=1.4, out=6.0),
                 R.tbeacon("xsb", P("Singampettai"), start=8.2),
                 R.tside_label("ysl", P("Singampettai"), "Singampettai", side="right", start=8.6),
                 R.tbeacon("xpb", P("Boothapadi"), start=9.2),
                 R.tside_label("ypl", P("Boothapadi"), "Boothapadi", side="left", start=9.6),
                 R.tside_label("yml", P("Muzhiyanur_zone"), "Muzhiyanur", side="right", start=16.0, gap=70)],
              top=[R.card("qc1", *CARD_TR, "15 Nov &middot; the Kaveri side", ["a house on the Erode&ndash;Mettur road"], fn=10, start=1.6, out=7.6),
                   R.card("qc2", 1180, 560, "A local leader's house", ["at Muzhiyanur, Boothapadi panchayat"], fn=10, start=9.8, out=15.0),
                   R.card("qc3", 1180, 560, "16 Nov &middot; the press, then home", ["by helicopter from the", "Singampettai school ground"], fn=10, start=15.6),
                   R.track_kick()])
    return ok, f1 - f0 + 1, [sc], ("15 November 2000", "FREE")


def reversed_route(trk):
    """the same route drawn from its other end (the OSRM path runs Muzhiyanur -> Singampettai already; kept as is)."""
    return trk


SHOTS = {"S11": S11, "S13": S13, "S14": S14}
DAY = {"S11", "S14"}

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
                                      title=f"Veerappan {scenes[0]['shot']} in ChatGPT's look (build_ch10_east_v1.py)",
                                      extra_css=R.CSS + R.theme_css("gpt") + (DAY_CSS if name in DAY else ""))
        print(name, "built", round(total, 2), "s", "" if ok else "(plate not ready: no video yet)")
