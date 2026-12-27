import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"chapter12/flash_police_mix_v1.py",[
('FPS, LEN, T0, T1 = 24, 43.0, 2.4, 4.0; N = int(LEN * FPS)',
 'FPS, LEN = 24, 43.0; T0, T1 = (float(x) for x in os.environ.get("TIMES", "2.4,4.0").split(",")); N = int(LEN * FPS)      # T0 = the headlights go out (on "fired"), T1 = the first red flash (on "And the police fired back"): from the recording, TIMES=2.1,3.6'),
('    def shot(cam, t, i, s=1.0):\n        f = int(round(t * FPS));','    def shot(cam, t, i, s=1.0):\n        f = int(round((t + T1 - 4.0) * FPS));'),
('burst("A", T1 + dt, i, n, gap)','burst("A", 4.0 + dt, i, n, gap)'),
('CLK = [text(960, 96, f"{10 + (50 + m) // 60}.{(50 + m) % 60:02d} PM", font(CB, 62), (255, 206, 138), 7, True) for m in range(21)]; TWO =',
 'CLK = [text(1764, 59, f"{10 + (50 + m) // 60}.{(50 + m) % 60:02d} PM", font(CB, 30), (255, 206, 138), 3, True) for m in range(21)]; TWO = [] if os.environ.get("LINES", "1") == "0" else'),
('m.filter(ImageFilter.GaussianBlur(7))','m.filter(ImageFilter.GaussianBlur(4))'),
('else: im = cv2.imread(q, -1)[..., ::-1].astype(np.float32) / 257 if os.path.exists(q) else np.zeros((1080, 1920, 3), np.float32); im = put(im, CLK[min(20, max(0, int((t - T1) / (16.0 - T1) * 21)))])',
 'else: im = cv2.resize(cv2.imread(q, -1)[..., ::-1].astype(np.float32) / 257, (1920, 1080), interpolation=cv2.INTER_CUBIC) if os.path.exists(q) else np.zeros((1080, 1920, 3), np.float32); im = put(im, CLK[min(20, max(0, int((t - T1) / 12.0 * 21)))])'),
])
