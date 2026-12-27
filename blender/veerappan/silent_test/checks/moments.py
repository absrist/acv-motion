import os, sys
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); import importlib; V5 = importlib.import_module(os.environ.get("MOD", "silent_test_v6"))
T3, B = V5.T3, V5.B; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
E = [("VI", "M:dance", [(24, "clip second 1")]), ("VI", "M:march", [(334, "the first new street lamp comes on"), (404, "he is in the middle"), (425, "the last lamp")]), ("VI", "M:voice", [(36, "first ring"), (112, "2nd ring series"), (175, "only the light on the wall")]), ("VI", "M:tape", [(1, "start")]),
     ("VII", "M:fire7", [(24, "the string burns")]), ("VII", "M:boxes7", [(24, "sweets")]), ("IX", "M:bstop", [(146, "the bus stands")]), ("IX", "M:bin", [(24, "in the bus")]), ("IX", "M:bpass", [(24, "past the inspector")]), ("IX", "M:sixa", [(50, "lamp 2"), (58, "lamp 3"), (66, "lamp 4"), (74, "lamp 5"), (82, "lamp 6")]), ("IX", "M:fourb", [(44, "lamp 1 goes out"), (52, "lamp 6 goes out")]), ("IX", "M:sixthc", [(70, "the 6th lamp")]),
     ("X", "M:ytorch", [(202, "he stops"), (304, "he begins to turn"), (331, "his light goes out: black"), (367, "the trees come back, nobody there")]), ("XI", "M:mobile2", [(34, "first ring"), (92, "2nd ring"), (150, "3rd ring"), (208, "4th ring")]),
     ("XII", "M:xshuta", [(84, "door 1 shuts"), (90, "door 2 shuts"), (100, "the headlamps come on")]), ("XII", "M:xwait", [(400, "the van stops"), (402, "first rifle up"), (450, "last rifle up"), (708, "the driver gets out")])]
for ch, pic, ev in E:
    prev = None
    for q, e, p, l, nr in T3.segs(ch):
        m = T3.parse(p); prev = T3.Mov(p, e - q, prev) if m and os.path.exists(T3.wc(m[0])) else None
        if p.startswith(pic + "@") and prev:
            print(f"== {ch} {pic} chapter {mm(q)} to {mm(e)}, film {mm(B.start(ch) + q)}; clip from {prev.a:.2f} speed {prev.sp:.2f} | {l[:60]}")
            for f, t in ev:
                x = q + ((f - 1) / 24 - prev.a) / prev.sp; print(f"     {mm(x)}  film {mm(B.start(ch) + x)}  {'(outside)' if not q - .05 <= x <= e + .05 else ''} {t}")
