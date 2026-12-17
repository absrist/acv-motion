"""Deliver the v2 renders (gold #FFC857 + steel blue #2D5B7C on black, 2026-12-17, PC).
1. Checks every shot render (exists, length matches the shot, 1920x1080 24 fps).
2. Copies each to the film's 05 Videos/Motion Graphics/CHxx/ with a clear name (_v2).
3. Joins CH00, CH01, CH03, CH05 into one file each in 10 Exports/Review Drafts (no captions: those
   chapters have no caption list in the PC's review tool). CH02/06/07/08 get captioned review copies
   from ch02_review.py / chapter_review.py.
Usage: python -I deliver_v2.py"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FILM = Path("S:/ACViO/Why Every Bollywood Hit Is Now a Remix")
MG, RD = FILM / "05 Videos" / "Motion Graphics", FILM / "10 Exports" / "Review Drafts"
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
FP = "C:/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffprobe.exe"
TAG = "v2"

# shot -> (chapter folder, file name without version), in film order
SHOTS = [
 ("ch00-s01-counter", "CH00", "CH00_S01_counter"), ("ch00-s02-keys", "CH00", "CH00_S02_keys"),
 ("ch00-s03-new-clothes", "CH00", "CH00_S03_new_clothes"), ("ch00-s04-dhurandhar-chart", "CH00", "CH00_S04_dhurandhar_chart"),
 ("ch00-s05-title", "CH00", "CH00_S05_title"),
 ("ch01-s00-card", "CH01", "CH01_S00_card_where_it_began"), ("ch01-s01-birmingham", "CH01", "CH01_S01_birmingham"),
 ("ch01-s02-flashback", "CH01", "CH01_S02_flashback"), ("ch01-s03-shop", "CH01", "CH01_S03_shop"),
 ("ch01-s04-borrowed", "CH01", "CH01_S04_borrowed"), ("ch01-s05-back", "CH01", "CH01_S05_back"),
 ("ch01-s06-circles", "CH01", "CH01_S06_circles"),
 ("ch02-s00-card", "CH02", "CH02_S00_card_remake_machine"), ("ch02-s01-club-to-film", "CH02", "CH02_S01_club_to_film"),
 ("ch02-s02-three-cards", "CH02", "CH02_S02_three_remakes"), ("ch02-s03-counters", "CH02", "CH02_S03_view_counters"),
 ("ch02-s04-vault", "CH02", "CH02_S04_masters_vault"), ("ch02-s05-contract", "CH02", "CH02_S05_contract_empty_line"),
 ("ch02-s06-head", "CH02", "CH02_S06_already_in_your_head"), ("ch02-s07-poster", "CH02", "CH02_S07_laziness_pays"),
 ("ch03-s00-card", "CH03", "CH03_S00_card_why_we_press_repeat"), ("ch03-s01-exposure", "CH03", "CH03_S01_exposure"),
 ("ch03-s02-nostalgia", "CH03", "CH03_S02_nostalgia"), ("ch03-s03-reels", "CH03", "CH03_S03_reels"),
 ("ch03-s04-young", "CH03", "CH03_S04_young"),
 ("ch05-s06b-names", "CH05", "CH05_S06B_the_names"), ("ch05-s08-places", "CH05", "CH05_S08_A_where_remixes_live_graphics"),
 ("ch05-s08-places-real", "CH05", "CH05_S08_B_where_remixes_live_real_clips"),
 ("ch06-s00-card", "CH06", "CH06_S00_card_one_song_five_languages"), ("ch06-s01-five", "CH06", "CH06_S01_srivalli_five_languages"),
 ("ch06-s02-bengaluru", "CH06", "CH06_S02_A_bengaluru_codemade"), ("ch06-s02-bengaluru-real", "CH06", "CH06_S02_B_bengaluru_real_clip"),
 ("ch06-s03-who-owns", "CH06", "CH06_S03_who_owns_it"), ("ch06-s04-claim", "CH06", "CH06_S04_the_claim"),
 ("ch07-s00-card", "CH07", "CH07_S00_card_the_cost"), ("ch07-s01-money", "CH07", "CH07_S01_did_it_help"),
 ("ch07-s02-habit", "CH07", "CH07_S02_good_bad_habit"), ("ch07-s03-booth", "CH07", "CH07_S03_empty_booth"),
 ("ch07-s04-ai", "CH07", "CH07_S04_ai"), ("ch07-s05-split", "CH07", "CH07_S05_A_hours_vs_ten_seconds"),
 ("ch07-s05-split-capture", "CH07", "CH07_S05_B_capture_slot"),
 ("ch08-s00-card", "CH08", "CH08_S00_A_card_the_next_song"), ("ch08-s00-card-b", "CH08", "CH08_S00_B_card_ending"),
 ("ch08-s01-forces", "CH08", "CH08_S01_four_forces"), ("ch08-s02-sheet", "CH08", "CH08_S02_next_new_song"),
 ("ch08-s03-next-key", "CH08", "CH08_S03_for_now"),
]
JOIN = {"CH00": "CH00_cold_open", "CH01": "CH01_where_it_began", "CH03": "CH03_why_we_press_repeat", "CH05": "CH05_S06B_S08_names_and_places"}

def probe(f):
    j = json.loads(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
                                   "-of", "json", str(f)], capture_output=True, text=True).stdout)
    v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    return float(j["format"]["duration"]), v["width"], v["height"], v["r_frame_rate"], any(s["codec_type"] == "audio" for s in j["streams"])

def shot_len(shot):
    import re
    s = (HERE / "_src" / f"{shot}.html").read_text(encoding="utf-8")
    m = re.search(r"boot\((\d+(?:\.\d+)?)", s) or re.search(r'data-duration="([\d.]+)"', s)
    return float(m.group(1))

bad, rows = [], []
for shot, ch, name in SHOTS:
    f = HERE / shot / "renders" / f"{shot}_{TAG}.mp4"
    if not f.exists(): bad.append(f"{shot}: no render"); continue
    d, w, h, r, a = probe(f); want = shot_len(shot)
    ok = abs(d - want) < 0.15 and (w, h) == (1920, 1080) and r == "24/1"
    if not ok: bad.append(f"{shot}: {d:.2f}s (want {want}), {w}x{h}, {r}")
    rows.append((shot, ch, name, f, d, a))
if bad: print("PROBLEMS:\n  " + "\n  ".join(bad)); sys.exit(1)

for shot, ch, name, f, d, a in rows:
    (MG / ch).mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, MG / ch / f"{name}_{TAG}.mp4")
print(f"copied {len(rows)} shots into {MG}")

for ch, title in JOIN.items():
    parts = [r for r in rows if r[1] == ch and "_B_" not in r[2]]
    tmp = Path(tempfile.mkdtemp(prefix=ch + "_")); lst = []
    for i, (shot, _, name, f, d, a) in enumerate(parts):
        o = tmp / f"{i:02d}.mp4"
        cmd = [FF, "-y", "-v", "error", "-i", str(f)] + ([] if a else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]) + \
              ["-map", "0:v", "-map", "0:a" if a else "1:a", "-t", f"{d:.3f}", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "19", "-b:v", "0",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(o)]
        subprocess.run(cmd, check=True); lst.append(f"file '{o.as_posix()}'")
    (tmp / "list.txt").write_text("\n".join(lst), encoding="utf-8")
    out = RD / f"{title}_{TAG}.mp4"
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "-movflags", "+faststart", str(out)], cwd=tmp, check=True)
    print("joined", out.name, f"{sum(p[4] for p in parts):.0f} s")
