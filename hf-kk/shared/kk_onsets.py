"""Move each lyric line's start to where the voice really comes in (Whisper stretches a line's first word back over the pause).
Usage: python kk_onsets.py <vocals.wav> <lyrics.json> <vwords.json>   -> rewrites lyrics.json (keeps lyrics_raw.json)"""
import json, os, subprocess, sys
import numpy as np
wav, lp, wp = sys.argv[1:4]
sr = 16000
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
h = 160
e = np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, "same")[::h] + 1e-12)
db = 20 * np.log10(e)
raw = lp.replace("lyrics.json", "lyrics_raw.json")
if not os.path.exists(raw): open(raw, "w", encoding="utf-8").write(open(lp, encoding="utf-8").read())
L = json.load(open(raw, encoding="utf-8"))
words = [w for s in json.load(open(wp, encoding="utf-8")) for w in s["words"]]
for l in L:
    fw = [w for w in words if abs(w[0] - l["start"]) < 0.02]
    if not fw or fw[0][1] - fw[0][0] < 0.85: continue
    s, t = fw[0][0], fw[0][1]
    i0, i1 = int(s * 100), int((t - 0.25) * 100)
    # biggest rise: mean of the next 120 ms minus mean of the 250 ms before
    best = max(range(i0, i1), key=lambda i: db[i:i + 12].mean() - np.clip(db[max(0, i - 25):i], -60, None).mean())
    rise = db[best:best + 12].mean() - np.clip(db[max(0, best - 25):best], -60, None).mean()
    old = l["start"]
    if rise > 7: l["start"] = round(best / 100, 2)
    print(f'{old:7.2f} -> {l["start"]:7.2f}  rise {rise:4.1f} dB  {l["text"][:30]}')
json.dump(L, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
