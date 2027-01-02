"""places.json (terrain/osm_pbf_places.py) -> places_clean.json for shot 6.5: shops and hotels that only carry the name Nandini go out, and metro stations that are not open yet.  python3 prep_places_clean.py   Mac, 2 Jan 2027"""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__)) + "/lpcity/data/"; P = json.load(open(D + "places.json")); n0 = {k: len(v) for k, v in P.items()}
NOMILK = r"palace|restaurant|andh?ra|police|silks|bakery|grand|clinic|medical|cafe|photo|library|condiments|swadista|dream world|raitha|collections|thengu|vadilal|dlecta|siri's|karthik|veggo|pvkr|cool corner"
PINK = ("S.G. Palya", "Kalena Agrahara", "Hulimavu", "Bilekahalli", "N.S. Palya")          # not open; BMRCL's fare table of Oct 2026 has Purple 37, Green 32, Yellow 16, 2 of them shared = 83
NOWATER = r"tubewell|shudhi|minor irrigation|pump room"
P["milk"] = [p for p in P["milk"] if not re.search(NOMILK, p[2], re.I)]; P["metro"] = [p for p in P["metro"] if not p[2].startswith(PINK)]; P["water"] = [p for p in P["water"] if not re.search(NOWATER, p[2], re.I)]
json.dump(P, open(D + "places_clean.json", "w"), ensure_ascii=False); print({k: (n0[k], len(v)) for k, v in P.items()})
