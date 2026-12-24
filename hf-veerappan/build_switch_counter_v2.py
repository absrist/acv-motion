"""Veerappan: 4 counters of the flashback switch, v2, so the years fit today's scripts (Mac, 24 Dec 23:30; PC: yes). Same timing and look as build_switch_counter_v1.py.
  FB3 back  Chapter IV   1999 to 2000 (v1: 1992)      its story runs from 1992 to 25 November 1999
  FB5 back  Chapter VI   1998 to 2000 (v1: 1997)      it ends in December 1998
  FB7 in    Chapter X    2004 to 1989 (v1: 1990)      the script begins in 1989
  FB7 back  Chapter X    2000 to 2004 (v1: 1990)      its last scene is his visit in 2000
  python -I build_switch_counter_v2.py  -> switch-ov/SWITCH_FB<n>_<in|back>_counter_v2/index.html, then render_switch_v2_mac.sh"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.dirname(HERE)
for p in (os.path.join(MO, "_kit"), HERE, os.path.join(MO, "blender", "veerappan", "flashback", "switch")): sys.path.insert(0, p)
import acv_cards, acv_routes as R, switch_timeline as TL, build_switch_counter_v1 as SW
from build_fb1_overlays_v1 import CSS
TL.YEARS.update({3: (2000, 1992, 1999, 2000), 5: (2000, 1993, 1998, 2000), 7: (2004, 1989, 2000, 2004)})
for n, way in ((3, "back"), (5, "back"), (7, "in"), (7, "back")):
    T = TL.get(n, way); name = f"SWITCH_FB{n}_{way}_counter_v2"; proj = os.path.join(HERE, "switch-ov", name); tr = os.path.join(proj, "tracks"); os.makedirs(tr, exist_ok=True); json.dump({"frames": len(T), "pos": {}}, open(os.path.join(tr, name + "_track.json"), "w"))
    acv_cards.build([dict(shot=name, date=False, pins=[], under=[R.track_runtime(), SW.layer(T)], over=[], top=[R.track_kick()])], tr, proj, cards_only=True, date=None, fps=24, title=f"Veerappan {name} (build_switch_counter_v2.py)", extra_css=R.CSS + R.theme_css("final") + CSS + SW.SW_CSS); print(name, len(T), "years", " ".join(dict.fromkeys(f["txt"] for f in T)))
