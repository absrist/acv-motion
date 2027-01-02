"""The walk before and after, 1 clip for the page: first as in version 8 (1.22 times too fast, men smeared), then the new pictures at normal speed.  PY -I clip.py"""
import subprocess, numpy as np, cv2, glob
from PIL import Image, ImageDraw, ImageFont
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; W, H = 1280, 720; fo = ImageFont.truetype("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit/look-v1/fonts/SpecialElite-Regular.ttf", 30)
def lab(t):
    b = ImageDraw.Draw(Image.new("L", (10, 10))).textbbox((0, 0), t, font=fo); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); d.rounded_rectangle((36, 32, 36 + b[2] + 36, 32 + 54), 3, fill=(17, 25, 23, 230), outline=(242, 240, 233, 110)); d.text((54, 43), t, font=fo, fill=(242, 240, 233, 255)); a = np.array(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255
w = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-movflags", "+faststart", S + "walk5/walk.mp4"], stdin=subprocess.PIPE); n = 0
def put(im, L):
    global n; c, q = L; w.stdin.write(np.clip(im.astype(np.float32) * (1 - q) + c * q + .5, 0, 255).astype(np.uint8).tobytes()); n += 1
r = subprocess.Popen([FF, "-v", "error", "-ss", "2349.45", "-i", S + "v10/film_silent.mp4", "-frames:v", "216", "-vf", f"crop=1040:584:120:0,scale={W}:{H}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); A, B = lab("Before"), lab("New")
while True:
    b = r.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    put(np.frombuffer(b, np.uint8).reshape(H, W, 3), A)
for _ in range(10): put(np.zeros((H, W, 3), np.uint8), (np.zeros((H, W, 3), np.float32), np.zeros((H, W, 1), np.float32)))
for f in sorted(glob.glob(S + "walk5/pv_post/f_*.png")): put(cv2.resize(cv2.imread(f), (W, H), interpolation=cv2.INTER_AREA), B)
w.stdin.close(); w.wait(); print(n, "pictures", round(n / 24, 1), "s")
