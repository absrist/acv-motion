import numpy as np, subprocess, json, cv2
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", S + "film_with_voice.mp4", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); h = 80; e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); on = e > -38
M = json.load(open(S + "map.json", encoding="utf8")); R = json.load(open(S + "onsets.json")); d = []
for m, r in zip(M, R):
    if not r: continue
    t = r[0] - 2.6; i = int(t * 100); w = np.where(on[max(0, i - 25):i + 60])[0]; d.append(((max(0, i - 25) + w[0]) / 100 - m[1]) if len(w) else None)
q = np.array([a for a in d if a is not None]); print("sound %.1f s | lines with voice where it should be: %d of %d | voice minus line, s: 5%% %.2f 25%% %.2f middle %.2f 75%% %.2f 95%% %.2f" % (len(x) / 8000, len(q), len(d), *np.percentile(q, (5, 25, 50, 75, 95)))); print("silent parts: loudness between lines, 20 %% quietest: %.0f dB; voice: %.0f dB" % (np.percentile(e, 20), np.percentile(e, 90)))
v = cv2.VideoCapture(S + "film_with_voice.mp4"); print("pictures", int(v.get(7)), v.get(5), v.get(3), v.get(4))
