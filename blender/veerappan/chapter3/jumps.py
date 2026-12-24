"""jumps and flicker in a clip: mean change from frame to frame, and frames that stand out from their neighbours. jumps.py <clip> ..."""
import subprocess, sys, numpy as np
for p in sys.argv[1:]:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=480:270", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 270, 480).astype(np.float32); d = np.abs(np.diff(a, axis=0)).mean((1, 2)); m = a.mean((1, 2))
    med = np.array([np.median(d[max(0, i - 4):i + 5]) for i in range(len(d))]); bad = [int(i + 2) for i in np.where(d > med * 1.8 + .25)[0]]; b2 = m[1:-1] - (m[:-2] + m[2:]) / 2
    print(p.split("/")[-1], len(a), "frames, mean change %.2f, most %.2f" % (d.mean(), d.max()), "| jumps at", bad[:12] or "none", "| brightness flicker max %.3f" % np.abs(b2).max())
