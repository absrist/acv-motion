"""CH09 S07: the empty courtroom, afternoon (Mac, 26 Dec 2026). The room is the PC's (chapter6/court_v1.py, read as text, that file is not changed), the tied file is from chapter6/office_v1.py. No emblem, no flag, no names; nobody.
  The camera travels along the back of the last bench, the wood passes the lens, turns into the aisle and goes to the lawyers' table: 1 file, tied with string, in the sun
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s07_court_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SIX = os.path.join(VEER, "chapter6"); os.environ["SHOT"] = "TRIAL"; os.environ.setdefault("FB1_FRAMES", "480"); sys.path[:0] = [os.path.join(VEER, "chapter7"), SIX]
src = open(os.path.join(SIX, "court_v1.py")).read(); off = open(os.path.join(SIX, "office_v1.py")).read(); files = off[off.index("CV = [grain("):off.index("def rack(")]
def sw(s, a, b): assert s.count(a) == 1, (a[:60], s.count(a)); return s.replace(a, b)
src = sw(src, 'top=dust_wood()); lint();', 'top=wy);'); src = sw(src, '"JUDGE": ["ACV_ct_chair", "ACV_ct_wood"]}[SHOT]', '"JUDGE": []}.get(SHOT, ["ACV_ct_wood", "ACV_file"])'); src = sw(src, '.get(SHOT, (-18, 14.5))', '.get(SHOT, (E("AZ", "-33"), E("EL", "24")))')
mine = files + '''
import ch07_cam as MV
FX, FY, FA = .16, .86, math.radians(-40); fo = put_file(4, at(FX, FY, .771, FA)); fo.scale = (1.0,) * 3
P_ = (FX - .02, FY - .10, .82)
MV.path(FRAMES, [(0, (-6.42, 3.10, 1.06), (-3.4, 1.55, .93), (-5.86, 2.80, .92), 0, 32), (.30, (-6.38, 1.62, 1.07), (-2.6, .70, .92), (-5.86, 1.35, .92), 0, 32), (.52, (-5.75, .42, 1.09), (-1.4, .62, .88), (-1.6, .7, .85), 0, 32), (.76, (-3.4, .10, 1.12), (.0, .78, .84), P_, 0, 34), (1, (-1.02, -.06, 1.20), (FX + .03, FY - .03, .80), P_, 0, 38)], fstop=E("FST", "2.8"), a=.18, hold=54)
'''
src = sw(src, 'subj = {"NINE"', mine + 'subj = {"NINE"'); __file__ = os.path.join(SIX, "court_v1.py"); exec(compile(src, __file__, "exec"))
