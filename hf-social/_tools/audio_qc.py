"""Audio check for a finished reel or Short, run before posting (user, 2026-12-18: "Check the audio quality before
posting, I see a bit of rumble on the music... Balance the volume of both, both should blend, just like in the movies,
not over powering each other").

Use (the earshot venv has numpy):
  C:\\Users\\ACV\\Documents\\ACV-CLAUDE-Tools\\earshot-env\\Scripts\\python.exe -I audio_qc.py <final.mp4> [<project dir>]

Checks the final file: loudness -14 LUFS (+-0.5), true peak at or under -1.0 dBTP, no clipped samples, no click in the
first or last 30 ms, and how much sub-bass rumble is left (energy under 50 Hz). With the project folder it also reads the
stems the builder keeps (assets/media/_qc_vo.wav and _qc_music.wav, from build_blr_reels.mix_steady) and measures the
blend while the narration is speaking: how far the music sits under the voice and the voice's lead over the music in
the bands that matter (body 150-500 Hz, vowels 500 Hz-1 kHz, clarity 1-4 kHz). The aims come from the user's own
approved mix, Eleven Days (FINAL VO / FINAL SCORE stems): score about 10 LU under the voice while speaking.
Prints one line per check (ok / CHECK) and a verdict. Nothing is changed.
"""

import pathlib
import re
import subprocess
import sys

import numpy as np

FFMPEG = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
SR = 48000


def load(path, mono=True):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path)] + (["-ac", "1"] if mono else []) +
                         ["-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def r128(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r.rsplit("Summary:", 1)[1]
    num = lambda key: float(re.search(key + r":\s+(-?[\d.]+|-inf)", s).group(1))
    return num("I"), num("LRA"), num("Peak")


def momentary(path):
    out = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-af",
                          "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-", "-f", "null", "-"],
                         capture_output=True, text=True).stdout
    t, m, cur = [], [], None
    for ln in out.splitlines():
        if "pts_time:" in ln:
            cur = float(ln.split("pts_time:")[1].split()[0])
        elif ln.startswith("lavfi.r128.M=") and cur is not None:
            v = ln.split("=", 1)[1].strip()
            t.append(cur); m.append(-120.0 if v in ("-inf", "nan", "inf") else max(float(v), -120.0))
    return np.array(t), np.array(m)


def band_db(x, lo, hi, total=None):
    n = 1 << 15
    w = np.hanning(n)
    acc = np.zeros(n // 2 + 1)
    for i in range(0, max(1, len(x) - n), n // 2):
        seg = x[i:i + n]
        if len(seg) < n:
            seg = np.pad(seg, (0, n - len(seg)))
        acc += np.abs(np.fft.rfft(seg * w)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    tot = acc.sum() if total is None else total
    return 10 * np.log10(acc[(f >= lo) & (f < hi)].sum() / tot + 1e-20)


def frames_band(x, bands, hop=0.1, win=0.4):
    """Band power in dB per 0.1 s frame (0.4 s windows), one row per band."""
    n, h = int(win * SR), int(hop * SR)
    w = np.hanning(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    rows = [[] for _ in bands]
    for i in range(0, len(x) - n, h):
        X = np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2
        for k, (lo, hi) in enumerate(bands):
            rows[k].append(10 * np.log10(X[(f >= lo) & (f < hi)].sum() + 1e-20))
    return np.array(rows), (np.arange(len(rows[0])) * h + n / 2) / SR


def main():
    final = pathlib.Path(sys.argv[1])
    proj = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
    bad = []

    def line(ok, text):
        print(("  ok     " if ok else "  CHECK  ") + text)
        if not ok:
            bad.append(text)

    print(f"audio check: {final.name}")
    i, lra, tp = r128(final)
    line(abs(i + 14) <= 0.5, f"loudness {i:.1f} LUFS (aim -14 +-0.5), range {lra:.1f} LU")
    line(tp <= -1.0, f"true peak {tp:.1f} dBTP (aim -1.0 or lower)")
    st = load(final, mono=False)
    clip = int(np.sum(np.abs(st) >= 0.999))
    line(clip == 0, f"clipped samples: {clip}")
    x = load(final)
    pk = np.max(np.abs(x)) + 1e-12
    head = 20 * np.log10(np.sqrt(np.mean(x[:int(0.03 * SR)] ** 2)) / pk + 1e-12)
    tail = 20 * np.log10(np.sqrt(np.mean(x[-int(0.03 * SR):] ** 2)) / pk + 1e-12)
    line(head <= -30 and tail <= -30, f"start / end clean: first 30 ms {head:.0f} dB, last 30 ms {tail:.0f} dB under the peak (aim -30 or lower)")
    n = 1 << 15
    tot = sum(np.abs(np.fft.rfft(x[k:k + n] * np.hanning(n))) ** 2 for k in range(0, len(x) - n, n // 2)).sum()
    sub = band_db(x, 20, 50, tot)
    line(sub <= -25, f"rumble under 50 Hz: {sub:.1f} dB of the whole mix (aim -25 or lower)")

    if proj:
        qv, qm = proj / "assets/media/_qc_vo.wav", proj / "assets/media/_qc_music.wav"
        if not (qv.exists() and qm.exists()):
            print("  (no stems in the project: rebuild it with the current build_blr_reels.py for the blend checks)")
        else:
            tv, mv = momentary(qv)
            tm, mm = momentary(qm)
            grid = np.arange(0.5, min(tv[-1], tm[-1]), 0.1)
            V, M = np.interp(grid, tv, mv), np.interp(grid, tm, mm)
            speak = V > -32
            gap = V[speak] - M[speak]
            med, p10, p90 = np.median(gap), np.percentile(gap, 10), np.percentile(gap, 90)
            line(9 <= med <= 12.5 and p10 >= 3, f"music under the voice while speaking: {med:.1f} LU (10-90%: {p10:.1f} .. {p90:.1f}; aim 9-12.5, 10% mark 3 or more; Eleven Days 9.9, 3.2 .. 16.5)")
            vx, mx = load(qv), load(qm)
            msub = band_db(mx, 20, 50)
            line(msub <= -18, f"music bed under 50 Hz: {msub:.1f} dB of the music (aim -18 or lower; the raw Lego score had -9)")
            bands = [(150, 500), (500, 1000), (1000, 4000)]
            BV, tb = frames_band(vx, bands)
            BM, _ = frames_band(mx[:len(vx)], bands)
            sp = np.interp(tb, grid, speak.astype(float)) > 0.5
            names = {(150, 500): "body 150-500 Hz", (500, 1000): "500 Hz-1 kHz", (1000, 4000): "clarity 1-4 kHz"}
            aims = {(150, 500): 8, (500, 1000): 0, (1000, 4000): 5}   # Eleven Days: 13.9 / 3.1 / 6.7
            for k, b in enumerate(bands):
                lead = np.median(BV[k][sp] - BM[k][sp])
                line(lead >= aims[b], f"voice ahead of the music, {names[b]}: {lead:.1f} dB (aim {aims[b]} or more)")
    print("verdict: " + ("ready to post" if not bad else f"{len(bad)} to look at"))


if __name__ == "__main__":
    main()
