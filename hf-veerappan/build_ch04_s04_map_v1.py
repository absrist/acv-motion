"""Veerappan Chapter IV, S04: the road from Ramapura to Meenyam, 14 August 1992 (PC, 27 Dec 2026). Plate: blender/veerappan/chapter4/build_ch04_s04_map_v1.py (312 frames), its track mode writes the points of every frame.
2 see-through layers in the kit's theme "final": routes (the gold line, 23.7 km by Google Maps on 27 Dec) and places (2 red dots, 2 names). The date is a layer of its own (build_ch04-12_dates_v1.py).
  ACV_SPLIT=1 python build_ch04_s04_map_v1.py <M4_track.json>     -> ch04-s04/all_routes and all_places (needs numpy: the ComfyUI python); render each as mov"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_kit")); import acv_cards, acv_routes as R
T = json.load(open(sys.argv[1])); N, F1, F2 = T["frames"], 30, 245; O = os.path.join(HERE, "ch04-s04"); tr = os.path.join(O, "tracks"); os.makedirs(tr, exist_ok=True)
s = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, u))); m = len(T["route"][0]); G, K = T["pins"]["RAMAPURA"], T["pins"]["MEENYAM"]; t2 = (F2 - 6) / 24
sc = dict(shot="S04", date=False, pins=[], under=[R.track_runtime(), R.troute("r", T["route"], reveal=[(k / 24, s((k + 1 - F1) / (F2 - F1))) for k in range(N)], fade=0.0, step_m=120.0, glow_m=300.0)],
          over=[R.tbeacon("g", G, start=.5), R.tside_label("gl", G, "Ramapura", side="right", start=.65), R.tbeacon("k", K, start=t2), R.tside_label("kl", K, "Meenyam", side="left", start=t2 + .15)], top=[R.track_kick()])
json.dump({"frames": N, "pos": {}}, open(os.path.join(tr, "S04_track.json"), "w")); os.environ["ACV_SPLIT"] = "1"
acv_cards.build([sc], tr, os.path.join(O, "all"), cards_only=True, date=("x", "x"), fps=24, title="Veerappan CH04 S04 (build_ch04_s04_map_v1.py)", extra_css=R.CSS + R.theme_css("final")); print(m, "points,", N, "frames", os.listdir(O))
