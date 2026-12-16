"""ACVIO reel: Nokia, the phone left, the company stayed. Version 3 (2026-12-17): the v2 look on the user's own voice.

VO\\Nokia_VO_user_v2.wav = Nokia_VO_user_raw.wav -> vo_clean.py -> vo_breaths_pauses.py (breaths gated, long beat before
the last line). Script changed by the user: "networks that phones work on". Music: the user's Suno cover; its major-key
lift (~0:32-0:38) lands on "But Nokia did not disappear".
s07 mill: the clip starts at 1.0 s (was 1.4) and the chimney track moves 0.4 s later, so the "18|65" split meets the
chimney at the same clip frame as in v2, now when "1865" is said.

Run: python -I build_nokia_reel_v3.py   -> hf-social/acvio-nokia-v3
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_nokia_reel_v2 as v2
import build_doomsday_reel as dm
import captions_apple

REEL = nk.REEL
DUR = 50.5
S = {s["id"]: dict(s) for s in v2.SCENES}

S["s01"].update(start=0, dur=4.5)
S["s02"].update(start=4.5, dur=6.6)
S["s03"].update(start=11.1, dur=8.5, t_sub=1.2, t_num=5.2)
S["s04"].update(start=19.6, dur=5.0, t_sub=1.6, t_num=2.3)
S["s05"].update(start=24.6, dur=3.4, t_big=0.7, t_sub=1.3)
S["s06"].update(start=28.0, dur=5.4)
S["s07"].update(start=33.4, dur=6.8, ms=1.0, t_big=2.8, track=[(t + 0.4, x) for t, x in S["s07"]["track"]])
S["s08"].update(start=40.2, dur=5.8)
S["s09"].update(start=46.0, dur=4.5)
SCENES = [S[k] for k in ("s01", "s02", "s03", "s04", "s05", "s06", "s07", "s08", "s09")]

FIXES = {1: "2007,", 8: "Earth", 10: "Nokias.", 36: "€5.44", 37: None, 47: "$7.6", 48: None, 49: "billion.", 50: None,
         51: "And", 55: "7,800", 56: None, 58: None, 59: "From", 65: "write-off,", 66: None, 78: "1865,", 85: "Today,",
         97: "left.", 98: "The"}
GROUPS = [0, 2, 6, 9, 11, 13, 16, 19, 23, 26, 31, 33, 36, 40, 44, 47, 51, 55, 59, 63, 67, 70, 72, 75, 79, 83, 85, 86, 91, 95, 98]


def main():
    nk.NAME, nk.DUR = "acvio-nokia-v3", DUR
    nk.PROJ = nk.b.SOCIAL / nk.NAME
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = v2.FOOT, SCENES
    nk.CFG.clear()
    nk.CFG.update(vo="Nokia_VO_user_v2", dur=DUR, vo_path=str(REEL / "VO" / "Nokia_VO_user_v2.wav"),
                  words_json=str(REEL / "VO" / "Nokia_VO_user_v2_words.json"),
                  music_path=str(REEL / "Music" / "nokia_suno_cover_v1.mp3"), music_fade=1.5, music_lift=(48.3, 5.0), fixes=FIXES, groups=GROUPS)
    nk.KINDS.update(deep=dm.deep)
    nk.EXTRA_ASSETS.clear()
    light = [(x["start"], x["start"] + x["dur"]) for x in SCENES if x["kind"] in ("phones", "price")]
    nk.glass_captions = lambda: captions_apple.html_for(nk.CFG, nk.b, top=1160, light=light)
    nk.build()


if __name__ == "__main__":
    main()
