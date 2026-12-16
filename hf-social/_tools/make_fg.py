"""Foreground cut-out for "text behind objects" in reels.

From a clip and its MoGe depth frames (moge_matte.py: white = near), keep only what is nearer than a threshold,
as a VP9 video with alpha that HyperFrames lays over the text. The text then sits behind pillars, seats, ridges...

Run with the ComfyUI venv python (numpy, opencv):
  python -I make_fg.py <clip.mp4> <depth dir> <out.webm> --near 0.62 --soft 0.06 [--sky-mask <mask dir>] [--preview out.png --at 4]
  --near : depth value (0..1, 1 = nearest) above which a pixel counts as foreground
  --soft : width of the soft edge around the threshold
The matte is smoothed over 5 frames (median) so it does not flicker, upscaled to 1080x1920 and feathered.
"""
import glob, os, subprocess, sys
import numpy as np, cv2

FFMPEG = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
args = sys.argv[1:]
def opt(k, d):
    return args[args.index(k) + 1] if k in args else d
clip, ddir, out = args[0], args[1], args[2]
near = float(opt("--near", 0.62)); soft = float(opt("--soft", 0.06)); preview = opt("--preview", ""); at = float(opt("--at", 2.0))
W, H = 1080, 1920

depth = sorted(glob.glob(os.path.join(ddir, "depth_*.png")))
assert depth, "no depth frames in " + ddir
D = np.stack([cv2.imread(f, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0 for f in depth])   # n x h x w
# temporal median over 5 frames against per-frame normalisation jitter
pad = np.concatenate([D[:1], D[:1], D, D[-1:], D[-1:]])
D = np.median(np.stack([pad[i:i + len(D)] for i in range(5)]), axis=0)
M = np.clip((D - (near - soft / 2)) / max(soft, 1e-3), 0, 1)
M = M * M * (3 - 2 * M)

# read the clip frames (1088x1920 -> crop to 1080)
cmd = [FFMPEG, "-v", "error", "-i", clip, "-vf", f"crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
raw = subprocess.run(cmd, capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
n = min(len(F), len(M))
print("frames", len(F), "mattes", len(M), "->", n)

def matte_full(i):
    m = cv2.resize(M[i], (1088, 1920), interpolation=cv2.INTER_CUBIC)[:, 4:4 + W]
    m = cv2.GaussianBlur(m, (0, 0), 2.2)
    return np.clip(m, 0, 1)

if preview:
    i = min(n - 1, int(at * 24))
    m = matte_full(i)[..., None]
    rgb = F[i].astype(np.float32)
    show = rgb * (0.25 + 0.75 * m) + np.array([200, 60, 50], np.float32) * (1 - m) * 0.35
    cv2.imwrite(preview, cv2.cvtColor(np.clip(show, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    print("preview", preview, "foreground share", float(m.mean()))
    sys.exit(0)

enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1", "-auto-alt-ref", "0", out],
                       stdin=subprocess.PIPE)
for i in range(n):
    a = (matte_full(i) * 255).astype(np.uint8)[..., None]
    enc.stdin.write(np.concatenate([F[i], a], axis=2).tobytes())
enc.stdin.close(); enc.wait()
print("wrote", out)
