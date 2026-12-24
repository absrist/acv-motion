"""The camera's motor for S13 (PC, 24 Dec): the steady part of our own video-recorder rewind (option 5, the user's pick), slowed down, laid over itself in random
pieces so it never repeats audibly. 20 s, mono, seamless loop.   python -I make_camera_motor_v1.py <out.wav>"""
import subprocess, sys, wave
import numpy as np
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; SR = 48000; N = SR * 20
SRC = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/Flashback switch/For any cut/Sound options/SWITCH_rewind-long_sound_option5_vcr_v1.wav"
x = np.frombuffer(subprocess.run([FF, "-v", "error", "-ss", "1.80", "-t", "0.92", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
R = float(sys.argv[2]) if len(sys.argv) > 2 else .75; LP = float(sys.argv[3]) if len(sys.argv) > 3 else 4000; AIR = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2; y = np.interp(np.arange(0, len(x) - 1, R), np.arange(len(x)), x)          # slower and lower, as on a tape: the whine goes from about 1,700 to 1,300 Hz
G = 19200; hop = G // 2; w = np.sin(np.pi * (np.arange(G) + .5) / G); r = np.random.default_rng(3); out = np.zeros(N); last = -1
for i in range(N // hop):                                                         # pieces of 0.4 s, each over half of the last, wrapping round at the end
    a = int(r.integers(0, len(y) - G)); g = y[a:a + G]; g = g / np.sqrt((g ** 2).mean()); out[(i * hop + np.arange(G)) % N] += g * w
F = np.fft.rfft(out); f = np.fft.rfftfreq(N, 1 / SR); F *= (1 / (1 + (f / LP) ** 4)) * (1 - 1 / (1 + (f / 110) ** 4)); out = np.fft.irfft(F, N)   # heard through the camera's body
if AIR:                                                                           # soft air over the whine: tape hiss and the small fan of a camera
    n = np.fft.rfft(np.random.default_rng(5).normal(size=N)); n = np.fft.irfft(n * (f > 0) / np.maximum(f, 200) ** .5 * (1 / (1 + (f / 5000) ** 4)), N); out = out / out.std() + AIR * n / n.std()
out *= 10 ** (-30 / 20) / np.sqrt((out ** 2).mean())
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(3); w.setframerate(SR); v = (out.clip(-1, 1) * 8388607).astype("<i4"); w.writeframes(v.view("u1").reshape(-1, 4)[:, :3].tobytes()); w.close()
e = [20 * np.log10(np.sqrt((out[i:i + 4800] ** 2).mean())) for i in range(0, N, 4800)]; ac = np.array(e) - np.mean(e)
c = np.fft.rfft(out[:SR * 4] * np.hanning(SR * 4)); fr = np.fft.rfftfreq(SR * 4, 1 / SR); print("level", round(np.mean(e), 1), "varies +-", round(np.std(e), 2), "dB, max", round(max(ac), 1), "| strongest", round(fr[np.argmax(np.abs(c))]), "Hz | jump at the seam", round(abs(out[0] - out[-1]) / np.abs(np.diff(out)).max(), 2), "of the biggest step inside")
