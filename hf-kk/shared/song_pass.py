"""Password-u ಮರ್ತೋಯ್ತು (Kannada Klub, Mon 4 Jan 2027, 9 AM): first Monday after the holidays, on a 1995 computer."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from px_kit import Desk, RED, GREY, BLUE
from sprite_kit import Sprites
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = 134.4
L = lambda s: [[(w.rsplit("@", 1)[0].strip(), float(w.rsplit("@", 1)[1])) for w in r.strip().split("|")] for r in s.split(" / ")]
NM = "Password-u ಮರ್ತೋಯ್ತು"

# picture: start, end, window title, icon, layout (R right, L left, F whole screen), camera (from, to, ox, oy), kicks
PH = [
 ("p01", 0, 6.85, "monday.exe", "computer", "F", (1.0, 1.12, 50, 40)),
 ("p02", 6.85, 16.35, "login.exe", "key", "R", (1.0, 1.12, 55, 35)),
 ("p03", 16.35, 18.95, "who_am_i.txt", "ques", "L", (1.0, 1.08, 50, 40)),
 ("p04", 18.95, 22.85, "attempt_2.exe", "key", "R", (1.0, 1.08, 50, 40)),
 ("p05", 22.85, 25.95, "laptop.bmp", "sad", "L", (1.0, 1.1, 50, 50)),
 ("p06", 25.95, 30.5, "lift.avi", "folder", "R", (1.0, 1.1, 50, 35)),
 ("p07", 30.5, 32.1, "silence.wav", "mute", "F", (1.0, 1.05, 50, 50)),
 ("p08", 32.1, 35.45, "goa_return.avi", "smile", "L", (1.0, 1.1, 45, 30)),
 ("p09", 35.45, 38.5, "beach-u.wav", "warn", "R", (1.02, 1.1, 50, 40)),
 ("p10", 38.5, 41.65, "chakli.zip", "chakli", "L", (1.0, 1.1, 50, 55)),
 ("p11", 41.65, 45.15, "chakli.zip (0 KB)", "chakli", "R", (1.0, 1.08, 50, 45)),
 ("p12", 45.15, 47.95, "happy_new_year.gif", "heart", "L", (1.0, 1.08, 50, 35)),
 ("p13", 47.95, 52.15, "handshake.gif (Not Responding)", "glass", "R", (1.0, 1.1, 50, 40)),
 ("p14", 52.15, 55.45, "pray.exe", "key", "L", (1.0, 1.08, 50, 40)),
 ("p15", 55.45, 58.25, "notes.txt", "note", "R", (1.0, 1.08, 50, 40)),
 ("p16", 58.25, 61.6, "security.exe", "lock", "L", (1.0, 1.1, 50, 40)),
 ("p17", 61.6, 64.85, "laptop.lck", "lock", "R", (1.0, 1.1, 50, 60)),
 ("p18", 64.85, 68.15, "it_support.exe", "phone", "L", (1.0, 1.08, 50, 50)),
 ("p19", 68.15, 71.45, "houda.wav", "phone", "R", (1.0, 1.1, 50, 35)),
 ("p20", 71.45, 74.75, "inbox (812)", "mail", "L", (1.0, 1.1, 50, 45)),
 ("p21", 74.75, 78.0, "peace.bmp", "bin", "R", (1.0, 1.08, 50, 45)),
 ("p22", 78.0, 81.3, "new_energy.gif", "smile", "L", (1.0, 1.1, 50, 35)),
 ("p23", 81.3, 83.75, "leave_balance.xls", "sad", "R", (1.0, 1.08, 50, 40)),
 ("p24", 83.75, 87.5, "calendar.exe", "cal", "L", (1.0, 1.1, 50, 35)),
 ("p25", 87.5, 91.1, "sankranti.exe", "kite", "F", (1.0, 1.12, 50, 40)),
 ("p26", 91.1, 92.9, "her_name.txt", "heart", "R", (1.0, 1.06, 50, 40)),
 ("p27", 92.9, 94.5, "dog_name.txt", "dog", "L", (1.0, 1.06, 50, 40)),
 ("p28", 94.5, 96.15, "amma_birthday.txt", "cal", "R", (1.0, 1.06, 50, 40)),
 ("p29", 96.15, 98.65, "secret.txt", "warn", "L", (1.0, 1.1, 50, 35)),
 ("p30", 98.65, 102.2, "my_desk.map", "folder", "R", (1.0, 1.08, 50, 40)),
 ("p31", 102.2, 105.3, "office.dark", "lock", "L", (1.0, 1.08, 50, 45)),
 ("p32", 105.3, 110.7, "office.lck", "lock", "R", (1.0, 1.1, 50, 45)),
 ("p33", 110.7, 113.7, "holiday.exe", "smile", "F", (1.0, 1.1, 50, 40)),
 ("p34", 113.7, 118.5, "it_support.exe", "key", "L", (1.0, 1.1, 50, 40)),
 ("p35", 118.5, 122.3, "friday123.exe", "sad", "R", (1.0, 1.1, 50, 40)),
]
# words: (text, end, title, icon, button, extras)
WD = [
 ("ಹೊಸ@3.0|ವರ್ಷ.@3.8", 5.45, "2027", "smile", "OK", {}),
 ("ಹಳೇ@5.66|chair-u.@5.95", 7.0, "2027", "sad", "OK", {}),
 ("Password-u@12.9 / ಮರ್ತೋಯ್ತು!@14.1", 16.3, "error", "err", "OK", dict(trail=(7, 1, 0, 14.5, .2), big=1)),
 ("ಹತ್@16.46|ದಿನ@16.84|ರಜೆ,@17.12 / ನನ್@17.62|ಹೆಸ್ರೇ@17.96|ಮರ್ತೋಯ್ತು!@18.22", 18.95, "who are you?", "ques", "OK", {}),
 ("Password-u@19.05 / ಮರ್ತೋಯ್ತು!@20.5", 22.8, "error", "err", "OK", dict(trail=(7, 1, 0, 21.0, .2), big=1)),
 ("ಮೂರನೇ@23.02|ಸಲ@23.56|ತಪ್ಪು,@23.88", 24.3, "attempt 3 of 3", "warn", None, {}),
 ("ಸೋಮವಾರ@26.02|ಒಂಬತ್ತು,@27.0 / lift-ಅಲ್ಲಿ@27.64|ಹತ್ತು@28.12|ಜನ@28.38", 28.72, "monday 9:00", "computer", "OK", {}),
 ("ಎಲ್ರೂ@28.78|ನೆಲ@29.6|ನೋಡ್ತಿದಾರೆ@29.94", 30.5, "monday 9:00", "computer", None, {}),
 ("ರಜೆಗೆ@30.64|ಒಂದ್@31.0|ನಿಮಿಷ@31.2|ಮೌನ@31.7", 32.1, "sound off", "mute", None, {}),
 ("Goa-ಗ್@32.16|ಹೋಗಿದ್ದೋನು@32.6|ಬಂದ,@33.72 / ಕೂದ್ಲಲ್ಲಿ@34.22|ಜಡೆ@35.1", 35.45, "new device found", "info", "OK", {}),
 ("ಬಾಯ್@35.54|ಬಿಟ್ರೆ@35.8|“beach-u”@36.2|ಅಂತಾನೆ,@36.6 / ಹಾಕ್ರೋ@37.3|ಅವ್ನಿಗ್@37.75|ತಡೆ@38.12", 38.5, "block sender?", "warn", "YES", {}),
 ("ಊರಿಂದ@38.58|ಬಂದೋಳು@39.3|ತಂದ್ಳು@40.2 / ಚಕ್ಲಿ@40.72|ಡಬ್ಬ@41.1", 41.65, "unzip", "chakli", "OPEN", {}),
 ("ಎರಡೇ@41.76|ನಿಮಿಷಕ್@42.3|ಖಾಲಿ,@43.1 / team@43.5|work-u@43.75|ಅಂದ್ರೆ@44.04|ಹಬ್ಬ@44.45", 45.15, "disk empty", "err", "OK", {}),
 ("“Happy@45.22|New@45.55|Year@45.9|ಸರ್”@46.2|ಅಂದೆ,@46.5 / ಕೈ@46.98|ಹಿಡ್ಕೊಂಡ್ರು@47.15|boss-u@47.62", 47.97, "connected", "info", "OK", {}),
 ("ಬಿಡ್ದೇನೇ@48.1|ಕೇಳಿದ್ರು@48.7|report-u,@49.3", 49.88, "not responding", "glass", "END", {}),
 ("ಹೋಯ್ತು@49.94|ಹೊಸ@50.46|ವರ್ಷದ@50.84|josh-u@51.55", 52.15, "josh-u.exe", "err", "OK", dict(shake=[51.6])),
 ("Password-u@52.3 / ಮರ್ತೋಯ್ತು!@53.28", 55.4, "error", "err", "OK", dict(trail=(5, 1, 0, 53.7, .2), big=1, row=1)),
 ("ಹತ್@55.58|ದಿನ@55.9|ರಜೆ,@56.28 / ನನ್@56.74|ಹೆಸ್ರೇ@57.0|ಮರ್ತೋಯ್ತು!@57.4", 58.2, "name?", "ques", "OK", {}),
 ("Password-u@58.32 / ಮರ್ತೋಯ್ತು!@59.4", 61.55, "error", "err", "OK", dict(trail=(5, 1, 0, 59.9, .2), big=1, row=1)),
 ("ಮೂರನೇ@61.75|ಸಲ@62.3|ತಪ್ಪು,@62.6 / laptop-ಏ@63.15|lock@63.7|ಆಯ್ತು!@64.05", 64.85, "locked", "lock", None, dict(shake=[63.7])),
 ("IT-ಗೆ@64.97|phone@65.4|ಮಾಡ್ದೆ,@65.8 / “Ticket-u@66.5|ಹಾಕಿ”@67.1|ಅಂದ್ರು@67.5", 68.1, "help desk", "phone", "HELP", {}),
 ("ಅದನ್@68.5|ಹಾಕೋಕ್@68.88|laptop-u@69.3|ಬೇಕು@69.82|ಅಂದೆ@70.15", 70.45, "ticket", "ques", "OK", {}),
 ("“ಹೌದಾ?”@70.52|ಅಂದ್ರು@70.9", 71.45, "help desk", "phone", "OK", dict(big=1)),
 ("Phone-ಅಲ್ಲಿ@71.54|mail-u@72.1|ನೋಡ್ದೆ,@72.5 / ಎಂಟ್ನೂರ್@73.1|ಹನ್ನೆರಡು@73.8", 74.75, "new mail", "mail", "OK", {}),
 ("ಎಲ್ಲಾ@74.83|select-u,@75.2|delete-u,@75.9 / ಈಗ@76.3|ಮನ್ಸು@77.02|ಹಗುರು@77.46", 78.0, "recycle bin", "bin", "YES", {}),
 ("“New@78.1|year,@78.5|new@79.0|energy!”@79.34 / ಅಂತ@79.7|HR-u@80.16|ಕುಣೀತಿತ್ತು@80.74", 81.3, "update available", "info", "LATER", {}),
 ("Leave@81.56|balance-u@82.0|ನೋಡ್ದೆ,@82.6", 83.0, "leave_balance.xls", "note", None, {}),
 ("ಸೊನ್ನೆ@83.14|ಕಣ್@83.45|ಹೊಡೀತಿತ್ತು@83.6", 84.2, "leave_balance.xls", "note", None, {}),
 ("ಮುಂದಿನ್@84.1|ರಜೆ@85.2|ಯಾವಾಗ@85.46|ಅಂತ@85.92 / calendar-u@86.28|ತಿರುಗಿಸ್ದೆ@86.96", 87.5, "search", "cal", "FIND", {}),
 ("ಸಂಕ್ರಾಂತಿ@87.6|ಮಚ್ಚಾ!@88.96 / ಇನ್ನ್@89.62|ಹತ್ತೇ@89.95|ದಿನ@90.35|ಇದೆ!@90.7", 91.1, "1 holiday found", "kite", "YES", dict(big=1, shake=[88.96])),
 ("ಅವ್ಳ್@91.2|ಹೆಸ್ರು@91.9|ಹಾಕ್ದೆ...@92.4", 92.9, "password?", "heart", "OK", {}),
 ("ನಾಯಿ@92.98|ಹೆಸ್ರು@93.6|ಹಾಕ್ದೆ...@94.1", 94.5, "password?", "dog", "OK", {}),
 ("ಅಮ್ಮನ್@94.58|ಹುಟ್ಟಬ್ಬ@95.2|ಹಾಕ್ದೆ...@95.75", 96.15, "password?", "cal", "OK", {}),
 ("ಅಮ್ಮಂಗೆ@96.24|ಹೇಳ್ಬೇಡಿ@96.75|ಗುರು,@97.4 / date-ಏ@97.72|ತಪ್ಪು!@98.2", 98.65, "secret", "warn", "SHH", {}),
 ("Password-u@98.8 / ಮರ್ತೋಯ್ತು!@100.0", 102.15, "error", "err", "OK", dict(trail=(5, 1, 0, 100.4, .2), big=1, row=1)),
 ("ಹತ್@102.3|ದಿನ@102.7|ರಜೆ,@103.1 / ನನ್@103.6|desk-ಏ@103.95|ಮರ್ತೋಯ್ತು!@104.4", 105.25, "not found", "ques", "OK", {}),
 ("Password-u@105.4 / ಮರ್ತೋಯ್ತು!@106.4", 108.75, "error", "err", "OK", dict(trail=(5, 1, 0, 107.0, .2), big=1, row=1)),
 ("ಇಡೀ@108.84|office-u@109.4|lock-u,@110.2", 110.7, "office.lck", "lock", None, {}),
 ("ಇವತ್ತೂ@110.8|ರಜೆ@111.26|ಆಯ್ತು!@111.76", 113.6, "holiday", "smile", "YES", dict(big=1, shake=[111.8])),
 ("ಹೊಸ@113.8|password-u@114.5|ಇಟ್ಕೊಳಿ@116.1|ಸರ್.@117.0 / ಹಳೇದು@117.5|ಏನಿತ್ತು?@118.04", 118.55, "new password", "key", None, {}),
 ("Friday@118.7|one@119.7|two@120.35|three.@120.85", 122.3, "old password", "key", "OK", {}),
]
BLUES = [("laptop-ಏ@24.4 / lock@24.9|ಆಯ್ತು!@25.25", 24.3, 25.95, ["press any key to go home"])]
CLOCK = [(0, "9:00"), (16.35, "9:01"), (26, "9:02"), (52.15, "9:03"), (64.85, "9:04"), (78, "9:05"), (91.1, "9:06"), (105.3, "9:07"), (113.7, "9:08"), (122.3, "9:09"), (128.4, "6:00")]
HITS = json.load(open(os.path.join(K, "pass", "hits.json"))) if os.path.exists(os.path.join(K, "pass", "hits.json")) else dict(low=[], high=[])
RED2 = "#b80000"


def full(sp, t0=0):
    W, H = 1920, 1080; p = Desk("pass", W, H, D, sp, title="Password Martoytu | Password-u ಮರ್ತೋಯ್ತು"); F = os.path.join(K, "pass", "assets", "img"); miss = []
    for n, (ic, t) in enumerate((("computer", "my office"), ("bin", "recycle bin"), ("folder", "holidays"), ("chakli", "chakli.zip"), ("disk", "report (old)"))):
        im, w, h = p.ui(t, "#ffffff"); y = 34 + n * 182; p.lay(f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{p.icon(ic, 96)}{im}</div>', 0, D, (20, y, 250, 170), 1)
    BOX = dict(R=(590, 26, 1300, 838), L=(40, 26, 1300, 838), F=(0, 0, 1920, 1012)); lay = []
    for k, a, b, t, ic, l, c in PH:
        if not os.path.exists(os.path.join(F, k + ".jpg")): miss.append(k); k = "p01"
        i = p.photo(k, a, b + .02, BOX[l], t, cam=c[:2], ox=c[2], oy=c[3], icon=ic, load=.34 if a else 0, kick=[h for h in HITS["low"] if (12.9 < h < 26 or 52 < h < 65 or 98.7 < h < 113.6)][::2])
        lay.append((a, b, l))
    for s, e, t, ic, bt, o in WD:
        r = L(s); a = r[0][0][1] - .1; l = [x[2] for x in lay if x[0] <= a + .15][-1]; big = o.get("big"); tr = o.get("trail")
        cx, cy = {"R": (620, 800), "L": (1290, 800), "F": (960, 850)}[l]; kw = {}
        if tr: d = 1 if l == "R" else -1; kw["trail"] = (tr[0], 10 * d, -46, tr[3], tr[4]); cx -= 20 * d
        if o.get("row"): r = [[w for z in r for w in z]]; cx, cy = 960 - 90 * d, 900; kw["trail"] = (tr[0], 16 * d, -15, tr[3], tr[4])   # one long line low down, so every face stays free
        p.box(r, a, e, cx, cy if len(r) > 1 else cy + 30, title=t, icon=ic, k=6 if big and not o.get("row") else 5, maxw=1180 if not o.get("row") else 1780, btn=bt, shake=o.get("shake", ()), **kw)
    for s, a, b, sm in BLUES: p.blue(L(s), a, b, sm, k=8)
    extras(p, W, H)
    p.taskbar(CLOCK, [(a, b, t, ic) for _, a, b, t, ic, _, _ in PH]); p.mouse(p.cur, [(.3, 2.8, 0), (30.55, 32.1, 0), (48.0, 49.8, 0)])
    return p, miss


def extras(p, W, H):
    wide = W > H; X = lambda x: x if wide else x * W / 1920
    # booting Monday
    p.bars(.35, 2.9, ((W - 900) / 2, H * .62, 900, 230), "monday.exe", "ಸೋಮವಾರ... 3%", 0, .1, icon="glass")
    # typing the password: dots that come and go
    dots = [7.3 + .16 * k for k in range(9)]; q = "".join(f'<div class="dt" style="position:absolute;left:{26 + k * 56}px;top:22px;width:32px;height:32px;background:#000"></div>' for k in range(9))
    w = 860; x, y = ((130, 640) if wide else ((W - w) / 2, H * .56)); u, _, _ = p.ui("name:  arun", k=4); v, _, _ = p.ui("password:", k=4); ok, _, _ = p.ui("OK"); cn, _, _ = p.ui("GO HOME")
    def login(a, b, n, title, t1, sp=.16, wrong=None):
        i = p.win(a, b, (x, y, w, 330), title, f'<div style="position:absolute;left:40px;top:76px">{p.icon("key", 96)}</div><div style="position:absolute;left:170px;top:76px">{u}</div><div style="position:absolute;left:170px;top:142px;display:flex;align-items:center;gap:20px">{v}</div><div class="sk" style="left:170px;right:40px;top:206px;height:76px"><div class="ds" style="position:absolute;inset:0">{q}</div></div>', op="zoom", q=False)
        if i:
            for k in range(9): s = f"#{i} .dt:nth-child({k + 1})"; p.set(s, dict(opacity=0), 0); (p.set(s, dict(opacity=1), t1 + k * sp) if k < n else None)
            if wrong: p.set(f"#{i} .ds", dict(opacity=0), wrong)
        return i
    login(7.0, 9.55, 9, "welcome back", 7.5, .17); login(9.6, 12.85, 9, "try again", 10.0, .2, 12.3)
    # one minute of silence
    im, a, b = p.px("1:00", 9, 20); p.win(30.6, 32.1, (1410 if wide else 60, 400 if wide else H * .47, 480, 330), "silence.wav", f'<div style="position:absolute;left:0;right:0;top:62px;text-align:center">{im}</div>', q=False, op="pop") if wide else None
    # 812 mails
    i = None
    cx, cy = (1440, 120) if wide else (W / 2 - 200, H * .5)
    if wide:
        for k, n in enumerate(("12", "97", "204", "381", "560", "699", "812")):
            im, a, b = p.px(n, 9, 24, "#b80000"); t = 71.6 + k * .28; e = 74.75 if k == 6 else t + .28; p.win(t, e, (1400, 90, 480, 372), "unread", f'<div style="position:absolute;left:0;right:0;top:58px;display:flex;justify-content:center">{im}</div>', q=False, op="none", icon="mail")
        # the zero that winks
        for k, (a, b, t) in enumerate(((81.45, 82.75, "open"), (82.75, 83.0, "wink"), (83.0, 83.25, "open"), (83.25, 83.75, "wink"))):
            eye = '<div style="position:absolute;left:{}px;top:132px;width:26px;height:44px;background:#000"></div>'; cl = '<div style="position:absolute;left:{}px;top:150px;width:44px;height:12px;background:#000"></div>'
            p.win(a, b, (130, 90, 430, 420), "leave_balance.xls", f'<div class="sk" style="left:30px;right:30px;top:76px;bottom:30px"><div style="position:absolute;left:95px;top:28px;width:180px;height:230px;border:38px solid #b80000;border-radius:90px"></div>{eye.format(150)}{(cl if t == "wink" else eye).format(190 if t == "wink" else 196)}<div style="position:absolute;left:160px;top:196px;width:54px;height:12px;background:#000"></div></div>', q=False, op="none" if k else "pop")
        # wrong, wrong, wrong
        for a, b in ((92.45, 92.9), (94.1, 94.5), (95.75, 96.15)):
            im, _, _ = p.px("ತಪ್ಪು!", 6, 26, "#b80000"); l = "R" if a < 93 or a > 95 else "L"; p.win(a, b, (70 if l == "R" else 1400, 110, 460, 310), "error", f'<div style="position:absolute;left:0;right:0;top:72px;display:flex;justify-content:center">{im}</div>', q=False, op="pop")
    # the screensaver: the word bounces about, and then it is still wrong
    if wide:
        p.lay('<div style="position:absolute;inset:0;background:#000"></div>', 122.3, D, (0, 0, W, H), 500)
        im, w, h = p.px("ಮರ್ತೋಯ್ತು!", 7, 26, "#00e0e0"); i = p.lay(im, 122.5, 130.2, (0, 0, w, h), 501); xs, ys, vx, vy, t, x, y = W - w, H - h, 560, 420, 122.5, 200, 300
        cols = ["#ff5050", "#ffe000", "#40ff60", "#ff60ff", "#60a0ff", "#ffffff"]; c = 0
        while t < 130.2:
            tx = ((xs - x) if vx > 0 else -x) / vx; ty = ((ys - y) if vy > 0 else -y) / vy; d = max(.05, min(tx, ty)); nx, ny = x + vx * d, y + vy * d; hue = c * 67 % 360
            p.js.append(f'tl.fromTo("#{i} .wr",{{x:{x:.0f},y:{y:.0f}}},{{x:{nx:.0f},y:{ny:.0f},duration:{d:.3f},ease:"none",immediateRender:false}},{t:.3f}).set("#{i} .wr",{{filter:"hue-rotate({hue}deg)"}},{t:.3f});'); x, y, t = nx, ny, t + d; c += 1
            if tx <= ty: vx = -vx
            else: vy = -vy
        p.lay(f'<div style="position:absolute;inset:0;background:#007a7c"></div>', 130.2, D, (0, 0, W, H), 502)
        b = p.box([[("“Friday123”", 130.6)], [("ತಪ್ಪು", 131.6), ("password.", 131.9)]], 130.3, D, 960, 500, title="error", icon="sad", k=8, maxw=1700, btn="GO HOME", click=False, z=505, shake=[131.6])


def wrap(rows, n=17):
    """narrow rows for the tall screen"""
    o = []
    for r in rows:
        c = []
        for w in r:
            if c and sum(len(x[0]) + 1 for x in c) + len(w[0]) > n: o.append(c); c = []
            c.append(w)
        o.append(c)
    return o


def short(sp):
    """12.8 to 52.2: the first hook and the first morning (lift, Goa boy, chakli, the boss's handshake)"""
    W, H, T0, T1 = 1080, 1920, 12.8, 52.25; p = Desk("pass_s", W, H, round(T1 - T0, 2), sp, t0=T0, title="Password Martoytu Short"); F = os.path.join(K, "pass", "assets", "img")
    for n, (ic, t) in enumerate((("computer", "my office"), ("bin", "recycle bin"), ("folder", "holidays"), ("chakli", "chakli.zip"))):
        im, w, h = p.ui(t, "#ffffff"); p.lay(f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{p.icon(ic, 96)}{im}</div>', T0, T1, (20 + n * 262, 1610, 250, 160), 1)
    for k, a, b, t, ic, l, c in PH:
        if b <= T0 or a >= T1: continue
        if not os.path.exists(os.path.join(F, k + ".jpg")): k = "p01"
        p.photo(k, a, b + .02, (18, 150, 1044, 880), t, cam=c[:2], ox=c[2], oy=c[3], icon=ic, load=.34, kick=[h for h in HITS["low"] if 12.9 < h < 26][::2], pos=POS.get(k, "50% 50%"))
    for s, e, t, ic, bt, o in WD:
        r = L(s); a = r[0][0][1] - .1
        if a < T0 - .05 or a > T1 - .3: continue
        tr = o.get("trail"); kw = dict(trail=(tr[0], 9, -40, tr[3], tr[4])) if tr else {}; r = wrap(r) if not o.get("big") else r
        p.box(r, a, e, 540 - (20 if tr else 0), 1330 if tr else 1290, title=t, icon=ic, k=7 if o.get("big") else (6 if len(r) < 4 else 5), maxw=1020, btn=bt, pad=40, shake=o.get("shake", ()), ic=118, **kw)
    for s, a, b, sm in BLUES: p.blue(L(s), a, b, sm, k=7)
    im, a, b = p.px("1:00", 9, 20); p.win(30.6, 32.1, (300, 1540, 480, 300), "silence.wav", f'<div style="position:absolute;left:0;right:0;top:50px;text-align:center">{im}</div>', q=False, op="pop")
    p.taskbar([(T0, "9:00")] + [c for c in CLOCK if T0 < c[0] < T1], [(a, b, t, ic) for _, a, b, t, ic, _, _ in PH if b > T0 and a < T1]); p.mouse([c for c in p.cur if T0 < c[0] < T1], [(30.55, 32.1, 0), (48.0, 49.8, 0)])
    return p


POS = {}


def run_short():
    sp = Sprites(os.path.join(K, "pass", "assets", "img", "px"))
    for k in range(3):
        p = short(sp)
        if not sp.q: break
        print("letters drawn:", sp.draw())
    p.write(os.path.join(K, "pass_s"))


def run(only=None):
    sp = Sprites(os.path.join(K, "pass", "assets", "img", "px")); 
    for k in range(3):
        p, miss = full(sp)
        if not sp.q: break
        print("letters drawn:", sp.draw())
    p.write(os.path.join(K, "pass")); print("missing pictures:", miss)


if __name__ == "__main__":
    run(); run_short()
