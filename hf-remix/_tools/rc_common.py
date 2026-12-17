"""Shared timing for the remix film rough cut (PC, 2026-12-17).
Scratch VO lines (vo_generate.py) -> processed lines (slowed to the user's pace, ends trimmed, 48 kHz 16-bit mono)
-> line start times inside each shot. Used by ch04_retime.py (sets CH04's CUE/DUR) and rc_build.py (the cut)."""
import json, subprocess, wave
from pathlib import Path

FILM = Path("S:/ACViO/Why Every Bollywood Hit Is Now a Remix")
VO = FILM / "04 Voiceover" / "Generated scratch"
LINES, PROC = VO / "lines", VO / "lines_paced"
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
TEMPO = 0.92          # the clone reads ~9% faster than the user (working notes, 2026-12-16)
LEAD, GAP, TAIL = 0.5, 0.32, 0.7

def shots():
    return json.loads((VO / "vo_lines_v5.json").read_text(encoding="utf-8"))

def paced(sid, n):
    """Processed line file (made on first use)."""
    src, dst = LINES / f"{sid}_{n:02d}.wav", PROC / f"{sid}_{n:02d}.wav"
    if not src.exists(): return None
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        PROC.mkdir(parents=True, exist_ok=True)
        af = (f"rubberband=tempo={TEMPO}:formant=preserved,aresample=48000,"
              "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
              "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,"
              "afade=t=in:d=0.01")
        subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-af", af, "-ac", "1", "-c:a", "pcm_s16le", str(dst)], check=True)
    return dst

def wav_len(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()

def layout(shot):
    """[(start, dur, subtitle, path), ...], vo_end for one script shot. Missing lines are timed at 2.9 words/s."""
    t, out = LEAD, []
    n = 0
    for it in shot["items"]:
        if it[0] == "pause": t += it[1]; continue
        n += 1
        p = paced(shot["id"], n)
        d = wav_len(p) if p else max(1.0, len(it[1].split()) / 2.9)
        out.append((round(t, 3), round(d, 3), it[1], p)); t += d + GAP
    end = (t - GAP + TAIL) if out else 0.0
    return out, round(end, 3)
