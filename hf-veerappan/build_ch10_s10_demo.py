"""Veerappan CH10_S10 demo frame: Nagappa gets out (27-28 Sep 2000), two versions over the Blender clay plate.

Builds two HyperFrames pages with the kit (acv_cards + acv_routes):
  ch10-s10-demo        the finished frame: Blender plate + Look V1 grade, map layers, cards, date, dust and grain
  ch10-s10-demo-layer  the same page on black: only what HyperFrames draws (to show how the frame is made)
Facts on screen: research doc "Rajkumar Kidnap - How It Happened v1" (Nagappa's escape table, sources Rediff 28 Sep
and 30 Sep 2000) and the route plan v1 (map grammar, the two clocks). Footnote numbers are placeholders until the
film's source list is numbered.

  python -I build_ch10_s10_demo.py      (then snapshot each page at 4.5 s)
"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_cards, acv_routes as R

KID = os.path.join(HERE, "..", "blender", "veerappan", "kidnap")
PLATE = os.path.join(KID, "renders", "CH10_S10_plate_golden_v1.png")
ov = json.load(open(os.path.splitext(PLATE)[0] + "_overlay.json"))
FFMPEG = (glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin\ffmpeg.exe")) or ["ffmpeg"])[0]
FPS, N = 24, 120          # a 5 s page; the still is taken at 4.5 s
P = ov["pins"]


def media(proj, black):
    os.makedirs(os.path.join(proj, "assets", "media"), exist_ok=True)
    out = os.path.join(proj, "assets", "media", "CH10_S10_v1.mp4")
    src = ["-f", "lavfi", "-i", f"color=c=black:s=1920x1080:r={FPS}"] if black else ["-loop", "1", "-framerate", str(FPS), "-i", PLATE]
    subprocess.run([FFMPEG, "-v", "error", "-y", *src, "-t", str(N / FPS), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                    "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709",
                    "-color_trc", "bt709", out], check=True)


def scene():
    A, B = ov["routes"]["A"], ov["routes"]["B"]
    return dict(shot="CH10_S10", ver="v1", date=True,
                pins=[dict(a="farm", kind="mk", text="Gajanur", sub=["Rajkumar's farm", "28 Sep, about 5 pm"], align="right", win=(63, N))],
                under=[R.zone("z", ov["zone"], start=0.2),
                       R.route("ra", A, start=0.6, dur=2.0, fade=0.3, letter="A", letter_at=0.5),
                       R.route("rb", B, start=0.6, dur=2.0, fade=0.3, letter="B", letter_at=0.55)],
                over=[R.label("zl", *P["zone_label"][:2], "Thalamalai&ndash;Bannari forests", ["where the camps were: never made public"], start=1.0),
                      R.place("pt", *P["Talavadi"][:2], "Talavadi", side="left", start=2.2),
                      R.place("pb", *P["Bannari"][:2], "Bannari", side="right", start=2.4),
                      R.card("ca", CARD_A[0], CARD_A[1], R.version("A", "his account"),
                             ["about 15 hours on foot to Talavadi", "then on to the farm"], fn=1, start=2.9),
                      R.card("cb", CARD_B[0], CARD_B[1], R.version("B", "as the DGP reported it"),
                             ["10+ hours on foot to Bannari", "then on to Gajanur"], fn=2, start=3.1)],
                top=[R.day_tag("DAY 61 OF 108")])


CARD_A = (650, 226)
CARD_B = (1330, 430)

if __name__ == "__main__":
    tracks = os.path.join(HERE, "ch10-s10-demo", "tracks"); os.makedirs(tracks, exist_ok=True)
    json.dump({"frames": N, "pos": {str(f): {"farm": P["farm"]} for f in range(1, N + 1)}},
              open(os.path.join(tracks, "CH10_S10_track.json"), "w"))
    for name, black in (("ch10-s10-demo", False), ("ch10-s10-demo-layer", True)):
        proj = os.path.join(HERE, name)
        media(proj, black)
        path, total = acv_cards.build([scene()], tracks, proj, date=("28 September 2000", "1,481 days left"),
                                      title="Veerappan CH10_S10 demo: Nagappa, two versions", extra_css=R.CSS)
        print("built", path, round(total, 2), "s")
