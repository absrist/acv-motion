"""Veerappan CH10 (The Farmhouse): kidnap-route plan schematic, six map beats on one sheet.

Real coordinates (Google / OSM pins from the kidnap research doc), Library map data (DataMeet states, pre-2019
borders; Natural Earth rivers and lakes). A planning sheet, not a final frame: it shows what each map beat
will say and how sure each mark is (solid ring = place on record, dashed = approximate, dots = route nobody
recorded, hatch = area named in reports, grey = version no eyewitness backs).

Run with the ComfyUI venv python (PIL, numpy):
  python -I route_schematic.py <out.png>
"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LIB = "S:/ACViO/Assets/_Channel Assets/Library/05 Maps/"
FT = "S:/ACViO/Assets/_Channel Assets/Fonts/Typewriter/"
OUT = sys.argv[1]

SS = 2                       # supersampling
PW, PH = 960, 560            # map area of one panel (final pixels)
TH, GAP, HEAD, FOOT = 70, 28, 118, 150
COLS, ROWS = 3, 2
SW = COLS * PW + (COLS + 1) * GAP
SH = HEAD + ROWS * (TH + PH) + (ROWS - 1) * GAP + FOOT

RED = (232, 60, 46); WHITE = (236, 232, 222); GREY = (128, 128, 118); DGREY = (78, 80, 72)
BG = (13, 14, 12); WATER = (74, 124, 190); CGREY = (150, 150, 142)


def F(name, size):
    return ImageFont.truetype(FT + name, int(size * SS))


TAG = lambda s: F("SpecialElite-Regular.ttf", s)
TXT = lambda s: F("CourierPrime-Regular.ttf", s)
BLD = lambda s: F("CourierPrime-Bold.ttf", s)

states = json.load(open(LIB + "India (DataMeet)/india-states.geojson", encoding="utf-8"))["features"]
rivers = json.load(open(LIB + "World (Natural Earth, public domain)/ne_10m_rivers_lake_centerlines.geojson", encoding="utf-8"))["features"]
lakes = json.load(open(LIB + "World (Natural Earth, public domain)/ne_10m_lakes.geojson", encoding="utf-8"))["features"]


def sname(p):
    return p.get("ST_NM") or p.get("st_nm") or p.get("NAME_1") or p.get("name") or ""


def rings(g):
    if g is None: return []
    if g["type"] == "Polygon": return g["coordinates"]
    if g["type"] == "MultiPolygon": return [r for poly in g["coordinates"] for r in poly]
    return []


def glines(g):
    if g is None: return []
    if g["type"] == "LineString": return [g["coordinates"]]
    if g["type"] == "MultiLineString": return g["coordinates"]
    return []


# ---- places (lat, lon) ----
PL = {
    "Gajanur": (11.76402, 76.99564),     # Google place "Dr. Rajakumar Old House"
    "Talavadi": (11.7771, 77.0053), "Hasanur": (11.6469, 77.1271), "Dimbam": (11.6233, 77.1290),
    "Bannari": (11.5528, 77.1389), "Sathyamangalam": (11.5524, 77.2654), "Anthiyur": (11.5753, 77.5886),
    "Bhavani": (11.4448, 77.6829), "Erode": (11.3306, 77.7277), "Ammapettai": (11.6198, 77.7426),
    "Mettur": (11.7902, 77.7981), "Boothapadi": (11.6102, 77.7080), "Singampettai": (11.5922, 77.7286),
    "Chamarajanagar": (11.926, 76.940), "HAL": (12.9498, 77.6655), "Jakkur": (13.0779, 77.5976),
    "Mysuru": (12.2958, 76.6394),
}
# area named in the reports (Thalavadi - Thalamalai - Bannari forests); drawn as a zone, never a pin
ZONE = [(11.738, 76.985), (11.732, 77.045), (11.700, 77.100), (11.655, 77.118), (11.600, 77.122),
        (11.572, 77.112), (11.566, 77.060), (11.585, 77.000), (11.630, 76.962), (11.690, 76.958)]
ZONE_S = [(11.640, 77.005), (11.650, 77.112), (11.600, 77.122), (11.572, 77.112), (11.566, 77.060), (11.585, 77.002)]
ROADS = [["Sathyamangalam", "Bannari", "Dimbam", "Hasanur", "Chamarajanagar"],
         ["Erode", "Bhavani", "Ammapettai", "Mettur"]]

EXT_REGION = (76.85, 77.865, 11.28, 11.86)      # lon0, lon1, lat0, lat1 (16:9.3 at this latitude)
EXT_SOUTH = (75.95, 79.63, 11.25, 13.35)


def area_km2(poly):
    lat0 = sum(p[0] for p in poly) / len(poly)
    xy = [((lo - 77) * 111.32 * math.cos(math.radians(lat0)), (la - 11.6) * 111.2) for la, lo in poly]
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]))) / 2


class Panel:
    def __init__(self, ext):
        self.ext = ext
        self.im = Image.new("RGBA", (PW * SS, PH * SS), BG + (255,))
        self.red = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        self.top = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA"); self.dr = ImageDraw.Draw(self.red, "RGBA")
        self.dt = ImageDraw.Draw(self.top, "RGBA")
        self.base()

    def p(self, lat, lon):
        lon0, lon1, lat0, lat1 = self.ext
        return ((lon - lon0) / (lon1 - lon0) * PW * SS, (lat1 - lat) / (lat1 - lat0) * PH * SS)

    def P(self, name):
        return self.p(*PL[name])

    def base(self):
        fills = {"Tamil Nadu": (20, 22, 18), "Karnataka": (15, 16, 13)}
        for f in states:
            for r in rings(f["geometry"]):
                pts = [self.p(la, lo) for lo, la in r]
                if len(pts) > 2: self.d.polygon(pts, fill=fills.get(sname(f["properties"]), (14, 15, 12)))
        for f in states:
            for r in rings(f["geometry"]):
                pts = [self.p(la, lo) for lo, la in r]
                if len(pts) > 2: self.d.line(pts + [pts[0]], fill=(96, 98, 88), width=int(1.6 * SS), joint="curve")
        for f in lakes:
            for r in rings(f["geometry"]):
                pts = [self.p(la, lo) for lo, la in r]
                if len(pts) > 2: self.d.polygon(pts, fill=WATER)
        for f in rivers:
            if (f["properties"].get("name") or "") != "Cauvery": continue
            for ln in glines(f["geometry"]):
                self.d.line([self.p(la, lo) for lo, la in ln], fill=WATER, width=int(3 * SS), joint="curve")
        for rd in ROADS:
            self.d.line([self.P(n) for n in rd], fill=(58, 60, 52), width=int(2 * SS), joint="curve")

    # ---- marks ----
    def town(self, name, dx=8, dy=-22, label=None):
        x, y = self.P(name); r = 3 * SS
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=CGREY)
        self.d.text((x + dx * SS, y + dy * SS), label or name, font=TXT(15), fill=CGREY)

    def ring(self, name_or_pt, r=9, dashed=False, color=RED, layer="red"):
        x, y = self.P(name_or_pt) if isinstance(name_or_pt, str) else self.p(*name_or_pt)
        d = self.dr if layer == "red" else self.d
        R = r * SS
        if dashed:
            for a in range(0, 360, 30):
                d.arc([x - R, y - R, x + R, y + R], a, a + 17, fill=color, width=int(2.4 * SS))
        else:
            d.ellipse([x - R, y - R, x + R, y + R], outline=color, width=int(2.6 * SS))
            d.ellipse([x - 2.6 * SS, y - 2.6 * SS, x + 2.6 * SS, y + 2.6 * SS], fill=color)
        return x, y

    def ellipse_zone(self, lat, lon, a_km, b_km, color=RED):
        x, y = self.p(lat, lon)
        lon0, lon1, lat0, lat1 = self.ext
        sx = PW * SS / ((lon1 - lon0) * 111.32 * math.cos(math.radians(lat)))
        sy = PH * SS / ((lat1 - lat0) * 111.2)
        A, B = b_km * sx, a_km * sy
        for a in range(0, 360, 12):
            self.dr.arc([x - A, y - B, x + A, y + B], a, a + 7, fill=color, width=int(2.2 * SS))

    def dots(self, pts_ll, color=RED, r=2.3, step=10, fade_end=False, layer="red"):
        pts = [self.P(q) if isinstance(q, str) else self.p(*q) for q in pts_ll]
        seg = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in seg]; tot = sum(L)
        d = self.dr if layer == "red" else self.d
        s = 0.0
        while s <= tot:
            acc = 0.0
            for (a, b), l in zip(seg, L):
                if s <= acc + l or (a, b) == seg[-1]:
                    t = 0 if l == 0 else min(1.0, (s - acc) / l)
                    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    break
                acc += l
            al = 255 if not fade_end else int(255 * max(0.0, 1 - (s / tot) ** 1.6))
            R = r * SS
            d.ellipse([x - R, y - R, x + R, y + R], fill=color + (al,))
            s += step * SS

    def hatch(self, poly_ll, alpha=70, spacing=10, edge=150, color=RED):
        poly = [self.p(*q) for q in poly_ll]
        mask = Image.new("L", self.im.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
        lay = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        w, h = self.im.size; s = spacing * SS
        for k in range(-h, w, s):
            dl.line([(k, h), (k + h, 0)], fill=color + (alpha,), width=int(1.6 * SS))
        a = np.minimum(np.array(lay.getchannel("A")), np.array(mask))
        lay.putalpha(Image.fromarray(a))
        self.im.alpha_composite(lay)
        if edge:
            self.d.line(poly + [poly[0]], fill=color + (edge,), width=int(1.8 * SS), joint="curve")

    def dash_poly(self, poly_ll, color=WHITE, alpha=210):
        poly = [self.p(*q) for q in poly_ll] ; poly = poly + [poly[0]]
        for a, b in zip(poly[:-1], poly[1:]):
            l = math.dist(a, b); n = max(1, int(l / (9 * SS)))
            for i in range(0, n, 2):
                t0, t1 = i / n, min(1, (i + 1) / n)
                self.d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                             (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color + (alpha,), width=int(2 * SS))

    def label(self, at, dx, dy, lines, pointer=True, red_first=False, size=16, box=(8, 8, 8, 228)):
        """lines: list of str; at: place name, (lat, lon) or pixel tuple tagged 'px'."""
        if isinstance(at, str): x0, y0 = self.P(at)
        elif len(at) == 3: x0, y0 = at[0] * SS, at[1] * SS
        else: x0, y0 = self.p(*at)
        fonts = [TAG(size + 1) if (i == 0 and red_first) else TXT(size) for i in range(len(lines))]
        bbs = [self.dt.textbbox((0, 0), t, font=f) for t, f in zip(lines, fonts)]
        pad = 7 * SS; lh = [b[3] - b[1] for b in bbs]; gap = 4 * SS
        W = max(b[2] - b[0] for b in bbs) + 2 * pad; H = sum(lh) + gap * (len(lines) - 1) + 2 * pad
        bx = x0 + dx * SS if dx >= 0 else x0 + dx * SS - W
        by = y0 + dy * SS if dy >= 0 else y0 + dy * SS - H
        bx = min(max(bx, 4 * SS), PW * SS - W - 4 * SS); by = min(max(by, 4 * SS), PH * SS - H - 4 * SS)
        if pointer:
            cx, cy = min(max(x0, bx), bx + W), min(max(y0, by), by + H)
            self.dt.line([(x0, y0), (cx, cy)], fill=WHITE + (220,), width=int(1.3 * SS))
            self.dt.ellipse([x0 - 2 * SS, y0 - 2 * SS, x0 + 2 * SS, y0 + 2 * SS], fill=WHITE)
        self.dt.rectangle([bx, by, bx + W, by + H], fill=box, outline=(222, 218, 208), width=int(1.4 * SS))
        yy = by + pad
        for i, (t, f, b) in enumerate(zip(lines, fonts, bbs)):
            self.dt.text((bx + pad - b[0], yy - b[1]), t, font=f, fill=RED if (i == 0 and red_first) else WHITE)
            yy += lh[i] + gap

    def state_name(self, txt, lat, lon):
        x, y = self.p(lat, lon)
        self.d.text((x, y), " ".join(txt), font=TAG(18), fill=(104, 106, 96), anchor="mm")

    def edge_arrow(self, side, pos, lines, size=15):
        W, H = PW * SS, PH * SS; a = 10 * SS
        if side == "top":
            x = pos * SS; tri = [(x, 4 * SS), (x - a, 4 * SS + a * 1.4), (x + a, 4 * SS + a * 1.4)]
            self.dr.polygon(tri, fill=RED); self.label((pos, 4 + 16, 0), 14, 4, lines, pointer=False, size=size)
        elif side == "right":
            y = pos * SS; tri = [(W - 4 * SS, y), (W - 4 * SS - a * 1.4, y - a), (W - 4 * SS - a * 1.4, y + a)]
            self.dr.polygon(tri, fill=RED); self.label((PW - 22, pos, 0), -2, 12, lines, pointer=False, size=size)
        elif side == "bottom":
            x = pos * SS; tri = [(x, H - 4 * SS), (x - a, H - 4 * SS - a * 1.4), (x + a, H - 4 * SS - a * 1.4)]
            self.dr.polygon(tri, fill=(150, 150, 142)); self.label((pos, PH - 22, 0), 14, -2, lines, pointer=False, size=size)

    def finish(self):
        glow = self.red.filter(ImageFilter.GaussianBlur(4 * SS))
        self.im.alpha_composite(glow); self.im.alpha_composite(self.red); self.im.alpha_composite(self.top)
        return self.im


def region_panel():
    pn = Panel(EXT_REGION)
    pn.state_name("KARNATAKA", 11.835, 77.10); pn.state_name("TAMIL NADU", 11.43, 77.33)
    for t in ("Talavadi", "Hasanur", "Sathyamangalam", "Bhavani", "Mettur", "Ammapettai"):
        pn.town(t)
    pn.town("Erode", 10, -8)
    return pn


panels = []

# 1 ---- the night
pn = region_panel(); pn.hatch(ZONE, alpha=26, edge=70)
pn.dots(["Gajanur", (11.748, 77.003), (11.722, 77.012), (11.695, 77.030), (11.668, 77.040)], fade_end=True)
pn.ring("Gajanur", 10)
pn.label("Gajanur", 34, -44, ["OLD HOUSE, DODDA GAJANUR", "taken from here, about 9 pm", "the new house across the road"], red_first=True)
pn.label((11.700, 77.030), 40, 18, ["about 10 km in about 4 hours (press)", "direction not recorded: the dots fade"])
pn.ring("Dimbam", 7)
pn.label("Dimbam", 30, 26, ["DIMBAM, 22 km from the farm", "both STF chiefs here that night,", "on a tip about a temple visit"], red_first=True)
pn.edge_arrow("top", 470, ["to Bengaluru, about 200 km by road:", "Parvathamma is driven there that night"])
panels.append((pn, "DAY 1 \u00b7 SUN 30 JUL 2000", "The night: taken from the old house, walked into the dark"))

# 2 ---- held
pn = region_panel(); pn.hatch(ZONE, alpha=80, edge=170)
pn.dash_poly(ZONE_S, color=WHITE, alpha=200)
pn.dots(["Talavadi", (11.752, 77.022), (11.728, 77.040), (11.712, 77.052)])
pn.ring("Gajanur", 6, layer="red")
pn.label("Talavadi", 60, -40, ["2 AUG: GOPAL WALKS IN FROM TALAVADI", "trip 1 of 6; 24 km of zigzags to a camp", "8 km from the road"], red_first=True)
pn.label((11.665, 77.040), 70, 40, ["THALAVADI - THALAMALAI FORESTS", "camps moved 50 to 80 times", "(accounts differ); no camp was ever pinned"], red_first=True)
pn.label((11.575, 77.080), 60, 24, ["OUR READING", "by Oct-Nov the camps were near the", "southern edge, close to roads (3 clues)"], red_first=True)
panels.append((pn, "DAYS 1 - 108", "Held: an area, never a pin"))

# 3 ---- Nagappa, day 60
pn = region_panel(); pn.hatch(ZONE, alpha=40, edge=110)
pn.dots([(11.690, 77.035), (11.735, 77.020), "Talavadi", "Gajanur"])
pn.dots([(11.610, 77.090), (11.575, 77.120), "Bannari"])
pn.dots(["Bannari", (11.640, 77.095), (11.720, 77.030), "Gajanur"], color=(200, 60, 50), r=1.7, step=12)
pn.ring("Gajanur", 10); pn.ring("Bannari", 7, dashed=True)
pn.label("Gajanur", 34, -44, ["28 SEP, ABOUT 5 PM", "Nagappa collapses at the farmhouse (firm)"], red_first=True)
pn.label((11.725, 77.022), 64, -6, ["A \u00b7 HIS FIRST ACCOUNT", "out at 2 am, about 15 hours on foot", "to Talavadi; no moon that night"], red_first=True)
pn.label("Bannari", 30, 20, ["B \u00b7 LATER CLAIMS", "10+ hours to Bannari, then by road", "(the DGP said checks showed them untrue)"], red_first=True)
panels.append((pn, "DAY 60 \u00b7 WED 27 SEP 2000", "Nagappa gets out: how is disputed"))

# 4 ---- Govindaraj, day 79
pn = region_panel(); pn.hatch(ZONE, alpha=40, edge=110)
pn.dots([(11.585, 77.112), (11.470, 77.420), "Erode"])
pn.ring("Erode", 9)
pn.label((11.585, 77.112), 26, 30, ["LEFT THE CAMP ABOUT 5 PM", "to a road on the Tamil Nadu side", "(which road was not reported)"], red_first=True)
pn.label("Erode", -30, -40, ["ERODE, 7.30 PM (firm)", "dinner, then by road to Bengaluru,", "arriving early on 17 Oct"], red_first=True)
pn.label((11.83, 77.42), 0, 0, ["WHO CAME OUT WITH HIM", "A \u00b7 first report: Gopal only", "B \u00b7 his own account: all four emissaries", "OUR READING: B (he was there)"], pointer=False, red_first=True)
panels.append((pn, "DAY 79 \u00b7 MON 16 OCT 2000", "Govindaraj freed for his health"))

# 5 ---- the release, day 108
pn = region_panel(); pn.hatch(ZONE, alpha=40, edge=110)
pn.dots([(11.600, 77.110), (11.580, 77.330), "Anthiyur", (11.600, 77.690)])
pn.dots([(11.582, 77.118), (11.563, 77.134), "Bannari"])
pn.dots(["Bannari", "Sathyamangalam", (11.520, 77.500), (11.585, 77.700)], step=12)
pn.dots([(11.640, 77.112), "Dimbam"], color=(150, 150, 142), r=1.8, step=11, layer="top")
pn.ring("Dimbam", 6, dashed=True, color=(150, 150, 142), layer="top")
pn.ellipse_zone(11.612, 77.716, 9.0, 5.0)
pn.ring("Boothapadi", 7); pn.ring("Singampettai", 7)
pn.label("Anthiyur", -10, -36, ["A \u00b7 handover about 5 pm, 14 Nov;", "Anthiyur about 9 pm (Frontline)"], red_first=False)
pn.label("Bannari", 24, 30, ["B \u00b7 about 5 km on foot after dark,", "then past Bannari by midnight (Frontline)"])
pn.label("Dimbam", -24, -26, ["C \u00b7 FIRST REPORTS, 15 NOV", "Dimbam guesthouse; Coimbatore hospital", "no eyewitness report backs them"], red_first=True, box=(20, 20, 18, 228))
pn.label((11.70, 77.716), -40, -60, ["MUZHIYANUR (not on maps)", "night of 15 Nov; about 10 km from", "Singampettai on the Erode-Mettur road"], red_first=True)
pn.label("Singampettai", 14, 30, ["BOOTHAPADI \u00b7 SINGAMPETTAI", "16 Nov: press meeting, then the", "helicopters from the school ground"], red_first=True)
panels.append((pn, "DAY 108 \u00b7 TUE 14 NOV 2000", "The release: three versions, one night"))

# 6 ---- home
pn = Panel(EXT_SOUTH)
pn.state_name("KARNATAKA", 12.75, 76.55); pn.state_name("TAMIL NADU", 11.62, 78.65)
pn.hatch(ZONE, alpha=90, edge=170)
pn.town("Mysuru", 8, -24, "Mysuru (TADA court and jail)")
pn.ring("Gajanur", 5, color=(150, 150, 142), layer="top")
pn.ring("Singampettai", 7); pn.ring("HAL", 7); pn.ring("Jakkur", 7)
pn.dots(["Singampettai", (12.30, 77.82), "HAL"], step=11)
pn.dots(["HAL", "Jakkur"], step=8)
pn.label("Singampettai", 26, -10, ["SINGAMPETTAI, 16 NOV", "two helicopters, about 150 km north"], red_first=True)
pn.label("HAL", 34, 10, ["HAL AIRPORT, AROUND NOON", "landed here first, to avoid the", "crowds at Jakkur; kissed the ground"], red_first=True)
pn.label("Jakkur", 34, -50, ["JAKKUR, 12.25 PM", "out of the helicopter, home"], red_first=True)
pn.label("Gajanur", -26, 26, ["the farm and the forests"], size=14)
pn.edge_arrow("right", 190, ["Chennai, about 390 km:", "Karunanidhi; Gopal's base"])
panels.append((pn, "THU 16 NOV 2000", "Home: HAL first, then Jakkur"))

# ---- sheet
sheet = Image.new("RGBA", (SW * SS, SH * SS), (7, 7, 6, 255)); ds = ImageDraw.Draw(sheet)
ds.text((GAP * SS, 26 * SS), "CH10 THE FARMHOUSE \u00b7 KIDNAP ROUTE \u00b7 PLAN SCHEMATIC v1", font=TAG(40), fill=RED)
ds.text((GAP * SS, 76 * SS), "Real coordinates; a planning sheet, not a final frame. Every route is dotted: in the 108 days, no path was recorded, only where it began, where it ended and when.",
        font=TXT(19), fill=WHITE)
for i, (pn, t1, t2) in enumerate(panels):
    c, r = i % COLS, i // COLS
    x = GAP + c * (PW + GAP); y = HEAD + r * (TH + PH + GAP)
    ds.text((x * SS, (y + 6) * SS), t1, font=TAG(28), fill=RED)
    ds.text((x * SS, (y + 40) * SS), t2, font=TXT(18), fill=(210, 206, 196))
    im = pn.finish()
    sheet.alpha_composite(im, (x * SS, (y + TH) * SS))
    ds.rectangle([x * SS, (y + TH) * SS, (x + PW) * SS, (y + TH + PH) * SS], outline=(60, 60, 56), width=SS)
# legend
ly = (SH - FOOT + 40) * SS; lx = GAP * SS
def leg(x, sym, txt):
    X = x * SS
    if sym == "ring":
        ds.ellipse([X, ly, X + 18 * SS, ly + 18 * SS], outline=RED, width=int(2.6 * SS))
    elif sym == "dash":
        for a in range(0, 360, 30): ds.arc([X, ly, X + 18 * SS, ly + 18 * SS], a, a + 17, fill=RED, width=int(2.4 * SS))
    elif sym == "dots":
        for k in range(4): ds.ellipse([X + k * 9 * SS, ly + 7 * SS, X + k * 9 * SS + 5 * SS, ly + 12 * SS], fill=RED)
    elif sym == "grey":
        for k in range(4): ds.ellipse([X + k * 9 * SS, ly + 7 * SS, X + k * 9 * SS + 4 * SS, ly + 11 * SS], fill=(150, 150, 142))
    elif sym == "hatch":
        for k in range(0, 26, 6): ds.line([(X + k * SS, ly + 18 * SS), (X + (k + 8) * SS, ly)], fill=RED, width=int(1.6 * SS))
    elif sym == "road":
        ds.line([(X, ly + 9 * SS), (X + 30 * SS, ly + 9 * SS)], fill=(90, 92, 84), width=int(2 * SS))
    elif sym == "water":
        ds.line([(X, ly + 9 * SS), (X + 30 * SS, ly + 9 * SS)], fill=WATER, width=int(3 * SS))
    ds.text((X + 42 * SS, ly - 1 * SS), txt, font=TXT(17), fill=WHITE)
items = [("ring", "place on record"), ("dash", "place approximate / not on maps"), ("dots", "route nobody recorded"),
         ("grey", "version no eyewitness backs"), ("hatch", "area named in reports, no camp pinned")]
xs = [GAP, 330, 760, 1130, 1530]
for (s, t), x in zip(items, xs): leg(x, s, t)
ly += 34 * SS
items2 = [("road", "main roads, drawn straight between towns"), ("water", "the Kaveri and its reservoirs"),
          ("ring", "OUR READING = our inference, labelled as ours")]
for (s, t), x in zip(items2, [GAP, 560, 1130]): leg(x, s, t)
ds.text(((SW - GAP) * SS, (SH - 26) * SS), "Pins: Google Maps / OpenStreetMap \u00b7 borders: DataMeet (pre-2019) \u00b7 river: Natural Earth",
        font=TXT(14), fill=(120, 120, 112), anchor="rs")

sheet = sheet.resize((SW, SH), Image.LANCZOS).convert("RGB")
sheet.save(OUT, quality=92)
print("saved", OUT, sheet.size, "zone km2 %.0f, southern part km2 %.0f" % (area_km2(ZONE), area_km2(ZONE_S)))
