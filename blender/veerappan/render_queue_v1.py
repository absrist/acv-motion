"""Who renders what: 1 shared list for both machines (PC, 27 Dec 2026). It lives and runs on the PC; the Mac calls it over ssh.
  python -I render_queue_v1.py list                    every scene: frames, who has it, what is done, and the totals
  python -I render_queue_v1.py next PC|Mac [n]         the next free scene(s) for that machine. Claims them and prints 1 line each: NAME FRAMES NOISE FOLDER
                                                       (NOISE: .05, or "own" = leave the file's own limit alone). Its own unfinished scenes come first, so it can be asked again after a power cut
  python -I render_queue_v1.py done PC|Mac NAME [s]    the clip is finished, checked and on S: (s = seconds a frame, for the forecast)
  python -I render_queue_v1.py back NAME               give a claimed scene back
  python -I render_queue_v1.py skip NAME why           the user said no, or it gets a new version: nobody renders it
  python -I render_queue_v1.py hold NAME why           a new picture the user hasn't seen: neither machine gets it (HOLD.txt, 29 Dec) ... until
  python -I render_queue_v1.py yes NAME                the user said yes to it
  python -I render_queue_v1.py pause "the user's words"  nobody gets a new scene until `resume`; both loops end by themselves after the clip that's running (29 Dec). Then start the loops again
  python -I render_queue_v1.py resume                  the pause is over
  python -I render_queue_v1.py open "the user's words" the yes. Before this, `next` gives nothing: no full render without the user's yes
A claim is a folder made with mkdir, so only 1 machine can get it. The Mac takes the heavy ones (leaves, fire light, mist: 2 to 4 times faster there), the PC the light rooms; both go through the film in order.
"first": 1 or more in the list = before everything else (27 Dec: the ambulance shots with people). "late": 1 = after everything else: new pictures the user hasn't seen yet (27 Dec, night).
When 1 of them has nothing left, it takes from the other's end. State: S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/"""
import sys, os, json, time
Q = os.environ.get("VEER_QUEUE") or "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending"
HERE = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.environ.get("VEER_LIST") or HERE + "/render_queue_27dec.json", encoding="utf8")); CH = ["CH04", "CH06", "CH07", "CH08", "CH09", "CH10", "CH11", "CH12", "ENDING"]
sys.stdout.reconfigure(encoding="utf8"); now = lambda: time.strftime("%d %b %H:%M"); os.makedirs(Q + "/claims", exist_ok=True)
ch = lambda e: {"INTRO": 0, "ENDING": 99}.get(e["name"].split("_")[0]) if not e["name"].startswith("CH") else int(e["name"][2:4]); D = lambda n: f"{Q}/claims/{n}"
def rd(p): return open(p, encoding="utf8").read().strip() if os.path.exists(p) else ""
def wr(p, t): open(p, "w", encoding="utf8").write(t + "\n")
held = lambda: {x.split("|")[0].strip(): x.split("|", 1)[-1].strip() for x in rd(Q + "/HOLD.txt").splitlines() if x.strip()}
def state(n):
    if not os.path.isdir(D(n)): return "", ""
    who = rd(D(n) + "/who.txt").split(" ")[0]; return who, "skip" if os.path.exists(D(n) + "/skip.txt") else "done" if os.path.exists(D(n) + "/done.txt") else "running"
# ---- who does what first: the heavy half of the shared work goes to the Mac
ANY = sorted((e for e in L if e["who"] == "any"), key=lambda e: -e["w"]); tot = sum(e["frames"] * e["w"] for e in ANY); acc = 0
for e in ANY: e["pref"] = "Mac" if acc < tot * .48 else "PC"; acc += e["frames"] * e["w"]
for e in L:
    if e["who"] != "any" or e.get("prefer"): e["pref"] = e.get("prefer") or e["who"]
def order(m):
    mine = sorted((e for e in L if e["pref"] == m), key=lambda e: (-e.get("first", 0), ch(e), e["w"] if m == "PC" else 0, e["name"])); other = sorted((e for e in L if e["pref"] != m and e["who"] == "any"), key=lambda e: (e.get("first", 0), ch(e), e["name"]), reverse=True); late = lambda q: [e for e in q if e.get("late")]; f = lambda q, k: [e for e in q if bool(e.get("first")) == k and not e.get("late")]; return f(mine, True) + f(other, True) + f(mine, False) + f(other, False) + late(mine) + late(other)
def cmd(a):
    if a[0] == "open": wr(Q + "/OPEN.txt", f"{now()}: {a[1]}"); return print("open")
    if a[0] == "pause": wr(Q + "/PAUSED.txt", f"{now()}: {a[1]}"); return print("paused")
    if a[0] == "resume": wr(Q + "/PAUSED.txt", ""); return print("goes on")
    if a[0] == "hold": assert any(e["name"] == a[1] for e in L), "not on the list: " + a[1]; h = held(); h[a[1]] = f"{now()}: {' '.join(a[2:])}"; wr(Q + "/HOLD.txt", "\n".join(f"{k} | {v}" for k, v in h.items())); return print("on hold:", a[1])
    if a[0] == "yes": h = held(); assert a[1] in h, "not on hold: " + a[1]; h.pop(a[1]); wr(Q + "/HOLD.txt", "\n".join(f"{k} | {v}" for k, v in h.items())); return print("free:", a[1])
    if a[0] == "next":
        m, k = a[1], int(a[2]) if len(a) > 2 else 1; assert m in ("PC", "Mac")
        if not rd(Q + "/OPEN.txt"): return print("CLOSED: no full renders before the user's yes")
        if rd(Q + "/PAUSED.txt"): return print("CLOSED: PAUSED", rd(Q + "/PAUSED.txt"))
        H = held(); got = [e for e in L if state(e["name"]) == (m, "running") and e["name"] not in H][:k]
        for e in order(m):
            if len(got) >= k: break
            if e.get("byhand") or e["name"] in H: continue
            if os.path.isdir(D(e["name"])):
                if not os.path.exists(D(e["name"]) + "/who.txt") and not os.path.exists(D(e["name"]) + "/skip.txt") and time.time() - os.path.getmtime(D(e["name"])) > 60: wr(D(e["name"]) + "/who.txt", f"{m} {now()}"); got.append(e)      # claimed, then the power went
                continue
            try: os.mkdir(D(e["name"]))
            except FileExistsError: continue
            wr(D(e["name"]) + "/who.txt", f"{m} {now()}"); got.append(e)
        for e in got: print(e["name"], e["frames"], e.get("noise", ".05"), e["folder"].replace(" ", "_"))
        return None if got else print("NOTHING LEFT")
    if a[0] == "done": wr(D(a[2]) + "/done.txt", f"{a[1]} {now()} {a[3] if len(a) > 3 else ''}"); return print("done", a[2])
    if a[0] == "back":
        if not os.path.isdir(D(a[1])): return print("nobody has it", a[1])
        for f in ("who.txt", "skip.txt"): os.path.exists(D(a[1]) + "/" + f) and os.remove(D(a[1]) + "/" + f)
        os.rmdir(D(a[1])); return print("free again", a[1])
    if a[0] == "skip": os.makedirs(D(a[1]), exist_ok=True); wr(D(a[1]) + "/skip.txt", f"{now()}: {' '.join(a[2:])}"); return print("skipped", a[1])
    if a[0] == "list":
        T = {"PC": [0, 0, 0], "Mac": [0, 0, 0]}; n = [0, 0, 0]
        for e in sorted(L, key=lambda e: (ch(e), e["name"])):
            w, s = state(e["name"]); T[w or e["pref"]][0] += e["frames"] * (s != "skip"); T[w or e["pref"]][1] += e["frames"] * (s == "done"); n[0] += s != "skip"; n[1] += s == "done"; n[2] += s == "running"
            print(f"{e['name']:44s} {e['frames']:5d}  {(w + ' ' + s) if s else 'ON HOLD, waits for the user' if e['name'] in held() else 'free, first choice ' + e['pref']}  {rd(D(e['name']) + '/done.txt')}")
        print("PAUSED " + rd(Q + "/PAUSED.txt") if rd(Q + "/PAUSED.txt") else "OPEN" if rd(Q + "/OPEN.txt") else "CLOSED (waits for the user's yes)", "|", n[0], "scenes,", n[1], "done,", n[2], "running |", ", ".join(f"{m}: {v[1]} of {v[0]} frames" for m, v in T.items()))
if __name__ == "__main__": cmd(sys.argv[1:] or ["list"])
