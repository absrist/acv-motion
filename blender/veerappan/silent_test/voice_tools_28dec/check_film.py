import sys, os, subprocess, re, numpy as np; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); os.chdir(sys.path[0]); F = sys.argv[1]; sys.argv = ["x", "none"]
import silent_test_v8 as V8, cv2; from concurrent.futures import ThreadPoolExecutor; B = V8.B; FF = B.FF
def cnt(f): return int(re.findall(r"frame=\s*(\d+)", subprocess.run([FF, "-hide_banner", "-i", f, "-map", "0:v", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
with ThreadPoolExecutor(4) as ex: n = list(ex.map(cnt, [f"{B.PARTS}/{k}.mp4" for k in B.ORDER] + [F]))
print("pictures in the film", n[-1], "= sum of the parts", sum(n[:-1])); c = 0; w = 0
for k, q in zip(B.ORDER, n): w = max(w, abs(c / 24 - B.start(k))); c += q
print("chapter starts, picture against voice, at most %.3f s apart" % w)
sr = 16000; x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", F, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); h = sr // 100; e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6); print("sound %.1f s" % (len(x) / sr)); late = []; quiet = []
for k in B.ORDER:
    for a, b, t, s in V8.timed8(k):
        if t:
            z = int((B.start(k) + a) * 100); loud = np.nonzero(e[max(0, z - 20):z + 80] > -38)[0]; late.append((loud[0] - min(20, z)) / 100 if len(loud) else 9)
            j = int((B.start(k) + b) * 100); quiet.append(float(np.median(e[j - 25:j - 5])))
L = np.array(late); print("line begins against its place: middle %.2f s, 5%% %.2f, 95%% %.2f, over 0.3 s:" % (np.median(L), *np.percentile(L, (5, 95))), int((np.abs(L) > .3).sum()), "| never:", int((L > 8).sum())); print("stops between the lines: %.0f dB in the middle" % np.median(quiet))
