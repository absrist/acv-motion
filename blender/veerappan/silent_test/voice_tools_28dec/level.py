"""How loud is the voice, how loud the room? 85 minutes, 16 bit mono"""
import numpy as np, wave
w = wave.open("C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/raw_v7.wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; h = int(.05 * sr); n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
print("percentiles of 50 ms loudness, dB:", {p: round(float(np.percentile(e, p)), 1) for p in (1, 5, 10, 25, 50, 75, 90, 95, 99, 99.9)}); print("highest sample %.1f dB at %.1f s" % (20 * np.log10(np.abs(x).max()), np.abs(x).argmax() / sr), "| DC", round(float(x.mean()) * 1e4, 2), "e-4")
m = e[:n // 1200 * 1200].reshape(-1, 1200)      # per minute
print("per 5 minutes: quiet (10 %) / voice (90 %):", [f"{5 * i}: {np.percentile(m[5 * i:5 * i + 5], 10):.0f}/{np.percentile(m[5 * i:5 * i + 5], 90):.0f}" for i in range(len(m) // 5 + 1) if len(m[5 * i:5 * i + 5])])
loud = np.where(e > -34)[0] * .05; print("very loud moments (over -34 dB):", len(loud), [f"{t // 60:.0f}:{t % 60:04.1f}" for t in loud[:24]])
# spectrum of the quiet parts and of the voice
q = np.where(e < np.percentile(e, 8))[0][:1500]; v = np.where((e > np.percentile(e, 85)) & (e < np.percentile(e, 98)))[0][:1500]; W = np.hanning(h); f = np.fft.rfftfreq(h, 1 / sr); P = lambda I: 10 * np.log10(np.mean([np.abs(np.fft.rfft(x[i * h:i * h + h] * W)) ** 2 for i in I], 0) + 1e-12); a, b = P(q), P(v)
for lo, hi in ((20, 70), (70, 150), (150, 300), (300, 1000), (1000, 3000), (3000, 6000), (6000, 10000), (10000, 16000), (16000, 20000)): s = (f >= lo) & (f < hi); print(f"{lo:6d}-{hi:5d} Hz: room {10 * np.log10(np.mean(10 ** (a[s] / 10))):6.1f}  voice {10 * np.log10(np.mean(10 ** (b[s] / 10))):6.1f}  difference {10 * np.log10(np.mean(10 ** (b[s] / 10)) / np.mean(10 ** (a[s] / 10))):5.1f} dB")
