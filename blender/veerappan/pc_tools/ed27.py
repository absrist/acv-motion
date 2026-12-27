import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('PP.LOOKS["police"] = ((.30, .33, .27), .80, .62, .0, .85);','PP.LOOKS["police"] = ((.30, .33, .27), .80, E("PGAIN", ".62"), .0, .85);'),
('"police", E("VX_", ".42") + .84, y0 - .20, .30, True)','"police", E("VX_", ".42") + E("RX_", ".50"), y0 - E("RY_", ".40"), .30, True)'),
('f = walker(n, kind, h, lk, x, y, x * .5 + .1, -3.2, F0, E("SP", ".80"), ph, gun)','f = walker(n, kind, h, lk, x, y, x - .10, -3.2, F0, E("SP", ".80"), ph, gun)'),
('E("PH", ".10"), path=px)','E("PH", ".10"), path=px); only_him(v, "last_light", (-1.8, 2.2, 2.7), E("RIM", "10"), 1.2, (1.0, .82, .66)); only_him(v, "sky_back", (1.2, -2.6, 2.8), E("BACK", "5"), 1.4, (.80, .93, .92))'),
])
