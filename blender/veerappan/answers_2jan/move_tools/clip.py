"""clip.py FOLDER STEP out.mp4 sheet.jpg : a preview clip at the right speed (every picture stands STEP frames) and a sheet of 12 moments"""
import sys, os, glob, subprocess, cv2, numpy as np
d, st, mp, jp = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; F = sorted(glob.glob(d + "/f_*.png")); FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; rd = lambda p: (lambda i: (i[:, :, :3] / 257).astype(np.uint8) if i.dtype == np.uint16 else i[:, :, :3])(cv2.imread(p, cv2.IMREAD_UNCHANGED))
L = d + "/list.txt"; open(L, "w").write("".join("file '%s'\nduration %.5f\n" % (os.path.basename(p), st / 24) for p in F) + "file '%s'\n" % os.path.basename(F[-1])); subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", L, "-r", "24", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", mp], check=True)
k = min(12, len(F)); ix = [round(i * (len(F) - 1) / max(1, k - 1)) for i in range(k)]; w = 640; im = []
for i in ix: a = rd(F[i]); a = cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA).copy(); cv2.putText(a, os.path.basename(F[i])[2:6].lstrip("0"), (8, 24), 0, .7, (120, 210, 255), 2); im.append(a)
while len(im) % 3: im.append(np.zeros_like(im[0]))
cv2.imwrite(jp, np.vstack([np.hstack(im[r:r + 3]) for r in range(0, len(im), 3)]), [1, 88]); print("sheet", jp, len(F))
