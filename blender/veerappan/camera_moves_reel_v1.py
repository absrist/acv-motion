"""previews -> clips with a label (24 fps, real speed) -> 1 reel. Also the speed of each move in pixels per frame at 1080p."""
import subprocess, sys, os, glob, concurrent.futures as cf, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/cam/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; F = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit/look-v1/fonts/"
L = [("supreme", "3", "Supreme Court", "low on the lawn, then it rises"), ("stream", "4", "The stream", "skims the water, tilts up to his cloth"), ("photo", "24", "The photo", "straight above, sinks down beside it"), ("radio", "23", "The radio", "curves round to the dial"),
     ("farm", "15", "The farm by day", "rises to the view of the kidnap night"), ("lantern", "7", "The lantern", "slides until the tree lets the light go"), ("search", "8", "The search", "follows them between the trees"), ("roofs", "11", "Gopinatham", "straight down, tilts up to the temple"),
     ("tap", "12", "The tap", "pulls back and up to the street"), ("lamp", "25", "The oil lamp", "pulls back into the dark"), ("desk", "16", "The desk in Chennai", "comes round the magazines"), ("court", "20", "The court office", "stamp, receipt book, then the money"), ("stacks", "22", "The 2 stacks", "pulls back until both are seen")]
font = lambda b, n: ImageFont.truetype("C:/Users/ACV/AppData/Local/Microsoft/Windows/Fonts/Poppins-Bold.ttf", n)
def make(x):
    n, no, t, d = x; fr = sorted(glob.glob(S + f"p/{n}/f_*.png"))[::1]; fr = [f for f in fr if int(f[-8:-4]) % 2 == 1]
    if len(fr) < 190: return n, "only %d frames" % len(fr)
    im = Image.new("RGBA", (1280, 720)); g = ImageDraw.Draw(im); g.rounded_rectangle((28, 640, 28 + 24 + g.textlength(f"{no}  {t}", font(True, 24)) + 18 + g.textlength(d, font(False, 20)) + 16, 692), 5, (7, 28, 26, 200)); g.text((44, 650), f"{no}  {t}", font=font(True, 24), fill=(255, 212, 154)); g.text((44 + g.textlength(f"{no}  {t}", font(True, 24)) + 18, 653), d, font=font(False, 20), fill=(229, 227, 220)); im.save(S + f"l_{n}.png")
    ls = S + f"l_{n}.txt"; open(ls, "w").write("".join(f"file '{f}'\nduration 0.0833333\n" for f in fr))
    r = subprocess.run([FF, "-y", "-v", "error", "-threads", "3", "-r", "12", "-f", "concat", "-safe", "0", "-i", ls, "-i", S + f"l_{n}.png", "-filter_complex", "[0:v]setpts=N/12/TB,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1280:720:flags=lanczos[a];[a][1:v]overlay=0:0,format=yuv420p", "-r", "24", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-movflags", "+faststart", S + f"r_{n}.mp4"], capture_output=True, text=True)
    I = [cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY) for f in fr]; v = []
    for i in range(4, len(I) - 1, 12): fl = cv2.calcOpticalFlowFarneback(I[i], I[i + 1], None, .5, 4, 25, 3, 7, 1.5, 0); m = np.linalg.norm(fl, axis=2); v.append((np.percentile(m, 50) * 1.5, np.percentile(m, 95) * 1.5))      # 2 frames at 640 wide -> per frame at 1920
    return n, r.stderr[:200] or "ok", "px/frame at 1080p, middle of the picture max %.1f, fastest edge %.1f" % (max(a for a, _ in v), max(b for _, b in v))
if __name__ == "__main__":
    w = [x for x in L if len(sys.argv) < 2 or x[0] in sys.argv[1:]]
    with cf.ThreadPoolExecutor(3) as e:
        for r in e.map(make, w): print(*r, flush=True)
