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
    if ln.startswith("("): continue  # stage directions
    sheet.append({"section": section, "text": ln})

words = []
for s in json.load(open(wf, encoding="utf-8")):
    for a, b, w in s["words"]:
        w = w.strip()
        if w: words.append((a, b, w))

def norm(t):
    return re.sub(r"[^\u0C80-\u0CFF]", "", t)

cur = 0
for L in sheet:
    target = norm(L["text"])
    n = max(1, len(L["text"].split()))
    best = (0.0, None, None)
    for i in range(cur, min(len(words), cur + 40)):
        for k in range(max(1, n - 2), n + 3):
            j = i + k
            if j > len(words): break
            cand = norm("".join(w for _, _, w in words[i:j]))
            r = difflib.SequenceMatcher(None, target, cand).ratio()
            r -= 0.004 * (i - cur)  # prefer the nearest match
            if r > best[0]: best = (r, i, j)
    r, i, j = best
    if i is not None and r >= 0.5:
        L.update(start=words[i][0], end=words[j - 1][1], score=round(r, 2))
        cur = j
    else:
        L.update(start=None, end=None, score=round(r, 2))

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
