"""ACVIO reel: Avengers: Doomsday, v3 (2026-12-17). v2 re-laid on the frame centre (x 540) for every word, title, chart and
caption (user: "always align it at the centre ... it should be symmetrical"). Same voice, music and timing as v2.

Run: python -I build_doomsday_reel_v3.py   -> hf-social/acvio-doomsday-v3
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_doomsday_reel_v2  # noqa: F401  (sets scenes, captions, VO and music)
import build_doomsday_reel as dm

dm.NAME = "acvio-doomsday-v3"

if __name__ == "__main__":
    dm.main()
