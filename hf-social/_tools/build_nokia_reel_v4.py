"""ACVIO reel: Nokia, v4 (2026-12-17). v3 re-laid on the frame centre (x 540): words, titles, charts, captions; the tower clip
is scaled 1.075 so the mast stands on the centre line with "To|day" split around it. Same voice, music and timing as v3.

Run: python -I build_nokia_reel_v4.py   -> hf-social/acvio-nokia-v4
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_nokia_reel_v3 as v3

if __name__ == "__main__":
    _main = v3.main
    def patched():
        nk.NAME = "acvio-nokia-v4"
        nk.PROJ = nk.b.SOCIAL / nk.NAME
    # v3.main sets NAME/PROJ first, so set them again right before build
    _build = nk.build
    def build():
        patched(); _build()
    nk.build = build
    _main()
