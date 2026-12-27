# join2.py <folder of f_XXXX.png> <out.mp4> <step> : small preview, the pictures in between are guessed (24 fps)
import sys, os, glob, subprocess, shutil
d, out, st = sys.argv[1], sys.argv[2], int(sys.argv[3]); fs = sorted(glob.glob(d + "/f_*.png")); n = [int(os.path.basename(f)[2:6]) for f in fs]; use = [f for f, k in zip(fs, n) if (k - 1) % st == 0]; t = d + "/_seq"; shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
for i, f in enumerate(use): shutil.copyfile(f, f"{t}/s_{i:04d}.png")
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; vf = f"minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if st > 1 else ""
subprocess.run([FF, "-v", "error", "-y", "-framerate", f"24/{st}", "-i", f"{t}/s_%04d.png", "-vf", vf + "format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-movflags", "+faststart", out], check=True); print(out, len(use), "pictures")
