"""Chapter I, 1:03: I-04 (her drive) cuts to I-05 (the city). Same camera, but the orange haze and the road vanish in one frame (user, 22 Dec).
A see-through overlay: I-04's last frame (plate + route + place, no date) fading away over I-05's first 1.5 s. Length and sync of the cut stay.
  python -I soften_i04_i05_v1.py <out.mov> <test.mp4>"""
import subprocess, sys, numpy as np
F = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; V = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/"; O = V + "Graphics/CH01 final v2/Overlays v3/CH01_"; W, H = 1920, 1080; N = 36
X = "flags=bicubic+accurate_rnd+full_chroma_int"; TAG = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]; SP = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"


def grab(p, f0, n, px):
    c = len(px.rstrip("24")); r = subprocess.run([F, "-v", "error", "-threads", "2", "-ss", f"{max(0, (f0 - .5) / 24):.4f}", "-i", p, "-frames:v", str(n), "-vf", f"scale=in_color_matrix=bt709:in_range=tv:{X},format={px}", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, H, W, c); assert len(a) == n, (p, len(a)); return a


def over(b, o): a = o[..., 3:].astype(np.float32) / 255; return b * (1 - a) + o[..., :3] * a


def out(p, px, enc): return subprocess.Popen([F, "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", px, "-s", f"{W}x{H}", "-r", "24", "-i", "-"] + enc + ["-threads", "2"] + TAG + [p], stdin=subprocess.PIPE)


p4, p5 = V + "Blender/CH01_I04_night_drive_v1/CH01_I04_night_drive_plate_v1.mp4", V + "Blender/CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4"
last = grab(p4, 263, 1, "bgr24")[0].astype(np.float32)
for l in ("routes", "places"): last = over(last, grab(O + f"I04_night-drive_{l}_v3.mov", 263, 1, "bgra")[0])
k = lambda i: 1 - (lambda t: t * t * (3 - 2 * t))((i + 1) / (N + 1))
e = out(sys.argv[1], "bgra", ["-vf", f"scale=out_color_matrix=bt709:out_range=tv:{X},format=yuva444p10le,{SP}", "-c:v", "prores_ks", "-profile:v", "4444", "-alpha_bits", "8", "-qscale:v", "5", "-vendor", "apl0"])
for i in range(N): e.stdin.write(np.dstack([last + .5, np.full((H, W), 255 * k(i) + .5, np.float32)]).clip(0, 255).astype(np.uint8).tobytes())
e.stdin.close(); assert e.wait() == 0
# the test: 1.5 s before, the join, 3 s after, with the real layers
fade = grab(sys.argv[1], 0, N, "bgra"); a4, a5 = grab(p4, 228, 36, "bgr24"), grab(p5, 0, 72, "bgr24"); L4 = [grab(O + f"I04_night-drive_{l}_v3.mov", 228, 36, "bgra") for l in ("routes", "places", "dates")]; L5 = [grab(O + f"I05_city-night_{l}_v3.mov", 0, 72, "bgra") for l in ("places", "dates")]
t = out(sys.argv[2], "bgr24", ["-vf", f"scale=1280:720:out_color_matrix=bt709:out_range=tv:{X},format=yuv420p,{SP}", "-c:v", "libx264", "-crf", "16"]); S = []
for i in range(108):
    if i < 36: im = a4[i].astype(np.float32); [im := over(im, l[i]) for l in L4]
    else:
        j = i - 36; im = a5[j].astype(np.float32); im = over(im, fade[j]) if j < N else im; [im := over(im, l[j]) for l in L5]
    im = np.clip(im + .5, 0, 255).astype(np.uint8); t.stdin.write(im.tobytes()); S.append(im[::4, ::4, :].astype(np.int16))
t.stdin.close(); assert t.wait() == 0; print("step per frame around the join:", [round(float(np.abs(S[i + 1] - S[i]).mean()), 2) for i in range(30, 76, 3)], "at the join", round(float(np.abs(S[36] - S[35]).mean()), 2), "(was 8.6)")
