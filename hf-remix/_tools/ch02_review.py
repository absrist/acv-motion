"""CH02 review copy (PC): joins the eight CH02 renders and burns in the script v5 lines + shot labels.
Usage: python -I ch02_review.py <version tag, e.g. v1>
Writes S:/ACViO/<film>/10 Exports/Review Drafts/CH02_remake_machine_review_<tag>.mp4 (NVENC, silent: no narration yet)."""
import subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FILM = Path("S:/ACViO/Why Every Bollywood Hit Is Now a Remix")
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
FONTS = HERE / "_kit" / "fonts"
TAG = sys.argv[1] if len(sys.argv) > 1 else "v1"

SHOTS = [  # (shot, seconds, label, [(start, line), ...]) times inside the shot, from each shot's VO comment
    ("ch02-s00-card", 6, "CARD · THE REMAKE MACHINE", []),
    ("ch02-s01-club-to-film", 20, "S01 · OUT OF THE CLUB, INTO THE FILM", [
        (0.2, "Somewhere around 2016, something shifted."), (3.0, "The remix moved out of the club, and into the film itself."),
        (7.6, "Before, a remix was something extra. A bonus track at the end of the album."), (12.6, "Now, the remake became the song."),
        (15.0, "A new film, new actors, a new video,"), (17.8, "and an old tune at the centre.")]),
    ("ch02-s02-three-cards", 11, "S02 · THREE REMAKES", [
        (0.2, "In 2017, OK Jaanu brought back A.R. Rahman's Humma Humma, as The Humma Song."),
        (5.6, "In 2018, Satyameva Jayate brought back Dilbar."), (8.4, "And Simmba brought back Aankh Marey.")]),
    ("ch02-s03-counters", 16, "S03 · THE NUMBERS (REAL, READ 17 DEC 2026)", [
        (0.2, "And the numbers were enormous."), (2.2, "Dilbar has been watched about two billion times."), (5.0, "There's even an Arabic version."),
        (6.6, "Aankh Marey crossed one billion."), (9.6, "Many of these were made by one composer, Tanishk Bagchi."),
        (12.8, "People started calling him Bollywood's remake king.")]),
    ("ch02-s04-vault", 21, "S04 · WHO OWNS WHAT", [
        (0.2, "So why did this happen?"), (2.0, "The answer isn't really about creativity."), (4.4, "It's about who owns what."),
        (6.4, "In India, the big music labels own huge libraries of old songs."), (10.2, "T-Series. Saregama."),
        (12.0, "One person inside the industry put it like this:"), (14.4, "even if these labels stopped making new music today,"),
        (17.8, "they would still be the biggest music companies in the country.")]),
    ("ch02-s05-contract", 13, "S05 · THE EMPTY LINE", [
        (0.2, "When a label owns a song, it can remake that song."), (3.4, "It doesn't need the original composer's permission."),
        (6.2, "Legally, that's fine."), (9.0, "Whether it's fair, is another question.")]),
    ("ch02-s06-head", 25, "S06 · ALREADY IN YOUR HEAD", [
        (0.2, "And a remake is a safe bet."), (2.4, "A new song needs weeks of promotion before people even know it."),
        (6.4, "An old tune is already inside your head."), (9.0, "You hear the first line, and you're already singing."),
        (12.2, "Bhushan Kumar of T-Series has called it simple demand and supply."),
        (16.0, "Keep the old melody and the first few lines, so people remember it."), (20.2, "Then add new lyrics, a new sound, a new arrangement.")]),
    ("ch02-s07-poster", 20, "S07 · LAZINESS PAYS", [
        (0.2, "It's exactly like a movie remake."), (2.6, "Why take a risk on a new story, when an old one already worked?"),
        (6.4, "People say the labels are lazy. Maybe."), (9.4, "But I think it's simpler than that."), (14.0, "Laziness pays."),
        (16.0, "And as long as it pays, it will keep happening.")]),
]

def ts(s):
    h, m = int(s // 3600), int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"

def main():
    tmp = Path(tempfile.mkdtemp(prefix="ch02rev_"))
    lst, ev, off = [], [], 0.0
    for shot, dur, lab, lines in SHOTS:
        f = HERE / shot / "renders" / f"{shot}_{TAG}.mp4"
        if not f.exists(): sys.exit(f"missing render: {f}")
        lst.append(f"file '{f.as_posix()}'")
        ev.append(f"Dialogue: 0,{ts(off)},{ts(off + dur)},Lab,,0,0,0,,{lab}")
        for i, (a, txt) in enumerate(lines):
            b = lines[i + 1][0] - 0.1 if i + 1 < len(lines) else dur - 0.1
            ev.append(f"Dialogue: 0,{ts(off + a)},{ts(off + b)},Cap,,0,0,0,,{txt}")
        off += dur
    (tmp / "list.txt").write_text("\n".join(lst), encoding="utf-8")
    ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins Medium,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H38000000,0,0,0,0,100,100,0,0,3,14,0,2,200,200,40,1
Style: Lab,Poppins SemiBold,19,&H000C0B0B,&H000C0B0B,&H0057C8FF,&H0057C8FF,0,0,0,0,100,100,2,0,3,7,0,8,0,0,14,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
    (tmp / "caps.ass").write_text(ass, encoding="utf-8")
    out = FILM / "10 Exports" / "Review Drafts" / f"CH02_remake_machine_review_{TAG}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    fontsdir = FONTS.as_posix().replace(":", "\\:")
    vf = f"subtitles=caps.ass:fontsdir='{fontsdir}'"
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "list.txt", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", vf, "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", "-b:v", "0", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)], cwd=tmp, check=True)
    print("wrote", out, f"({off:.0f} s)")

main()
