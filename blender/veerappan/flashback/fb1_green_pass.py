"""Half green on the leaves of a finished Flashback 1 clip (user, 23 Dec: "Approve all"). Needs the cutouts from leaf_matte.py.
  python -I fb1_green_pass.py <clip in.mp4> <matte prefix> <clip out.mp4> [frames]   the picture outside the leaves isn't changed; the old clip is kept"""
import os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit")); import acv_leafgreen as LG  # noqa: E402
cv2.setNumThreads(4); src, mp, dst = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 384; W, H = 1920, 1080
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe" if os.name == "nt" else "ffmpeg"; assert not os.path.exists(dst), "exists: " + dst
rd = subprocess.Popen([FF, "-v", "error", "-i", src, "-vf", "scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb48le", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen([FF, "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                       "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-threads", "6", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
prev = None
for f in range(1, n + 1):
    b = rd.stdout.read(W * H * 6); assert len(b) == W * H * 6, ("clip ends at", f); im = np.frombuffer(b, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535
    m = cv2.imread(f"{mp}{f:04d}.png"); assert m is not None, ("no cutout", f); m = cv2.GaussianBlur(m[..., ::-1].astype(np.float32) / 255, (0, 0), .7)      # takes the cutout's grain away, so the green can't flicker
    wr.stdin.write((np.clip(LG.green(im, m), 0, 1) * 65535 + .5).astype(np.uint16).tobytes())
    if f % 48 == 0: print("frame", f, flush=True)
wr.stdin.close(); print("encode", wr.wait(), "read rest", rd.kill()); print("DONE", dst, flush=True)
