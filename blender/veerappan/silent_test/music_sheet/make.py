import runpy, re, sys
m = runpy.run_path("C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/sheet8/conv.py"); C, A, line, pic, S, P = [m[x] for x in ("C", "A", "line", "pic", "sec", "P")]
def T(t, d=0):
    t = round(t * 10) / 10 if d else int(t + .5); h, q = int(t // 3600), t % 3600; x = ("%04.1f" if d else "%02d") % (q % 60)
    return (f"{h}:{int(q // 60):02d}:{x}" if h else f"{int(q // 60)}:{x}")
def snap(k, t):
    """chapter time in V7 -> chapter time in V8, put on the start of the line it belongs to"""
    a = A[k]["timed"]; c = C[k]["timed"]; o = 1 if c[0][2] is None and len(c) == len(a) + 2 else 0
    if t < .5: return 0.
    if k == "I" and t == 197: return line(k, t)[0]      # the rewind itself, not the line after it
    for j, (x, y, s) in enumerate(a):
        if x <= t < y:
            n = next((i for i in range(j + 1, len(a)) if a[i][2]), None)
            if s and t - x <= 1.6: return c[j + o][0]
            if n and a[n][0] - t <= (2.2 if not s else 1.2): return c[n + o][0]
            return line(k, t)[0]
    return c[-1][1]
# times inside the texts, by hand from the lists above (chapter time in V8, seconds)
FIX = {("VI", "3:51"): ("The march of 1982, he joins at {0}. Then Bengaluru, 1991", [183.6]), ("IX", "1:19"): ("200 men wait for orders. He stops a bus ({0}) and rides past the inspector", [79.0]), ("X", "3:14"): None}
TXT = {("IV", "1:44"): "**Out at \"A sharp bend.\"** Nothing until \"The case goes to court\"", ("VI", "3:51"): "Piece 2, the same as in Chapter I's Kannada and Tamil part. 1 more layer when the street lamps come on. Thin again right after the march: 1991 isn't one",
       ("VI", "7:27"): "**Silence before it, then the warm chord, with the first ring on the water**", ("X", "3:14"): "**Everything stops with him.** Back in only after the forest is back", ("End", "3:54"): "**None.** The lamp burns alone for 6 seconds, then the flame goes out (rule)"}
WHAT = {("VI", "7:27"): "\"She answers in Kannada.\" Rings on the water in his tumbler", ("IX", "2:37"): "6 cassettes, 6 lamps. Then 2 of them go out", ("IX", "3:07"): "His diary: a prayer every day. A Kannada letter, drawn in the dust", ("IX", "5:18"): "The empty page. The last 3 seconds have no words",
        ("VII", "2:14"): "The helicopter. **He kisses the ground at {kiss}**", ("X", "3:14"): "**\"He stops.\"** His torch goes out 5 seconds later", ("End", "3:54"): "\"Not for the man the forest hid. For the man who walked in without a gun.\"", ("I", "3:17"): "The tape rewinds"}
III = [(0, 12.2, "Innocent, or his gang?", "Piece 5, short"), ("19 May 1992", "They've been told", "The police station at night, 1992. Then the ambush", "**None.** Crickets carry it"), ("They've been told", "The road was mined", "The buses on the forest road", "A single low note that rises"), ("The road was mined", None, "\"The road was mined.\"", "**Everything stops with the engine**"),
       ("After that, both", "The task force had camps", "Villages between 2 sides", "Piece 6"), ("The task force had camps", "11 women", "The camps in the hills, 243 people heard", "Piece 6, thinner"), ("11 women", "Then it counts", "8 seconds of black", "**Silence (on purpose)**"), ("Then it counts", "And the people they", "66 dead, 36 suspicious, nobody punished", "Piece 6, only the lowest layer"),
       ("And the people they", "So were they his gang", "The jail wall, year after year", "Piece 4: the same wait, now for years"), ("So were they his gang", "6 August", "His gang, or villagers?", "Piece 5"), ("6 August", "But one man has", "The charges are dropped, bail for all 51", "Piece 6 opens up a little: hope"), ("But one man has", "Nobody gets out", "The police officer who lost his son", "Piece 6, 1 instrument alone"), ("Nobody gets out", None, "\"Nobody gets out.\"", "**Out.** The iron bolt has the last word")]
at = lambda k, w: w if isinstance(w, (int, float)) else next(x[0] for x in C[k]["timed"] if x[2] and x[2].lstrip('"\u201c').startswith(w))
NAMES = {"Open": "The opening", "I": "I, The Cassette, and his past", "II": "II, The Hut", "III": "III, The Jail", "IV": "IV, The Petition", "V": "V, The New Moon", "VI": "VI, The Moustache", "VII": "VII, The Medallion", "VIII": "VIII, The Verdict", "IX": "IX, The Minister", "X": "X, The Northern Star", "XI": "XI, The Cataract", "XII": "XII, The Ambulance", "End": "The Ending, The Grave"}
ROWS = {k: [] for k in C}; k = None; heads = {"Cold open": "Open", "Chapter I and": "I", "Chapter II,": "II", "Chapter III,": "III"}; kiss = next(z for z in C["VII"]["segs"] if z[4] == "runway")[0]
for fn in ("Music sheet - cold open to Chapter III v1.md", "Music sheet - Chapters IV to the Ending v2.md"):
    for l in open(P + fn, encoding="utf8"):
        if l.startswith("## "): h = l[3:]; k = next((v for n, v in heads.items() if h.startswith(n)), None) or next((q for q in A if h.startswith(q + ",")), None) or ("End" if h.startswith("The Ending") else None); continue
        if not l.startswith("|") or not k or k in ("III", "Open"): continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]; t = re.findall(r"\d+:\d\d", c[0])
        if not t: continue
        a = snap(k, S(t[0])); b = C[k]["timed"][-1][1] if "end" in c[0] else snap(k, S(t[1])) if len(t) > 1 else None; w, u = c[1], c[2]
        if FIX.get((k, t[0])): w = FIX[(k, t[0])][0].format(*[T(C[k]["start"] + x) for x in FIX[(k, t[0])][1]])
        w = WHAT.get((k, t[0]), w).replace("{kiss}", T(C["VII"]["start"] + kiss)); u = TXT.get((k, t[0]), u); w = re.sub(r"^\*\*(.*)\*\*$", r"\1", w) if w.count("**") == 2 and w.startswith("**") else w; ROWS[k].append([a, b, w, u])
ROWS["III"] = [[at("III", a), None if b is None else at("III", b), w, u] for a, b, w, u in III]
tt = C["Open"]["segs"][-1][0]; ROWS["Open"] = [[0, tt, "The farm, the walk into the forest", "**None (rule).** Rain and room tone only"], [at("Open", "Ayya, polaam"), None, "\"Sir, let's go.\"", "**Silence (rule)**"], [tt, C["Open"]["segs"][-1][1], "The title. The words sink into the forest", "**The film's first note.** Piece 1, and it dies away with the title"]]
E_ = C["End"]["timed"][-1][1]; D = C["End"]["start"] + E_
if "check" in sys.argv:
    for k in ROWS:
        for a, b, w, u in ROWS[k]: print(k, T(a, 1), T(b, 1) if b else "", "|", w[:50], "|", next((x[2] for x in C[k]["timed"] if x[2] and x[0] >= a - .05), "")[:44], "| prev", next((x[2] for x in reversed(C[k]["timed"]) if x[2] and x[1] <= a + .05), "")[-26:])

def film(k, t): return C[k]["start"] + t
def P_(k, t): u = pic(k, S(t))[0]; assert u is not None, (k, t); return film(k, u)
ph = next(z for z in C["XI"]["segs"] if z[4] == "mobile2"); ring = 2.4 / ph[6]; bus = film("XI", at("XI", "Bus conductors")); flame = film("End", next(z for z in C["End"]["segs"] if z[4] == "LAMP")[0]) + 482 / 24
MO = [("VI", T(P_("VI", "1:43.6"), 1), "He puts on a cassette. We see only the player by the fire", "**Your tune starts here, as if from a small, cheap speaker.** Any tempo, no real song"),
      ("VI", T(P_("VI", "1:44.5"), 1), "The play key goes down. The wheels of the cassette start to turn", "Half a second of tape hiss"),
      ("VI", T(P_("VI", "4:04"), 1) + " to " + T(P_("VI", "4:08"), 1), "1982. He joins the march, and 17 street lamps come on, 1 after the other", "Piece 2 opens up: 1 more layer"),
      ("VI", T(P_("VI", "7:28.2"), 1), "Her first word makes a ring on the water in his tumbler", "**The warm chord starts with this ring**"),
      ("VI", T(P_("VI", "7:34"), 1), "Only the light of the water is left. It dances on the wall", "Let the chord ring out"),
      ("VII", T(film("VII", next(z for z in C["VII"]["segs"] if z[4] == "runway")[0]), 1), "Cut to the runway. Rajkumar is already down, his head on the ground. The words \"He kneels down\" come 3.6 seconds later", "**Piece 1 comes to rest right on this cut, the only time in the film.** Let it ring out under the words"),
      ("IX", T(P_("IX", "1:38.8"), 1), "The bus stops right in front of him", "A low note grows with its lights. Out when it stands"),
      ("IX", T(P_("IX", "2:44.4"), 1) + " to " + T(P_("IX", "2:45.7"), 1), "5 more lamps go on, 1 for each cassette", "5 small notes, a third of a second apart"),
      ("IX", "46:33.0 and 46:33.4", "2 of the 6 lamps go out", "2 of the notes fall away"),
      ("X", T(P_("X", "3:14.8"), 1), "He stops", "**Everything stops with him**"),
      ("X", T(P_("X", "3:20.2"), 1) + " to " + T(P_("X", "3:21.7"), 1), "His torch goes out, it's black. Then the forest comes back, and nobody's there", "Nothing. Not even wind, until the forest is back"),
      ("XI", T(bus, 1) + " to " + T(bus + 2.8, 1), "Bus conductors. Cobblers. Cowherds. Beggars. 4 things, 1 on each word", "4 very small notes, or nothing"),
      ("XI", T(P_("XI", "3:50.4"), 1), f"The phone rings, every {ring:.1f} seconds", "No music. The phone is the sound"),
      ("XII", T(P_("XII", "1:30.4"), 1), "The doors of the ambulance shut", "No music. 2 dull bangs"),
      ("XII", T(P_("XII", "2:00.9"), 1) + " to " + T(P_("XII", "2:03.0"), 1), "The van stops. 5 rifles go up, 1 after the other", "No music. Cloth and metal, very soft"),
      ("XII", T(P_("XII", "7:16"), 1) + " to " + T(P_("XII", "7:24"), 1), "The empty player on the road. The camera goes back, and nobody says a word for 8 seconds", "**Nothing at all.** The longest complete silence in the film"),
      ("The Ending", T(flame, 1), "The lamp has burned alone for a while. Its flame goes out", "**Nothing** (rule)")]
use = {}
for k in ROWS:
    for a, b, w, u in ROWS[k]:
        g = re.search(r"[Pp]iece (\d)", u)
        if g and b and not u.startswith("**None") and not u.startswith("**Everything"): use.setdefault(int(g[1]), []).append((b - a, k, film(k, a)))
long = lambda n: max(use[n]); tot = lambda n: sum(x[0] for x in use[n]); mmss = lambda t: f"{int(t + .5) // 60}:{int(t + .5) % 60:02d}"
PIECE = {1: ("**The forest** (main theme)", "Something is watching. Patient, never resolved", "3 or 4 slow notes over a low drone, 60 to 66 BPM"), 2: ("**The road**", "A night drive, news spreading", "A soft pulse, the same notes underneath, 80 to 90 BPM"), 3: ("**Gopinatham** (his past)", "Old, dusty, almost kind, then it turns dark", "A plucked string or an old, slightly warbling keyboard"),
         4: ("**The wait**", "Days go by, nobody comes", "Very little: 1 note, long gaps, a slow tick"), 5: ("**Who's writing his lines?**", "Curious, a puzzle", "A low pluck or a bass figure that keeps asking the same question"), 6: ("**The cost**", "The people who paid for it. No villain, no hero", "Strings or pads, almost no movement")}
o = [f"""# Music sheet for the whole film, in the times of version 8

_1 January 2027, PC. For scoring in FL Studio. It replaces the 2 older sheets (cold open to Chapter III v1, Chapters IV to the Ending v2): same ideas, but every time now fits version 8, the film at your own pace ({T(D)}). Silences marked **rule** come from the film's notes. Every mood, tempo and instrument is my suggestion: your ear decides._

## Before you start

- **Every time on this page is the time you see in the player** of `Veerappan_V8_at-your-pace_v2`. From 1:00:00 on it has 3 parts: hours, minutes, seconds.
- **Your final recording will move things a little,** and so will your own cuts. So make each piece as a loop that can run longer or shorter, not as 1 long song cut to the second.
- **1 steady volume** (rule). A piece grows by adding instruments, never by getting louder. The music isn't turned down under your voice.
- **The music stops 1 beat *before* a big line,** not on it.
- **Leave room for your voice:** nothing busy between about 1 and 4 kHz, no lead melody while you talk. Melody belongs in the pauses.
- **Export:** WAV, 24-bit, **48 kHz** (your FL is set to 44.1). No limiter, peaks around -6 dB. Separate tracks help a lot: pulse, pads, melody, low end.
- **No film songs,** no cassette clicks in the music: the tape sounds come from the sound kit.

## 6 pieces carry the whole film

| | Piece | Feeling | An idea to start from | Used | Longest stretch |
|---|---|---|---|---|---|"""]
for n in range(1, 7): x = PIECE[n]; L = long(n); o.append(f"| **{n}** | {x[0]} | {x[1]} | {x[2]} | {len(use[n])} times, {mmss(tot(n))} min in all | {mmss(L[0])} min (at {T(L[2])}) |")
o.append("""
If all 6 share 1 key, any of them can run into any other.

## The 3 ideas that hold it together

1. **The forest theme never comes to rest. Except once:** when Rajkumar kneels on the runway in Chapter VII. That's the only time it reaches its last note.
2. **The warm chord** from Chapter II ("He's alive.") comes back only 2 more times: when Bhanu answers him in Kannada, and when he's free.
3. **The film gets quieter towards the end.** Fewer layers in every chapter after VIII. By the ambulance there's nothing left.

## In what order I'd do it

1. **Piece 1,** with 1 extra ending for the runway. It's the title, and the whole film hangs on it.
2. **The warm chord.** 3 lengths: short, middle, long.
3. **Piece 5.** It's in almost every chapter, so build it from 4 or 5 layers that can come and go.
4. Then 4, 6, 2 and 3.

## Exact moments you can play to

| Chapter | Time | What you see | My idea |
|---|---|---|---|""")
o += [f"| {k} | **{t}** | {w} | {u} |" for k, t, w, u in MO]
for k in ROWS:
    o.append(f"\n## {NAMES[k]} ({T(C[k]['start'])}, {mmss(C[k]['timed'][-1][1])} min)\n\n| Time | Length | What happens | Music |\n|---|---|---|---|")
    for a, b, w, u in ROWS[k]:
        q = u.startswith("**") and b is None; t = T(film(k, a)) + (f" to {T(film(k, b))}" if b else ""); o.append(f"| {'**' + t + '**' if q or u.startswith('**None') or u.startswith('**Nothing') or u.startswith('**Silence') else t} | {mmss(b - a) if b else ''} | {w} | {u} |")
if "write" in sys.argv:
    import os
    q = P + "Music sheet - whole film in version 8 times v1.md"; assert not os.path.exists(q); open(q, "w", encoding="utf8", newline="\n").write("\n".join(o) + "\n"); print(q)
else: print("\n".join(o)[:9000])
