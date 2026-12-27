"""A finished clip in numbers and in 6 pictures (Mac, 27 Dec 2026).   python -I clip_jumps_v1.py <clip.mp4> <sheet.png>      needs ffmpeg, numpy, pillow
Prints  JUMPS name | frames | brightness first last | biggest step at frame | biggest change against the usual one at frame | black or white frames | equal neighbours"""
import sys, subprocess, os, numpy as np
from PIL import Image
c, o = sys.argv[1:3]; W, H = 640, 360
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", c, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL); a = []
while len(b := p.stdout.read(W * H * 3)) == W * H * 3: a.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
n = len(a); m = np.array([x.mean() for x in a]); d = np.array([np.abs(a[i + 1].astype(np.int16) - a[i]).mean() for i in range(n - 1)]) if n > 1 else np.zeros(1); s = np.abs(np.diff(m)) if n > 1 else np.zeros(1); md = float(np.median(d))
flat = sum(1 for x in a if x.std() < .8)
print(f"JUMPS {os.path.basename(c)[:-4]} | {n} | light {m[0]:.1f} {m[-1]:.1f} | step {s.max():.2f} at {int(s.argmax()) + 1} | change {d.max():.2f} against {md:.2f} at {int(d.argmax()) + 1} | empty {flat} | equal {int((d < .02).sum())}")
S = Image.new("RGB", (W * 2, H * 3))
for i in range(6): S.paste(Image.fromarray(a[round(i * (n - 1) / 5)]), ((i % 2) * W, (i // 2) * H))
S.save(o)
