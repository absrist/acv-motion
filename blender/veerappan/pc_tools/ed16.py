import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"chapter12/build_ch12_s03b_two-men_v1.py",[
('inside("in_1", "gang-lungi", 1.50,','inside("in_1", os.environ.get("M1", "gang-lungi"), 1.50,'),
('inside("in_2", "gang-blanket", 1.52,','inside("in_2", os.environ.get("M2", "gang-blanket"), 1.52,'),
('for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1','if os.environ.get("BOX"): sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = (float(q) for q in os.environ["BOX"].split(","))\nfor f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1'),
])
