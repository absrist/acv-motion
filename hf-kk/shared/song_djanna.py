"""ಡಿಜೆ ಅಣ್ಣ | DJ Anna : a 2009 wedding tape. The titles slowly forget the couple; Ajji takes over."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page, star, heart
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = .4511; O = .4825
VW = 1440
CSS = """.scan{position:absolute;inset:0;background:repeating-linear-gradient(#0000 0 2px,#0002 2px 4px)}
.cam img{filter:saturate(1.12) contrast(.97) brightness(1.03)}
.ky{position:absolute;left:0;right:0;bottom:18px;text-align:center;font-family:AK;font-weight:800;font-size:76px;line-height:1.14;white-space:nowrap;color:#fff}
.ky .w{display:inline-block;-webkit-text-stroke:14px #1622a8;paint-order:stroke fill}
.gt{position:absolute;left:0;right:0;top:22px;text-align:center;font-family:AK;font-weight:800;font-size:104px;line-height:1.12;white-space:nowrap}
.g{display:inline-block;background:linear-gradient(#fff6b0 18%,#ffc21a 48%,#b35a00 56%,#ffe27a 82%);-webkit-background-clip:text;background-clip:text;color:#0000;filter:drop-shadow(0 2px 0 #7a1b00) drop-shadow(0 4px 0 #7a1b00) drop-shadow(0 7px 0 #4d0f00) drop-shadow(0 12px 8px #000a)}
.gs{font-size:.52em;display:block;line-height:1.2}
.ds{position:absolute;left:46px;top:auto;bottom:124px;font:700 36px/1.25 Consolas,monospace;color:#ffb347;text-shadow:0 0 6px #f60,2px 2px 0 #000,-2px -2px 0 #000,2px -2px 0 #000,-2px 2px 0 #000;white-space:pre}
.vcr{position:absolute;font:700 60px/1.1 Consolas,monospace;color:#fff;text-shadow:3px 3px 0 #000,0 0 14px #fff8;white-space:pre}
.sat{position:absolute;inset:0;background:repeating-linear-gradient(104deg,#b3135f 0,#e0408f 46px,#ff8fc0 78px,#d62a7c 118px,#8f0d4c 176px)}
.nm{position:absolute;left:0;right:0;text-align:center;font-family:AK;font-weight:700;color:#fff;font-size:42px;line-height:1.2;text-shadow:0 3px 0 #0008}.nm small{display:block;font-size:31px;font-weight:500}
.bd{position:absolute;left:0;top:0;bottom:0;width:10px;border-left:10px ridge #ffd34d}
.dvd{position:absolute;inset:0}"""
HP = "M228 415C60 290 12 200 22 122 34 30 160 0 228 98 296 0 422 30 434 122 444 200 396 290 228 415Z"

# karaoke lines: start, end, [(word, time)...]
KY = [
 (3.6, 6.95, [("ಏ ಡಿಜೆ ಅಣ್ಣಾ...", 3.77), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 5.1)]),
 (31.95, 35.5, [("ಮದವಿ", 32.09), ("ಮನ್ಯಾಗ", 33.2), ("ಹಚ್ಯಾರ", 33.84), ("ಲೈಟು", 34.6)]),
 (35.6, 39.3, [("ಕೆಂಪು ಸೀರಿ", 35.76), ("ಉಟ್ಟೀನಿ,", 37.12), ("ಸೆರಗ", 38.05), ("ಟೈಟು", 38.6)]),
 (39.35, 43.05, [("ಹೋಳಿಗಿ", 39.48), ("ಮೂರ ತಿಂದು", 40.45), ("ಬಂದೀನಿ", 41.43), ("ನಾನು", 42.58)]),
 (43.05, 46.7, [("ಕರಗಸಬೇಕು", 43.16), ("ಈಗ,", 44.49), ("ಹಚ್ಚ ಹಾಡನ್ನು", 45.07)]),
 (46.72, 50.2, [("ಇಷ್ಟ ಸೌಂಡಿಗೆ", 46.81), ("ಯಾರ ಕುಣೀತಾರ?", 48.3)]),
 (50.4, 55.65, [("ನಮ್ಮಜ್ಜಿ", 50.6), ("ನೋಡ,", 53.0), ("ಇನ್ನೂ", 53.6), ("ಮಕ್ಕೊಂಡಾಳ!", 54.4)]),
 (55.68, 59.3, [("ಡಿಜೆ ಅಣ್ಣಾ,", 55.8), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 57.27)]), (59.35, 62.8, [("ಹಲಗಿ ಮ್ಯಾಲ", 59.46), ("ಬೇಸ್ ಏರ್ಸೋ!", 60.9)]),
 (62.82, 66.35, [("ಗ್ವಾಡಿ ನಡಗ್ಲಿ,", 62.9), ("ಗಾಜ್ ಒಡೀಲಿ", 64.59)]), (66.4, 69.85, [("ಡಿಜೆ ಅಣ್ಣಾ,", 66.5), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 67.9)]),
 (99.75, 102.85, [("ಲ್ಯಾಪ್‌ಟಾಪ್ ಮುಂದ ಕುಂತ", 99.86), ("ಚಶ್ಮಾದ ಹುಡುಗ", 101.08)]), (102.88, 106.5, [("ಹಾಡ ಮರತಾನ", 102.96), ("ನನ್ನ ನೋಡೋದ್ರಾಗ", 104.26)]),
 (106.55, 109.6, [("ಮೂರ ಸಲ", 106.64), ("ಒಂದ ಹಾಡ", 107.6), ("ಹಚ್ಚೀದಿ", 108.5)]), (109.62, 113.0, [("ಯಾಕೋ ಅಣ್ಣಾ,", 109.68), ("ಎಲ್ಲಿ ನೋಡಾಕತ್ತೀದಿ?", 111.12)]),
 (113.03, 116.9, [("ಇಷ್ಟ ಸೌಂಡಿಗೆ", 113.12), ("ಯಾರ ಕುಣೀತಾರ?", 114.62)]), (117.1, 122.45, [("ನಮ್ಮಜ್ಜಿ", 117.28), ("ನೋಡ,", 119.86), ("ಈಗ", 120.4), ("ಎದ್ದ ಕುಂತಾಳ!", 121.14)]),
 (122.5, 125.85, [("ಡಿಜೆ ಅಣ್ಣಾ,", 122.58), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 123.86)]), (125.9, 129.35, [("ಹಲಗಿ ಮ್ಯಾಲ", 125.98), ("ಬೇಸ್ ಏರ್ಸೋ!", 127.48)]),
 (129.4, 133.25, [("ಗ್ವಾಡಿ ನಡಗ್ಲಿ,", 129.5), ("ಗಾಜ್ ಒಡೀಲಿ", 131.34)]), (133.3, 136.7, [("ಡಿಜೆ ಅಣ್ಣಾ,", 133.38), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 135.08)]),
 (136.8, 140.2, [("ನೀ ಕೇಳಿದ", 136.9), ("ಹಾಡೆಲ್ಲಾ", 138.0), ("ಹಚ್ಚತೀನಿ", 139.1)]), (140.22, 143.85, [("ಸೌಂಡೂ ಏರಸತೀನಿ,", 140.32), ("ಬೇಸೂ ಏರಸತೀನಿ", 142.12)]),
 (143.88, 147.6, [("ಒಂದ ಮಾತ ಕೇಳ", 143.96), ("ಹುಡುಗಿ...", 145.42)]), (147.9, 149.68, [("ಅಣ್ಣಾ", 148.04), ("ಅನಬ್ಯಾಡ!", 148.6)]),
 (149.7, 151.58, [("ಹಂಗಾದ್ರ", 149.8), ("ಏನ ಅನ್ನಲಿ?", 150.6)]), (151.6, 156.5, [("ಮಾವ ಅನ್ನ!", 151.7), ("ಮಾವ ಅನ್ನ!", 152.4)]), (157.7, 160.6, [("ಮಾವ ಅನ್ನ!", 157.84), ("ಮಾವ ಅನ್ನ!", 158.5)]),
 (166.35, 169.8, [("ಡಿಜೆ ಮಾವಾ,", 166.46), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 167.86)]), (169.82, 173.2, [("ಹಲಗಿ ಮ್ಯಾಲ", 169.9), ("ಬೇಸ್ ಏರ್ಸೋ!", 171.35)]),
 (173.22, 176.8, [("ಅಜ್ಜೀನೂ ಬಂದ್ಲು,", 173.3), ("ದಾರಿ ಬಿಡ್ರೋ!", 175.1)]), (176.82, 180.2, [("ಡಿಜೆ ಮಾವಾ,", 176.9), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 178.27)]),
 (180.22, 183.5, [("ಡಿಜೆ ಮಾವಾ,", 180.3), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 181.84)]), (183.52, 187.4, [("ಹಲಗಿ ಮ್ಯಾಲ", 183.6), ("ಬೇಸ್ ಏರ್ಸೋ!", 185.8)]),
 (187.42, 191.0, [("ಗ್ವಾಡಿ ನಡಗ್ಲಿ,", 187.5), ("ಗಾಜ್ ಒಡೀಲಿ", 189.38)]), (191.02, 194.8, [("ಡಿಜೆ ಮಾವಾ,", 191.1), ("ಸೌಂಡ್ ಏರ್ಸೋ!", 192.5)])]


def chant(a, b, words, step=8):
    """crowd calls on the beat grid: two words, one per half bar"""
    import math
    n = math.ceil((a - O) / (B * 4)); t = O + n * B * 4; k = 0
    while t + B * 4 <= b + .05:
        w = words[k % len(words)]
        KY.append((t, min(t + B * 4 - .03, b), [(w, t + .05), (w, t + B * 2 + .05)])); t += B * 4; k += 1


chant(7.2, 18.4, ["ಹೊಯ್!"]); chant(69.9, 97.2, ["ಹೊಯ್!", "ಏರ್ಸೋ!"]); chant(195.0, 211.6, ["ಹೊಯ್!", "ಮಾವಾ!", "ಹೊಯ್!", "ಏರ್ಸೋ!"])

STAR = ({"clipPath": star(s=0, rot=-90)}, {"clipPath": star(s=4.2, rot=-60)}, .55, "power2.in")
HEART = ({"clipPath": heart(0)}, {"clipPath": heart(4.4)}, .55, "power2.in")
CIRC = ({"clipPath": "circle(0% at 50% 50%)"}, {"clipPath": "circle(75% at 50% 50%)"}, .5, "power2.inOut")
WIPE = ({"clipPath": "polygon(0% 0%,0% 0%,-30% 100%,-30% 100%)"}, {"clipPath": "polygon(0% 0%,130% 0%,100% 100%,-30% 100%)"}, .45, "power1.inOut")
DOOR = ({"clipPath": "inset(0% 50% 0% 50%)"}, {"clipPath": "inset(0% 0% 0% 0%)"}, .45, "power2.inOut")
SPIN = ({"scale": .05, "rotation": -300, "opacity": 1}, {"scale": 1, "rotation": 0, "opacity": 1}, .6, "power3.out")
DROP = ({"y": -1080}, {"y": 0}, .5, "bounce.out")
FLIP = ({"rotationY": 90, "transformPerspective": 1600}, {"rotationY": 0, "transformPerspective": 1600}, .45, "power2.out")
DIAM = ({"clipPath": "polygon(50% 50%,50% 50%,50% 50%,50% 50%)"}, {"clipPath": "polygon(50% -60%,160% 50%,50% 160%,-60% 50%)"}, .5, "power2.in")

# image, start, end, move, transition, clock, gold title (text, small text, time), focus x for the Short (0-100)
S = [
 ("couple2", 0, 3.45, "in", None, "PM 09:12", ("Manjunath weds Akshata", "", .25), 40),
 ("shout", 3.45, 7.2, "beat", None, "PM 09:14", None, 45),
 ("halgi", 7.2, 18.45, "beat", STAR, "PM 09:20", None, 40),
 ("chairs", 18.45, 24.9, "in", DOOR, "PM 09:41", ("ಅಜ್ಜಿ", "Dances so far: 0", 19.4), 48),
 ("whistle", 24.9, 31.8, "beat", WIPE, "PM 09:55", ("Live Music", "", 25.6), 50),
 ("house", 31.8, 35.55, "in", HEART, "PM 10:02", None, 55),
 ("mirror", 35.55, 39.3, "out", None, "PM 10:03", None, 55),
 ("holige", 39.3, 43.05, "in", SPIN, "PM 10:10", ("Holige count: 3", "", 40.5), 40),
 ("uncle2", 43.05, 46.72, "beat", None, "PM 10:16", None, 45),
 ("stiff", 46.72, 50.45, "pan", FLIP, "PM 10:17", ("Dance Floor", "1 balloon", 47.6), 45),
 ("mouth", 50.45, 55.68, "in", HEART, "PM 10:18", ("Just Married", "(wrong person)", 51.2), 40),
 ("tumblers", 55.68, 59.35, "shake", None, "PM 10:19", None, 55),
 ("skin", 59.35, 62.82, "shake", None, "PM 10:19", None, 50),
 ("frame", 62.82, 66.42, "shake", None, "PM 10:20", None, 55),
 ("roof", 66.42, 69.95, "shake", None, "PM 10:20", None, 50),
 ("cook", 69.95, 75.4, "beat", STAR, "PM 10:31", ("Cook weds Ladle", "", 70.9), 35),
 ("police", 75.4, 80.8, "beat", DROP, "PM 10:38", ("On Duty", "(left leg only)", 76.3), 65),
 ("goat", 80.8, 86.2, "beat", DIAM, "PM 10:44", ("Chief Guest", "", 81.7, 800), 55),
 ("children", 86.2, 91.6, "beat", WIPE, "PM 10:52", ("Mattress Company", "no bed for guests tonight", 87.1, 730), 50),
 ("cameraman", 91.6, 97.0, "beat", SPIN, "PM 10:58", ("Your Cameraman", "(please cut this part)", 92.5, 780), 50),
 ("dj", 97.0, 102.86, "in", CIRC, "PM 11:03", ("DJ. Single.", "", 97.9), 50),
 ("glasses", 102.86, 106.55, "in", None, "PM 11:04", None, 30),
 ("REW", 106.55, 109.62, "", None, "", None, 50),
 ("hips", 109.62, 113.05, "in", None, "PM 11:06", None, 45),
 ("tap", 113.05, 117.1, "beat", DOOR, "PM 11:07", None, 45),
 ("eye", 117.1, 120.3, "zoom", None, "PM 11:07", None, 60),
 ("upright", 120.3, 122.5, "punch", None, "PM 11:08", None, 50),
 ("stick", 122.5, 125.9, "in", STAR, "PM 11:09", ("Groom. Stick holder.", "", 123.3, 800), 50),
 ("gate", 125.9, 129.4, "beat", None, "PM 11:10", None, 50),
 ("feet", 129.4, 133.3, "beat", None, "PM 11:10", ("Knee pain: cancelled", "", 130.2), 40),
 ("circle", 133.3, 136.8, "in", CIRC, "PM 11:11", None, 50),
 ("dark", 136.8, 143.9, "in", None, "", None, 45),
 ("laugh", 149.72, 151.62, "in", None, "", None, 45),
 ("glow", 143.9, 149.72, "in", None, "", None, 45),
 ("crowd", 151.62, 157.0, "shake", None, "", None, 50),
 ("torches", 157.0, 161.0, "high", None, "", None, 50),
 ("leap", 161.0, 166.4, "beat", None, "PM 11:38", ("Power is back", "so is Ajji", 161.9, 770), 50),
 ("lesson", 166.4, 173.22, "beat", STAR, "PM 11:40", ("Ajji Dance Class", "fees: 1 holige", 167.2), 45),
 ("ajji", 173.22, 176.85, "beat", HEART, "PM 11:42", ("ಅಜ್ಜಿ weds Dance Floor", "", 173.9), 50),
 ("table", 176.85, 180.25, "beat", DROP, "PM 11:45", ("DJ ಮಾವಾ", "(not anna)", 177.5, 770), 50),
 ("garland", 180.25, 183.55, "beat", HEART, "PM 11:48", ("Just Married", "(correct person)", 180.9, 780), 50),
 ("ride", 183.55, 187.45, "beat", DIAM, "PM 11:52", None, 50),
 ("portrait", 187.45, 191.05, "shake", None, "PM 11:55", ("Married 1964", "still dancing", 188.2), 50),
 ("feed", 191.05, 195.0, "in", WIPE, "PM 11:58", None, 50),
 ("conga", 195.0, 203.6, "beat", SPIN, "AM 12:00", ("Express Train", "stops only for food", 196.0), 50),
 ("group", 203.6, 211.7, "beat", STAR, "AM 12:07", ("Family Photo", "couple: far left", 204.5, 780), 50)]


def keys(mv, a, b):
    if mv == "in": return [(a, 1.0, 0, 0), (b, 1.09, 0, 0)]
    if mv == "out": return [(a, 1.1, 0, 0), (b, 1.0, 0, 0)]
    if mv == "high": return [(a, 1.62, 0, 334), (b, 1.5, 0, 270)]
    if mv == "pan": return [(a, 1.14, 90, 0), (b, 1.14, -90, 0)]
    if mv == "zoom": return [(a, 1.0, 0, 0), (a + 1.4, 1.03, 0, 0), (a + 1.75, 2.7, -560, 120, "power4.in"), (b, 2.8, -590, 130)]
    if mv == "punch": return [(a, 1.35, 0, 90), (a + .3, 1.0, 0, 0, "back.out(2)"), (b, 1.04, 0, 0)]
    import math
    n = math.ceil((a - O) / B); t = O + n * B; out = [(a, 1.03, 0, 0)]; k = 0
    st = 1 if mv == "shake" else 2
    while t < b - .12:
        dx, dy = (0, 0) if mv == "beat" else ((-1) ** k * 14, (-1) ** (k // 2) * 10)
        z = 1.10 if mv == "beat" and k % 2 else 1.07
        e = min(t + B * st, b)
        if t > out[-1][0] + .01: out.append((t, 1.03, 0, 0))
        out.append((min(t + .06, e - .02), z, dx, dy, "power1.out")); out.append((e, 1.03, 0, 0, "power2.out")); t += B * st; k += 1
    return [q for i, q in enumerate(out) if i == 0 or q[0] > out[i - 1][0]]


def kline(p, a, b, ws, box, z=30, size=None, two=False):
    v = p.vis(a, b)
    if not v: return
    sp = []
    for k, (w, t) in enumerate(ws):
        j = p.uid("k"); sp.append(f'<span class="w" id="{j}">{w}</span>')
        p.tw("#" + j, {"color": "#ffffff"}, {"color": "#ffe600"}, t, .12)
    st = f' style="font-size:{size}px"' if size else ""
    p.layer(f'<div class="ky"{st}>{("<br>" if two else " ").join(sp)}</div>', a, b, box, z=z, track=8)


PANEL = [(0, 18.45, 0, None, "Wedding Video", "Part 1 of 1"), (18.45, 55.68, 0, ("couple2", -125, -60, 1.457), "Manjunath ♥ Akshata", "(waiting)"), (55.68, 97.0, 150, ("ignored", -40, -130, 1.75), "Akshata", "(hungry)"),
 (97.0, 122.5, -55, ("ignored", -400, -40, 1.65), "Manjunath", "(looking for Ajji)"), (122.5, 136.8, 35, ("stick", -30, -90, 1.5), "Manjunath + stick", "(new couple)"), (136.8, 161.0, 0, "dark", "", ""),
 (161.0, 173.22, 60, ("lesson", -455, -40, 1.6), "Akshata", "(learning)"), (173.22, 187.45, 0, ("ignored", -2, 14, 1), "Manjunath ♥ Akshata", "(also present)"), (187.45, 211.7, 215, ("ajji", -692, -267, 3), "ಅಜ್ಜಿ", "(main role)")]


def panel(p, box):
    for a, b, hue, pic, n1, n2 in PANEL:
        dk = pic == "dark"
        inner = f'<div class="sat" style="filter:hue-rotate({hue}deg){" brightness(.16) saturate(.5)" if dk else ""}"></div><div class="bd"></div>'
        if dk:
            inner += '<div class="nm" style="top:500px;color:#ffffff99">No power<small>please wait</small></div>'
        elif pic is None:
            inner += f'<div class="gt" style="top:330px;font-size:74px;white-space:normal"><span class="g">{n1}</span></div><div class="nm" style="top:560px">{n2}<small>14 May 2009</small></div>'
        else:
            im, x, y, s = pic; w = 460 * s
            inner += f'<svg class="ht" style="position:absolute;left:12px;top:300px;width:456px;height:430px" viewBox="0 0 456 430"><defs><clipPath id="hc{int(a*10)}"><path d="{HP}"/></clipPath></defs><g clip-path="url(#hc{int(a*10)})"><rect width="456" height="430" fill="#4d0f2a"/><image href="assets/img/{im}.png" x="{x}" y="{y}" width="{w if im=="ignored" else w*4/3:.0f}" height="{w:.0f}" preserveAspectRatio="xMidYMid slice"/></g><path d="{HP}" fill="none" stroke="#ffd34d" stroke-width="12"/></svg><div class="nm" style="top:744px">{n1}<small>{n2}</small></div>'
        i = p.layer(inner, a, b, box, z=60, track=9)
        if i and not dk and pic: p.tw(f"#{i} .ht", {"scale": .6, "transformOrigin": "50% 50%"}, {"scale": 1, "transformOrigin": "50% 50%"}, a, .5, "back.out(1.8)")


def rew(p, a, b, box):
    """3 times the same song: the tape runs back 3 times"""
    names = ["glasses", "dj", "cameraman", "children", "goat", "police", "cook", "roof", "frame", "tumblers", "mouth", "stiff"]
    h = box[3]
    strip = "".join(f'<img src="assets/img/{n}.png" style="position:absolute;left:0;top:{k*h}px;width:100%;height:{h}px;object-fit:cover">' for k, n in enumerate(names))
    i = p.layer(f'<div class="st" style="position:absolute;left:0;top:0;width:100%;height:{h*12}px">{strip}</div><div style="position:absolute;inset:0;background:repeating-linear-gradient(#0000 0 60px,#fff3 60px 66px,#0000 66px 150px)"></div><div class="scan"></div><div class="vcr" style="left:60px;top:60px">◀◀ REW</div><div class="vcr n1" style="right:70px;top:60px">x1</div><div class="vcr n2" style="right:70px;top:60px">x2</div><div class="vcr n3" style="right:70px;top:60px">x3</div>', a, b, box, z=20, track=3)
    if not i: return
    for k, (t, d) in enumerate([(a, .95), (a + 1.0, .95), (a + 2.0, 1.0)]):
        p.tw(f"#{i} .st", {"y": -k * 3 * h}, {"y": -(k * 3 + 3.0) * h}, t, d, "steps(9)")
        p.tw(f"#{i} .n{k+1}", {"opacity": 0}, {"opacity": 1}, max(t, a + .01), .02)
        if k < 2: p.tw(f"#{i} .n{k+1}", {"opacity": 1}, {"opacity": 0}, [a + 1.0, a + 2.0][k], .02)


def full():
    p = Page("dj-anna", 1920, 1080, 214.8, css=CSS, bg="#1a0510", title="ಡಿಜೆ ಅಣ್ಣ | DJ Anna")
    V = (0, 0, VW, 1080)
    for k, (im, a, b, mv, tin, ck, ti, _) in enumerate(S):
        if im == "REW":
            rew(p, a, b, V); continue
        nxt = [s for s in S if abs(s[1] - b) < .02]
        e = b + (.62 if nxt and nxt[0][4] else 0)
        kk = keys(mv, a, b); kk = kk + ([(e, *kk[-1][1:4])] if e > b else [])
        ex = '<div class="scan"></div>'
        if ck: ex += f'<div class="ds">{ck}\n{"15" if ck.startswith("AM") else "14"} MAY 2009</div>'
        elif a >= 136: ex += '<div class="vcr" style="left:50px;top:44px;font-size:44px">● REC   <span style="color:#ff5a4d">LOW LIGHT</span></div>'
        i = p.shot(im + ".png", a, e, box=V, keys=kk, cam=(1, 1, 50, 50, 0, 0), tin=tin, extra=ex, z=2 + k % 2 * 0 + k * 0 + (k + 1), track=1 + k % 2)
        if ti:
            t1, t2, tt = ti[:3]; ty = f' style="top:{ti[3]}px;font-size:88px"' if len(ti) > 3 else ""
            sm = f'<span class="gs">{t2}</span>' if t2 else ""
            j = p.layer(f'<div class="gt"{ty}><span class="g">{t1}{sm}</span></div>', tt, b + (.1 if not (nxt and nxt[0][4]) else 0), V, z=70, track=6)
            anim = [({"scale": .1, "rotation": -20, "opacity": 0}, {"scale": 1, "rotation": 0, "opacity": 1}, .55, "back.out(2)"), ({"rotationX": 90, "opacity": 0}, {"rotationX": 0, "opacity": 1}, .6, "back.out(2.4)"),
                    ({"x": 1500, "opacity": 1}, {"x": 0, "opacity": 1}, .6, "power3.out"), ({"y": -260, "opacity": 1}, {"y": 0, "opacity": 1}, .7, "bounce.out")][k % 4]
            p.tw(f"#{j} .gt", anim[0], anim[1], tt, anim[2], anim[3])
    for a, b, ws in KY: kline(p, a, b, ws, (0, 0, VW, 1080), z=75)
    panel(p, (VW, 0, 480, 1080))
    # the power cut and the light coming back
    i = p.layer('<div style="position:absolute;inset:0;background:#000"></div>', 136.72, 137.15, (0, 0, 1920, 1080), z=90, track=11); p.tw(f"#{i} .in", {"opacity": 1}, {"opacity": 0}, 136.9, .25)
    i = p.layer('<div style="position:absolute;inset:0;background:#fff"></div>', 160.96, 161.5, (0, 0, 1920, 1080), z=90, track=11); p.tw(f"#{i} .in", {"opacity": 1}, {"opacity": 0}, 161.0, .45)
    p.shot("dvd.png", 211.7, 214.8, cam=(1.0, 1.05, 50, 50, 0, 0), z=95, track=12, tin=SPIN, imgcss="filter:none")
    p.write(os.path.join(K, "dj-anna"))


def short():
    S0, S1 = 99.78, 136.72
    W, H = 1080, 1920; PT, PH = 330, 1180; IW = round(PH * 4 / 3)
    p = Page("dj-anna-short", W, H, round(S1 - S0, 2), t0=S0, css=CSS + ".ky{font-size:104px;bottom:auto;top:0}.gt{font-size:118px;white-space:normal}.ds{bottom:auto;top:1090px;left:40px}", bg="#1a0510", title="DJ Anna Short")
    p.layer('<div class="sat"></div>', S0, S1, (0, 0, W, H), z=1, track=9)
    p.layer('', S0, S1, (0, PT - 10, W, PH + 20), z=2, track=10, css="background:linear-gradient(90deg,#b8860b,#ffe27a,#b8860b)")
    fx = dict(dj=52, glasses=28, REW=50, hips=48, tap=42, eye=62, upright=50, stick=62, gate=48, feet=38, circle=50)
    for k, (im, a, b, mv, tin, ck, ti, _) in enumerate(S):
        if im not in fx: continue
        if im == "REW":
            rew(p, a, b, (0, PT, W, PH)); continue
        nxt = [s for s in S if abs(s[1] - b) < .02]; e = b + (.62 if nxt and nxt[0][4] and b < S1 - .1 else 0)
        kk = keys(mv, a, b); kk = kk + ([(e, *kk[-1][1:4])] if e > b else [])
        p.shot(im + ".png", a, e, box=(0, PT, W, PH), keys=kk, cam=(1, 1, 50, 50, 0, 0), pos=f"{fx[im]}% 50%", tin=tin if a > S0 else None, extra=f'<div class="scan"></div><div class="ds">{ck}\n14 MAY 2009</div>', z=3 + k, track=1 + k % 2)
    G = [(99.78, 102.86, "DJ", "single"), (102.86, 106.55, "Problem", "found"), (106.55, 109.62, "Same song", "3 times"), (109.62, 113.05, "DJ", "caught"), (113.05, 117.1, "ಅಜ್ಜಿ", "Dances so far: 0"), (117.1, 120.3, "ಅಜ್ಜಿ", "wait..."), (120.3, 122.5, "ಅಜ್ಜಿ", "!!!"), (122.5, 125.9, "Groom", "stick holder"), (125.9, 129.4, "ದಾರಿ ಬಿಡ್ರೋ!", ""), (129.4, 133.3, "Knee pain", "cancelled"), (133.3, 136.72, "ಅಜ್ಜಿ weds", "Dance Floor")]
    for k, (a, b, t1, t2) in enumerate(G):
        i = p.layer(f'<div class="gt" style="top:{34 if t2 else 90}px"><span class="g">{t1}{f"<span class=gs>{t2}</span>" if t2 else ""}</span></div>', a, b, (0, 0, W, PT), z=70, track=6)
        if a > S0: p.tw(f"#{i} .gt", {"scale": .3, "opacity": 0}, {"scale": 1, "opacity": 1}, a, .4, "back.out(2)")
    for a, b, ws in KY:
        if b > S0 and a < S1:
            half = ws if len(ws) < 3 else [(" ".join(w for w, _ in ws[:-1]), ws[0][1]), ws[-1]]
            kline(p, a, b, half, (0, PT + PH + 30, W, 300), z=75, two=True, size=84 if len(half[0][0]) > 19 else None)
    p.write(os.path.join(K, "dj-anna-short"))


if __name__ == "__main__":
    full(); short()
