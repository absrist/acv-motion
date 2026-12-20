"""Veerappan Chapter I, I-08 (3:00-3:20): the day after. OVERLAY on a transparent page for Premiere, over
CH01_I08_talavadi_plate_v1.mp4 (22 s = 20 s + 1 s handles; chapter1/i08_plate.py: the CH10 K04 day still with an
eased 1.9x push drifting to Talavadi). The PC took I-08 from the Mac's list (user, 20 Dec 22:15: "Share with MAC").

Facts (kidnap research doc, steps 8-9 and "No family complaint on record"): STF men were rushed to Talavadi police
station, about 1 km from the farm (The Hindu, 1 Aug 2000); the formal case (Thalavadi police, 90/2000) was filed by the
village officer at 9 pm on 31 Jul, about 24 hours after the raid (Madras High Court record).
Look: the final card system. Places on record: red ripple dots with their names in box tags; one card at a time.

  python -I build_ch01_i08_v1.py   -> ch01-i08-ov/CH01_I08_talavadi_overlay_v1/index.html
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit")); sys.path.insert(0, HERE)
import acv_cards, acv_routes as R  # noqa: E402
from build_fb1_overlays_v1 import CSS as FB_CSS, dates  # noqa: E402
from build_ch01_i02_v1 import CLOCK_CSS  # noqa: E402

NAME = "CH01_I08_talavadi_overlay_v1"
OUT = os.path.join(HERE, "ch01-i08-ov", NAME)
TRK = os.path.join(os.path.dirname(HERE), "blender", "veerappan", "kidnap", "renders", "tracks_v2", "K04_home_day_track.json")
FPS = 24
N = 22 * FPS
TARGET, ZOOM = (0.263, 0.34), 1.9                  # chapter1/i08_plate.py


def _ease(t):
    return t * t * (3 - 2 * t)


def held(x, y):
    """a point of the still (1920 x 1080) under the plate's push (i08_plate.view: zoom and drifting crop centre)."""
    out = []
    for i in range(N):
        e = _ease(i / (N - 1)); z = ZOOM ** e; m = 0.5 / z
        cx = min(max(0.5 + (TARGET[0] - 0.5) * e, m), 1 - m); cy = min(max(0.5 + (TARGET[1] - 0.5) * e, m), 1 - m)
        out.append([((x / 1920 - cx) * z + 0.5) * 1920, ((y / 1080 - cy) * z + 0.5) * 1080, 1])
    return out


def day_line(gid, text, t_in=0.0):
    def lay(sid, t0, fps):
        g = f"{sid}{gid}"
        return f'<div class="fbc" id="{g}" style="font-size:30px;top:62px">{text}</div>', []
    return lay


def overlay():
    P = {k: v[0] for k, v in json.load(open(TRK))["pins"].items()}
    tv, fm = held(*P["Talavadi"][:2]), held(*P["farm"][:2])
    CARD = (1848, 132)
    sc = dict(shot="CH01_I08", date=False, pins=[],
              under=[R.track_runtime(), dates("dt", [("31 JULY 2000", 0, None)]), day_line("dy", "DAY 2 / 108"),
                     R.tbeacon("bt", tv, start=1.4, until=22.0), R.tbeacon("bf", fm, start=2.4, until=22.0)],
              over=[R.tside_label("lt", tv, "Talavadi police station", side="right", start=1.8),
                    R.tside_label("lf", fm, "The farm", side="left", start=2.8)],
              top=[R.ecard("e1", *CARD, "STF men rushed in", "About 1 km from the farm", start=4.6, out=11.0),
                   R.ecard("e2", *CARD, "The case is filed", "9 pm &middot; about 24 hours after the raid", start=11.6, out=20.6),
                   R.track_kick()])
    return [sc]


if __name__ == "__main__":
    tracks = os.path.join(OUT, "tracks"); os.makedirs(tracks, exist_ok=True)
    json.dump({"frames": N, "pos": {}}, open(os.path.join(tracks, "CH01_I08_track.json"), "w"))
    path, total = acv_cards.build(overlay(), tracks, OUT, cards_only=True, date=None, fps=FPS,
                                  title=f"Veerappan Chapter I {NAME} (build_ch01_i08_v1.py)",
                                  extra_css=R.CSS + R.theme_css("final") + FB_CSS + CLOCK_CSS)
    print(NAME, "built", round(total, 2), "s")
