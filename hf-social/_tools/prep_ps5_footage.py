"""PS5 India reel: official PlayStation footage laid out 9:16 (2026-12-18). Copy of prep_gta_footage.py.

Each scene clip = one or more shots cut together, each a 9:16 crop around its subject (cx = subject x as a fraction of
the 16:9 frame) from the 4K source, slowed where a shot is short. Output 1088x1920, 24 fps, like the LTX clips, into the
reel's Footage folder. Sources (05 Videos/raw_youtube): Sony's PS5 Hardware Reveal Trailer and PS5 Hardware Trailer,
PlayStation India's video of its first exclusive store (Mumbai). Cut points from ffmpeg scene detection + 2-4 fps sheets.

Run: python -I prep_ps5_footage.py [name ...]
"""
import pathlib, subprocess, sys

FF = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
REEL = pathlib.Path(r"S:\ACViO\Reels\PS5 India - The Console Country")
RAW = REEL / "05 Videos" / "raw_youtube"
OUT = REEL / "Footage"
SRC = {"R": RAW / "PS5 Hardware Reveal Trailer [RkC0l4iekYo].mp4",
       "H": RAW / "PS5 Hardware Trailer [_NX8F9FBvg0].mp4",
       "St": RAW / "Mumbai's First PlayStation Exclusive Store Is HERE \U0001F525 [LYw0xH6fm5k].mp4"}
GRADE = {"St": "eq=brightness=-0.06:saturation=0.92,vignette=angle=0.55"}   # the store is bright white: a touch darker

# name -> shots: (source, start s, length s, cx, speed)
CLIPS = {
    "reveal":    [("R", 80.0, 3.3, 0.50, 0.75)],      # the console out of the dark (1:20), title lockup over it
    "dualsense": [("H", 1.55, 3.85, 0.50, 0.89)],       # DualSense under the console, dark
    "bluelines": [("R", 66.8, 3.05, 0.24, 0.70)],      # the reveal's blue light lines
    "store":     [("St", 49.50, 0.52, 0.17, 0.47),    # store wall: CONSOLE / SOFTWARE / ACCESSORIES (cut 49.46-50.04)
                  ("St", 59.66, 1.05, 0.42, 0.47),    # CONSOLE shelf of PS5 boxes (59.62-60.74)
                  ("St", 57.54, 0.98, 0.46, 0.47)],   # a PS5 Slim on display (57.52-58.56)
    "lineup":    [("H", 49.0, 5.6, 0.37, 1.0)],       # PS5 family line-up
}


def shot(i, src, ss, ln, cx, sp, tmp):
    out = tmp / f"_s{i}.mp4"
    h = 2160
    w = round(h * 1088 / 1920)
    x = max(0, min(3840 - w, round(cx * 3840 - w / 2)))
    g = ("," + GRADE[src]) if src in GRADE else ""
    vf = f"[0:v]setpts=(PTS-STARTPTS)/{sp},fps=24,crop={w}:{h}:{x}:0,scale=1088:1920:flags=lanczos{g},format=yuv420p[v]"
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{ln:.3f}", "-i", str(SRC[src]),
                    "-filter_complex", vf, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "medium",
                    str(out)], check=True)
    return out


def make(name):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_tmp"; tmp.mkdir(exist_ok=True)
    parts = [shot(i, *s, tmp) for i, s in enumerate(CLIPS[name])]
    dst = OUT / f"PS_{name}_v1.mp4"
    if len(parts) == 1:
        parts[0].replace(dst)
    else:
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(dst)], check=True)
    for p in tmp.iterdir():
        p.unlink()
    tmp.rmdir()
    print(name, "->", dst.name)


if __name__ == "__main__":
    for n in (sys.argv[1:] or CLIPS):
        make(n)
