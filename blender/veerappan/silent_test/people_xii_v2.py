"""Version 2 (PC, 27 Dec 2026, 17:10). User, 15:14: "make sure veerappan and other three men are inside the ambulance and the door closes" (row "4 men get in" = 2 shots, after their words of 17:35: "Zoom out, show that they are in ambulance and then close the door, next shot we push in when the ambulance moves"; and of 18:12 and 18:19: faces turned away, only outlines, less light in the cabin) and "make the first scene truck direction same as the shooting time direction" (the road of the cold open v2, the police wait v2, the shooting v2: the lorry along the road, its back to the ambulance).
Chapter XII with people, 0:27 to about 3:37, as 1 small film in the frame of the silent test: every line typed under its picture. User, 27 Dec 12:50: "I would suggest to use some in between, even his last ambulance scene, where he is shot, we can show some cops, shooting at the ambulance, without showing their faces".
  python people_xii_v2.py plan | clips | film <out.mp4>
The new pictures come from small previews (640x360, every 2nd or 3rd frame) in the scratch folder am/pv; the shooting from chapter12/flash_police_mix_v2.py. Nothing here is a full render."""
import os, re, sys, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import build_silent_test_v3 as T3
B, N = T3.B, T3.N; F = B.F; AM = N.S + "am/"; OUTD = AM + "film2/"; os.makedirs(OUTD, exist_ok=True); B.PARTS = OUTD; T3.WC = OUTD; wc0 = T3.wc
NEWC = {"xcab": ("CAB", 2), "xin": ("IN", 2), "xlook": ("LOOK", 2), "xcomes": ("COMES", 2), "xmirror": ("MIRROR", 2), "xwait": ("WAIT2", 3), "xshuta": ("SHUTA", 2), "xleaveb": ("LEAVEB2", 2), "xfar": ("FAR", 6), "xroad": ("ROAD2", 3)}
T3.wc = lambda n: OUTD + n + ".mp4" if n in NEWC or n == "xfire" else N.S + "v3/clips/" + (n if n.islower() else "T_" + n) + ".mp4"
for k in NEWC: N.MOV[k] = ["2:" + AM + "pv/" + NEWC[k][0]]
N.MOV["xfire"] = [AM + "fire2.mp4"]; N.TEST.update(set(NEWC) | {"xfire"})
# ---- only these lines, each sentence on its own, the chapter's own clock
L = F.P["XII"]; a = next(i for i, x in enumerate(L) if x[1] and x[1].startswith("Monday, 18")); b = next(i for i, x in enumerate(L) if x[1] and x[1].startswith("And Veerappan.")); T_ALL = B.timed("XII"); START = next(x[0] for x in T_ALL if x[2] and x[2].startswith("Monday, 18")); END = T_ALL[b + 1][1]
NEWWORDS = {"2 reports have a truck across the road.": "1 report has a truck across the road. Another has it parked at the side."}      # the old line was wrong: only Gulf News has it across the road (27 Dec, 16:30); in the old line's time, the script itself is corrected at the rewrite
def timed(k):
    out = []
    for q, e, x, s in T_ALL[a:b + 2]:
        q, e = q - START, e - START
        if x is None: out.append((q, e, x, s)); continue
        p = re.split(r"(?<=[.?!])\s+(?=[A-Z0-9])", x); w = [len(z.split()) for z in p]; t = q
        for z, n in zip(p, w): u = t + (e - q) * n / sum(w); out.append((t, u, NEWWORDS.get(z, z), s)); t = u
    return out
B.timed = timed; B.start = lambda k: START
ROWS = [("", "M:village@0", "3"), ("The driver", "M:xcab@0", "4"), ("2 men come", "M:xin@1.7!", "3"), ("They get in", "M:xlook@0", "3"), ("Then Veer", "M:xcomes@1.0!", "5"), ("But he doesn", "M:xmirror@0", "5"), ("4 men get in", "M:xshuta@0.5!", "5"), ("On the way", "M:xleaveb@0!", "5"), ("You've seen", "M:xroad@0!"), ("Now we know", "M:xwait@0!", "6"), ("This is what", "M:xfar@0!", "7"), ("Then the men", "M:xfire@0!", "8"), ("When it's quiet", "S:vandark~.50,.50,1>.50,.51,.95", "7")]
B.X.STILL["vandark"] = AM + "far/quiet_look.jpg"
B.X.PIC["XII"] = [r[:2] for r in ROWS]; N.NUM["XII"] = [r[2] if len(r) > 2 else None for r in ROWS]
q_ = {x[2]: x[0] for x in timed("XII") if x[2]}; at = lambda s: next(v for k, v in q_.items() if k.startswith(s)); quiet = at("When it's quiet")
N.OVER["XII"] = [("Monday, 18", 0, None, "D:CH12_S03_18-october-2004"), ("Next to him", .6, None, "L:CH12_S04_the-officers-account_typed"), ("It's near", 0, at("Around 10.40") - at("It's near") - .1, "D:CH12_S06_10-15-pm"), ("Around 10.40", 0, None, "D:CH12_S06_10-40-pm"), ("This is what", 0, None, "D:CH12_S07_10-50-pm"), ("Then the men", 0, 3.5, "D:CH12_S07_10-50-pm"), ("When it's quiet", 0, None, "D:CH12_S07_11-10-pm")]
for l, who, say, x in (("But in his account", "THE POLICE CHIEF", "The gang fired first.", ".26"), ("The grenade came", "THE OFFICER IN THE VAN", "The grenade came first.", ".74")): N.OVER["XII"] += [(l, .1, quiet - at(l) - .3, f"Y:{who}|{x}|.80|22|m"), (l, .6, quiet - at(l) - .8, f"Y:{say}|{x}|.86|40|m|E")]
def clips():
    for k, (d, st) in NEWC.items():
        fr = [f for f in sorted(glob.glob(AM + f"pv/{d}/f_*.png")) if os.path.getsize(f)]; o = T3.wc(k)
        if not fr: print(k, "NO FRAMES"); continue
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(fr[-1]): print(k, "there"); continue
        nr = [int(os.path.basename(f)[2:6]) for f in fr]; open(o + ".txt", "w").write("".join(f"file '{f}'\nduration {(b - a) / 24:.7f}\n" for f, a, b in zip(fr, nr, nr[1:] + [nr[-1] + 1])))      # every picture stands until the next one that was rendered; the pictures between them are worked out
        r = subprocess.run([B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", o + ".txt", "-filter_complex", f"[0:v]minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1040:586:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p[v]", "-map", "[v]", "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-bf", "0", "-g", "12", "-threads", "4", "-colorspace", "bt709", o], capture_output=True, text=True); print(k, len(fr), "pictures", f"{T3.length(k):.1f} s", r.stderr[:200], flush=True)
    f = AM + "fire2.mp4"
    if os.path.exists(f): print("xfire", T3.make("xfire"))
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        for q, e, x, s in timed("XII"): print(f"{START + q:6.1f} {e - q:5.2f}  {x or '~'}")
        print(); [print(f"{START + s[0]:6.1f} {s[1] - s[0]:5.1f} = {round((s[1] - s[0]) * 24):4d} frames  {s[4] or '':>2} {s[2]:18} | {s[3]}") for s in T3.segs("XII")]
    if c == "clips": clips()
    if c == "film": T3.render("XII"); import shutil; shutil.copyfile(OUTD + "/XII.mp4", sys.argv[2]); print("film", sys.argv[2])
