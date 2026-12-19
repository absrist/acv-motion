"""GHSL built-up surface, 1975-2020 every 5 years, cropped to the Bengaluru master box (2026-12-19).

  <ComfyUI venv python> -I prep_ghsl.py

Source: European Commission JRC, GHS-BUILT-S R2023A (3 arc-sec, ~92 m), CC BY 4.0: credit in the description
("GHSL: Pesaresi & Politis 2023, European Commission JRC"). Tiles R8_C26 in terrain/data/ghsl/zips.
Writes terrain/data/ghsl/blr_ghsl.npz: built (10, H, W) uint16 = m2 of built surface per cell, epochs, lat/lon of the
grid (row 0 = north), and 'byr' (H, W) float32 = the year the cell first passed BUILT_M2 of built surface
(<= 1975 cells get 1950-1973, never-built cells get 2021-2026; a random year inside each 5-year step).
"""
import glob, os, zipfile
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data", "ghsl")
EP = [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020]
LAT0, LAT1, LON0, LON1 = 12.15, 13.25, 77.05, 77.90           # a little bigger than the master box
TLON, TLAT, RES = 69.9920830785043, 19.099583459366997, 0.0008333333300326821
BUILT_M2 = 1100.0                                              # ~13% of a cell built = "built" (tuned so 1973 ~ 8%)

c0, c1 = int((LON0 - TLON) / RES), int((LON1 - TLON) / RES); r0, r1 = int((TLAT - LAT1) / RES), int((TLAT - LAT0) / RES)
stack = []
for e in EP:
    tifs = glob.glob(os.path.join(D, "e%d" % e, "*.tif"))
    if not tifs:
        z = zipfile.ZipFile(os.path.join(D, "zips", "e%d_R8_C26.zip" % e)); z.extractall(os.path.join(D, "e%d" % e))
        tifs = glob.glob(os.path.join(D, "e%d" % e, "*.tif"))
    im = Image.open(tifs[0]); stack.append(np.asarray(im.crop((c0, r0, c1, r1)), np.uint16)); print(e, stack[-1].shape, flush=True)
built = np.stack(stack)
rng = np.random.default_rng(11)
first = np.full(built.shape[1:], -1, np.int32)
for i in range(len(EP) - 1, -1, -1):
    first[built[i] >= BUILT_M2] = i
byr = np.where(first < 0, 2021 + rng.random(first.shape) * 5,
      np.where(first == 0, 1950 + rng.random(first.shape) * 23, np.array(EP)[np.maximum(first, 0)] - rng.random(first.shape) * 5))
lats = TLAT - (np.arange(r0, r1) + 0.5) * RES; lons = TLON + (np.arange(c0, c1) + 0.5) * RES
# Timing calibrated to the film's measurement (Ramachandra et al. 2023, Table 5, built share of the BBMP area:
# 1973 8.05, 1999 35.51, 2005 48.52, 2014 69.42, 2022 86.63 %). GHSL gives the ORDER in which places were built
# (first epoch over the threshold, denser cells first); the years come from the paper's curve over the central city.
core = (np.abs(lats[:, None] - 12.97) < 0.12) & (np.abs(lons[None, :] - 77.59) < 0.13)
dens = built[-1].astype(np.float32) / max(1.0, float(built[-1].max()))
score = np.where(first < 0, 10.0, first.astype(np.float32)) + (1.0 - dens) * 0.99
qs = np.sort(score[core]); pct = np.searchsorted(qs, score) / len(qs)
byr = np.interp(pct, [0, 0.0805, 0.3551, 0.4852, 0.6942, 0.8663, 1.0], [1930, 1973, 1999, 2005, 2014, 2022, 2030])
byr = byr + (rng.random(byr.shape) - 0.5) * 1.2
np.savez_compressed(os.path.join(D, "blr_ghsl.npz"), built=built, epochs=np.array(EP), lats=lats, lons=lons, byr=byr.astype(np.float32))
# check against the film's numbers (IISc study: 8% in 1973, 87% in 2022, over the city area)
for y in (1973, 1990, 2000, 2010, 2022):
    print(y, "built share in the central 26 x 28 km:", round(float(((byr <= y) & core).sum() / core.sum()) * 100, 1), "%")
