"""Innonde Haadu: lines split in two halves (big stacked words on the dark left side) + plan.json. Run from hf-kk."""
import json
N = "innonde-haadu/"
L = json.load(open(N + "lyrics_timed.json", encoding="utf-8"))
SEC = {"Verse 1": "Verse 1 Male", "Verse 2": "Verse 2 Female", "Pre-Cho": "Pre Female", "Chorus ": "Chorus", "Bridge ": "Bridge Female", "Final C": "Chorus", "Outro -": "Outro Female"}
out = []
def add(sec, text, s, e, echo=False):
    d = {"section": sec, "text": text, "start": round(s, 2), "end": round(e, 2)}
    if echo: d["echo"] = True
    out.append(d)
SPLIT = {"ರಾತ್ರಿ ಪೂರ್ತಿ ಗೋಡೆಗೆ ಒರಗ್ಕೊಂಡಿದ್ದೆ": 2, "ಹಾಯ್ ಹೇಳೋಕೆ ಮೂರು ಸಲ ಬಂದು ಹೋಗಿದ್ದೆ": 2, "ಕ್ಯಾಬು ಬರೋಕೆ ಮೂರೇ ನಿಮಿಷ": 2, "ಈಗಾ ಕೇಳೋದು? ಏನ್ ಮನುಷ್ಯ!": 2,
         "ನಿನ್ ಪಕ್ಕ ನಿಲ್ಲೋಕೆ ಬೇರೆ ನೆಪಾನೇ ಇಲ್ಲ": 3, "ಈ ಪೆದ್ದನ್ ಮುಖ ನೋಡಿ ನಗು ಬರ್ತಿದೆ": 3}
HOOK = "ಇನ್ನೊಂದೇ ಹಾಡು"
k = 0
for l in L:
    sec, t, s, e = SEC.get(l["section"][:7], ""), l["text"], l["start"], l["end"]
    if l["section"].startswith("Intro"): add("Intro", HOOK, s, e, True); continue
    if l["section"].startswith("Drop"): continue            # sung hook: the title picture carries it
    if t == HOOK + ", " + HOOK:                                 # sung once or twice, set by ear-check of the voice
        if s > 125 and s < 135: add("Chorus", HOOK, 129.40, 130.70); add("Chorus", HOOK, 131.94, 133.26)
        else: add("Chorus", HOOK, s, e, True)
        if s > 145:                                             # sung 3 more times at dawn (Whisper missed them)
            for j, (x, y) in enumerate([(152.30, 153.75), (157.38, 159.60), (163.50, 164.70)]): add(f"Chorus dawn{j}", HOOK, x, y, True)
        continue
    if "ಮೂರ್ ಗಂಟೆ" in t: s, e = 146.08, 149.04
    if l["section"].startswith("Bridge"): add(sec + str(k // 2), t, s, e); k += 1; continue
    if l["section"].startswith("Outro"): add(sec, "ಅದ್ಸರಿ...", 165.68, 166.6); add(sec, "ಹೆಸ್ರೇನು?", 167.64, 168.62); add("Outro2 Female", "ಹೆಸ್ರೇನು?", 172.02, 173.5, True); continue
    w = t.split()
    n = SPLIT.get(t) or next(i + 1 for i, x in enumerate(w) if x.endswith(","))
    a, b = " ".join(w[:n]).rstrip(","), " ".join(w[n:])
    m = s + (e - s) * len(a) / (len(a) + len(b))
    sid = f"{sec} {len(out)}"
    add(sid, a, s, m); add(sid, b, m, e)

# on-screen words: English words in English letters
EN = [("ಬ್ಯಾಗ್","BAG"),("ಕ್ಯಾಬ್ ಬುಕ್","CAB BOOK"),("ಕ್ಯಾಬು","CAB-u"),("ಡಿಜೆ","DJ"),("ಹೀಲ್ಸು","HEELS-u"),("ಸಾರೀನೂ","SORRY-ನೂ"),("ಡ್ರೈವರ್ ಕಾಲ್","DRIVER CALL"),("ಕ್ಯಾನ್ಸಲ್","CANCEL"),("ಸೌಂಡ್","SOUND")]
for o in out:
    for a, b in EN: o["text"] = o["text"].replace(a, b)
out = [o for o in out if not (129 < o["start"] < 133)]      # the lettering behind the couple sings these two
def ph(src, start, sx, y, maxw, fade=0.6):
    return {"src": f"assets/img/{src}.jpg", "start": start, "zoom": [1.0, 1.0], "fade": fade, "sx": sx, "lyr": {"side": "left", "y": y, "gap": 138, "maxw": maxw}}
json.dump(out, open(N + "lyrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
plan = {"theme": "innonde", "title": HOOK, "duration": 174.3, "lyr": {"side": "left", "y": 390, "gap": 138, "maxw": 760},
        "photos": [ph("title", 0, 1290, 400, 700), ph("inn_1_wall", 16.6, 1290, 400, 700, 1.1), ph("inn_2_hand", 45.0, 1380, 400, 760), ph("inn_4_chorus", 57.9, 1290, 380, 800),
                   ph("title", 78.9, 1290, 400, 700, 0.4), ph("inn_3_foot", 92.4, 1290, 380, 730), ph("inn_5_fifty", 113.2, 1345, 330, 760), ph("inn_4_chorus", 120.4, 1290, 380, 800),
                   ph("inn_5_fifty", 133.9, 1345, 330, 760), ph("inn_4_chorus", 140.6, 1290, 380, 800, 0.3), ph("inn_6_dawn", 146.08, 1310, 610, 900, 0.25)],
        "doodles": [],
        "particles": [{"kind": "confetti", "n": 46, "on": [[57.9, 92.4], [120.4, 134.0], [140.45, 146.0]]}, {"kind": "dust", "n": 24, "on": [[0, 57.9], [92.4, 120.4], [134.0, 140.4], [146.0, 174.3]]}],
        "glow": {"on": [[20.8, 50], [58.0, 92.0], [104, 119], [120.5, 133.4], [140.5, 146.0]], "min": 0.6, "peak": 0.42,
                 "css": "radial-gradient(ellipse 60% 70% at 88% 0%, rgba(255,40,170,.55), rgba(255,40,170,0) 70%), radial-gradient(ellipse 60% 50% at 60% 105%, rgba(255,30,150,.45), rgba(255,30,150,0) 70%)"},
        "cards": [], "endfade": 1.2, "mark_bottom": 38,
        "short": {"start": 113.2, "end": 152.4, "focus": 1290, "lyr_y": 1160, "gap": 146,
                  "css": "#vtitle{top:auto;bottom:120px} .ly .in{font-size:112px} .chorus.r1 .in,.chorus.r2 .in{font-size:138px}"}}
json.dump(plan, open(N + "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in out: print(f'{o["start"]:7.2f} {o["end"]:7.2f}  {o["section"][:16]:16} {o["text"]}')
