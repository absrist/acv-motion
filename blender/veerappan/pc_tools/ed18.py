import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"chapter12/build_ch12_s04_two-in-front_v1.py",[
('PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); VX','PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["cab_dark"] = ((.16, .17, .15), .975, .42, .0, .85); VX'),
('height=h, look="gang_dark", coll=col, gun=False','height=h, look="cab_dark", coll=col, gun=False'),
('geom=[v for v in b.verts if v.co.z < .46]','geom=[v for v in b.verts if v.co.z < (.38 if abs(v.co.x) > .135 else .46)]'),
])
