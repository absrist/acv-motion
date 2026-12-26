"""Veerappan Chapter IX, map M1: Rajkumar's home and H. Nagappa's house, 25 August 2002 (PC, 27 Dec 2026). Plate: blender/veerappan/chapter6/map9_v1.py (648 frames), its track mode writes the points of every frame.
2 see-through layers in the kit's theme "final": routes (the gold road, Gajanur to Kamagere, 79 km by NH 948, checked on Google Maps on 27 Dec) and places (2 red dots, 2 names). The date is a layer of its own (build_ch04-12_dates_v1.py).
  ACV_SPLIT=1 python build_ch09_m1_v1.py <M9_track.json>     -> ch09-m1/routes and ch09-m1/places (needs numpy: the ComfyUI python); render each as mov"""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_kit")); import acv_cards, acv_routes as R
T = json.load(open(sys.argv[1])); N, F1, F2 = T["frames"], 236, 430; O = os.path.join(HERE, "ch09-m1"); tr = os.path.join(O, "tracks"); os.makedirs(tr, exist_ok=True)
s = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, u))); m = len(T["route"][0]); km = 79.0; G, K = T["pins"]["GAJANUR"], T["pins"]["KAMAGERE"]; t2 = (F2 - 8) / 24
sc = dict(shot="M1", date=False, pins=[], under=[R.track_runtime(), R.troute("r", T["route"], reveal=[(k / 24, s((k + 1 - F1) / (F2 - F1))) for k in range(N)], fade=0.0, step_m=km * 1000 / (m - 1), glow_m=900.0)],
          over=[R.tbeacon("g", G, start=1.0), R.tside_label("gl", G, "Gajanur", side="right", start=1.15), R.tbeacon("k", K, start=t2), R.tside_label("kl", K, "Kamagere", side="left", start=t2 + .15)], top=[R.track_kick()])
json.dump({"frames": N, "pos": {}}, open(os.path.join(tr, "M1_track.json"), "w")); os.environ["ACV_SPLIT"] = "1"
acv_cards.build([sc], tr, os.path.join(O, "all"), cards_only=True, date=("x", "x"), fps=24, title="Veerappan CH09 M1 (build_ch09_m1_v1.py)", extra_css=R.CSS + R.theme_css("final")); print(m, "points,", N, "frames", os.listdir(O))
