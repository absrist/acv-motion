import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('E("GAIN", ".34")','E("GAIN", ".42")'),('E("UP", "5.6")','E("UP", "7")'),('E("PGAIN", ".62")','E("PGAIN", "1.5")'),
('os.environ["TORCHBLEND"]','os.environ.get("TORCHBLEND", os.path.join(V, "renders", "final", "stills", "CH11_S12_until-six_4.blend"))'),
('''  blender -b <base.blend> -y --python still''','''  The frames of the stills shown to the user on 27 Dec (numbers 8 to 14): CAMERA 180, OUT 300, GROUP 75, CROP 420, GUEST 120, TORCH 120, STOP 1 (+ 2 labels: label_on_still_v1.py)
  Bases: renders/final/CH06_S06…, CH06_S39…, CH10_S18… and stills/CH11_S06…; the Mac's packed CH07_S01 v4, CH09_S01 v2, CH09_S03 v4 in renders/from_mac/blend
  blender -b <base.blend> -y --python still'''),
])
