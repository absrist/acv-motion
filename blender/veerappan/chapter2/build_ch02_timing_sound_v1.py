"""Chapter II timing draft: a first sound layer (PC, 24 Dec), from our own kit in 07 SFX/Generated/Chapter II - The Hut v1, laid on the draft's times.
No voice, no music, no real tape. Levels are for listening WITHOUT the voice: under the narrator the whole layer goes down about 8 dB.
  python -I build_ch02_timing_sound_v1.py <out.wav>       48 kHz stereo, 8:18; prints what plays where"""
import subprocess, sys, wave
import numpy as np
OUT = sys.argv[1]; SR = 48000; DUR = 498; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; R = "S:/ACViO/Veerappan - The Man The Forest Hid/"; K = R + "07 SFX/Generated/Chapter II - The Hut v1/CH02_"
CEIL = 10 ** (-14 / 20); mix = np.zeros((SR * DUR, 2), np.float32); log = []; memo = {}
def load(n, af=""):
    if (n, af) not in memo: memo[n, af] = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", K + n + ".wav"] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    return memo[n, af]
db = lambda x: 10 ** (x / 20)
def bed(n, a, b, rms, fi=1.0, fo=1.0, af="", env=None):
    """a loop from a to b (s), at a mean level rms (dB full scale), faded; env = [(second, gain 0-1), ...] for a bed that comes and goes"""
    x = load(n, af); N = int((b - a) * SR); y = np.resize(x, (N, 2)) * db(rms) / np.sqrt((x ** 2).mean()); y = np.tanh(y / CEIL) * CEIL;      # single snaps and drops never stick out
    t = np.arange(N) / SR
    g = np.minimum(1, np.minimum(t / fi, (b - a - t) / fo)).clip(0, 1); g = np.sin(g * np.pi / 2)
    if env: g = g * np.interp(a + t, [e[0] for e in env], [e[1] for e in env])
    i = int(a * SR); mix[i:i + N] += y * g[:, None]; log.append((a, f"{n.replace('bed_', '')}, to {int(b) // 60}:{b % 60:04.1f}"))
def hit(n, t, peak, af="", pan=0.0, cut=None):
    """one sound at t, its loudest point at peak dB"""
    x = load(n, af); x = x[:int(cut * SR)].copy() if cut else x.copy(); f = min(len(x), int(.03 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    x *= db(peak) / np.abs(x).max(); x[:, 0] *= min(1, 1 - pan); x[:, 1] *= min(1, 1 + pan); i = int(t * SR); x = x[:len(mix) - i]; mix[i:i + len(x)] += x; log.append((t, n))
def tone():                                                 # a quiet room: soft low air made here (the wind loop has branches that knock, wrong indoors)
    n = SR * 24; r = np.random.default_rng(7); f = np.fft.rfftfreq(n, 1 / SR); sh = np.where(f > 0, 1 / np.maximum(f, 40) ** .9, 0) * (1 / (1 + (45 / np.maximum(f, 1)) ** 4)) / (1 + (f / 420) ** 3)
    c = [np.fft.irfft((r.normal(size=len(f)) + 1j * r.normal(size=len(f))) * sh, n) for _ in range(3)]; return np.stack([c[0] + .5 * c[1], c[0] + .5 * c[2]], 1).astype(np.float32)
memo["room", ""] = tone()
far = "lowpass=f=1100,highpass=f=300"

# A, the call
bed("bed_rain_leaves_loop", 0, 20.2, -30, 1.5, 1.2); hit("S01_phone_ring_1", 2.2, -27, far); hit("S01_phone_ring_1", 5.4, -24, far)
bed("room", 19, 84, -44, .8, 1.5); hit("S01_phone_ring_2", 18.9, -15)
P, M, M2 = "S06_paper_", "S06_marker_1", "S06_marker_2"
hit(P + "1", 30.0, -21); hit(M, 32.6, -25); hit(P + "2", 39.0, -21); hit(M, 42.4, -25)
for t, k, g in ((61.9, 1, -14), (66.7, 2, -14), (70.2, 3, -15), (72.2, 1, -16), (74.2, 2, -17), (75.8, 3, -18)): hit(f"S01_phone_ring_{k}", t, g)      # the calls; quiet before "13 times"
bed("bed_wind_trees_loop", 82, 112, -40, 2, 2, "lowpass=f=700")
# B, the way in
bed("bed_rain_leaves_loop", 109.8, 118, -31, 1.2, 4); bed("bed_wind_trees_loop", 114, 147, -34, 2, 2); hit("S03_steps_mud", 115.2, -20, cut=6); hit("S03_steps_mud", 121.0, -24, cut=3.5)
# C, the hut: crickets when it's dark, rain that comes and goes
bed("bed_rain_leaves_loop", 145, 169, -30, 1.5, .8, env=[(145, 1), (150, .9), (154, .25), (158, .25), (162, .9), (169, .7)]); bed("bed_night_crickets_loop", 145, 169, -37, 1, .8, env=[(145, .1), (150, .1), (153, 1), (157, .2), (160, .2), (163, 1), (169, .8)])
# D, the demands
bed("room", 168, 195, -44, .6, .6); hit(P + "1", 168.0, -21); hit("S06_typewriter", 169.4, -22)
for t in (175.8, 178.6, 182.5): hit(M, t, -24)
bed("bed_night_crickets_loop", 193.6, 213.6, -38, .8, .6)
for t, p in ((195.4, -.2), (201.0, .15), (207.2, 0)): hit("S07_cloth_wind", t, -22, pan=p)
bed("room", 213, 246, -44, .6, .8); hit(P + "3", 213.0, -21)
bed("bed_embers_loop", 244.6, 277.4, -33, .8, .6); bed("bed_night_crickets_loop", 244.6, 277.4, -41, 1, .6)
bed("room", 277, 297.4, -44, .5, .6); hit(P + "1", 277.0, -21); hit(M, 286.5, -25)
# E, the white shirt
bed("bed_night_crickets_loop", 296.5, 336.2, -35, 1.2, .3); bed("bed_wind_trees_loop", 296.5, 336.2, -40, 1.2, .3); hit("S13_sheet_flaps_1", 309.0, -30, pan=.4); hit("S13_sheet_flaps_3", 322.5, -30, pan=.3)
hit("S13_camera_button", 335.9, -16); bed("S13_wind_mic_loop", 336.1, 373.9, -31, .15, .06); bed("S13_camera_motor_loop", 336.1, 373.75, -44, .4, .06)
for t, k, p in ((339.5, 1, -.3), (345.2, 2, .3), (346.0, 3, .3), (355.0, 1, -.2), (363.8, 2, .2), (364.5, 1, .2)): hit(f"S13_sheet_flaps_{k}", t, -22, pan=p)
hit("S13_camera_button", 373.7, -16); bed("room", 374, 409, -44, .4, 1); hit(P + "2", 374.0, -21); hit(M, 380.0, -25); hit(P + "3", 391.0, -21); hit(M, 400.0, -25)
# F, the walk, the elephant, number 6
bed("bed_wind_trees_loop", 407.5, 438, -33, 1, 1); bed("S03_steps_mud", 408.5, 427, -42, 1, 2.5, "lowpass=f=2500")
bed("bed_wind_trees_loop", 436.6, 458.3, -35, 1, .5, env=[(436.6, 1), (442, 1), (447, .35), (449, .35), (449.4, 1), (459, 1)])      # it goes still before the tree moves
hit("S10_elephant_trumpet_real", 448.7, -15); hit("S10_branch_shaken", 449.1, -17); hit("S10_branch_shaken", 451.0, -20)
bed("room", 458, 497.6, -44, .5, 3, env=[(458, 1), (480, 1), (484, .25), (498, .25)]); hit(P + "1", 458.0, -21); hit("S11_tape_peel", 482.4, -19); hit(M2, 486.2, -25)

pk = np.abs(mix).max(); print("peak", round(20 * np.log10(pk), 1), "dB"); mix *= min(1, db(-2) / pk)
for a, n in sorted(log): print(f"{int(a) // 60}:{a % 60:04.1f}  {n}")
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes()); w.close()
