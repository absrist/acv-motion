"""The 2 joined review cuts, taken apart (PC, 28 Dec 2026), for premiere_timeline_v1.py: which plate and which layers stand at every moment.
  From build_cold_open_cut_v2.sh (0.5 s dissolves, here a hard cut in their middle) and flashback/build_ch01_fb1_joined_cut_v3.sh with the scripts it calls.
  CUT["O" | "C"] = [(shown from, to, cut frame where the plate's picture 0 would stand, shot, plate or None = black, [(layer, its first picture, cut frame where that picture stands)])], bottom to top"""
import math, os
def table(G, F):
    BL = F + "05 Videos/Blender/"; CO, CV = G + "Cold open v1/", G + "Cold open v1/Overlays v3/"; P10, V10 = G + "CH10 final v2/Plates/", G + "CH10 final v2/Overlays v3/"; C1 = G + "CH01 final v2/"; V1 = C1 + "Overlays v3/"; FB, FV = BL + "Flashback 1 v2/", G + "Flashback 1 v2/Overlays v3/"; KM = G + "Flashback 1 v2/Full graphics/FB1_S09_killings-map"; S1 = G + "Flashback switch/Flashback 1/SWITCH_FB1_"; TL = G + "Flashback switch/For any cut/SWITCH_tape-lines_"
    v = lambda d, n, w: [d + n.replace("*", x) + ".mov" for x in w.split()]
    O = [("S01", 480, P10 + "CH10_S01_descent-to-gajanur_plate_v3.mp4", [CV + "INTRO_S01_descent_dates_v3.mov"]), ("S02", 960, CO + "INTRO_S02_gajanur_farm_push_v1.mp4", v(CV, "INTRO_S02_farm_*", "routes_v3 places_v4 locator_v1 dates_v3")), ("S04", 360, CO + "INTRO_S04_gajanur_lit_door_hold_v1.mp4", []),
         ("S05", 456, P10 + "CH10_S03_first-night-walk_plate_v3.mp4", v(V10, "CH10_S03_first-night-walk_*", "routes_v3 places_v3") + [CV + "INTRO_S05_first-night-walk_dates_no-counter_v1.mov"]), ("S06", 192, F + "03 Storyboard/Review sheets/INTRO_S06_record-card_still_v1.png", []), ("S06b", 336, P10 + "CH10_S04_stf-at-dimbam_plate_v3.mp4", v(V10, "CH10_S04_stf-at-dimbam_*", "routes_v3 places_v4") + [CV + "INTRO_S06_stf-at-dimbam_dates_no-counter_v1.mov"]),
         ("S07", 108, None, [CV + "INTRO_S07_day-counter_dates_v3.mov"]), ("", 36, None, []), ("S07", 60, CO + "INTRO_S07_papparapatti_ambulance_road_v2.mp4", [CV + "INTRO_S07_road_dates_v3.mov"]), ("", 72, None, []), ("S08", 192, P10 + "CH10_S01_descent-to-gajanur_plate_v3.mp4", []), ("", 120, None, [])]
    o, t = [], 0
    for i, (s, n, p, L) in enumerate(O): o.append((t + 6 if i else 0, t + n - 6, t, s, p, [(x, 0, t) for x in L])); t += n - 12
    I9, Q9 = BL + "CH01_I09_farm_night_v1/CH01_I09_farm_night_plate_v1.mp4", V1 + "CH01_I09_farm-question_v3.mov"; D = v(FV, "FB1_S01_dam-reveal_*", "places_v5 dates_v5")
    C = [("I-01", 144, BL + "CH01_I01_opener_v1/CH01_I01_opener_v1.mp4", 24, []), ("I-02", 864, BL + "CH01_I02_farm_from_above_v1/CH01_I02_farm_from_above_plate_v1.mp4", 0, v(V1, "CH01_I02_farm-from-above_*", "routes_v3 places_v4 dates_v3")), ("I-03", 240, BL + "CH01_I03_cassette_v3/CH01_I03_cassette_v3.mp4", 0, []), ("I-04", 264, BL + "CH01_I04_night_drive_v1/CH01_I04_night_drive_plate_v1.mp4", 0, v(V1, "CH01_I04_night-drive_*", "routes_v3 places_v3 dates_v3")),
         ("I-05", 480, BL + "CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4", 0, v(V1, "CH01_I05_city-night_*", "soft-in_v1 places_v3 dates_v3")), ("I-06", 240, C1 + "I06/CH01_I06_news_v2.mp4", 0, []), ("I-06", 384, C1 + "I06/CH01_I06_chennai-map_plate_v3.mp4", 0, v(C1 + "I06/", "CH01_I06_chennai-map_*", "routes_v3 places_v3 dates_v3")), ("I-07", 1128, C1 + "I07/CH01_I07_riots_news_v3.mp4", 0, []),
         ("I-08", 528, BL + "CH01_I08_talavadi_v1/CH01_I08_talavadi_plate_v1.mp4", 0, v(V1, "CH01_I08_talavadi_*", "places_v3 dates_v3")), ("I-09", 468, I9, 0, [Q9]), ("I-10", 148, S1 + "in_picture_v2.mp4", 0, [S1 + "in_question_v1.mov", TL + "rewind-long_v1.mov", S1 + "in_counter_v1.mov", (D[0], 0, 106)]), ("FB1 S01", 534, FB + "FB1_S01_dam-reveal_v5.mp4", 42, D), ("FB1 S02", 240, FB + "FB1_S02_forest_push_twotone_v1.mp4", 24, []),
         ("FB1 S03", 120, FB + "FB1_S03_zoom_gopinatham_twotone_v1.mp4", 0, [FV + "FB1_S03_zoom-gopinatham_places_v3.mov"]), ("FB1 S04", 240, FB + "FB1_S04_kaveri_gorge_twotone_v1.mp4", 24, []), ("FB1 S05", 384, FB + "FB1_S05_village_anim_v3.mp4", 0, [FV + "FB1_S05_gopinatham-dusk_dates_v3.mov"]), ("FB1 S06a", 384, FB + "FB1_S06a_elephants_anim_v3.mp4", 0, []), ("FB1 S07", 384, FB + "FB1_S07_tusks_graded_v1.mp4", 0, [FV + "FB1_S07_tusks_counter_v3.mov"]),
         ("FB1 S08", 384, FB + "FB1_S08_checkpost_graded_v1.mp4", 0, []), ("FB1 S06", 384, FB + "FB1_S06_hideout_v4_anim.mp4", 0, [FV + "FB1_S06_sandalwood-hideout_counter_v3.mov"]), ("FB1 S09", 1040, KM + "_plate_v3.mp4", 0, [KM + "_places_v4.mov", KM + "_dates_v3.mov"]), ("FB1 S10", 90, S1 + "back_picture_v1.mp4", 0, [S1 + "back_question_v1.mov", TL + "forward_v1.mov", S1 + "back_counter_v1.mov"]), ("I-09", 148, I9, 500, [Q9])]
    c, t = [], 0
    for s, n, p, f, L in C: c.append((t, t + n, t - f, s, p, [(x, f, t) if isinstance(x, str) else (x[0], x[1], t + x[2]) for x in L])); t += n
    return {"O": o, "C": c}
def pieces(CUT, c, a, sp, f0, run, frames):
    """a stretch of a joined cut (from its second a, at speed sp, on film frames f0 to f0 + run) -> ("P" | "L", first frame, end frame, file, first source second, shot, order)"""
    for p0, p1, z, shot, plate, L in CUT[c]:
        n0, n1 = max(0, math.ceil((p0 - a * 24) / sp - 1e-6)), min(run, math.ceil((p1 - a * 24) / sp - 1e-6)); at = lambda n: a * 24 + n * sp
        if n1 <= n0: continue
        if plate: yield "P", f0 + n0, f0 + n1, plate, max(0, at(n0) - z) / 24, shot, 0
        for j, (x, first, w) in enumerate(L):
            b0 = max(n0, math.ceil((w - a * 24) / sp - 1e-6)); s = at(b0) - w + first; b1 = min(n1, b0 + int((frames(x)[0] - s) / sp))
            if b1 > b0: yield "L", f0 + b0, f0 + b1, x, max(0, s) / 24, shot, j
def missing(CUT): return sorted({x for L in CUT.values() for p in L for x in [p[4]] + [y[0] for y in p[5]] if x and not os.path.exists(x)})
if __name__ == "__main__":
    F = "S:/ACViO/Veerappan - The Man The Forest Hid/"; T = table(F + "05 Videos/Graphics/", F); print({k: v[-1][1] for k, v in T.items()}); print("missing:", *missing(T), sep="\n  ")
