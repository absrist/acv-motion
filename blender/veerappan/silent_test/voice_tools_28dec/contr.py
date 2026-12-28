"""Short forms in the script (he's, Bengaluru's = is, they're ...): kept or read in full? Only by what the word finder wrote."""
import json, re
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); L = json.load(open("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test/voice_v7_lines.json", encoding="utf8"))
R = {}; EX = {}
for l in L:
    h = " ".join(w[2] for w in W if l["a"] - 2.2 < w[0] < l["b"] + .3).lower().replace("’", "'")
    for m in re.finditer(r"\b([A-Za-z]+)'(s|re|d|ll|ve)\b(?: (\w+))?", l["text"].replace("’", "'")):
        a, s, nx = m[1].lower(), m[2], (m[3] or "").lower(); pr = a in "he she it that there they we you i who what where here how".split(); full = {"s": ("is", "has"), "re": ("are",), "d": ("had", "would"), "ll": ("will",), "ve": ("have",)}[s]
        if s == "s" and not pr and not re.search(r"'s (a|about|with|been|got|gone|back|hurt|home|hoping|in|selling|banned|coming|not|too|the|still|out|closed|run|over|on|at|given|off|free|wanted|dead|heard)\b", m[0].lower() + " "): continue      # possessive
        k = ("pronoun " if pr else "name or noun ") + "'" + s; kept = a + "'" + s in h; ex = any(f"{a} {f}" in h for f in full); r = R.setdefault(k, [0, 0, 0]); r[0 if kept and not ex else 1 if ex and not kept else 2] += 1
        if not pr and ex and not kept: EX.setdefault(k, []).append(m[0])
for k, r in sorted(R.items()): print(k, "kept", r[0], "| read in full", r[1], "| unclear", r[2])
for k, v in EX.items(): print(k, v)
d = [(l, " ".join(w[2] for w in W if l["a"] - 2.2 < w[0] < l["b"] + .3)) for l in L if re.match(r"\d+ (January|February|March|April|May|June|July|August|September|October|November|December)\b", l["text"])]
print("lines that begin with a date:", len(d), "| '14th of ...':", sum(bool(re.search(r"\d+(st|nd|rd|th) of", h)) for l, h in d), "| '14th ...':", sum(bool(re.search(r"\d+(st|nd|rd|th) (?!of)", h)) for l, h in d))
