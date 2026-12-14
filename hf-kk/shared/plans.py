"""Write plan.json for the three Set 1 lyric videos. Coordinates measured on the chosen photos (1920x1080)."""
import json, os

HF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def photos(seq):
    out = []
    for i, (src, start, lyr) in enumerate(seq):
        z = [1.0, 1.05] if i % 2 == 0 else [1.05, 1.0]
        p = {"src": f"assets/img/{src}.jpg", "start": start, "zoom": z}
        if lyr: p["lyr"] = lyr
        out.append(p)
    return out


def D(t, at, end, x, y, **kw):
    d = {"type": t, "at": at, "end": end, "x": x, "y": y}
    d.update(kw)
    return d


# ------------------------------------------------------------------ Appana Hegalu
def appana():
    L_hero = {"side": "left", "y": 770, "maxw": 860}
    L_chap = {"side": "left", "y": 64, "gap": 106, "maxw": 900}
    L_bus = {"side": "left", "y": 770, "maxw": 860}
    L_tog = {"side": "center", "y": 34, "gap": 104, "maxw": 1500}
    # opening: one long shot of the father carrying his son (user, Dec 14: no chappal photo).
    # three takes of hero.jpg that join without a jump: push in on the boy, ease back, breathe in again
    # Dec 14 later: a second take of the same pair (side view, ap_shoulders_side s333) opens the song and carries the pre-chorus
    KID = "61% 37%"
    L_side = {"side": "right", "y": 830, "gap": 100, "maxw": 600}
    ph = photos([
        ("ap_side", 0, None), ("hero", 26.2, L_hero), ("hero", 39.6, L_hero), ("ap_side", 53.3, L_side), ("hero", 59.9, L_hero),
        ("ap_wall", 81.0, None), ("ap_busstand", 109.0, L_bus), ("hero", 134.7, L_hero), ("ap_steps", 162.5, None),
        ("ap_together", 188.2, L_tog), ("hero", 203.0, L_hero), ("ap_together", 215.8, L_tog), ("hero", 227.0, L_hero)])
    for p_, z_, o_ in zip(ph[:5], ([1.0, 1.07], [1.0, 1.1], [1.1, 1.0], [1.06, 1.0], [1.0, 1.05]), ("55% 25%", KID, KID, "55% 25%", KID)):
        p_["zoom"], p_["origin"] = z_, o_
    for p_ in ph[5:]:  # keep the old alternation for the rest
        p_["zoom"] = p_["zoom"][::-1]
    dd = []
    # intro (side view): the boy's grin, birds, a few hearts
    dd += [D("sparkle", 12.0, 26.0, 1120, 175, s=1.0),
           D("birds", 13.0, 26.0, 1500, 300, draw=0.8),
           D("hearts", 16.0, 26.0, 1280, 150, s=0.8, c="#ffd6e0")]
    # verse 1, hero
    dd += [D("howdah", 29.8, 39.4, 1168, 505, s=3.0),
           D("birds", 26.8, 39.4, 560, 190, draw=0.8),
           D("footprints", 36.6, 39.4, 1390, 990, n=6, step=80, rot=-6, fstagger=0.25)]
    # verse 1, same shot: torn chappal by his feet, new shirt by the boy, empty pocket, his question
    dd += [D("chappal", 39.9, 53.2, 1440, 890, s=1.25, rot=-14),
           D("shirt", 43.1, 53.2, 1440, 360, s=1.0),
           D("pocket", 46.5, 53.2, 1680, 640, s=0.85),
           D("moth", 47.4, 53.2, 1680, 600, s=0.9),
           D("bubble", 49.8, 53.2, 1500, 170, text="ಏನೂ ಬೇಡ್ವಾ ಮಗಾ?", w=470, size=46)]

    def prechorus(t0, t1):
        return [D("heartbeat", t0 + 0.1, t1, 1600, 250, w=560, s=1.0),
                D("hearts", t0 + 4.0, t1, 1380, 420, s=0.8, c="#ffd6e0")]

    def chorus(l, end, big=False):
        c = [D("crown", l[0], end, 1162, 205, s=1.0),
             D("rainbow", l[1], end, 1165, 470, w=570),
             D("sun", l[1] + 0.3, end, 1640, 190, s=1.0, short={"x": 1380, "y": 110, "s": 0.75}),
             D("birds", l[1] + 0.7, end, 580, 190, short={"x": 960, "y": 120, "s": 0.7}),
             D("stars", l[1] + 1.5, end, 300, 110, pts=[[0, 0, 16], [1450, 0, 12], [600, 60, 10]], short={"x": 900, "y": 60, "pts": [[0, 0, 12], [500, 160, 10], [60, 300, 9]]}),
             D("drops", l[2], l[3] + 0.6, 1268, 520, s=1.0),
             D("rays", l[3], end, 1640, 190, r0=62, r1=112, short={"x": 1380, "y": 110, "s": 0.75}),
             D("hands", l[5], end, 1600, 560, s=0.8, short={"x": 990, "y": 620, "s": 0.55})]
        if big:
            c += [D("stars", l[1] + 2.2, end, 860, 80, pts=[[0, 0, 12], [420, 30, 9], [-300, 160, 10], [780, 120, 14]]),
                  D("hearts", l[4], end, 1420, 430, s=0.8, c="#ffd6e0")]
        return c

    dd += prechorus(53.5, 61.0)
    dd += chorus([61.0, 64.3, 68.8, 70.9, 73.5, 77.6], 81.0)
    # interlude: the wall of heights (ages 3, 7, 12, 18), one every few seconds
    dd += [D("heights", 82.0, 109.0, 330, 860, s=1.35, step=140, ages=[3, 7, 12, 18], c="#5a3f2c", draw=0.6, stagger=5.0, fstagger=5.0, fat=0.5)]
    # verse 2, bus stand
    dd += [D("bus", 109.4, 113.6, 1520, 820, s=0.9, dx=520, dy=40),
           D("wave", 111.7, 115.0, 1236, 398, s=0.9),
           D("cloud", 115.2, 121.4, 1580, 150, s=1.0),
           D("drops", 116.0, 121.4, 1580, 250, s=0.9, pts=[[-40, 0], [10, 30], [55, 5]]),
           D("envelope", 121.7, 127.5, 1720, 250, s=0.9),
           D("bubble", 127.7, 134.6, 1520, 220, text="ನೀನು ಚೆನ್ನಾಗಿದ್ರೆ ಸಾಕು ಮಗಾ", w=700, size=44)]
    dd += prechorus(134.9, 142.2)
    dd += chorus([142.2, 145.6, 148.6, 152.4, 154.9, 159.1], 162.5, big=True)
    # instrumental: temple steps, calendar pages fly away
    dd += [D("pages", 165.0, 188.0, 260, 330, s=1.0)]
    # bridge: together
    dd += [D("glints", 188.6, 203.0, 1180, 292, s=1.0, pts=[[-22, -6, 14], [26, 6, 10], [2, 22, 8]]),
           D("snail", 192.7, 203.0, 1640, 1000, s=0.8),
           D("crown", 197.6, 203.0, 1185, 262, s=0.8),
           D("hearts", 199.0, 203.0, 1040, 330, s=0.6)]
    # final chorus: hero, then together for the last two lines
    dd += [D("crown", 203.1, 215.8, 1162, 205), D("rainbow", 206.6, 215.8, 1165, 470, w=570),
           D("sun", 206.9, 215.8, 1640, 190), D("birds", 207.3, 215.8, 580, 190),
           D("drops", 209.7, 214.0, 1268, 520), D("rays", 213.5, 215.8, 1640, 190, r0=62, r1=112),
           D("hearts", 216.0, 227.0, 1040, 330, s=0.6), D("hands", 220.0, 227.0, 1560, 640, s=0.8),
           D("crown", 216.0, 227.0, 1185, 262, s=0.8)]
    # outro on the hero: the whole sky retraced, echo line, fade
    dd += [D("crown", 228.0, 258, 1162, 205), D("rainbow", 229.0, 258, 1165, 470, w=570),
           D("sun", 230.0, 258, 1640, 190), D("rays", 231.0, 258, 1640, 190, r0=62, r1=112),
           D("birds", 232.0, 258, 580, 190), D("stars", 233.0, 258, 300, 110, pts=[[0, 0, 16], [1450, 0, 12], [600, 60, 10], [860, -30, 9]]),
           D("hands", 249.8, 258, 1600, 560, s=0.8)]
    return {"theme": "appana", "title": "ಅಪ್ಪನ ಹೆಗಲು", "duration": 257.88, "lyr": L_hero, "photos": ph, "doodles": dd,
            "particles": [{"kind": "dust", "n": 36, "on": [[0, 258]]}],
            "cards": [{"kind": "plain", "title": "ಅಪ್ಪನ ಹೆಗಲು", "at": 1.0, "end": 11.0, "tat": 1.2, "write": 2.6, "fadeout": 1.0,
                       "tstyle": "top:140px;left:1190px;width:680px", "tsize": 118}],
            "short": {"start": 61.0, "end": 81.0, "focus": 1165, "lyr_y": 1290, "gap": 120}}


# ------------------------------------------------------------------ Ilkal Seeri Hudugi
def ilkal():
    L_hero = {"side": "right", "y": 600, "gap": 100, "maxw": 600}
    L_door = {"side": "right", "y": 620, "gap": 100, "maxw": 640}
    L_jaa = JAA["lyr"]
    L_lamp = LAMP["lyr"]
    L_char = {"side": "right", "y": 50, "gap": 96, "maxw": 610}
    ph = photos([
        ("hero", 0, L_hero), ("il_jaatre", 59.0, L_jaa), ("il_doorway", 81.6, L_door), ("hero", 103.0, L_hero),
        ("il_lamps", 114.0, L_lamp), ("il_chariot", 134.5, L_char), ("hero", 148.0, L_hero)])
    dd = [D("bunting", 4.8, 27.6, 0, 70, w=1960, n=11, top=True)]
    # verse 1
    dd += [D("sparkle", 34.9, 38.2, 842, 468, s=1.1),
           D("eyes", 38.3, 40.6, 700, 300, pts=[[-520, -40], [-300, -150], [660, -20]], short={"pts": [[150, -130], [560, -40]]}),
           D("jingle", 40.7, 44.5, 800, 890, s=1.4, pulse=[41.0, 41.5, 42.0, 42.6, 43.2, 43.8]),
           D("heartbig", 44.6, 48.0, 1560, 380, s=1.2, pulse=[46.0, 46.42, 46.9, 47.35], pscale=1.25, short={"x": 1290, "y": 330, "s": 0.9})]

    def chorus(l, end, maxi=False):
        c = [D("doll", l[1], end, 1560, 330, s=1.0, short={"x": 1300, "y": 430, "s": 0.8}),
             D("smile", l[2], end, 1420, 200, s=0.8, short={"x": 1250, "y": 220, "s": 0.6}),
             D("confetti", l[3], end, 1500, 380, s=1.0, short={"x": 1080, "y": 380, "s": 0.8})]
        if maxi:
            c += [D("confetti", l[3] + 1.6, end, 600, 300, s=1.0), D("heartbig", l[0], end, 1760, 160, s=0.8)]
        return c

    dd += chorus([48.0, 51.4, 53.1, 55.4], 58.8)
    # jaatre interlude
    dd += [D("balloons", 60.5, 81.4, JAA["balloons"][0], JAA["balloons"][1], s=1.0),
           D("bunting", 59.6, 81.4, 0, 40, w=1960, n=11)]
    # verse 2 (her), doorway
    dd += [D("footprints", 82.0, 84.4, 1250, 880, s=1.3, n=6, step=78, c="#ffd6e0", fstagger=0.25),
           D("stophand", 82.3, 84.4, 1520, 330, s=1.2),
           D("eyes", 84.6, 89.3, 1500, 250, pts=[[-150, -40], [200, -90], [330, 140]]),
           D("dad", 92.2, 96.0, 1560, 320, s=1.1),
           D("hearts", 96.1, 99.5, 1520, 420, s=0.8, c="#ffc2d1"),
           D("mangalsutra", 99.7, 103.1, 1560, 330, s=1.0)]
    dd += chorus([103.2, 106.6, 108.5, 110.8], 113.9)
    # lamps, echo line
    dd += [D("glints", 115.0, 134.4, LAMP["glint"][0], LAMP["glint"][1], s=1.2, pts=[[0, 0, 16], [90, 30, 10], [-80, 40, 11], [40, -60, 9]])]
    # bridge, chariot
    dd += [D("glints", 137.4, 148.0, 890, 96, s=1.3, c="#ffd76a"),
           D("bangles", 141.1, 145.4, 1720, 470, s=0.9),
           D("hands", 145.5, 148.1, 1560, 470, s=0.8, c="#fff3d6", c2="#ffc531")]
    dd += chorus([148.2, 150.9, 152.8, 155.3], 158.5, maxi=True)
    return {"theme": "ilkal", "title": "ಇಳಕಲ್ ಸೀರಿ ಹುಡುಗಿ", "duration": 182.92, "lyr": L_hero, "photos": ph, "doodles": dd,
            "pop_words": {"ಢಮ": [1.4, 1.82]},
            "band": {"pulse": [[48.0, 58.8], [59.0, 81.5], [103.2, 113.9], [114.0, 134.5], [148.2, 158.5]], "min": 0.7},
            "mark_bottom": 80,
            "cards": [{"kind": "weave", "title": "ಇಳಕಲ್ ಸೀರಿ ಹುಡುಗಿ", "at": 0, "end": 28.0, "tat": 1.2, "write": 2.4, "open": 26.0},
                      {"kind": "weave", "title": "ಇಳಕಲ್ ಸೀರಿ ಹುಡುಗಿ", "at": 160.0, "end": 182.92, "tat": 1.6, "write": 2.4, "close": 160.0}],
            "short": {"start": 40.0, "end": 59.0, "focus": 1090, "lyr_y": 1330, "gap": 112, "css": "#vtitle{top:auto;bottom:120px}"}}


# ------------------------------------------------------------------ Kannalle Ondu Kavithe
def kannalle():
    L_hero = {"side": "left", "y": 400, "gap": 118, "maxw": 760}
    L_lake = {"side": "left", "y": 440, "gap": 112, "maxw": 790}
    L_umb = {"side": "right", "y": 600, "gap": 104, "maxw": 470}
    ph = photos([
        ("kn_window", 0, None), ("hero", 22.0, L_hero), ("kn_cafe", 73.0, None), ("kn_lake", 98.3, L_lake),
        ("hero", 125.5, L_hero), ("kn_boat", 153.0, None), ("kn_umbrella", 166.1, L_umb), ("hero", 177.6, L_hero),
        ("kn_window", 199.0, None)])
    dd = []
    # verse 1
    dd += [D("raindrop", 22.3, 28.3, 400, 860, s=1.1),
           D("hearts", 25.5, 28.3, 1450, 430, s=0.7, c="#ff8fa8"),
           D("notes", 28.5, 36.9, 1700, 250, s=1.0, pts=[[0, 0], [70, -50], [-60, -80]]),
           D("flowers", 40.1, 45.6, 600, 760, pts=[[0, 0, 1], [110, 60, .9], [230, 130, 1.1], [-120, -40, .8], [340, 190, 1]])]
    # pre-chorus (her)
    dd += [D("hearts", 45.8, 51.3, 1460, 470, s=0.9, c="#ff5a6e", short={"x": 1340, "y": 430, "s": 0.7})]

    def chorus(l, end):
        return [D("uline", l[1] + 0.3, end, 140, 646, w=640, short={"x": 880, "y": 868, "w": 470}),
                D("hearts", l[3], end, 1460, 470, s=0.8, c="#ff8fa8", short={"x": 1340, "y": 430, "s": 0.6}),
                D("notes", l[4], end, 1700, 250, s=0.9, pts=[[0, 0], [70, -50]], short={"x": 1380, "y": 200, "s": 0.7})]

    dd += chorus([51.4, 54.6, 57.0, 62.9, 65.9, 68.9], 72.8)
    # café interlude: steam heart
    dd += [D("steam", 76.0, 98.0, 905, 520, s=1.2)]
    # verse 2 (her), lake
    dd += [D("smile", 101.3, 109.8, 874, 250, s=0.8, c="#fff3d6"),
           D("clock", 110.1, 120.3, 1720, 560, s=0.9),
           D("twodots", 120.5, 125.4, 560, 900, gap=300)]
    dd += [D("hearts", 125.7, 131.7, 1460, 470, s=0.9, c="#ff5a6e")]
    dd += chorus([131.8, 135.0, 137.5, 143.4, 146.3, 149.4], 153.0)
    # paper boat sails
    dd += [D("boat", 154.0, 166.0, 760, 330, s=1.1, dx=-430, dy=0)]
    # bridge, umbrella night
    dd += [D("constellation", 166.3, 177.6, 1620, 230, s=1.0),
           D("flag", 174.5, 177.6, 300, 560, s=1.0)]
    dd += chorus([177.8, 181.0, 183.5, 189.7, 192.1, 195.4], 199.0)
    return {"theme": "kannalle", "title": "ಕಣ್ಣಲ್ಲೇ ಒಂದು ಕವಿತೆ", "duration": 226.4, "lyr": L_hero, "photos": ph, "doodles": dd,
            "pop_words": {"ಓದುತ್ತಾ": [0.0, 0.9]},
            "particles": [{"kind": "rain", "n": 70, "on": [[0, 51.4], [153.0, 177.8]]},
                          {"kind": "petals", "n": 26, "on": [[51.4, 73.0], [131.8, 153.0], [177.8, 199.0]]}],
            "cards": [{"kind": "paper", "title": "ಕಣ್ಣಲ್ಲೇ ಒಂದು ಕವಿತೆ", "at": 1.0, "end": 15.0, "tat": 1.4, "write": 2.6, "fadein": 0.8, "fadeout": 1.0},
                      {"kind": "paper", "title": "ಕಣ್ಣಲ್ಲೇ ಒಂದು ಕವಿತೆ", "at": 204.0, "end": 226.4, "tat": 1.2, "write": 2.4, "fadein": 1.0}],
            "short": {"start": 45.0, "end": 73.0, "focus": 1140, "lyr_y": 1290, "gap": 116, "css": "#vtitle{top:auto;bottom:110px}"}}


CHAP = json.load(open(os.path.join(HF, "appana-hegalu", "chappal_pts.json"))) if os.path.exists(os.path.join(HF, "appana-hegalu", "chappal_pts.json")) else \
    {"torn": [960, 820], "shirt": [480, 280], "pocket": [1450, 280], "bubble": [960, 160]}
JAA = {"lyr": {"side": "right", "y": 620, "gap": 100, "maxw": 700}, "balloons": [300, 420]}
LAMP = {"lyr": {"side": "right", "y": 620, "gap": 100, "maxw": 700}, "glint": [1500, 300]}
extra = os.path.join(HF, "shared", "plan_points.json")
if os.path.exists(extra):
    e = json.load(open(extra))
    CHAP.update(e.get("chappal", {})); JAA.update(e.get("jaatre", {})); LAMP.update(e.get("lamps", {}))

for folder, fn in (("appana-hegalu", appana), ("ilkal-seeri-hudugi", ilkal), ("kannalle-ondu-kavithe", kannalle)):
    json.dump(fn(), open(os.path.join(HF, folder, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("plan", folder)
