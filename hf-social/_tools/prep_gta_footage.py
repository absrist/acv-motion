"""GTA VI reel: official Rockstar trailer pieces laid out 9:16 (2026-12-18).

Each scene clip = one or more trailer shots cut together. A shot is either a 9:16 crop around a subject (cx = subject x as a
fraction of the 16:9 frame, from the 4K source) or a "band": the whole 16:9 frame (title cards, the logo) as a sharp band
over its own blurred copy (Frame Rules 1.13). Output 1088x1920, 24 fps, like the LTX clips, into the reel's Footage folder.

Run: python -I prep_gta_footage.py [name ...]
"""
import pathlib, subprocess, sys

FF = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
REEL = pathlib.Path(r"S:\ACViO\Reels\GTA VI - The Calendar")
RAW = REEL / "05 Videos" / "raw_youtube"
OUT = REEL / "Footage"
SRC = {"L": RAW / "Grand Theft Auto VI Launch Trailer [rz1B4B2yBZY].mp4",
       "T1": RAW / "Grand Theft Auto VI Trailer 1 [QdBZY2fkU-0].mp4",
       "T2": RAW / "Grand Theft Auto VI Trailer 2 [VQRLujxTm3c].mp4"}
BAND_Y = 700   # band centre in the 1920 frame (clear of the captions at y 1160)
PIC = {"L": (120, 1920), "T2": (216, 1728), "T1": (0, 2160)}   # picture inside the letterbox bars (cropdetect, 4K)

# name -> shots: (trailer, start s, length s, cx or "band", speed[, band centre y])
CLIPS = {   # times checked frame by frame (2 fps sheets) on 2026-12-18
    "logo":     [("L", 76.0, 3.0, "band", 1.0)],                       # real logo card, city fades in behind
    "cityblur": [("L", 80.5, 4.5, "blur", 0.82)],                      # night city under the calendar card
    "island":   [("T2", 5.0, 3.1, 0.50, 0.67)],                        # aerial over the Keys
    "nov19":    [("L", 80.5, 4.6, "band", 0.9, 640)],                       # real "November 19, 2026" card
    "sunset":   [("T2", 81.5, 1.5, 0.50, 1.0), ("T2", 83.0, 2.1, 0.50, 0.97)],
    "street":   [("L", 46.5, 1.5, 0.55, 0.75), ("T2", 22.0, 1.3, 0.50, 0.75), ("L", 24.85, 0.75, 0.50, 0.75)],
    "beach":    [("L", 54.4, 2.0, 0.40, 0.65), ("L", 48.0, 2.0, 0.50, 0.66)],
}


def shot(i, tr, ss, ln, cx, sp, tmp, band_y=BAND_Y):
    out = tmp / f"_s{i}.mp4"
    y0, h = PIC[tr]
    pts = f"crop=3840:{h}:0:{y0},setpts=(PTS-STARTPTS)/{sp}"
    if cx == "band":
        bh = round(1088 * h / 3840 / 2) * 2
        top = band_y - bh // 2
        vf = (f"[0:v]{pts},fps=24,split[a][b];[a]scale=1088:1920:force_original_aspect_ratio=increase,crop=1088:1920,"
              f"gblur=sigma=40,eq=brightness=-0.12:saturation=0.8[bg];[b]scale=1088:{bh}:flags=lanczos[fg];"
              f"[bg][fg]overlay=0:{top},format=yuv420p[v]")
    elif cx == "blur":
        vf = (f"[0:v]{pts},fps=24,scale=1088:1920:force_original_aspect_ratio=increase,crop=1088:1920,"
              f"gblur=sigma=70,eq=brightness=-0.08:saturation=0.9,format=yuv420p[v]")
    else:
        w = round(h * 1088 / 1920)
        x = max(0, min(3840 - w, round(cx * 3840 - w / 2)))
        vf = f"[0:v]{pts},fps=24,crop={w}:{h}:{x}:0,scale=1088:1920:flags=lanczos,format=yuv420p[v]"
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{ln:.3f}", "-i", str(SRC[tr]),
                    "-filter_complex", vf, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "medium",
                    str(out)], check=True)
    return out


def make(name):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_tmp"; tmp.mkdir(exist_ok=True)
    parts = [shot(i, *s[:5], tmp, *s[5:]) for i, s in enumerate(CLIPS[name])]
    dst = OUT / f"GTA_{name}_v1.mp4"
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
