"""Chapter review copy (PC): joins a chapter's renders and burns in the script v5 lines + shot labels.
Usage: python -I chapter_review.py <ch06|ch07> [version tag, default v1]
Writes S:/ACViO/<film>/10 Exports/Review Drafts/<CHxx>_<name>_review_<tag>.mp4 (NVENC, silent: no narration yet).
Same look as ch02_review.py. Where a shot has two versions (A/B), the review uses A; B is in the Motion Graphics folder."""
import subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FILM = Path("S:/ACViO/Why Every Bollywood Hit Is Now a Remix")
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
FONTS = HERE / "_kit" / "fonts"

CHAPTERS = {
  "ch06": ("CH06_one_song_five_languages", [
    ("ch06-s00-card", 6, "CARD · ONE SONG, FIVE LANGUAGES", []),
    ("ch06-s01-five", 22, "S01 · SRIVALLI IN FIVE LANGUAGES", [
        (0.2, "Remixing isn't the only way to reuse a song."), (2.8, "There's another one, and it's very Indian."),
        (5.4, "In 2021, Pushpa released a song called Srivalli."), (8.6, "It came out in five languages."),
        (10.8, "Telugu, Hindi, Tamil, Malayalam, Kannada."), (14.6, "Same tune. Same feeling."),
        (16.8, "Javed Ali sang the Hindi version. Sid Sriram sang the other four.")]),
    ("ch06-s02-bengaluru", 17, "S02 · THE PAN-INDIA MODEL (VERSION A, CODE-MADE; B = REAL CLIP)", [
        (0.2, "I'm from Bengaluru."), (2.0, "Hearing a big film song in Kannada felt good."), (4.6, "I'll admit that."),
        (6.0, "That's the pan-India model."), (8.0, "One tune, rewritten for every language, sold to the whole country at once."),
        (12.4, "It's a remake too."), (14.0, "Just across languages, instead of across time.")]),
    ("ch06-s03-who-owns", 37, "S03 · WHO OWNS IT?", [
        (0.2, "But when songs move this freely,"), (2.4, "one question follows them everywhere."), (7.4, "Who owns it?"),
        (9.2, "Remember the five hundred million dollars Saregama asked for?"), (12.6, "That's where the real money in music is."),
        (15.0, "Not in making songs. In owning them."), (18.6, "In 2022, Kantara's song Varaha Roopam was everywhere."),
        (22.0, "Then the Kerala band Thaikkudam Bridge"), (24.6, "said it was too close to their song Navarasam."),
        (27.4, "Courts stopped it in theatres, and then on streaming."), (30.6, "The band said all they really wanted was credit."),
        (33.6, "As far as I can find, there's still no final verdict.")]),
    ("ch06-s04-claim", 37, "S04 · THE CLAIM", [
        (0.2, "On YouTube, ownership works through a system called Content ID."), (4.0, "If your video uses someone's song,"),
        (6.0, "the owner can take the money your video makes, block it, or take it down."), (10.4, "Every remixer in India lives with this."),
        (12.8, "Most mashups on YouTube earn money for the song's owner,"), (16.0, "not for the person who made the mashup."),
        (18.6, "It doesn't even have to be a remix."),
        (20.6, "In 2025, the comedian Kunal Kamra used the old song Hawa Hawai for a parody in his stand-up show."),
        (26.0, "T-Series flagged it for composition rights, and the video was blocked."), (29.6, "The labels own the past."),
        (33.6, "And they guard it.")]),
  ]),
  "ch07": ("CH07_the_cost", [
    ("ch07-s00-card", 6, "CARD · THE COST", []),
    ("ch07-s01-money", 20, "S01 · DID IT HELP?", [
        (0.3, "So did all this help the industry?"), (2.6, "In some ways, yes."),
        (4.2, "Indian music earned about 59 billion rupees in 2025,"), (7.6, "up from 53 billion the year before."),
        (10.0, "More people pay for music than ever: 14.4 million paid subscriptions."),
        (14.6, "Old songs found new listeners."), (16.6, "Some remakes even sent people back to the originals.")]),
    ("ch07-s02-habit", 15, "S02 · THE GOOD, THE BAD, A HABIT", [
        (0.3, "The good: hits that are almost guaranteed, and old songs reaching new ears."),
        (4.8, "The bad: fewer chances for new composers."), (7.4, "And a habit."),
        (9.0, "Once you learn that the old tune always wins,"), (12.0, "why would you ever risk a new one?")]),
    ("ch07-s03-booth", 37, "S03 · THE EMPTY BOOTH", [
        (0.3, "On the 27th of January 2026,"), (3.2, "Arijit Singh, the voice of a whole generation of film songs,"),
        (7.0, "posted that he would take no new playback songs for films."), (10.6, "He said there wasn't one reason. There were several."),
        (14.0, "He'd been trying to do this for a long time, and he'd finally found the courage."),
        (19.0, "He's going back to Indian classical music."), (23.2, "I'm not saying he left because of remixes. He never said that."),
        (27.4, "But when the biggest voice in film music steps away from film songs,"), (33.4, "it's worth asking what film music has become.")]),
    ("ch07-s04-ai", 53, "S04 · AI", [
        (0.3, "And then, something else arrived."), (5.4, "AI."), (7.0, "Today you can type a few words, a mood, a language, a genre,"),
        (11.0, "and get a full song in seconds."), (13.6, "You can take any Bollywood track and turn it into lofi, or Afro house, or a Kannada version,"),
        (19.4, "without touching an instrument."), (21.6, "Apps like Suno made it as easy as typing."),
        (24.6, "In India, with almost everyone having access to cheap internet,"), (28.0, "everyone downloads every other app."),
        (31.4, "Overnight, every song had thousands of remixes."), (34.6, "Then more than anyone could count."),
        (38.6, "Even YouTube has drawn a line."), (40.8, "This December, it said songs made entirely by AI"),
        (43.8, "will no longer get a share of the money from YouTube Premium and YouTube Music subscriptions."),
        (48.0, "They can stay. They can still earn from ads."), (50.6, "But the line is there.")]),
    ("ch07-s05-split", 31, "S05 · HOURS VS TEN SECONDS (VERSION A; B = SLOT FOR YOUR FL CAPTURE)", [
        (0.8, "Remember what a mashup takes?"), (3.0, "The key. The tempo. The moment two choruses meet."),
        (7.2, "For a remixer, that's hours with one song."), (10.0, "A machine does it in ten seconds, for anyone, as many times as they like."),
        (16.2, "That doesn't make remixing wrong."), (18.2, "It makes the idea matter more than ever."),
        (20.6, "The machine can match the key and the tempo."), (23.4, "It can't decide why two songs belong together.")]),
  ]),
  "ch08": ("CH08_the_next_song", [
    ("ch08-s00-card", 6, "CARD · THE NEXT SONG (VERSION A; B = TITLE 'ENDING')", []),
    ("ch08-s01-forces", 16, "S01 · FOUR FORCES", [
        (0.3, "So here's where we are."), (2.4, "The labels remake the past, because it pays."),
        (5.8, "We keep listening, because it feels like home."),
        (9.2, "The real remixers keep building something new out of something old."), (13.4, "And now the machines can copy all of it.")]),
    ("ch08-s02-sheet", 22, "S02 · THE NEXT NEW SONG", [
        (0.3, "Which leaves one question I can't stop thinking about."),
        (3.6, "If an old song can be remade by a label, remixed by a DJ, and regenerated by a machine,"),
        (10.4, "what happens to the next new song?"), (13.4, "Who writes it?"), (15.4, "And will anyone let it be new?")]),
    ("ch08-s03-next-key", 13, "S03 · FOR NOW", [
        (0.5, "The score under this film is mine."), (3.0, "No remix. No machine."), (7.6, "For now.")]),
  ]),
}

def ts(s):
    h, m = int(s // 3600), int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"

def main():
    key = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else "v1"
    name, shots = CHAPTERS[key]
    tmp = Path(tempfile.mkdtemp(prefix=key + "rev_"))
    lst, ev, off = [], [], 0.0
    for shot, dur, lab, lines in shots:
        f = HERE / shot / "renders" / f"{shot}_{tag}.mp4"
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
    out = FILM / "10 Exports" / "Review Drafts" / f"{name}_review_{tag}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    fontsdir = FONTS.as_posix().replace(":", "\\:")
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "list.txt", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", f"subtitles=caps.ass:fontsdir='{fontsdir}'", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", "-b:v", "0", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)], cwd=tmp, check=True)
    print("wrote", out, f"({off:.0f} s)")

main()
