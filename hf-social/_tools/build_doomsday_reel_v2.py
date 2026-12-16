"""ACVIO reel: Avengers: Doomsday, the big screen bet, v2 (2026-12-17).

Same look as v1 (build_doomsday_reel.py), on the user's own narration instead of the clone:
VO\\Doomsday_VO_user_v2.wav = Doomsday_VO_user_raw.wav -> vo_clean.py -> vo_breaths_pauses.py (breaths gated, 3.45 s lead-in
cut, pauses at the script's beats), word times from whisper large-v3 fitted to the real spoken stretches.
Music: the user's Suno score (Music\\doomsday_suno_score_v1.mp3); its big hit (0:59-1:01) lands on the end card.

Run: python -I build_doomsday_reel_v2.py   -> hf-social/acvio-doomsday-v2
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_doomsday_reel as dm

REEL = dm.REEL
DUR = 62.5
dm.NAME = "acvio-doomsday-v2"
dm.DUR = DUR

S = dict
dm.SCENES[:] = [
    S(id="d01", kind="deep", start=0, dur=5.1, media="cinema", kick="INDIA · BEFORE DAY ONE",
      big="12 lakh+", big_top=905, big_size=168, t_big=0.0, sub="1.2 million tickets sold", sub_top=790, t_sub=1.0),
    S(id="d02", kind="trailer", start=5.1, dur=3.2, media="avtitle", kicks=[(0.0, "IN CINEMAS · 17 DECEMBER")]),
    S(id="d03", kind="bars", start=8.3, dur=5.3, kick="FIRST WEEKEND IN AMERICA"),
    S(id="d04", kind="deep", start=13.6, dur=5.5, media="booth", kick="REPORTED BUDGET",
      big="$400M", big_top=810, big_size=220, t_big=2.9, count=(0, 400, "${:.0f}M"), sub="to make, by most estimates", sub_top=720, t_sub=3.5),
    S(id="d05", kind="trailer", start=19.1, dur=6.3, media="avdoom",
      kicks=[(0.0, "THE RUSSO BROTHERS · ENDGAME"), (3.3, "ROBERT DOWNEY JR. · DOCTOR DOOM")]),
    S(id="d06", kind="num", start=25.4, dur=4.5, kick="AVENGERS: ENDGAME · 2019", big="$2.8 bn", count=(0, 2.8, "${:.1f} bn"),
      t_num=1.5, sub="worldwide"),
    S(id="d07", kind="trailer", start=29.9, dur=6.9, media="dune",
      kicks=[(0.0, "18 DECEMBER · SAME DAY"), (3.2, "IMAX SCREENS · THREE WEEKS")]),
    S(id="d08", kind="deep", start=36.8, dur=7.8, media="theatre", kick="IMAX · 2025",
      big="$1.28 bn", big_top=600, big_size=150, t_big=5.0, count=(0, 1.28, "${:.2f} bn"), sub="its biggest year ever", sub_top=1000, t_sub=5.9),
    S(id="d09", kind="deep", start=44.6, dur=2.6, media="cinema2", kick="", big="one room", big_top=640, big_size=150, t_big=1.2),
    S(id="d10", kind="deep", start=47.2, dur=7.3, media="screen2", kick=""),
    S(id="d11", kind="end", start=54.5, dur=8.0, t1="AVENGERS: DOOMSDAY", t2="THE BIG SCREEN BET", cta="Follow for the next story"),
]

# caption text fixes by word index (whisper -> how it should read); None hides a word
FIXES = {2: "1.2", 3: None, 13: "Avengers:", 21: "forecasts", 53: "Jr.", 62: "$2.8", 63: None, 64: "billion.", 65: None,
         66: "But", 74: "Dune:", 75: "Part", 76: "Three.", 77: "And", 83: "Still,", 93: "2025,", 115: "house,", 123: None}
GROUPS = [0, 5, 9, 13, 15, 19, 22, 26, 30, 32, 37, 40, 43, 45, 49, 51, 55, 60, 62, 66, 69, 73, 77, 79, 83, 85, 88, 92, 94, 96,
          100, 102, 107, 110, 113, 116, 120, 121, 126, 129]

dm.CFG.clear()
dm.CFG.update(vo="Doomsday_VO_user_v2", dur=DUR, vo_path=str(REEL / "VO" / "Doomsday_VO_user_v2.wav"),
              words_json=str(REEL / "VO" / "Doomsday_VO_user_v2_words.json"),
              music_path=str(REEL / "Music" / "doomsday_suno_score_v1.mp3"), music_fade=1.0, music_lift=(56.9, 6.0),
              fixes=FIXES, groups=GROUPS)

if __name__ == "__main__":
    dm.main()
