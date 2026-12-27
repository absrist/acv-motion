import cv2, numpy as np, os
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"
P = {"CH06_S13_shadow-that-dances_v2": "dance/mv3/f_0185", "CH07_S06a_firecrackers_v3": "crk/F/f_0060", "CH09_S02d_past-the-inspector_v1": "bus/mv/P/f_0081", "CH09_S04b_six-cassettes_v1": "six/A/f_0085", "CH06_S48_tape-on-her-shawl_v1": "tape/mv/f_0151", "CH07_S06b_boxes-of-sweets_v3": "crk/B/f_0100", "CH09_S02c_in-the-bus_v1": "bus/mvI2/f_0041", "CH09_S04c_four-of-six_v1": "six/B/f_0201", "CH09_S04d_the-6th-cassette_v1": "six/C/f_0201", "CH06_S19_camp-before-dawn_v2": "guns/mv/f_0301", "CH06_S24_march-1982_v1": "march/mv/f_0289"}
for n, t in P.items():
    a, b = cv2.imread(S + f"v5/t/{n}.png"), cv2.imread(S + t + ".png")
    if a is None or b is None: print(n, "missing", a is None, b is None); continue
    a, b = (cv2.GaussianBlur(x, (0, 0), 2).astype(float) for x in (a, b)); d = np.abs(a - b).mean(2); print(f"{n:42} difference {d.mean():5.2f}  worst spot {cv2.GaussianBlur(d, (0, 0), 8).max():5.1f}  bright {a.mean():.1f} / {b.mean():.1f}")
