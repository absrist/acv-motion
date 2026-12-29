# sums for the pictures of V/renders: which folders are safe (a master with the same number of pictures, 4 samples under .7), which are old, which have no master
import json, os, re
D = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/frames.json")); G = {"SAFE: finished, clean master on S:": [], "OLD version, the film uses a newer one": [], "LOOK: used, but no master": [], "OPEN: still rendering": [], "small rest": []}
NEW = {"CH05_S13_tap_v1": "v5", "CH12_F_two-stacks_v1": "v2", "CH06_A_desk_v1": "v2", "CH08_C_court-office_v1": "v2", "CH08_A_slips_v1": "v2", "CH05_S01_camp-night_v1": "v2", "CH02_S08_tent-in-white_v1": "v3", "CH07_S01_path-at-night_v9_pieces": "v9"}
for r in D:
    ok = r.get("mov") and r["n"] == r.get("mov_n") and r["gap"] == 0 and all(x is not None and x < .7 for x in r["mov_diff"])
    if ok: k = 0
    elif r["base"] in NEW or r["name"] in NEW or "before-folds" in r["name"] or r["name"].endswith("_frames_1-96"): k = 1
    elif r["name"].startswith("CH06_S13_player-by-the-fire_v2"): k = 3
    elif r["gb"] < .15: k = 4
    else: k = 2
    list(G.values())[k].append(r)
for k, L in G.items():
    print(f"\n{sum(r['gb'] for r in L):7.2f} GB  {len(L):2d} folders  {k}  (from_mac {sum(r['gb'] for r in L if 'from_mac' in r['dir']):.1f}, PC {sum(r['gb'] for r in L if 'from_mac' not in r['dir']):.1f})")
    if k[:4] != "SAFE": print("     ", "; ".join(f"{r['name']} {r['gb']:.2f}{' sub:' + ','.join(r['sub']) if r['sub'] else ''}" for r in sorted(L, key=lambda r: -r["gb"])))
