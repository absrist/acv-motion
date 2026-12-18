"""Veerappan CH10_S10 v2: Nagappa gets out, two versions, after the user's notes on the v1 demo frame (2026-12-18):
  - "too many details to read on screen, keep it simple, one by one": one short thing to read at a time; each label
    leaves (or steps back) when the next one comes in; every tag one line, cards one head line + one fact;
  - the date, outlines and routes in a new colour (samples: teal + orange, yellow, mustard, orange-yellow);
  - Gajanur marked by a small red dot whose thin ring beats slowly like a heart (user's pick after the samples
    below: "just a small red dot but its outer circle pulsating slowly like a heart beat, it shouldn't cover too much
    of the map"). Tried first and turned down ("I dont like them"): a 3D red pin and a small flag in the wind
    (Blender, markers.py); markers "pin" and "flag" still build them;
  - one clock at a time in this chapter: the date and DAY 61 OF 108 (the days-left box comes back after the chapter).

Builds one HyperFrames page per variant: ch10-s10-v2-<theme>-<dot|pin|flag>.
  python -I build_ch10_s10_v2.py [theme:marker ...]     default: the four colour samples with the dot
Then snapshot each page at 3.2, 6.6, 11.4, 16.2 s.
Facts: research doc "Rajkumar Kidnap - How It Happened v1" (Nagappa's escape, Rediff 28 and 30 Sep 2000). Footnote
numbers are placeholders until the film's source list is numbered.
"""
import glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_cards, acv_routes as R

KID = os.path.join(HERE, "..", "blender", "veerappan", "kidnap", "renders")
PLATE = os.path.join(KID, "CH10_S10_plate_golden_v1.png")
MK = os.path.join(KID, "S10_markers_v1")
NIGHT = r"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates/K05_home_night_v1/K05_home_night_v1.png"
ov = json.load(open(os.path.splitext(PLATE)[0] + "_overlay.json"))
mk = json.load(open(os.path.join(MK, "markers.json")))
if "pin" not in mk and os.path.exists(os.path.join(MK, "markers_pin.json")):
    mk["pin"] = json.load(open(os.path.join(MK, "markers_pin.json")))["pin"]
FFMPEG = (glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin\ffmpeg.exe")) or ["ffmpeg"])[0]
FPS = 24
N = int(16.5 * FPS)
P = ov["pins"]
FLAG_BOX = (200, 50, 940, 460)        # union of every flag frame (219, 64, 928, 450) plus a margin
SNAPS = "3.2,6.6,11.4,16.2"

CARD_A = (650, 226)
CARD_B = (1330, 430)


def media(proj, marker):
    os.makedirs(os.path.join(proj, "assets", "media"), exist_ok=True)
    out = os.path.join(proj, "assets", "media", "CH10_S10_v2.mp4")
    if not os.path.exists(out):
        subprocess.run([FFMPEG, "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", PLATE, "-t", str(N / FPS),
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "10",
                        "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], check=True)
    m = os.path.join(proj, "assets", "media")
    if marker == "pin":
        shutil.copy(os.path.join(MK, "pin_obj.png"), m)
        R.split_shadow(os.path.join(MK, "pin_full.png"), os.path.join(MK, "pin_obj.png"), os.path.join(m, "pin_shadow.png"))
    fs = sorted(glob.glob(os.path.join(MK, "flag", "f_*.png"))) if marker == "flag" else []
    if fs:                                   # the flying flag, cropped to the flag and its long 5 pm shadow
        from PIL import Image
        os.makedirs(os.path.join(m, "flag"), exist_ok=True)
        for f in fs:
            out_f = os.path.join(m, "flag", os.path.basename(f))
            if not os.path.exists(out_f):
                im = Image.open(f).crop(FLAG_BOX)
                fl = mk["flag"]; ox, oy = FLAG_BOX[:2]
                im = R.fade_shadow(im, (fl["foot"][0] - ox, fl["foot"][1] - oy), (fl["shadow_tip"][0] - ox, fl["shadow_tip"][1] - oy))
                im.save(out_f, optimize=True)


def scene(marker):
    A, B = ov["routes"]["A"], ov["routes"]["B"]
    if marker == "dot":
        gx, gy = P["farm"][:2]
        mark = R.beacon("gb", gx, gy, start=0.8, until=N / FPS)
        name = R.side_label("gn", gx - 22, gy, "Gajanur", side="left", start=1.3, out=4.2)
    elif marker == "pin":
        pin = mk["pin"]; bx, by = pin["ball"]
        mark = R.pin3d("pn", "assets/media/pin_obj.png", "assets/media/pin_shadow.png", pin["ball"], pin["ball_px"], start=0.8)
        name = R.side_label("gn", bx - 26, by, "Gajanur", side="left", start=1.4, out=4.2)
    else:
        fl = mk["flag"]; fx, fy = fl["foot"]
        frames = [f"assets/media/flag/{os.path.basename(f)}" for f in sorted(glob.glob(os.path.join(MK, "flag", "f_*.png")))]
        mark = R.flag3d("fg", fl["foot"], frames=frames, box=FLAG_BOX[:2], start=0.8, until=N / FPS)
        name = R.side_label("gn", fx - 12, fy - 22, "Gajanur", side="left", start=1.4, out=4.2)
    tx, ty = P["Talavadi"][:2]; bnx, bny = P["Bannari"][:2]
    return dict(shot="CH10_S10", ver="v2", date=True, pins=[],
                under=[R.zone("z", ov["zone"], start=4.4, out=(7.6, 0.55)),
                       R.route("ra", A, start=7.8, dur=2.0, fade=0.3, letter="A", letter_at=0.42, out=(12.4, 0.4), party=(0, 1, 0)),
                       R.route("rb", B, start=12.6, dur=2.0, fade=0.3, letter="B", letter_at=0.47, party=(0, 1, 0))],
                over=[mark, name,
                      R.label("zl", *P["zone_label"][:2], "Thalamalai&ndash;Bannari forests", start=4.9, out=7.6),
                      R.side_label("tv", tx + 4, ty, "Talavadi", side="right", start=9.6, out=12.4),
                      R.side_label("bn", bnx + 4, bny, "Bannari", side="right", start=14.4)],
                # cards go above the date block's dark backing (card A sits inside its 1100 x 300 box)
                top=[R.card("ca", CARD_A[0], CARD_A[1], R.version("A", "his account"), ["about 15 hours on foot"],
                            fn=1, start=8.6, out=12.4),
                     R.card("cb", CARD_B[0], CARD_B[1], R.version("B", "as the DGP reported it"), ["more than 10 hours on foot"],
                            fn=2, start=13.4)])


if __name__ == "__main__":
    want = sys.argv[1:] or ["teal_orange:dot", "yellow:dot", "mustard:dot", "amber:dot"]
    for w in want:
        theme, marker, *pl = w.split(":")
        plate = pl[0] if pl else "golden"
        if plate == "gptnight":   # 2026-12-19: the K05 night still with ChatGPT's night colour pass (acv_grade.gpt_night)
            import acv_grade as G
            PLATE = os.path.join(os.path.dirname(NIGHT), "K05_home_night_gpt_v1.png")
            if not os.path.exists(PLATE):
                G._save(G.gpt_night(G._load(NIGHT)), PLATE)
        if plate in ("night", "gptnight"):   # the K05 night still (street lamps, 2026-12-19); same home view as K04, so K04's track
            PLATE = PLATE if plate == "gptnight" else NIGHT
            tk = json.load(open(os.path.join(KID, "tracks", "K04_home_day_track.json")))
            ov = {"pins": {k: v[0] for k, v in tk["pins"].items()}, "routes": {k: v[0] for k, v in tk["routes"].items()},
                  "zone": [r[0] for r in tk["zone"]]}
            P = ov["pins"]
        proj = os.path.join(HERE, f"ch10-s10-v2-{theme}-{marker}" + ("" if plate == "golden" else f"-{plate}"))
        tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
        json.dump({"frames": N, "pos": {}}, open(os.path.join(tracks, "CH10_S10_track.json"), "w"))
        media(proj, marker)
        path, total = acv_cards.build([scene(marker)], tracks, proj, date=("28 September 2000", "DAY 61 OF 108"),
                                      title=f"Veerappan CH10_S10 v2 ({theme}, {marker})", fps=FPS,
                                      extra_css=R.CSS + R.theme_css(theme))
        print("built", path, round(total, 1), "s")
