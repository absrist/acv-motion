import os, glob, hashlib
L = [l.rstrip("\n").split("\t") for l in open("can_go.tsv", encoding="utf8") if l.count("\t") >= 2]; go = {p.replace("\\", "/").lower() for g, p, s in L}
W = [p.replace("\\", "/") for g, p, s in L if "claude-memory" in p.lower() or "raw takes" in p.lower() or p.lower().endswith((".wav", ".prproj", ".flp", ".mp3", ".aac", ".m4a", ".aup4"))]
F = "S:/ACViO/Veerappan - The Man The Forest Hid/"; T = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/"; H = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest(); P = collections = {}
for r in (F + "05 Videos/Graphics/Flashback switch", F + "06 Sounds", F + "06 Sound", F + "07 Music", F + "04 Voiceover", T + "motion/acv-remotion/public", T + "motion/hf-veerappan"):
    for d, _, fs in os.walk(r):
        for f in fs:
            if f.lower().endswith((".wav", ".mp3", ".m4a")): q = d.replace("\\", "/") + "/" + f; P.setdefault(os.path.getsize(q), []).append(q)
for p in W:
    s = os.path.getsize(p); c = [q for q in P.get(s, []) if q.lower() not in go and H(q) == H(p)]; print(os.path.relpath(p, "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad").replace("\\", "/"), "%.1f MB" % (s / 1e6), "->", c[0][-90:] if c else "NO SAME FILE FOUND")
V = T + "motion/blender/veerappan/"
for k in ("CH03_S03_forest-road", "CH12_S04_cab-with-men", "INTRO_S04b_farm-people", "INTRO_S07", "CH07_S03_camp-first-light", "CH07_S07_press-table", "CH09_S02_force-camp", "CH09_S04_camp-waits", "CH09_S05_notebook", "CH12_S03_village-edge"):
    a = [p.replace("\\", "/") for r in (V + "renders/", V + "renders/final/", V + "chapter3/", V + "chapter12/", V + "ambulance/", V + "kidnap/", V + "cold_open/", F + "05 Videos/Blender/", F + "05 Videos/Blender/*/", F + "05 Videos/Blender/Queue VI to the Ending/scenes/") for p in glob.glob(r + k + "*.blend")]; print(k, "| kept:", [q.split("/")[-1] for q in a if q.lower() not in go], "| on the list:", [q.split("/")[-1] for q in a if q.lower() in go])
