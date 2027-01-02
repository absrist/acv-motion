"""CH03_S12 one chair: a corner of the window ledge (17 x 26 px) came in at the top left from picture 307 on. Wall from right beside it is laid over it, softly (Mac, 2 Jan 2027).  ledge_out_v1.py <in.mov> <out.mov> <out.mp4>"""
import sys, subprocess as sp, numpy as np
i, m, p = sys.argv[1:]; W, H = 1920, 1080; T = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]; raw = ["-f", "rawvideo", "-pix_fmt", "gbrp16le", "-s", f"{W}x{H}", "-framerate", "24"]
r = sp.Popen(["ffmpeg", "-v", "error", "-i", i, "-vf", "scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=gbrp16le", "-f", "rawvideo", "-"], stdout=sp.PIPE)
a = sp.Popen(["ffmpeg", "-v", "error", "-y", *raw, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p10le", "-c:v", "prores_ks", "-profile:v", "4444", "-qscale:v", "4", "-vendor", "apl0", *T, m], stdin=sp.PIPE)
b = sp.Popen(["ffmpeg", "-v", "error", "-y", *raw, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "14", "-tune", "grain", "-preset", "slow", "-movflags", "+faststart", p], stdin=sp.PIPE)
w, h = 60, 150; f = lambda v, lo, hi: np.clip((hi - v) / (hi - lo), 0, 1); A = np.outer(f(np.arange(h), 90, 148), f(np.arange(w), 26, 58)); A = A * A * (3 - 2 * A); n = 0
while True:
    d = r.stdout.read(W * H * 6)
    if len(d) < W * H * 6: break
    v = np.frombuffer(d, "<u2").reshape(3, H, W).copy(); k = np.clip((n - 292) / 10, 0, 1)
    if k > 0: q = v[:, :h, :w].astype(float); s = v[:, :h, w:2 * w][:, :, ::-1].astype(float); v[:, :h, :w] = np.clip(q + (s - q) * A * k, 0, 65535).round().astype("<u2")
    t = v.tobytes(); a.stdin.write(t); b.stdin.write(t); n += 1
a.stdin.close(); b.stdin.close(); print("pictures", n, "exit", a.wait(), b.wait())
