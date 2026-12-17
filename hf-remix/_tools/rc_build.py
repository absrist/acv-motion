"""First rough cut of the remix film (PC, 2026-12-17): every chapter in order, generated scratch VO, burned-in subtitles.
Usage: python -I rc_build.py [tag=v1]
In : renders in hf-remix/<shot>/renders/, scratch VO lines (vo_generate.py), script v5 (vo_parse.py JSON).
Out: 10 Exports/Review Drafts/Remix_roughcut_<tag>.mp4 (+ .srt, + _shotlist.txt), 04 Voiceover/Generated scratch/Remix_scratch_VO_<tag>.wav
Rules: a shot runs for max(its render, its VO); if the VO is longer the last frame holds. Shots not built get a slate
(script id + the picture from the script). Picture-only shots (cards, light intro, title) keep their own length."""
import math, subprocess, sys, tempfile, textwrap, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rc_common as rc

HERE = Path(__file__).resolve().parent.parent
FILM, FF = rc.FILM, rc.FF
FFPROBE = "C:/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffprobe.exe"
FONTS = HERE / "_kit" / "fonts"
INTRO = Path("S:/ACViO/Assets/_Channel Assets/Logo/Light intro/ACV_light_intro_v4r3_4K_HEVC10_sound_v2.mp4")
SR = 48000

# (script id or None, source): source = hf shot name (render tag in brackets if not v2), "INTRO", or "SLATE"
CUT = [
 ("CH00_S01", "ch00-s01-counter"), ("CH00_S02", "ch00-s02-keys"), ("CH00_S03", "ch00-s03-new-clothes"),
 ("CH00_S04", "ch00-s04-dhurandhar-chart"), (None, "INTRO"), ("CH00_S05", "ch00-s05-title"),
 (None, "ch01-s00-card"), ("CH01_S01", "ch01-s01-birmingham"), ("CH01_S02", "ch01-s02-flashback"), ("CH01_S03", "ch01-s03-shop"),
 ("CH01_S04", "ch01-s04-borrowed"), ("CH01_S05", "ch01-s05-back"), ("CH01_S06", "ch01-s06-circles"),
 (None, "ch02-s00-card"), ("CH02_S01", "ch02-s01-club-to-film"), ("CH02_S02", "ch02-s02-three-cards"), ("CH02_S03", "ch02-s03-counters"),
 ("CH02_S04", "ch02-s04-vault"), ("CH02_S05", "ch02-s05-contract"), ("CH02_S06", "ch02-s06-head"), ("CH02_S07", "ch02-s07-poster"),
 (None, "ch03-s00-card"), ("CH03_S01", "ch03-s01-exposure"), ("CH03_S02", "ch03-s02-nostalgia"), ("CH03_S03", "ch03-s03-reels"), ("CH03_S04", "ch03-s04-young"),
 (None, "ch04-s00-card[v1]"), ("CH04_S01", "ch04-s01-lockdown[v1]"), ("CH04_S02", "ch04-s02-memes[v1]"), ("CH04_S03", "ch04-s03-post[v1]"),
 ("CH04_S04", "ch04-s04-humma[v1]"), ("CH04_S05", "ch04-s05-pile[v1]"), ("CH04_S06", "ch04-s06-call[v1]"), ("CH04_S07", "ch04-s07-flood[v1]"),
 (None, "ch05-s00-card[v1]"), ("CH05_S01", "ch05-s01-another-side[v1]"), ("CH05_S02", "ch05-s02-rebuild[v1]"), ("CH05_S03", "ch05-s03-chart[v1]"), ("CH05_S04", "ch05-s04-craft[v1]"), ("CH05_S05", "ch05-s05-slowed[v1]"),
 ("CH05_S06", "ch05-s06-craft[v1]"), ("CH05_S06B", "ch05-s06b-names"), ("CH05_S06C", "ch05-s06c-lottery[v1]"), ("CH05_S07", "ch05-s07-paths[v1]"), ("CH05_S08", "ch05-s08-places"), ("CH05_S09", "ch05-s09-stage[v1]"),
 (None, "ch06-s00-card"), ("CH06_S01", "ch06-s01-five"), ("CH06_S02", "ch06-s02-bengaluru"), ("CH06_S03", "ch06-s03-who-owns"), ("CH06_S04", "ch06-s04-claim"),
 (None, "ch07-s00-card"), ("CH07_S01", "ch07-s01-money"), ("CH07_S02", "ch07-s02-habit"), ("CH07_S03", "ch07-s03-booth"), ("CH07_S04", "ch07-s04-ai"), ("CH07_S05", "ch07-s05-split"),
 (None, "ch08-s00-card"), ("CH08_S01", "ch08-s01-forces"), ("CH08_S02", "ch08-s02-sheet"), ("CH08_S03", "ch08-s03-next-key"),
]

def probe_len(p):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip())

def src_path(src):
    if src == "INTRO": return INTRO
    tag = "v2"
    if src.endswith("]"): src, tag = src[:-1].split("[");
    return HERE / src / "renders" / f"{src}_{tag}.mp4"

def font(name, size): return ImageFont.truetype(str(FONTS / f"Poppins-{name}.ttf"), size)

def slate(sid, head, out):
    im = Image.new("RGB", (1920, 1080), (8, 8, 9)); d = ImageDraw.Draw(im)
    pic = head.split("Picture:", 1)[-1].strip() if "Picture:" in head else ""
    d.rectangle([96, 118, 1824, 846], outline=(58, 57, 54), width=1)
    d.text((960, 300), f"{sid.replace('_', ' · ')}  ·  NOT BUILT YET", font=font("SemiBold", 30), fill=(255, 200, 87), anchor="mm")
    y = 400
    for ln in textwrap.wrap(pic, 58)[:6]:
        d.text((960, y), ln, font=font("Medium", 40), fill=(236, 230, 218), anchor="mm"); y += 58
    d.text((960, 790), "ROUGH CUT PLACEHOLDER · NARRATION RUNS OVER IT", font=font("SemiBold", 18), fill=(106, 104, 98), anchor="mm")
    im.save(out)

def ts(s):
    h, m = int(s // 3600), int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"

def srt_ts(s):
    ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); se, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{se:02d},{ms:03d}"

def read_mono(p):
    with wave.open(str(p)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
        assert w.getframerate() == SR, p
    return a

def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "v1"
    script = {s["id"]: s for s in rc.shots()}
    tmp = Path(tempfile.mkdtemp(prefix="remix_rc_"))
    segs, events, srt, shotlist, voice = [], [], [], [], []
    off = 0.0
    for k, (sid, src) in enumerate(CUT):
        lines, vo_end = rc.layout(script[sid]) if sid else ([], 0.0)
        label = sid.replace("_", " · ") if sid else ("CH00 · LIGHT INTRO" if src == "INTRO" else src[:4].upper() + " · CARD")
        seg = tmp / f"seg_{k:03d}.mp4"
        if src == "SLATE":
            png = tmp / f"slate_{k:03d}.png"; slate(sid, script[sid]["head"], png)
            dur = math.ceil(max(4.0, vo_end) * 24) / 24
            cmd = [FF, "-v", "error", "-y", "-loop", "1", "-framerate", "24", "-i", str(png), "-t", f"{dur:.3f}"]
            vf = "format=yuv420p"; note = "slate (not built)"
        else:
            p = src_path(src)
            if not p.exists(): sys.exit(f"missing: {p}")
            vlen = probe_len(p); dur = math.ceil(max(vlen, vo_end) * 24) / 24
            hold = max(0.0, dur - vlen)
            cmd = [FF, "-v", "error", "-y", "-i", str(p)]
            vf = f"scale=1920:1080:flags=lanczos,fps=24,format=yuv420p" + (f",tpad=stop_mode=clone:stop_duration={hold + 0.1:.3f}" if hold > 0.01 else "")
            cmd += ["-t", f"{dur:.3f}"]
            note = f"render {vlen:.2f} s" + (f", last frame held {hold:.2f} s for the VO" if hold > 0.05 else "")
            if src == "INTRO":
                a = subprocess.run([FF, "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
                voice.append((off, np.frombuffer(a, dtype=np.int16).astype(np.float32) / 32768, "intro"))
        cmd += ["-vf", vf, "-an", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "20", "-b:v", "0", "-pix_fmt", "yuv420p", "-r", "24", str(seg)]
        subprocess.run(cmd, check=True)
        dur = probe_len(seg)
        segs.append(seg)
        events.append(f"Dialogue: 1,{ts(off)},{ts(off + dur - 0.05)},Lab,,0,0,0,,{label}")
        for (s, d, txt, path) in lines:
            a, b = off + s, off + s + d
            events.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{txt}")
            srt.append((a, b, txt))
            if path: voice.append((a, read_mono(path), "vo"))
        shotlist.append(f"{ts(off)[:-3]:>10}  {dur:6.2f} s  {label:<22} {src.split('[')[0]:<28} {note}")
        print(f"[{k + 1}/{len(CUT)}] {label:<20} {dur:6.2f} s  {note}", flush=True)
        off += dur
    total = off
    # the VO track: lines placed at their times, scratch VO at about -18 dBFS RMS, the intro's own sound under it
    mix = np.zeros(int(total * SR) + SR, dtype=np.float32)
    vo_only = np.zeros_like(mix)
    for at, a, kind in voice:
        i = int(at * SR); n = min(len(a), len(mix) - i)
        (vo_only if kind == "vo" else mix)[i:i + n] += a[:n]
    act = vo_only[np.abs(vo_only) > 0.01]
    g = (10 ** (-18 / 20)) / max(1e-6, float(np.sqrt(np.mean(act ** 2)))) if len(act) else 1
    mix += vo_only * g
    mix = np.clip(mix, -0.99, 0.99)
    vo_wav = rc.VO / f"Remix_scratch_VO_{tag}.wav"
    with wave.open(str(vo_wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix[:int(total * SR)] * 32767).astype(np.int16).tobytes())
    # subtitles + shot labels
    ass = (FILM / "10 Exports" / "Review Drafts")
    (tmp / "list.txt").write_text("\n".join(f"file '{s.as_posix()}'" for s in segs), encoding="utf-8")
    (tmp / "caps.ass").write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins Medium,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H40000000,0,0,0,0,100,100,0,0,3,14,0,2,220,220,36,1
Style: Lab,Poppins SemiBold,18,&H000C0B0B,&H000C0B0B,&H0057C8FF,&H0057C8FF,0,0,0,0,100,100,2,0,3,6,0,9,0,30,22,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n", encoding="utf-8")
    out = ass / f"Remix_roughcut_{tag}.mp4"
    fdir = FONTS.as_posix().replace(":", "\\:")
    subprocess.run([FF, "-v", "error", "-stats", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-i", str(vo_wav),
                    "-vf", f"ass=caps.ass:fontsdir='{fdir}'", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-ac", "2",
                    "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", "-b:v", "0", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True, cwd=str(tmp))
    (ass / f"Remix_roughcut_{tag}.srt").write_text("\n".join(f"{i + 1}\n{srt_ts(a)} --> {srt_ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(srt)), encoding="utf-8")
    (ass / f"Remix_roughcut_{tag}_shotlist.txt").write_text(
        f"Remix film, rough cut {tag} (PC, 2026-12-17). Total {int(total // 60)}:{total % 60:04.1f}. Scratch VO = the user's cloned voice (Chatterbox), not the final read.\n"
        "Start      Length    Shot                   Source                       Note\n" + "\n".join(shotlist) + "\n", encoding="utf-8")
    print(f"done: {out}  {total / 60:.2f} min")

if __name__ == "__main__":
    main()
