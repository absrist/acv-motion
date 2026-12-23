"""Veerappan Chapter II, the 24 km walk again, long enough for the script (PC, 2026-12-23): 31 s = the 29 s slot (6:48-7:17) + 1 s spare at both ends.
The same map, lines and names as CH10 S08 (build_ch10_s08_v2.py), timed to script v2, with the 2 end cards in the places layer.
  plate:  S08_SECS=31 S08_Z1=1.10 S08_GEO=<ch02-s08-walk/geometry.json> S08_OUT=<...plate_v1.mp4> python -I scripts/prep_veer_s08_v2.py
  layers: ACV_SPLIT=1 python -I build_ch02_s08_walk_v1.py   -> ch02-s08-walk_<routes|places|dates>/
Lines: 1.0 "they walk Gopal for 24 km", 11.8 "The main road was 8 km away", about 21.5 "That's 4 days on foot", 25.2 "Rajkumar was 400 metres away" """
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "_kit")]
import acv_cards, acv_routes as R, build_ch10_s08_v2 as M
PROJ = os.path.join(HERE, "ch02-s08-walk"); G = json.load(open(os.path.join(PROJ, "geometry.json")))
M.SECS, (M.Z0, M.Z1), M.A, M.B, M.ZS, M.ZD = G["secs"], G["zoom"], tuple(G["A"]), tuple(G["B"]), 2.0, 7.0
A, B = M.A, M.B; zz = M.zigzag(); road = [tuple(p) for p in G["road"]]; ry = 250.0; rx = min(road, key=lambda p: abs(p[1] - ry))[0]
mid = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2); ZB = max(q[1] for q in zz if abs(q[0] - mid[0]) < 220)
sc = dict(shot="CH02_S08_walk", date=True, pins=[],
          under=[R.track_runtime(), M.pushed("pg", [M.road_line("rd", road, 0.4), R.route("rz", zz, start=M.ZS, dur=M.ZD, fade=0.0, glow_px=16.0),
                                                    M.straight("st", 12.0, 1.1), R.beacon("cp", B[0], B[1], start=9.0, until=G["secs"])])],
          over=[M.pushed("pc", [M.pcard("lr", rx + 118, ry, "The road", 1.0), M.pcard("lc", B[0], B[1] + 66, "The camp", 9.4), M.pcard("lk", mid[0], ZB + 58, "8 km from the road", 13.0)])],
          top=[M.km_counter(M.ZS, M.ZD), R.track_kick(), R.ecard("w1", 1848, 132, "4 days on foot", start=21.6, out=25.0), R.ecard("w2", 1848, 132, "400 metres away", start=25.8)])
tr = os.path.join(PROJ, "tracks"); os.makedirs(tr, exist_ok=True); json.dump({"frames": int(round(G["secs"] * 24)), "pos": {}}, open(os.path.join(tr, "CH02_S08_walk_track.json"), "w"))
print(acv_cards.build([sc], tr, PROJ, cards_only=True, date=("16&ndash;24 August 2000", "0 KM ON FOOT"), fps=24, title="Veerappan CH02 the 24 km walk, 31 s (build_ch02_s08_walk_v1.py)", extra_css=R.CSS + R.theme_css("final") + M.CSS))
