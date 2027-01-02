"""ಯಾವೂರ್ ಗುರು ನಿಂದು? (Kannada Klub, Mon 4 Jan 2027, 6 PM): a fisheye roll call of Karnataka's towns.
Concrete words along the lens edge, a flat coloured wall with the KA code for every town, a colour wheel between rounds."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageFilter
from story_kit import Page
from stone import Stones
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = 184.77; BT = .652174
L = lambda s: [[(w.rsplit("@", 1)[0].strip(), float(w.rsplit("@", 1)[1])) for w in r.strip().split("|")] for r in s.split(" / ")]
TERRA, BLU, GRN, YEL, RED, OCH, DGR = "#7a2f14", "#1746d1", "#1f8a3b", "#e0a800", "#d4202a", "#d77f1e", "#0f6d4d"
WALL = {BLU: "#2f63ff", GRN: "#35b457", YEL: "#ffcb1f", RED: "#f23a3f", OCH: "#f6a33b", DGR: "#1c8f68", TERRA: "#cf6238"}
# picture: start, end, colour, camera (from, to, roll from, roll to, ox, oy), how it comes in
PH = [
 ("y01", 0, 6.15, TERRA, (1.28, 1.0, 14, 0, 50, 50), "cut"),
 ("y02", 9.2, 13.85, TERRA, (1.0, 1.1, -2, 2, 50, 55), "spin"), ("y03", 13.85, 19.1, RED, (1.12, 1.0, 2, -1, 50, 50), "cut"),
 ("y04", 19.1, 24.55, OCH, (1.0, 1.1, 2, -2, 50, 40), "spin"), ("y05", 24.55, 29.65, GRN, (1.0, 1.12, 0, 0, 50, 45), "cut"),
 ("y06", 31.05, 33.1, BLU, (1.0, 1.08, -2, 1, 50, 50), "spin"), ("y07", 33.1, 35.45, BLU, (1.0, 1.1, 0, 0, 50, 45), "cut"), ("y08", 35.45, 38.25, BLU, (1.0, 1.1, 2, -2, 50, 40), "cut"), ("y09", 38.25, 40.7, BLU, (1.0, 1.1, -1, 1, 50, 45), "cut"),
 ("y10", 41.5, 43.4, GRN, (1.0, 1.08, 2, -1, 50, 50), "spin"), ("y11", 43.4, 46.1, GRN, (1.0, 1.12, 0, 0, 50, 60), "cut"), ("y12", 46.1, 48.6, GRN, (1.0, 1.1, -2, 1, 50, 45), "cut"), ("y13", 48.6, 51.15, GRN, (1.0, 1.1, 1, -1, 50, 50), "cut"),
 ("y14", 52.1, 55.75, YEL, (1.0, 1.1, -2, 2, 50, 50), "spin"), ("y15", 55.75, 60.2, YEL, (1.14, 1.0, 0, 0, 50, 55), "cut"), ("y16", 60.2, 65.5, YEL, (1.0, 1.14, 4, -4, 50, 50), "cut"), ("y17", 65.5, 71.3, YEL, (1.1, 1.0, -4, 3, 50, 45), "cut"),
 ("y18", 71.3, 76.65, TERRA, (1.16, 1.0, 6, -4, 50, 50), "spin"), ("y19", 76.65, 81.72, OCH, (1.0, 1.1, 0, 0, 50, 45), "cut"),
 ("y20", 83.1, 85.15, RED, (1.0, 1.08, 2, -1, 50, 50), "spin"), ("y21", 85.15, 87.65, RED, (1.0, 1.1, 0, 0, 50, 55), "cut"), ("y22", 87.65, 90.2, RED, (1.0, 1.12, -1, 1, 50, 50), "cut"), ("y23", 90.2, 92.85, RED, (1.0, 1.08, 0, 0, 50, 50), "cut"),
 ("y24", 93.8, 95.95, OCH, (1.0, 1.08, -2, 1, 50, 50), "spin"), ("y25", 95.95, 98.5, OCH, (1.0, 1.1, 0, 0, 50, 45), "cut"), ("y26", 98.5, 101.0, OCH, (1.12, 1.0, 2, -2, 50, 50), "cut"), ("y27", 101.0, 103.35, OCH, (1.0, 1.1, 0, 0, 50, 55), "cut"),
 ("y28", 104.45, 107.5, DGR, (1.0, 1.1, 2, -2, 50, 50), "spin"), ("y29", 107.5, 112.45, DGR, (1.0, 1.12, -2, 2, 50, 40), "cut"), ("y30", 112.45, 117.9, DGR, (1.0, 1.12, 0, 0, 50, 50), "cut"), ("y31", 117.9, 122.6, DGR, (1.12, 1.0, 0, 0, 50, 60), "cut"),
 ("y32", 122.6, 125.24, YEL, (1.0, 1.1, -3, 3, 50, 45), "spin"), ("y33", 125.24, 127.85, RED, (1.0, 1.1, 3, -3, 50, 45), "spin"), ("y34", 127.85, 130.46, BLU, (1.0, 1.1, -3, 3, 50, 45), "spin"), ("y35", 130.46, 133.0, OCH, (1.0, 1.1, 3, -3, 50, 45), "spin"),
 ("y36", 133.0, 136.0, TERRA, (1.0, 1.14, 0, 0, 50, 40), "cut"),
 ("y37", 136.0, 140.55, RED, (1.0, 1.12, -4, 4, 50, 50), "spin"), ("y38", 140.55, 144.1, OCH, (1.16, 1.0, 3, 0, 50, 50), "cut"), ("y39", 144.1, 152.45, GRN, (1.0, 1.14, 0, 0, 50, 45), "cut"),
 ("y40", 155.15, 161.45, TERRA, (1.0, 1.12, 0, 0, 50, 40), "spin"), ("y41", 161.45, 168.9, BLU, (1.0, 1.16, 0, 0, 50, 40), "cut"), ("y42", 168.9, 176.4, TERRA, (1.08, 1.0, 3, -3, 50, 15), "cut"), ("y43", 176.4, 183.1, GRN, (1.0, 1.06, -2, 2, 50, 4), "spin"),
]
# walls with the code: start, end, colour, [(text, time)]
KA = [(29.65, 31.05, BLU, [("KA", 29.8), ("0", 30.2), ("1", 30.72)]), (40.7, 41.5, GRN, [("KA", 40.74), ("11", 41.03)]), (51.15, 52.1, YEL, [("KA", 51.2), ("19", 51.5)]), (81.72, 83.1, RED, [("KA", 81.8), ("6", 82.2), ("3", 82.62)]),
      (92.85, 93.8, OCH, [("KA", 92.9), ("3", 93.15), ("2", 93.42)]), (103.35, 104.45, DGR, [("KA", 103.45), ("14", 103.8)]), (183.1, D, BLU, [("KA", 183.25), ("51", 183.55)])]
WHEEL = [(6.15, 9.2), (152.45, 155.15)]
H1, H2 = "big", "line"
# words: (text, end, place t/b, kind)
WD = [
 ("ಎಲ್ಲಾ@1.7|ಬಂದ್ರಾ?@3.0", 6.1, "d", H2), ("ಸರಿ...@6.34 / ಒಬ್ಬೊಬ್ರೇ@7.36|ಹೇಳಿ!@8.0", 9.15, "c", H1),
 ("ಯಾವೂರ್@9.26|ಗುರು@10.28 / ನಿಂದು?@10.5", 11.8, "t", H1), ("ಯಾವೂರ್@11.88|ಗುರು@12.9 / ನಿಂದು?@13.1", 13.85, "t", H1),
 ("ಕೈ@13.94|ಎತ್ತಿ@14.96|ಕೂಗು@15.48", 15.7, "b", H2), ("ಒಂದ್@15.74|ಸಲ@16.1|ಹೆಸ್ರು@16.26|ನಿಮ್ಮೂರ್ದು!@16.78", 19.05, "b", H2),
 ("KA@19.35|ಎಷ್ಟು@20.12|ನಿಂದು?@21.0", 21.15, "b", H1), ("KA@21.2|ಎಷ್ಟು@21.48|ನಿಂದು?@22.22", 24.5, "b", H1),
 ("Number-u@24.9|ಬೇರೆ@26.18|ಬೇರೆ,@26.46", 26.8, "b", H2), ("ಊಟಕ್@26.84|ಕೂತ್ರೆ@27.2|ಎಲ್ಲಾ@27.52|ಒಂದು!@27.84", 29.6, "b", H2),
 ("ಬೆಂಗಳೂರು,@31.08|ಮನೆ@31.7|ಬಾಡಿಗೆ@32.06|ಕೇಳಿದ್ಯಾ?@32.5", 33.08, "b", H2), ("ಹತ್@33.14|ತಿಂಗ್ಳ್@33.35|advance-u@33.78|ಗುರು,@34.3 / kidney@34.62|ತಂದಿದ್ಯಾ?@34.94", 35.43, "b", H2),
 ("ಬೆಳಿಗ್ಗೆ@35.5|sweater-u,@35.92 / ಮಧ್ಯಾಹ್ನ@36.42|fan-u,@36.87|ಸಂಜೆ@37.25|ಛತ್ರಿ@37.58|ಹಿಡಿ@37.96", 38.23, "b", H2), ("ಯಾವೂರಿಂದ್@38.3|ಬಂದ್ರೂ@38.87|ಒಂದೇ@39.23|ಮಾತು,@39.49 / “ಸ್ವಲ್ಪ@39.91|adjust@40.22|ಮಾಡಿ”@40.45", 40.7, "b", H2),
 ("ಮಂಡ್ಯ@41.56|ಕಣ್ಲಾ,@41.8|ಕಬ್ಬಿನ್@42.12|ಗದ್ದೆ@42.6|ನಮ್ದು@43.05", 43.38, "b", H2), ("ಮುದ್ದೆ@43.44|ನುಂಗೋಕ್@43.76|ಬರಲ್ವಾ@44.16|ನಿಂಗೆ?@44.6 / Visa@45.0|ಇಲ್ಲ@45.35|ನಿಂದು@45.7", 46.08, "b", H2),
 ("ಬೈದ್ರೆ@46.13|ಬೇಜಾರ್@46.43|ಮಾಡ್ಕೋಬ್ಯಾಡ,@46.79 / ಬೈಯ್ಯೋದೇ@47.37|ಪ್ರೀತಿ@47.85|ಅಂದ್ರು@48.25", 48.6, "b", H2), ("ಉಣ್ದೆ@48.67|ಹೊಂಟ್ರೆ@48.97|ನೋಡು,@49.37 / tyre-u@49.65|ಗಾಳಿ@49.99|ಬಿಡ್ತಾರ್@50.27|ಬಂದು@50.75", 51.15, "b", H2),
 ("ಮಂಗಳೂರು@52.17|ಮಾರಾಯ್ರೆ,@52.79 / ಬಿಸಿಲಿಗ್@53.55|ಕರ್ಗ್ತೇವೆ@54.1|ನಾವು@54.71", 55.7, "b", H2), ("ಮೀನಿಲ್ದೆ@56.0|ಊಟ@56.84|ಅಂದ್ರೆ@57.2 / ಎಂಥದ್@58.06|ಮಾರಾಯ್ರೆ@58.78|ನೋವು@59.42", 60.15, "b", H2),
 ("Bus-u@60.5|driver-u@61.7|ನಮ್ಮಲ್ಲಿ@62.74 / race-ಗೆ@63.4|ಹೋಗ್ಬೇಕಿತ್ತು@64.02", 65.45, "b", H2), ("ಕಣ್@66.2|ಮುಚ್ಚಿ@67.1|ಕೂತೆ,@67.8 / ತೆಗ್ದಾಗ@68.26|stop-ಏ@68.9|ದಾಟಿತ್ತು@69.72", 71.25, "b", H2),
 ("ಯಾವೂರ್@72.0|ಗುರು@72.88 / ನಿಂದು?@73.12", 74.5, "t", H1), ("ಯಾವೂರ್@74.6|ಗುರು@75.5 / ನಿಂದು?@75.78", 76.65, "t", H1),
 ("ಕೈ@76.76|ಎತ್ತಿ@77.64|ಕೂಗು@78.08", 78.38, "b", H2), ("ಒಂದ್@78.42|ಸಲ@78.68|ಹೆಸ್ರು@78.88|ನಿಮ್ಮೂರ್ದು!@79.4", 81.7, "b", H2),
 ("ಹುಬ್ಬಳ್ಳಿ@83.18|ನೋಡ್ರಿ,@83.72|ಮಾತು@84.15|ಖಡಕ್@84.48|ಐತಿ@84.8", 85.13, "b", H2), ("ಗಿರ್ಮಿಟ್@85.22|ಮಿರ್ಚಿ@85.58|ಇಲ್ದ@85.88|ಸಂಜಿ,@86.1 / ಅದೇನ್@86.54|ಸಂಜಿ@86.86|ಐತಿ?@87.2", 87.63, "b", H2),
 ("“ಬರ್ರಿ,@87.72|ಕುಂದರ್ರಿ,@88.2 / ಚಾ@88.66|ಕುಡೀರಿ”,@88.88|ಬಿಡಂಗಿಲ್ಲ@89.34|ನಾವು@89.85", 90.2, "b", H2), ("ಒಂದ್@90.25|ಚಾ@90.48|ಅಂದ್ರ@90.72|ಐದ್@90.98|ಆಕ್ಕಾವು,@91.25 / ಬಂದ್@91.75|ಕೆಲಸ@92.0|ಮರ್ತ್ರಿ@92.3|ನೀವು@92.58", 92.85, "b", H2),
 ("ಕಲಬುರಗಿ,@93.86|ಇಲ್ಲಿ@94.5|ಬಿಸ್ಲು@94.9|ಅಂದ್ರ@95.25|ಬಿಸ್ಲು@95.55", 95.93, "b", H2), ("ನಿಮ್@96.02|summer-ದಾಗ@96.28|ನಮ್@96.82|ಮಂದಿ@97.05 / sweater-u@97.36|ಹುಡುಕ್ತಾರ್@97.85|ಮೊದ್ಲು@98.2", 98.5, "b", H2),
 ("ತೊಗರಿ@98.56|ಬ್ಯಾಳಿ@98.88|ನಮ್ದು,@99.18 / ನಿಮ್@99.6|ಸಾರಿನ್@99.85|ರುಚಿ@100.18|ಯಾರ್ದು?@100.45", 100.98, "b", H2), ("ಇಡೀ@101.04|ರಾಜ್ಯದ್@101.28|ಅಡ್ಗಿಮನ್ಯಾಗ@101.55 / ಹೆಸ್ರು@102.1|ಐತಿ@102.55|ನಮ್ದು@102.95", 103.35, "b", H2),
 ("ಮಲ್ನಾಡು@104.5|ಕಣ್ರೀ,@105.02 / ಮಳೆ@105.56|ನಮ್@106.1|ಮನೆ@106.4|ಮಗ@106.95", 107.45, "b", H2), ("ಛತ್ರಿ@107.8|ಒಣ್ಗೋದ್@108.9|ನೋಡಿಲ್ಲ@109.64|ನಾವು@110.32 / ಹುಟ್ಟಿದಾಗಿಂದ@110.88|ಮಗಾ@111.94", 112.42, "b", H2),
 ("“ಇಲ್ಲೇ@112.6|ಹತ್ರ”@113.5|ಅಂದ್ರೆ@114.24|ನಂಬ್ಬೇಡ,@114.88 / ನಾಲ್ಕ್@115.3|ಗುಡ್ಡ@115.74|ದಾಟ್ಬೇಕು@116.12", 117.85, "b", H2), ("ತಲುಪಿದ್ಮೇಲೆ@118.5|ಕಡುಬು,@119.95|coffee,@120.6 / ಇನ್ನೇನ್@121.25|ಬೇಕು?@122.0", 122.55, "b", H2),
 ("ನಿಮ್ಮೂರ್@133.05|ಬಂದಿಲ್ವಾ?@133.5", 134.25, "b", H2), ("Comment-ಅಲ್ಲಿ@134.35|ಬೈರಿ!@135.3", 136.0, "b", H1),
 ("ಯಾವೂರ್@136.1|ಗುರು@136.88 / ನಿಂದು?@137.12", 138.4, "t", H1), ("ಯಾವೂರ್@138.5|ಗುರು@139.4 / ನಿಂದು?@139.66", 140.53, "t", H1),
 ("ಕೈ@140.65|ಎತ್ತಿ@141.5|ಕೂಗು@141.98", 142.28, "b", H2), ("ಒಂದ್@142.32|ಸಲ@142.58|ಹೆಸ್ರು@142.8|ನಿಮ್ಮೂರ್ದು!@143.3", 144.08, "b", H2),
 ("Number-u@144.16|ಬೇರೆ@144.7|ಬೇರೆ,@145.02", 145.45, "b", H2), ("ಊಟಕ್@145.52|ಕೂತ್ರೆ@145.88|ಎಲ್ಲಾ@146.2|ಒಂದು!@146.52", 147.05, "b", H2), ("ಊಟಕ್@147.15|ಕೂತ್ರೆ@147.9|ಎಲ್ಲಾ@148.81|ಒಂದು!@149.07", 149.9, "b", H2), ("ಎಲ್ಲಾ@151.3|ಒಂದು!@151.65", 152.45, "b", H1),
 ("ನಿಂದ್ಯಾವೂರೋ?@155.5", 157.45, "b", H1), ("Electronic@157.6|City.@158.6", 159.3, "b", H2), ("ಅದು@159.45|ಊರಾ?@159.92", 161.45, "b", H1),
 ("ನಿಂದ್ಯಾವೂರೋ?@161.6", 164.2, "b", H1), ("Electronic@164.35|City.@165.1", 167.1, "b", H2), ("ಅದು@167.22|ಊರಾ?@167.72", 168.9, "b", H1),
 ("ಅದು@169.0|ಊರಾ?@170.32", 171.75, "b", H1), ("ಅದು@171.9|ಊರಾ?@172.9", 173.4, "b", H1), ("ಅದು@173.46|ಊರಾ?@174.2", 174.9, "b", H1), ("ಅದು@175.0|ಊರಾ?@175.94", 176.4, "b", H1),
 ("ನಿಂದ್ಯಾವೂರೋ?@176.65", 179.2, "b", H1), ("Electronic@179.38|City.@180.35", 180.85, "b", H2), ("ಅದು@180.95|ಊರಾ?@182.5", 183.1, "b", H1),
]
ROLL = list(zip("ಮೈಸೂರು! ಹಾಸನ! ತುಮಕೂರು! ಕೋಲಾರ! ಬೆಳಗಾವಿ! ಬಳ್ಳಾರಿ! ರಾಯಚೂರು! ಬೀದರ್! ಉಡುಪಿ! ಕೊಡಗು! ಕಾರವಾರ! ಹಾವೇರಿ! ದಾವಣಗೆರೆ! ಚಿತ್ರದುರ್ಗ! ವಿಜಯಪುರ! ಗದಗ!".split(), (122.65, 123.4, 124.0, 124.68, 125.26, 125.98, 126.56, 127.25, 127.87, 128.5, 129.2, 129.88, 130.48, 131.2, 131.86, 132.45)))
CSS = """.w3{position:absolute}.w3 img{display:block;width:100%;height:100%}.shot .kk{position:absolute;inset:0}.shot .cam{position:absolute;inset:-4%}.shot .cam img{width:100%;height:100%;object-fit:cover}"""


class Lens(Page):
    def __init__(self, name, W, H, dur, st, t0=0.0, **k): k["css"] = CSS + k.get("css", ""); super().__init__(name, W, H, dur, t0, bg="#000", **k); self.st = st; self.ln = 0; self.hits = []

    def lay(self, inner, a, b, box, z, css="", cls=""):
        v = self.vis(a, b)
        if not v: return None
        i = self.uid("l"); x, y, w, h = box; self.ln += 1
        self.html.append(f'<div class="clip layer {cls}" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.ln % 90}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;z-index:{z};overflow:visible;{css}">{inner}</div>'); return i

    def pic(self, img, a, b, cam, how, pos="50% 50%"):
        s0, s1, r0, r1, ox, oy = cam; i = self.lay(f'<div class="kk"><div class="cam" style="transform-origin:{ox}% {oy}%"><img src="assets/img/{img}.jpg" style="object-position:{pos}"></div></div>', a, b, (0, 0, self.W, self.H), 2, "overflow:hidden", "shot")
        if not i: return
        self.tw(f"#{i} .cam", dict(scale=s0 + .03, rotation=r0), dict(scale=s1 + .03, rotation=r1), a, b - a)
        if how == "spin" and a > self.t0 + .03: self.js.append(f'tl.fromTo("#{i} .kk",{{scale:2.3,rotation:{28 if len(img) % 2 else -28}}},{{scale:1,rotation:0,duration:.3,ease:"power3.out"}},{a - self.t0:.3f});')
        for s in self.hits:
            if a + (.34 if how == "spin" else -.01) <= s < b - .1: self.js.append(f'tl.fromTo("#{i} .kk",{{scale:1.07}},{{scale:1,duration:.3,ease:"power2.out",immediateRender:false}},{max(s - self.t0, 0):.3f});')

    def arc(self, rows, a, b, side, place="b", kind="line", R=2500, size=None, maxw=None, cy=None, z=40):
        """words on the lens edge. place: t = top (arch), b = bottom (bowl), c = middle (flat)"""
        W, H = self.W, self.H; big = kind == "big"; fs = size or (230 if big else 178); maxw = maxw or W * .8; src = 260 if big else 170; dep = 60 if big else 38
        M = [[self.st.word(t, side, src, dep) for t, _ in r] for r in rows]; gap = .2 * src; k = min([fs / src] + [maxw / (sum(m[1] for m in r) + gap * (len(r) - 1)) for r in M]); lh = src * k * 1.22
        top = (H * .075 if place == "t" else (H * .5 - lh * len(rows) / 2 if place == "c" else H * .925 - lh * len(rows))) if cy is None else cy - lh * len(rows) / 2
        for n, (r, m) in enumerate(zip(rows, M)):
            tw = (sum(x[1] for x in m) + gap * (len(r) - 1)) * k; x = W / 2 - tw / 2; by = top + n * lh
            for (t, at), (f, w, h) in zip(r, m):
                w, h = w * k, h * k; th = (x + w / 2 - W / 2) / R; dy = R * (1 - math.cos(th)); dy, rot = (dy, math.degrees(th)) if place == "t" else ((-dy, -math.degrees(th)) if place == "b" else (0, 0))
                i = self.lay(f'<div class="w3" style="inset:0;transform:rotate({rot:.2f}deg)"><div class="p" style="position:absolute;inset:0"><img src="assets/img/st/{f}" style="width:100%;height:100%;display:block"></div></div>', at - .05, b, (x, by + dy, w, h), z + n)
                if i: self.tw(f"#{i} .p", dict(scale=.2, y=70 if place != "t" else -70), dict(scale=1, y=0), at - .05, .2, "back.out(1.9)")
                x += w + gap * k

    def wall(self, a, b, side, parts):
        """a flat coloured wall with the town's code"""
        W, H = self.W, self.H; c = WALL[side]; self.lay(f'<div class="bg" style="position:absolute;inset:-30%;background:repeating-conic-gradient({c} 0 15deg,{side} 15deg 30deg);opacity:1"></div><div style="position:absolute;inset:0;background:{c};opacity:.55"></div>', a, b, (0, 0, W, H), 3, "overflow:hidden", "wl"); i = f"l{self.n}"
        self.tw(f"#{i} .bg", dict(rotation=0), dict(rotation=26), a, b - a)
        src = 420; M = [self.st.word(t, side, src, 90, fam="AN", weight=400) for t, _ in parts]; g = [0 if n else 70 for n in range(len(M))]; k = min(H * .62 / src * .8, W * .8 / (sum(m[1] for m in M) + 90)); x = W / 2 - (sum(m[1] for m in M) + 70) * k / 2
        for n, ((t, at), (f, w, h)) in enumerate(zip(parts, M)):
            w, h = w * k, h * k; j = self.lay(f'<div class="p" style="position:absolute;inset:0"><img src="assets/img/st/{f}" style="width:100%;height:100%;display:block"></div>', at - .05, b, (x, H / 2 - h / 2 + 20, w, h), 30 + n)
            if j: self.tw(f"#{j} .p", dict(scale=2.4, rotation=-8 if n % 2 else 8), dict(scale=1, rotation=0), at - .05, .16, "power3.in" if at - .05 > a + .01 else "power3.out")
            x += w + (70 * k if n == 0 else 0)

    def wheel(self, a, b):
        W, H = self.W, self.H; C = [WALL[c] for c in (BLU, GRN, YEL, RED, OCH, DGR)]; g = ",".join(f"{c} {n * 60}deg {n * 60 + 60}deg" for n, c in enumerate(C)); s = math.hypot(W, H) * 1.1; names = ["KA 01", "KA 11", "KA 19", "KA 63", "KA 32", "KA 14"]
        lab = "".join(f'<div style="position:absolute;left:50%;top:50%;width:0;height:0;transform:rotate({n * 60 + 30}deg)"><div style="position:absolute;left:-200px;width:400px;top:{-min(W, H) * .5 if W > H else -W * .62:.0f}px;text-align:center;font:400 120px/1 Anton;color:#fff;text-shadow:0 8px 0 #00000055">{t}</div></div>' for n, t in enumerate(names))
        i = self.lay(f'<div class="bg" style="position:absolute;left:{W / 2 - s / 2:.0f}px;top:{H / 2 - s / 2:.0f}px;width:{s:.0f}px;height:{s:.0f}px;border-radius:50%;background:conic-gradient({g})">{lab}</div>', a, b, (0, 0, W, H), 3, "overflow:hidden")
        if i: self.tw(f"#{i} .bg", dict(rotation=0), dict(rotation=330), a, b - a, "power2.out")


def edge(path, W, H):
    """the lens: round black corners, a thin coloured rim, a little glass shine"""
    if os.path.exists(path): return
    y, x = np.mgrid[0:H, 0:W].astype(float); nx, ny = abs(x - W / 2) / (W / 2), abs(y - H / 2) / (H / 2); p = 4.6; d = (nx ** p + ny ** p) ** (1 / p)
    a = np.clip((d - 1.06) / .03, 0, 1); sh = np.clip((d - .8) / .3, 0, 1) ** 2 * .45; A = np.maximum(a, sh); im = np.zeros((H, W, 4)); im[..., 3] = A * 255
    for c, o, w in (((90, 140, 255), 1.047, .006), ((255, 120, 60), 1.036, .005)):
        r = np.exp(-((d - o) / w) ** 2) * .55; im[..., :3] = np.maximum(im[..., :3], np.array(c) * r[..., None]); im[..., 3] = np.maximum(im[..., 3], r * 190)
    Image.fromarray(im.astype(np.uint8), "RGBA").save(path)


def phrases(r):
    """rap: one short phrase at a time, big"""
    n = lambda q: sum(len(t) for t, _ in q)
    if len(r) < 3 or n(r) < 17: return [r]
    k = min(range(1, len(r)), key=lambda i: abs(n(r[:i]) - n(r[i:])) + (3 if min(i, len(r) - i) == 1 and len(r[i - 1][0]) < 5 else 0)); return [r[:k], r[k:]]


def shade(p, W, H):
    """a soft dark floor under the words"""
    p.lay(f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,#0000 58%,#0009 100%)"></div>', 0, D, (0, 0, W, H), 2)


def full(st):
    W, H = 1920, 1080; p = Lens("yaav", W, H, D, st, title="Yaavoor Guru Nindu? | ಯಾವೂರ್ ಗುರು ನಿಂದು?"); F = os.path.join(K, "yaav", "assets", "img"); miss = []; edge(os.path.join(F, "lens.png"), W, H)
    p.hits = [round(.22 + BT * 2 * n, 3) for n in range(142)]
    for k, a, b, c, cam, how in PH:
        if not os.path.exists(os.path.join(F, k + ".jpg")): miss.append(k); k = "y01"
        p.pic(k, a, b + .02, cam, how)
    shade(p, W, H)
    for a, b, c, t in KA: p.wall(a, b + .02, c, t)
    for a, b in WHEEL: p.wheel(a, b + .02)
    for s, e, pl, kd in WD:
        r = L(s); a = r[0][0][1]; c = [x[3] for x in PH if x[1] <= a + .2][-1]
        if pl == "t": r, pl = [sum(r, [])], "b"   # one line low down: the faces stay free
        if pl == "d": p.arc(r, a, e, c, "b", kd, size=142, cy=992); continue   # small and deep: a ring of faces above
        if kd == "line": r = [q for z in r for q in phrases(z)]; [p.arc([q], q[0][1], r[n + 1][0][1] - .05 if n + 1 < len(r) else e, c, pl, kd) for n, q in enumerate(r)]
        else: p.arc(r, a, e, c, pl, kd)
    for n, (t, a) in enumerate(ROLL): p.arc([[(t, a)]], a, ROLL[n + 1][1] - .05 if n < 15 else 133.0, [YEL, RED, BLU, OCH][n // 4], "b", "big", size=250, maxw=1300)
    p.lay('<img src="assets/img/lens.png" style="width:100%;height:100%">', 0, D, (0, 0, W, H), 90)
    return p, miss


CUT = (19.13, 29.565)   # the Short leaves out 4 bars: hook, then Bengaluru and Mandya
RM = lambda t: t if t < CUT[0] + .05 else (t - (CUT[1] - CUT[0]) if t >= CUT[1] - .01 else None)


def short(st):
    """a round fisheye window on the town's coloured wall, concrete words above and below"""
    W, H, T0, T1 = 1080, 1920, 9.2, 51.2 - (CUT[1] - CUT[0]); p = Lens("yaav_s", W, H, round(T1 - T0, 2), st, t0=T0, title="Yaavoor Guru Nindu Short"); F = os.path.join(K, "yaav", "assets", "img")
    R = 1030; X0, Y0 = (W - R) / 2, 400; p.hits = [round(.22 + BT * 2 * n, 3) for n in range(40)]; seg = []
    for k, a, b, c, cam, how in PH:
        a2, b2 = RM(a), RM(b)
        if a2 is None or a2 < T0 - .1 or a2 > T1 - .1: continue
        if b2 is None and CUT[0] - a2 < .5: continue   # a picture that starts right at the jump would only flash
        b2 = b2 or CUT[0]; seg.append((a2, b2, c)); k = k if os.path.exists(os.path.join(F, k + ".jpg")) else "y01"
        w = p.lay(f'<div class="bg" style="position:absolute;inset:-60%;background:repeating-conic-gradient({WALL[c]} 0 15deg,{c} 15deg 30deg)"></div><div style="position:absolute;inset:0;background:{WALL[c]};opacity:.5"></div>', a2, b2 + .02, (0, 0, W, H), 1, "overflow:hidden"); p.tw(f"#{w} .bg", dict(rotation=0), dict(rotation=24), a2, b2 - a2)
        ps = POS.get(k, "50% 50%"); s0, s1, r0, r1, ox, oy = cam; i = p.lay(f'<div class="kk" style="position:absolute;inset:0;border-radius:50%;overflow:hidden;box-shadow:0 0 0 16px #0b0b0b,0 0 0 24px {c},0 30px 60px 20px #0008"><div class="cam" style="position:absolute;inset:-4%"><img src="assets/img/{k}.jpg" style="width:100%;height:100%;object-fit:cover;object-position:{ps}"></div><div style="position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 90px 30px #000b,inset 0 0 0 5px #6b8cff66"></div></div>', a2, b2 + .02, (X0, Y0, R, R), 3)
        p.tw(f"#{i} .cam", dict(scale=s0 + .03, rotation=r0 * 2), dict(scale=s1 + .03, rotation=r1 * 2), a2, b2 - a2)
        if a2 > T0 + .05: p.js.append(f'tl.fromTo("#{i} .kk",{{scale:{.5 if how == "spin" else .86},rotation:{-40 if how == "spin" else 0}}},{{scale:1,rotation:0,duration:.28,ease:"back.out(1.6)"}},{a2 - T0:.3f});')
        for s in p.hits:
            if a2 + .33 <= s < b2 - .1: p.js.append(f'tl.fromTo("#{i} .kk",{{scale:1.045}},{{scale:1,duration:.3,ease:"power2.out",immediateRender:false}},{s - T0:.3f});')
    for a, b, c, t in KA:
        a2, b2 = RM(a), RM(b)
        if a2 and CUT[0] <= a2 < CUT[0] + .2: a2 = CUT[0] - .03   # the wall starts on the jump: no black frames
        if a2 and b2 and a2 < T1 - .1 and b2 - a2 < 3: p.wall(a2, b2 + .02, c, [(x, RM(y)) for x, y in t])
    for s, e, pl, kd in WD:
        r = L(s); a = RM(r[0][0][1])
        if a is None or a < T0 or a > T1 - .2: continue
        r = [[(t, RM(x)) for t, x in z] for z in r]; e = RM(e) or CUT[0]; c = [x[2] for x in seg if x[0] <= a + .2][-1]
        if kd == "line":
            r = [q for z in r for q in phrases(z)]
            for n, q in enumerate(r): p.arc([q], q[0][1], r[n + 1][0][1] - .05 if n + 1 < len(r) else e, c, "b", kd, R=1500, size=190, maxw=970, cy=1500)
        else: p.arc([r[0]], a, e, c, "t", kd, R=1500, size=270, maxw=960, cy=270); (p.arc([r[1]], r[1][0][1], e, c, "b", kd, R=1500, size=300, maxw=900, cy=1500) if len(r) > 1 else None)
    return p


POS = {}


def run_short():
    st = Stones(os.path.join(K, "yaav", "assets", "img", "st"))
    for _ in range(3):
        p = short(st)
        if not st.q: break
        print("words made:", st.draw())
    p.write(os.path.join(K, "yaav_s"))


def run():
    st = Stones(os.path.join(K, "yaav", "assets", "img", "st"))
    for _ in range(3):
        p, miss = full(st)
        if not st.q: break
        print("words made:", st.draw())
    p.write(os.path.join(K, "yaav")); print("missing pictures:", miss)


if __name__ == "__main__": run(); run_short()
