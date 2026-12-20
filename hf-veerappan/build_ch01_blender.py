"""Build the HyperFrames finishing comp for the Veerappan CH01 Blender shots (Look V1 kit).

  python -I build_ch01_blender.py            -> ch01-blender/index.html        (footage + look + cards)
  python -I build_ch01_blender.py --cards    -> ch01-blender-cards/index.html  (cards only, transparent, for Premiere)
  python -I build_ch01_blender.py --final    -> ch01-final-cards/index.html    (cards only, transparent, in the FINAL card
        system of 20 Dec: neon golden-orange date and days line with no box, one-box cards, red beacons; CH10 redo brief v2)
Only this film's card list lives here; the builder, look, fonts and textures come from the shared kit
(motion/_kit/acv_cards.py + _kit/look-v1, since 2026-12-18). Tracks: motion/blender/veerappan/tracks/*_track.json.
Videos expected in ch01-blender/assets/media/<shot>_<ver>.mp4 (S02 and S05 are v2 since 2026-12-18).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOTION = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOTION, "_kit"))
import acv_cards  # noqa: E402

FINAL = "--final" in sys.argv     # 2026-12-20: the final card system (theme "final"), cards only
CARDS = "--cards" in sys.argv or FINAL
GPT = "--gpt" in sys.argv          # 2026-12-19: ChatGPT's look (colour pass, white-hot pins, boxed date, day clouds)
RICH = "--rich" in sys.argv        # 2026-12-19: + the rich day scene (dense varied canopy, deep blue water) for S02-S04,
GPT = GPT or RICH                  #   graded with a contrast curve, not the gpt_day colour pass (user: "use 'ours now' brightness")
PROJ = os.path.join(HERE, "ch01-final-cards") if FINAL else os.path.join(HERE, "ch01-blender-rich" if RICH else (("ch01-blender-gpt-cards" if CARDS else "ch01-blender-gpt") if GPT else ("ch01-blender-cards" if CARDS else "ch01-blender")))
# rich renders: folder under 05 Videos/Blender per shot (S05 stays the clay night plate: the night look is a colour change only)
RICH_SRC = {"CH01_S02_forest_push": "CH01_S02_forest_push_rich_v1", "CH01_S03_zoom_gopinatham": "CH01_S03_zoom_gopinatham_rich_v1",
            "CH01_S04_gorge_golden": "CH01_S04_gorge_rich_v1"}
TRK = os.path.join(MOTION, "blender", "veerappan", "tracks")

# pin kinds: "mk" = red neon marker + lead down to a tag; "state" = tag centred on the point;
# "ptr" = white dot + pointer line up-right to a tag. win = (first, last) frame the label may show.
SCENES = [
    dict(shot="CH01_S02_forest_push", ver="v2", date=True, pins=[
        dict(a="TAMIL NADU", kind="state", text="TAMIL NADU", win=(14, 288), dy=-120),
        dict(a="KARNATAKA", kind="state", text="KARNATAKA", win=(10, 288)),
        dict(a="Hogenakkal", kind="mk", small=True, text="Hogenakkal", win=(20, 288)),
        dict(a="Kaveri_c", kind="ptr", text="Kaveri river", win=(30, 288)),
        dict(a="Gopinatham", kind="mk", text="Gopinatham", win=(24, 288)),
    ]),
    dict(shot="CH01_S03_zoom_gopinatham", date=True, pins=[
        dict(a="KARNATAKA", kind="state", text="KARNATAKA", win=(1, 24)),
        dict(a="TAMIL NADU", kind="state", text="TAMIL NADU", win=(1, 24), dy=-120),
        dict(a="Gopinatham", kind="mk", text="Gopinatham, Karnataka", win=(86, 120)),
        dict(a="Kaveri_a", kind="ptr", text="Kaveri river", win=(94, 120)),
    ]),
    dict(shot="CH01_S04_gorge_golden", date=False, pins=[
        dict(a="Kaveri_b", kind="ptr", text="Kaveri river", sub="the state border", win=(20, 150)),
        dict(a="Kaveri_d", kind="ptr", text="towards Hogenakkal", win=(170, 288)),
    ]),
    dict(shot="CH01_S05_gopinatham_night", ver="v2", date=False, pins=[
        dict(a="Gopinatham", kind="mk", text="Gopinatham, Karnataka", win=(30, 240)),
    ]),
]

TITLE = ("Veerappan film, CH01 Blender shots with the Look V1 kit (built by build_ch01_blender.py, 2026-12-18).\n"
         "     Labels follow the 3D points tracked in Blender (tracks/*_track.json).")
def main():
    global TITLE
    extra = ""
    if GPT:
        import json
        import acv_routes as R, acv_grade as G, acv_clouds as C
        SRC = r"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"
        LOOK = {"CH01_S05_gopinatham_night": "gpt_night"}           # the rest: gpt_day (ChatGPT's "brigand's rise")
        RICH_LOOK = {}                                              # rich frames: rich_day unless a shot has its own curve
        # small clouds on the day shots, placed on frame 1 (no, x, y, width, opacity); they ride on the ground
        CLOUDS = {"CH01_S02_forest_push": [(1, 240, 300, 300, 0.5), (5, 760, 120, 260, 0.45), (9, 1380, 760, 320, 0.45),
                                           (14, 1660, 230, 280, 0.45)],
                  "CH01_S04_gorge_golden": [(1, 330, 250, 320, 0.5), (5, 1500, 170, 290, 0.45), (9, 1640, 720, 340, 0.45),
                                            (14, 900, -250, 300, 0.45)]}
        media = os.path.join(PROJ, "assets", "media"); os.makedirs(media, exist_ok=True)
        for sc in SCENES:
            ver = sc.get("ver", "v1"); name = f"{sc['shot']}_{ver}"
            look = LOOK.get(sc["shot"], "gpt_day")
            src_name = name
            if RICH and sc["shot"] in RICH_SRC:
                src_name = RICH_SRC[sc["shot"]]; look = RICH_LOOK.get(sc["shot"], "rich_day")
            out = os.path.join(media, name + ".mp4")
            if not CARDS and not os.path.exists(out):
                fr = os.path.join(SRC, src_name, "frames")
                src = fr if os.path.isdir(fr) and os.listdir(fr) else os.path.join(SRC, name, name + ".mp4")
                G.encode(src, out, look)
                print("graded", src_name, "with", look)
            if sc["shot"] in CLOUDS and not CARDS:
                gf = os.path.join(TRK, sc["shot"] + "_grid_track.json")   # shots.py track + VEER_TRACK_GRID=0.12
                if os.path.exists(gf):
                    gp = json.load(open(gf))["grid"]
                else:
                    tr = json.load(open(os.path.join(TRK, sc["shot"] + "_track.json")))
                    keys = list(tr["pos"]["1"])
                    gp = [[tr["pos"][str(f)][k] for k in keys] for f in range(1, tr["frames"] + 1)]
                lays = []
                for i, (no, x, y, w, op) in enumerate(CLOUDS[sc["shot"]]):
                    cl = C.cloud_rgba(no, w, op); sh, pad = C.shadow_of(cl)
                    cf = f"cloud_{sc['shot'][5:8]}_{i}.png"; sf = cf.replace(".png", "_shadow.png")
                    cl.save(os.path.join(media, cf)); sh.save(os.path.join(media, sf))
                    lays.append(R.tcloud(f"cl{i}", R.ground_motion(gp, x, y), f"assets/media/{cf}", f"assets/media/{sf}",
                                         cl.width, cl.height, sh.width, sh.height, drift=(2.6, -0.5), fade=1.4))
                sc["under"] = [R.track_runtime()] + lays
                sc["top"] = [R.track_kick()]
        extra = R.CSS + R.theme_css("gpt")
        TITLE = TITLE.replace("Look V1 kit", "Look V1 kit in ChatGPT's look (--rich: rich day scene, 2026-12-19)" if RICH
                              else "Look V1 kit in ChatGPT's look (--gpt, 2026-12-19)")
    if FINAL:
        import acv_routes as R
        extra = R.CSS + R.theme_css("final")
        TITLE = TITLE.replace("Look V1 kit", "Look V1 kit, cards only, in the final card system (--final, 2026-12-20)")
    path, total = acv_cards.build(SCENES, TRK, PROJ, cards_only=CARDS, title=TITLE,
                                  date=("18 January 1952", "19,267 DAYS LEFT" if FINAL else "19,267 days left"), extra_css=extra)
    print("wrote", path, "duration", round(total, 2), "s")


if __name__ == "__main__":   # the grading workers import this file again
    main()
