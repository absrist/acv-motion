# are finished files of the scratch folder and of the graphics projects also on S:? (same name and size, or same name)
import os, collections, sys
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; H = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan"; F = "S:/ACViO/Veerappan - The Man The Forest Hid"
N = collections.defaultdict(list); Z = set()
for r in ("05 Videos", "10 Exports", "03 Storyboard", "04 Voiceover", "06 Audio", "07 Images", "04 Images"):
    for d, ds, fs in os.walk(F + "/" + r):
        ds[:] = [x for x in ds if not x.endswith("_frames")]
        for f in fs:
            if f.lower().endswith((".mp4", ".mov", ".png", ".wav", ".html")):
                try: z = os.path.getsize(os.path.join(d, f))
                except OSError: continue
                N[f].append(z); Z.add(z)
def look(root, exts=(".mp4", ".mov", ".wav", ".png"), least=3e6):
    T = collections.defaultdict(lambda: [0, 0, 0, 0, []])
    for d, ds, fs in os.walk(root):
        for f in fs:
            if not f.lower().endswith(exts): continue
            z = os.path.getsize(os.path.join(d, f))
            if z < least: continue
            k = os.path.relpath(d, root).replace("\\", "/").split("/")[0]; t = T[k]; t[0] += z
            if z in N.get(f, []): t[1] += z
            elif z in Z: t[2] += z
            else: t[3] += z; t[4].append((z, f))
    print("==", root[-40:], "| all, same name+size on S:, same size other name, not on S:")
    for k, t in sorted(T.items(), key=lambda x: -x[1][0])[:16]: print(f"  {k[:26]:26s} " + " ".join(f"{x / 1e9:6.2f}" for x in t[:4]) + "  not there: " + ", ".join(f"{f[:44]} {z / 1e9:.2f}" for z, f in sorted(t[4], reverse=True)[:4]))
for x in sys.argv[1:]: look(x.replace("$S", S).replace("$H", H))
