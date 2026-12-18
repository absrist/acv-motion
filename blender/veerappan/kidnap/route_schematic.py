"""Veerappan CH10 (The Farmhouse): kidnap-route plan sheet, real coordinates.

Seven map beats and a key on one sheet, to check the geography and the dispute grammar before any Blender
work. Facts come from the kidnap research doc (Claude Doc rev 16, Markdown copy in 01 Research/Documents);
every label was checked against it. A planning sheet, not a final frame (Look V1 frames come later).

Map data: DataMeet states (pre-2019, CC BY 4.0) and Natural Earth rivers/lakes (public domain) from the
ACVIO Library; the close-up panel uses OpenStreetMap (ODbL) lines saved by the planning step.

Run with the ComfyUI venv python (PIL, numpy):
  python -I route_schematic.py <out.jpg> <kaveri_side_lines.json>
"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LIB = "S:/ACViO/Assets/_Channel Assets/Library/05 Maps/"
FT = "S:/ACViO/Assets/_Channel Assets/Fonts/Typewriter/"
OUT, OSM_LINES = sys.argv[1], sys.argv[2]

SS = 2                       # supersampling
PW, PH = 960, 560            # one panel's map area (final pixels)
TH, GAP, HEAD, FOOT = 74, 28, 128, 44
COLS, ROWS = 4, 2
SW = COLS * PW + (COLS + 1) * GAP
SH = HEAD + ROWS * (TH + PH) + (ROWS - 1) * GAP + FOOT

RED = (232, 60, 46); WHITE = (236, 232, 222); GREY = (150, 150, 142); DIM = (120, 120, 112)
BG = (13, 14, 12); WATER = (74, 124, 190); ROAD = (64, 66, 58)


def F(name, size):
    return ImageFont.truetype(FT + name, int(size * SS))


TAG = lambda s: F("SpecialElite-Regular.ttf", s)
TXT = lambda s: F("CourierPrime-Regular.ttf", s)

states = json.load(open(LIB + "India (DataMeet)/india-states.geojson", encoding="utf-8"))["features"]
rivers = json.load(open(LIB + "World (Natural Earth, public domain)/ne_10m_rivers_lake_centerlines.geojson", encoding="utf-8"))["features"]
lakes = json.load(open(LIB + "World (Natural Earth, public domain)/ne_10m_lakes.geojson", encoding="utf-8"))["features"]
osm = json.load(open(OSM_LINES, encoding="utf-8"))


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


def in_state(lat, lon, name):
    inside = False
    for f in states:
        if sname(f["properties"]) != name: continue
        for r in rings(f["geometry"]):
            j = len(r) - 1
            for i in range(len(r)):
                (xi, yi), (xj, yj) = r[i][:2], r[j][:2]
                if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi:
                    inside = not inside
                j = i
    return inside


# ---- places (lat, lon) ----
PL = {
    "Gajanur": (11.7647, 76.9816),       # research doc pin (Google, checked 18 Dec); the house is not pinned
    "Talavadi": (11.7771, 77.0053), "Hasanur": (11.6469, 77.1271), "Dimbam": (11.6233, 77.1290),
    "Bannari": (11.5528, 77.1389), "Sathyamangalam": (11.5524, 77.2654), "Anthiyur": (11.5753, 77.5886),
    "Bhavani": (11.4448, 77.6829), "Erode": (11.3306, 77.7277), "Ammapettai": (11.6198, 77.7426),
    "Mettur": (11.7902, 77.7981), "Boothapadi": (11.6102, 77.7080), "Singampettai": (11.5922, 77.7286),
    "Nerunjipettai": (11.65426, 77.75847),   # OSM place node
    "HAL": (12.9498, 77.6655), "Jakkur": (13.0779, 77.5976), "Mysuru": (12.2958, 76.6394),
}
# forests named in the reports (Thalavadi - Thalamalai - Bannari): a zone, never a pin
ZONE = [(11.738, 76.990), (11.732, 77.045), (11.700, 77.100), (11.655, 77.118), (11.600, 77.122),
        (11.572, 77.112), (11.566, 77.060), (11.585, 77.005), (11.630, 76.975), (11.690, 76.972)]
ZONE_S = [(11.640, 77.005), (11.650, 77.112), (11.600, 77.122), (11.572, 77.112), (11.566, 77.060), (11.585, 77.008)]
ROADHEAD = (11.598, 77.133)            # Version B: 7-8 km by road before Bannari, on the ghat (approximate)
MUZH = (11.680, 77.7655)               # our reading: where Frontline's two distances meet on the trunk road
ROADS = [["Sathyamangalam", "Bannari", "Dimbam", "Hasanur", (11.926, 76.940)],
         ["Erode", "Bhavani", (11.5536, 77.7182), "Singampettai", "Ammapettai", (11.6491, 77.7568),
          (11.6977, 77.7736), (11.7656, 77.7930), "Mettur"]]

EXT_REGION = (76.85, 77.865, 11.28, 11.86)       # lon0, lon1, lat0, lat1
EXT_KAVERI = (77.64, 77.85, 11.585, 11.705)
EXT_SOUTH = (75.95, 79.63, 11.25, 13.35)

for la, lo in ZONE:
    assert in_state(la, lo, "Tamil Nadu"), ("zone corner outside Tamil Nadu", la, lo)


class Panel:
    def __init__(self, ext, close=False):
        self.ext = ext
        self.im = Image.new("RGBA", (PW * SS, PH * SS), BG + (255,))
        self.red = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        self.top = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA"); self.dr = ImageDraw.Draw(self.red, "RGBA")
        self.dt = ImageDraw.Draw(self.top, "RGBA")
        self.base(close)

    def p(self, lat, lon):
        lon0, lon1, lat0, lat1 = self.ext
        return ((lon - lon0) / (lon1 - lon0) * PW * SS, (lat1 - lat) / (lat1 - lat0) * PH * SS)

    def q(self, a):
        return self.p(*PL[a]) if isinstance(a, str) else self.p(*a)

    def kmpx(self, lat):
        lon0, lon1, lat0, lat1 = self.ext
        return (PW * SS / ((lon1 - lon0) * 111.32 * math.cos(math.radians(lat))), PH * SS / ((lat1 - lat0) * 111.2))

    def base(self, close):
        fills = {"Tamil Nadu": (20, 22, 18), "Karnataka": (15, 16, 13)}
        for f in states:
            for r in rings(f["geometry"]):
                pts = [self.p(la, lo) for lo, la in r]
                if len(pts) > 2: self.d.polygon(pts, fill=fills.get(sname(f["properties"]), (14, 15, 12)))
        for f in states:
            for r in rings(f["geometry"]):
                pts = [self.p(la, lo) for lo, la in r]
                if len(pts) > 2: self.d.line(pts + [pts[0]], fill=(96, 98, 88), width=int(1.6 * SS), joint="curve")
        if close:      # OpenStreetMap lines for the close-up
            for ln in osm["other_main"]:
                self.d.line([self.p(la, lo) for la, lo in ln], fill=(44, 46, 40), width=int(2 * SS), joint="curve")
            for ln in osm["anthiyur_ammapettai"]:
                self.d.line([self.p(la, lo) for la, lo in ln], fill=ROAD, width=int(2.4 * SS), joint="curve")
            for ln in osm["kaveri"]:
                pts = [self.p(la, lo) for la, lo in ln]
                if ln[0] == ln[-1] and len(pts) > 3: self.d.polygon(pts, fill=WATER)
                else: self.d.line(pts, fill=WATER, width=int(5 * SS), joint="curve")
            for ln in osm["trunk"]:
                self.d.line([self.p(la, lo) for la, lo in ln], fill=(98, 100, 90), width=int(3.2 * SS), joint="curve")
            return
        for f in lakes:
            for r in rings(f["geometry"]):
                pts = [self.p(la, lo) for lo, la in r]
                if len(pts) > 2: self.d.polygon(pts, fill=WATER)
        for f in rivers:
            if (f["properties"].get("name") or "") != "Cauvery": continue
            for ln in glines(f["geometry"]):
                self.d.line([self.p(la, lo) for lo, la in ln], fill=WATER, width=int(3 * SS), joint="curve")
        for rd in ROADS:
            self.d.line([self.q(n) for n in rd], fill=ROAD, width=int(2 * SS), joint="curve")

    # ---- marks ----
    def town(self, name, side="r", dy=0, text=None, col=GREY, size=15):
        x, y = self.q(name); r = 3 * SS
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if side == "r": self.d.text((x + 8 * SS, y + dy * SS), text or name, font=TXT(size), fill=col, anchor="lm")
        else: self.d.text((x - 8 * SS, y + dy * SS), text or name, font=TXT(size), fill=col, anchor="rm")

    def ring(self, at, r=9, dashed=False, color=RED, layer="red"):
        x, y = self.q(at)
        d = self.dr if layer == "red" else self.dt
        R = r * SS
        if dashed:
            for a in range(0, 360, 30):
                d.arc([x - R, y - R, x + R, y + R], a, a + 17, fill=color, width=int(2.4 * SS))
        else:
            d.ellipse([x - R, y - R, x + R, y + R], outline=color, width=int(2.6 * SS))
            d.ellipse([x - 2.6 * SS, y - 2.6 * SS, x + 2.6 * SS, y + 2.6 * SS], fill=color)

    def ellipse_zone(self, at, a_km, b_km, color=RED, hatch=True):
        x, y = self.q(at); sx, sy = self.kmpx(self.ext[2] / 2 + self.ext[3] / 2)
        A, B = b_km * sx, a_km * sy
        if hatch:
            lay = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.ellipse([x - A, y - B, x + A, y + B], fill=color + (46,))
            self.im.alpha_composite(lay)
        for a in range(0, 360, 12):
            self.dr.arc([x - A, y - B, x + A, y + B], a, a + 7, fill=color, width=int(2.2 * SS))

    def dots(self, pts_ll, color=RED, r=2.3, step=10, fade=False, layer="red"):
        pts = [self.q(a) for a in pts_ll]
        seg = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in seg]; tot = sum(L)
        d = self.dr if layer == "red" else self.dt
        s = 0.0
        while s <= tot:
            acc = 0.0
            for (a, b), l in zip(seg, L):
                if s <= acc + l or (a, b) == seg[-1]:
                    t = 0 if l == 0 else min(1.0, (s - acc) / l)
                    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    break
                acc += l
            al = 255 if not fade else int(255 * max(0.0, 1 - (s / tot) ** 1.5))
            R = r * SS
            d.ellipse([x - R, y - R, x + R, y + R], fill=color + (al,))
            s += step * SS

    def hatch(self, poly_ll, alpha=70, spacing=10, edge=150, color=RED):
        poly = [self.q(a) for a in poly_ll]
        mask = Image.new("L", self.im.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
        lay = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        w, h = self.im.size; s = spacing * SS
        for k in range(-h, w, s):
            dl.line([(k, h), (k + h, 0)], fill=color + (alpha,), width=int(1.6 * SS))
        lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(mask))))
        self.im.alpha_composite(lay)
        if edge:
            self.d.line(poly + [poly[0]], fill=color + (edge,), width=int(1.8 * SS), joint="curve")

    def dash_poly(self, poly_ll, color=WHITE, alpha=210):
        poly = [self.q(a) for a in poly_ll]; poly = poly + [poly[0]]
        for a, b in zip(poly[:-1], poly[1:]):
            l = math.dist(a, b); n = max(1, int(l / (9 * SS)))
            for i in range(0, n, 2):
                t0, t1 = i / n, min(1, (i + 1) / n)
                self.dt.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                              (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color + (alpha,), width=int(2 * SS))

    def label(self, at, box, lines, title=True, size=16, grey=False):
        """at: place name / (lat, lon) / None; box: (x, y) of the box's top-left corner, panel pixels."""
        fonts = [TAG(size + 1) if (i == 0 and title) else TXT(size) for i in range(len(lines))]
        bbs = [self.dt.textbbox((0, 0), t, font=f) for t, f in zip(lines, fonts)]
        pad = 7 * SS; gap = 4 * SS; lh = [b[3] - b[1] for b in bbs]
        W = max(b[2] - b[0] for b in bbs) + 2 * pad; H = sum(lh) + gap * (len(lines) - 1) + 2 * pad
        bx = min(max(box[0] * SS, 4 * SS), PW * SS - W - 4 * SS); by = min(max(box[1] * SS, 4 * SS), PH * SS - H - 4 * SS)
        if at is not None:
            x0, y0 = self.q(at)
            cx, cy = min(max(x0, bx), bx + W), min(max(y0, by), by + H)
            self.dt.line([(x0, y0), (cx, cy)], fill=WHITE + (210,), width=int(1.3 * SS))
            self.dt.ellipse([x0 - 2 * SS, y0 - 2 * SS, x0 + 2 * SS, y0 + 2 * SS], fill=WHITE)
        self.dt.rectangle([bx, by, bx + W, by + H], fill=(8, 8, 8, 232), outline=GREY if grey else (222, 218, 208), width=int(1.4 * SS))
        yy = by + pad
        for i, (t, f, b) in enumerate(zip(lines, fonts, bbs)):
            if i == 0 and title: col = (176, 176, 168) if grey else RED
            else: col = (186, 186, 178) if grey else WHITE
            self.dt.text((bx + pad - b[0], yy - b[1]), t, font=f, fill=col)
            yy += lh[i] + gap
        assert bx + W <= PW * SS and by + H <= PH * SS, ("label does not fit", lines[0])

    def state_name(self, txt, lat, lon, st):
        assert in_state(lat, lon, st), ("state label outside its state", txt, lat, lon)
        x, y = self.p(lat, lon)
        self.d.text((x, y), " ".join(txt), font=TAG(18), fill=(104, 106, 96), anchor="mm")

    def arrow(self, x, y, direction, color=RED):
        a = 10 * SS; X, Y = x * SS, y * SS
        tri = {"up": [(X, Y), (X - a, Y + a * 1.4), (X + a, Y + a * 1.4)],
               "right": [(X, Y), (X - a * 1.4, Y - a), (X - a * 1.4, Y + a)],
               "down": [(X, Y), (X - a, Y - a * 1.4), (X + a, Y - a * 1.4)],
               "left": [(X, Y), (X + a * 1.4, Y - a), (X + a * 1.4, Y + a)]}[direction]
        (self.dr if color == RED else self.dt).polygon(tri, fill=color)

    def finish(self):
        glow = self.red.filter(ImageFilter.GaussianBlur(4 * SS))
        self.im.alpha_composite(glow); self.im.alpha_composite(self.red); self.im.alpha_composite(self.top)
        return self.im


def region_panel(towns=("Sathyamangalam", "Bhavani", "Mettur", "Ammapettai"), zone_alpha=34, zone_edge=100):
    pn = Panel(EXT_REGION)
    pn.state_name("KARNATAKA", 11.845, 76.93, "Karnataka"); pn.state_name("TAMIL NADU", 11.36, 77.10, "Tamil Nadu")
    for t in towns: pn.town(t)
    pn.town("Erode", "r", 0)
    pn.hatch(ZONE, alpha=zone_alpha, edge=zone_edge)
    return pn


panels = []

# 1 ---- the night
pn = region_panel(); pn.town("Hasanur", "l")
pn.dots(["Gajanur", (11.745, 76.995), (11.720, 77.005), (11.692, 77.020), (11.665, 77.030)], fade=True)
pn.ring("Gajanur", 10); pn.ring("Dimbam", 7)
pn.arrow(166, 4, "up")
pn.label(None, (182, 6), ["TO BENGALURU, ABOUT 200 KM BY ROAD", "Parvathamma is driven there that night"])
pn.label("Gajanur", (300, 70), ["HIS FARM, DODDA GAJANUR", "taken between 8.30 and 9.30 pm,", "in rain, on a moonless night;", "the house itself is not pinned yet"])
pn.label((11.705, 77.012), (300, 186), ["ABOUT 10 KM IN ABOUT 4 HOURS (press)", "the way they went was never recorded,", "so the line fades into the forest"])
pn.label("Dimbam", (330, 292), ["DIMBAM: BOTH STF CHIEFS, TILL MIDNIGHT", "55 km away (Frontline), on a tip that", "Veerappan would visit a temple there.", "Was the tip planted? No record says."])
panels.append((pn, "DAY 1 \u00b7 SUN 30 JUL 2000", "The night: taken from the farm, walked into the forest"))

# 2 ---- held
pn = region_panel(zone_alpha=84, zone_edge=170); pn.town("Talavadi", "l", -10); pn.town("Hasanur", "r")
pn.dash_poly(ZONE_S)
pn.dots(["Talavadi", (11.752, 77.020), (11.727, 77.035), (11.700, 77.046)], fade=True)
pn.ring("Gajanur", 5)
pn.label("Talavadi", (300, 28), ["2 AUG, 6.30 AM: MISSION 1 OF 6", "R. R. Gopal walks in from Talavadi:", "about 20 km on foot, then days in a hut"])
pn.label(None, (300, 128), ["16-24 AUG: MISSION 2", "a 24 km zigzag to a camp", "only 8 km from the road"])
pn.label((11.668, 77.035), (330, 222), ["THALAVADI - THALAMALAI FORESTS", "camps moved 50 to 80 times (accounts", "differ); no camp spot was made public"])
pn.label((11.600, 77.075), (330, 322), ["OUR READING", "by Oct-Nov the camps seem nearer the", "southern edge, close to roads", "(3 data points, not a record)"])
panels.append((pn, "DAYS 1 - 108", "Held: an area, never a pin"))

# 3 ---- Nagappa
pn = region_panel(); pn.town("Talavadi", "l", -10); pn.town("Hasanur", "l"); pn.town("Bannari", "l", 12)
pn.dots([(11.672, 77.035), (11.720, 77.018), "Talavadi", "Gajanur"])
pn.dots([(11.625, 77.085), (11.585, 77.124), "Bannari"])
pn.ring("Gajanur", 10)
pn.label("Gajanur", (300, 40), ["28 SEP, ABOUT 5 PM (firm)", "Nagappa collapses at the farmhouse,", "clothes torn; says Rajkumar is safe"])
pn.label((11.720, 77.018), (330, 150), ["A \u00b7 HIS ACCOUNT (Rediff, 28 Sep)", "slipped away at 2 am, no moon;", "about 15 hours on foot to Talavadi"])
pn.label("Bannari", (330, 300), ["B \u00b7 AS THE DGP REPORTED (30 Sep)", "10+ hours on foot to Bannari, money", "there, then by road to Gajanur;", "the DGP doubted his statements"])
panels.append((pn, "DAYS 60 - 61 \u00b7 NIGHT OF 27 - 28 SEP 2000", "Nagappa gets out: how is disputed"))

# 4 ---- Govindaraj
pn = region_panel()
pn.dots([(11.590, 77.118), (11.530, 77.300), (11.430, 77.520), "Erode"])
pn.ring("Erode", 9)
pn.label((11.590, 77.118), (20, 380), ["16 OCT, ABOUT 5 PM", "left the camp with the emissaries,", "for a road (which one wasn't reported)"])
pn.label("Erode", (420, 452), ["ERODE, 7.30 PM (firm)", "dinner, then by road to Bengaluru,", "arriving early on 17 Oct"])
pn.label(None, (540, 20), ["WHO CAME OUT WITH HIM", "A \u00b7 first report: Gopal only", "B \u00b7 Govindaraj: all four emissaries", "OUR READING: B, his own account"])
pn.label((11.590, 77.118), (300, 150), ["OUR READING", "5 pm at the camp, 7.30 pm in Erode,", "about 70 km from the forest's edge:", "the camp was close to a road"])
panels.append((pn, "DAY 79 \u00b7 MON 16 OCT 2000", "Govindaraj is freed for his health"))

# 5 ---- the release, three versions
pn = region_panel(towns=("Sathyamangalam", "Bhavani", "Mettur")); pn.town("Bannari", "l", 12)
pn.dots([(11.640, 77.112), "Dimbam", (11.420, 77.480), "Erode", (11.30, 77.30), (11.287, 77.00)], color=GREY, r=1.8, step=12, layer="top")
pn.ring("Dimbam", 7, dashed=True, color=GREY, layer="top")
pn.arrow(100, 556, "down", color=GREY)
pn.dots([(11.625, 77.118), "Anthiyur", "Ammapettai", MUZH])
pn.dots([(11.612, 77.100), ROADHEAD])
pn.dots([ROADHEAD, "Bannari", "Sathyamangalam", (11.500, 77.480)], step=12, fade=True)
pn.ring(ROADHEAD, 6, dashed=True); pn.ring("Anthiyur", 7)
pn.ellipse_zone(MUZH, 2.3, 1.3)
pn.label("Anthiyur", (440, 318), ["A \u00b7 HANDOVER ABOUT 5 PM, 14 NOV", "reached Anthiyur about 9 pm, then", "a night at Muzhiyanur (Frontline)"])
pn.label(ROADHEAD, (20, 372), ["B \u00b7 5 KM ON FOOT AFTER DARK", "to a road-head, then 7-8 km by", "vehicle, past Bannari by midnight;", "then Muzhiyanur (Frontline)"])
pn.label("Dimbam", (300, 112), ["C \u00b7 FIRST REPORTS, 15 NOV", "a guesthouse at Dimbam, then Erode,", "a Coimbatore hospital, a helicopter", "from there; no eyewitness report", "we found backs it"], grey=True)
pn.label(None, (118, 516), ["C: to Coimbatore"], title=False, size=14, grey=True)
pn.label(MUZH, (520, 20), ["MUZHIYANUR, 15 NOV", "A and B both end here; it is on", "no map (close-up: next panel)"])
panels.append((pn, "DAY 108 \u00b7 TUE 14 NOV 2000", "The release: three versions of one night"))

# 6 ---- close-up: the Kaveri side
pn = Panel(EXT_KAVERI, close=True)
pn.town("Ammapettai", "l"); pn.town("Nerunjipettai", "l")
pn.d.text(pn.p(11.640, 77.792), "KAVERI", font=TAG(17), fill=WATER, anchor="mm")
pn.dots(["Singampettai", (11.705, 77.7286)], step=11)
pn.arrow(405, 2, "up")
pn.arrow(4, 520, "left")
pn.ellipse_zone(MUZH, 2.3, 1.2)
pn.ring("Boothapadi", 9); pn.ring("Singampettai", 9)
pn.label(MUZH, (20, 20), ["MUZHIYANUR: ON NO MAP", "Frontline: on the Erode-Mettur road,", "45 km from Erode, 10 km from", "Singampettai. OUR READING: the two", "distances meet here, by Nerunjipettai"])
pn.label("Boothapadi", (40, 238), ["BOOTHAPADI", "its panchayat president hosted him", "(Frontline, B); 16 Nov: press meeting", "at its TMC leader's house (Rediff)"])
pn.label("Singampettai", (580, 420), ["SINGAMPETTAI, 16 NOV", "helicopters from the Higher Secondary", "School ground (Frontline)"])
pn.label(None, (430, 4), ["TO BENGALURU, ABOUT 150 KM"], title=False, size=14)
pn.label(None, (30, 476), ["A: from Anthiyur, 13 km west"], title=False, size=14)
pn.label(None, (640, 518), ["grey line: the Erode-Mettur road (OSM)"], title=False, size=13)
panels.append((pn, "15 - 16 NOV \u00b7 CLOSE-UP", "The Kaveri side: Muzhiyanur, Boothapadi, Singampettai"))

# 7 ---- home
pn = Panel(EXT_SOUTH)
pn.state_name("KARNATAKA", 12.05, 76.25, "Karnataka"); pn.state_name("TAMIL NADU", 11.42, 78.95, "Tamil Nadu")
pn.hatch(ZONE, alpha=90, edge=170)
pn.town("Mysuru", "r", -12, "Mysuru: TADA court and jail")
pn.ring("Gajanur", 5, color=GREY, layer="top")
pn.ring("Singampettai", 7); pn.ring("HAL", 7); pn.ring("Jakkur", 7)
pn.dots(["Singampettai", (12.30, 77.75), "HAL"], step=11)
pn.dots(["HAL", "Jakkur"], step=7)
pn.arrow(956, 71, "right")
pn.label("Jakkur", (40, 18), ["JAKKUR AERODROME, 12.25 PM", "the family objected to HAL, so he", "flew on and stepped out here"])
pn.label("HAL", (40, 118), ["HAL AIRPORT, AROUND NOON", "landed here first: the government", "wanted to avoid chaos at Jakkur.", "He knelt and kissed the ground."])
pn.label("Singampettai", (530, 420), ["SINGAMPETTAI, 16 NOV", "two helicopters, about 150 km north"])
pn.label(None, (600, 96), ["CHENNAI, ABOUT 390 KM", "Gopal's base; Karunanidhi", "got the tapes there"])
pn.label("Gajanur", (40, 470), ["the farm and the forests"], title=False, size=14)
panels.append((pn, "THU 16 NOV 2000", "Home: HAL first, then Jakkur"))

# 8 ---- key
key = Image.new("RGBA", (PW * SS, PH * SS), (10, 10, 9, 255)); dk = ImageDraw.Draw(key, "RGBA")
dk.text((22 * SS, 20 * SS), "KEY", font=TAG(24), fill=RED)
rows = [("ring", "place on record (town or village; a house only if we say so)"),
        ("dash", "approximate place (a road-head, a guesthouse)"),
        ("zone", "a place on no map: our reading of where"),
        ("hatch", "forests named in reports; no camp spot made public"),
        ("dots", "a route nobody recorded: start, end and time only"),
        ("fade", "the direction is unknown too, so it fades"),
        ("grey", "a version no eyewitness report backs"),
        ("ours", "OUR READING = our inference, always labelled")]
y = 64
for sym, txt in rows:
    X, Y = 26 * SS, y * SS
    if sym == "ring":
        dk.ellipse([X, Y, X + 18 * SS, Y + 18 * SS], outline=RED, width=int(2.6 * SS)); dk.ellipse([X + 6.4 * SS, Y + 6.4 * SS, X + 11.6 * SS, Y + 11.6 * SS], fill=RED)
    elif sym == "dash":
        for a in range(0, 360, 30): dk.arc([X, Y, X + 18 * SS, Y + 18 * SS], a, a + 17, fill=RED, width=int(2.4 * SS))
    elif sym == "zone":
        for a in range(0, 360, 24): dk.arc([X - 4 * SS, Y + 2 * SS, X + 26 * SS, Y + 16 * SS], a, a + 12, fill=RED, width=int(2 * SS))
    elif sym == "hatch":
        for k in range(0, 26, 6): dk.line([(X + k * SS, Y + 18 * SS), (X + (k + 8) * SS, Y)], fill=RED, width=int(1.6 * SS))
    elif sym in ("dots", "fade", "grey"):
        for k in range(5):
            al = 255 if sym != "fade" else int(255 * (1 - k / 5))
            col = (GREY if sym == "grey" else RED) + (al,)
            dk.ellipse([X + k * 8 * SS, Y + 7 * SS, X + k * 8 * SS + 5 * SS, Y + 12 * SS], fill=col)
    elif sym == "ours":
        dk.text((X - 2 * SS, Y + 9 * SS), "OURS", font=TAG(14), fill=RED, anchor="lm")
    dk.text((X + 58 * SS, Y + 9 * SS), txt, font=TXT(16), fill=WHITE, anchor="lm")
    y += 31
dk.text((22 * SS, (y + 8) * SS), "THE CLOCK", font=TAG(22), fill=RED)
y += 44
clock = [("Sun 30 Jul", "the night", "DAY 1", "1,541"), ("Wed 2 Aug", "mission 1 goes in", "DAY 4", "1,538"),
         ("Thu 28 Sep", "Nagappa at the farm", "DAY 61", "1,481"), ("Mon 16 Oct", "Govindaraj out", "DAY 79", "1,463"),
         ("Tue 14 Nov", "released", "DAY 108", "1,434"), ("Thu 16 Nov", "home", "", "1,432")]
dk.text((26 * SS, y * SS), "date 2000      beat                  of 108     days left*", font=TXT(15), fill=GREY)
y += 26
for a, b, c, d_ in clock:
    dk.text((26 * SS, y * SS), f"{a:<15}{b:<22}{c:<11}{d_}", font=TXT(15), fill=WHITE)
    y += 23
dk.text((26 * SS, (y + 6) * SS), "* Look V1 countdown to 18 Oct 2004", font=TXT(13), fill=GREY)
panels.append((key, "KEY", "How sure each mark is, and the clock"))

# ---- sheet
sheet = Image.new("RGBA", (SW * SS, SH * SS), (7, 7, 6, 255)); ds = ImageDraw.Draw(sheet)
ds.text((GAP * SS, 26 * SS), "CH10 THE FARMHOUSE \u00b7 KIDNAP ROUTE \u00b7 PLAN SHEET v1", font=TAG(42), fill=RED)
ds.text((GAP * SS, 80 * SS), "Real coordinates; a planning sheet, not a final frame. Every route is dotted: in the 108 days no path was "
        "recorded, only where each journey began, where it ended and when. Facts: the kidnap research doc (rev 16).",
        font=TXT(19), fill=WHITE)
for i, (pn, t1, t2) in enumerate(panels):
    c, r = i % COLS, i // COLS
    x = GAP + c * (PW + GAP); y = HEAD + r * (TH + PH + GAP)
    ds.text((x * SS, (y + 6) * SS), t1, font=TAG(28), fill=RED)
    ds.text((x * SS, (y + 42) * SS), t2, font=TXT(18), fill=(210, 206, 196))
    im = pn.finish() if isinstance(pn, Panel) else pn
    sheet.alpha_composite(im, (x * SS, (y + TH) * SS))
    ds.rectangle([x * SS, (y + TH) * SS, (x + PW) * SS, (y + TH + PH) * SS], outline=(60, 60, 56), width=SS)
ds.text(((SW - GAP) * SS, (SH - 16) * SS), "Pins: Google Maps / OpenStreetMap (ODbL) \u00b7 borders: DataMeet (pre-2019) \u00b7 "
        "rivers: Natural Earth; close-up roads and river: OpenStreetMap", font=TXT(14), fill=DIM, anchor="rs")

sheet = sheet.resize((SW, SH), Image.LANCZOS).convert("RGB")
sheet.save(OUT, quality=92)
print("saved", OUT, sheet.size)
