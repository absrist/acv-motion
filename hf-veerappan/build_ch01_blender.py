"""Build the HyperFrames finishing comp for the Veerappan CH01 Blender shots (Look V1 kit).

  python -I build_ch01_blender.py            -> ch01-blender/index.html        (footage + look + cards)
  python -I build_ch01_blender.py --cards    -> ch01-blender-cards/index.html  (cards only, transparent, for Premiere)
Only this film's card list lives here; the builder, look, fonts and textures come from the shared kit
(motion/_kit/acv_cards.py + _kit/look-v1, since 2026-12-18). Tracks: motion/blender/veerappan/tracks/*_track.json.
Videos expected in ch01-blender/assets/media/<shot>_<ver>.mp4 (S02 and S05 are v2 since 2026-12-18).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOTION = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOTION, "_kit"))
import acv_cards  # noqa: E402

CARDS = "--cards" in sys.argv
PROJ = os.path.join(HERE, "ch01-blender-cards" if CARDS else "ch01-blender")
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
path, total = acv_cards.build(SCENES, TRK, PROJ, cards_only=CARDS, title=TITLE,
                              date=("18 January 1952", "19,267 days left"))
print("wrote", path, "duration", round(total, 2), "s")
