"""Align a lyric sheet (in sung order) to Whisper word times from the separated vocals.
Usage: python kk_align.py <plan.md> <block_index> <vwords.json> <out.json> <song_seconds>
Each sung line gets start/end; lines Whisper missed are placed between their neighbours and flagged."""
import sys, json, re, difflib

plan, bi, wf, out, dur = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], float(sys.argv[5])
blocks = re.findall(r"```\n(.*?)```", open(plan, encoding="utf-8").read(), re.S)
sheet, section = [], ""
for ln in blocks[bi].splitlines():
    ln = ln.strip()
    if not ln: continue
    if ln.startswith("["): section = ln.strip("[]"); continue
    ln = re.sub(r"^\((?:male|female|both|pause|crowd)\)\s*", "", ln)  # singer tags
    if not ln or ln.startswith("("): continue  # stage directions
    sheet.append({"section": section, "text": ln})

words = []
for s in json.load(open(wf, encoding="utf-8")):
    for a, b, w in s["words"]:
        w = w.strip()
        if w: words.append((a, b, w))

def norm(t):
    return re.sub(r"[^\u0C80-\u0CFF]", "", t)

W = [norm(w) for _, _, w in words]
NL, NW = len(sheet), len(words)
NEG = -1e9
f = [[NEG] * (NW + 1) for _ in range(NL + 1)]
back = [[None] * (NW + 1) for _ in range(NL + 1)]
f[0][0] = 0.0
for i in range(NL + 1):
    target = norm(sheet[i]["text"]) if i < NL else ""
    n = max(1, len(sheet[i]["text"].split())) if i < NL else 1
    for j in range(NW + 1):
        v = f[i][j]
        if v == NEG: continue
        if j < NW and v > f[i][j + 1]:
            f[i][j + 1] = v; back[i][j + 1] = (i, j, None)
        if i < NL:
            if v > f[i + 1][j]:
                f[i + 1][j] = v; back[i + 1][j] = (i, j, None)
            for k in range(1, n + 4):
                if j + k > NW: break
                r = difflib.SequenceMatcher(None, target, "".join(W[j:j + k])).ratio()
                s = v + (r - 0.45) * len(target)
                if r >= 0.45 and s > f[i + 1][j + k]:
                    f[i + 1][j + k] = s; back[i + 1][j + k] = (i, j, (j, j + k, r))
j = max(range(NW + 1), key=lambda q: f[NL][q])
i = NL
for L in sheet: L.update(start=None, end=None, score=0.0)
while i > 0 or j > 0:
    pi, pj, m = back[i][j]
    if m is not None and pi == i - 1:
        a, b, r = m
        sheet[pi].update(start=words[a][0], end=words[b - 1][1], score=round(r, 2))
    i, j = pi, pj

# fill misses between neighbours
known = [k for k, L in enumerate(sheet) if L["start"] is not None]
for k, L in enumerate(sheet):
    if L["start"] is not None: continue
    prev = max([q for q in known if q < k], default=None)
    nxt = min([q for q in known if q > k], default=None)
    t0 = sheet[prev]["end"] if prev is not None else 0.0
    t1 = sheet[nxt]["start"] if nxt is not None else dur
    span = [q for q in range(prev + 1 if prev is not None else 0, nxt if nxt is not None else len(sheet))]
    pos = span.index(k)
    step = (t1 - t0) / len(span)
    L.update(start=round(t0 + pos * step, 2), end=round(t0 + (pos + 1) * step, 2), guessed=True)

json.dump(sheet, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for L in sheet:
    print(f"{L['start']:7.2f} {L['end']:7.2f} {'G' if L.get('guessed') else ' '} {L['score']:.2f} [{L['section']}] {L['text']}")
