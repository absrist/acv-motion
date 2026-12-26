"""How fast is the camera? Pixels per frame at 1080p, for mp4 clips or folders of frames (27 Dec 2026, PC). Needs OpenCV and numpy.
   python camera_speed.py clip.mp4 | folder:<film frames between 2 pictures> ...
main = the middle of the picture, fast part = what is near the lens or at the edges; then the fastest second and the frame where it starts.
Yardstick = the 13 moves the user loved on 26 Dec: main 0.4 to 3.4 on average, fastest second at most 7.4, fast part at most 17. Over about 11 in the main part a pan starts to stutter at 24 fps.
Too fast? Same path, same length, only spread the speed: chapter6/kit6.py, evened(keys) as the warp, or fly(..., even=1). A lamp that goes on or off also gives a high number: look at the frame first."""
import cv2, glob, os, sys, numpy as np, concurrent.futures as cf
cv2.setNumThreads(1)
def frames(p):
    q, _, st = p.rpartition(":")
    if q and st.isdigit() and os.path.isdir(q):
        for f in sorted(glob.glob(q + "/*.png")): yield cv2.imread(f, 0), int(st)
        return
    c = cv2.VideoCapture(p); i = 0
    while c.grab():
        if i % 2 == 0: yield cv2.cvtColor(c.retrieve()[1], cv2.COLOR_BGR2GRAY), 2
        i += 1
def one(p):
    a, M, P, L, st, n = None, [], [], [], 2, 0
    for g, st in frames(p):
        g = cv2.resize(g, (320, 180), interpolation=cv2.INTER_AREA); L.append(g.mean()); g = cv2.createCLAHE(3, (4, 4)).apply(g); n += 1
        if a is not None:
            F = cv2.calcOpticalFlowFarneback(a, g, None, .5, 4, 21, 3, 5, 1.1, 0); m = np.hypot(F[..., 0], F[..., 1]) * 6 / st; w = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > 40; q = m[w] if w.sum() > 400 else m.ravel(); M.append(np.median(q)); P.append(np.percentile(q, 90))
        a = g
    if len(M) < 24 // st: return f"{os.path.basename(p)[:50]:50} too short"
    k = 24 // st; ma = lambda x: np.convolve(np.array(x), np.ones(k) / k, "valid"); x, y = ma(M), ma(P); bad = "   <-- too fast" if x.max() > 9 or y.max() > 22 else ""
    return f"{os.path.basename(p)[:50]:50} {n * st:4} fr  main {np.mean(M):5.2f}  fast part {np.mean(P):5.2f}   fastest second: main {x.max():5.2f}  fast part {y.max():5.2f}  from frame {int(x.argmax()) * st:4}   light {np.mean(L):3.0f}{bad}"
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(one, sys.argv[1:]): print(r, flush=True)
