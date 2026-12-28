"""The user's own reading on the silent film (PC, 28 Dec 2026). They read the subs of V7 aloud and record in Audacity, in 1 or more files, with mistakes and stops. This finds every line in the recording and puts it where its line stands in the film.
  1. cinema-env\\Scripts\\python.exe -I voice_on_film_v1.py words <raw.wav> [...]            Whisper large-v3, times of every word, saved next to the file as <raw>.words.json (kept: done once)
  2. ComfyUI's python -I voice_on_film_v1.py place <out.wav> <clean.wav=raw.wav> [...]       every line's LAST good take goes to its place; a line that takes longer pushes the next one, a pause catches it up. Prints what's missing and how long the reading really is
  3. ComfyUI's python -I voice_on_film_v1.py film <voice.wav> <film.mp4> <out.mp4>            picture unchanged, voice under it
Lines come from silent_test_v7.py (B.timed). Digits and words are the same thing here ("13 times" = "thirteen times")."""
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
def say(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + say(n % 100))
    if 1900 <= n < 2000: return say(n // 100) + " " + (say(n % 100) if n % 100 else "hundred")
    if n < 100000: return say(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + say(n % 1000))
    return " ".join(ONES[int(c)] for c in str(n))
def toks(t):
    t = t.lower().replace("\u2019", "'").replace("%", " percent").replace("km", "kilometres") if re.search(r"\d\s*km", t.lower()) else t.lower().replace("\u2019", "'").replace("%", " percent"); t = re.sub(r"(\d),(\d)", r"\1\2", t); t = re.sub(r"(\d+)(st|nd|rd|th)\b", r"\1", t); t = re.sub(r"(\d+)\.(\d+)", lambda m: say(int(m[1])) + " " + ("thirty" if m[2] == "30" else say(int(m[2]))), t); t = re.sub(r"\d+", lambda m: " " + say(int(m[0])) + " ", t); return re.findall(r"[a-z]+", t.replace("'", ""))
def words(files):
    for s in ("cublas", "cudnn"):      # the graphics card's libraries lie in the environment itself
        b = os.path.join(sys.prefix, "Lib", "site-packages", "nvidia", s, "bin"); os.path.isdir(b) and (os.add_dll_directory(b), os.environ.__setitem__("PATH", b + os.pathsep + os.environ["PATH"]))
    from faster_whisper import WhisperModel, BatchedInferencePipeline; import numpy as np
    m = None
    for f in files:
        o = f + ".words.json"
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): print("there", o); continue
        m = m or WhisperModel("large-v3", device="cuda", compute_type="int8_float16"); x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); S, _ = BatchedInferencePipeline(m).transcribe(x, language="en", word_timestamps=True, vad_filter=True, vad_parameters=dict(min_silence_duration_ms=600, speech_pad_ms=250), batch_size=int(os.environ.get("BATCH", 6)), beam_size=5)
        W = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in S for w in s.words]; json.dump(W, open(o, "w", encoding="utf8")); print(o, len(W), "words", flush=True)
def lines():
    sys.path.insert(0, HERE); os.chdir(HERE); a, sys.argv = sys.argv, ["x", "none"]; import silent_test_v7 as V7; sys.argv = a; B = V7.B; L = []
    for k in B.ORDER:
        T = B.timed(k); s = B.start(k)
        for i, x in enumerate(T):
            if x[2]: L.append(dict(k=k, a=s + x[0], b=s + x[1], room=s + (T[i + 1][1] if i + 1 < len(T) and not T[i + 1][2] else x[1]), text=B.clean(x[2])))
    return L, s + T[-1][1]
def match(L, W):
    """for every line its place in the recorded words: [first word, last word, how sure]; the order of the film is kept, of 2 takes the later one wins"""
    import difflib
    R = []; own = []
    for i, w in enumerate(W):
        for q in toks(w[2]): R.append(q); own.append(i)
    pos = {}; [pos.setdefault(q, []).append(i) for i, q in enumerate(R)]; C = []
    for l in L:
        t = toks(l["text"]); n = len(t); st = {}
        for j, q in enumerate(t):
            for p in pos.get(q, ()): st[p - j] = st.get(p - j, 0) + (1 if len(q) > 3 else .5)
        best = {}
        for s in sorted(st, key=st.get, reverse=True)[:40]:
            a = max(0, s - 2); w = R[a:s + n + 3]; sm = difflib.SequenceMatcher(None, t, w, autojunk=False); bl = [b for b in sm.get_matching_blocks() if b.size]
            if not bl: continue
            hit = sum(b.size for b in bl); r = hit / n; f, e = a + bl[0].b, a + bl[-1].b + bl[-1].size - 1
            if r >= (.99 if n < 3 else .62): best[f] = max(best.get(f, (0, 0)), (r, e))
        g = []      # starts that end at the same words are 1 take: its best start counts (of 2 equal ones the later, that drops a stutter)
        for f, (r, e) in sorted(best.items(), key=lambda q: q[1][1]):
            if g and e - g[-1][-1][1] <= max(2, n // 3): g[-1].append((f, e, r))
            else: g.append([(f, e, r)])
        C.append(sorted(max(q, key=lambda c: (round(c[2], 2), c[0])) for q in g))
    # best chain through all lines: more words found is better, a later take a little better
    S = [(0.0, -1, None)]      # (score, last word used, way back)
    for i, c in enumerate(C):
        N = list(S); n = len(toks(L[i]["text"]))
        for f, e, r in c:
            p = max((s for s in S if s[1] < f), key=lambda s: s[0], default=None)
            if p: N.append((p[0] + min(r, .7) * n + .02 * f / max(1, len(R)), e, (i, f, e, r, p)))
        N.sort(key=lambda s: (s[1], -s[0])); S = []; m = -1
        for s in N:
            if s[0] > m: S.append(s); m = s[0]
    x = max(S, key=lambda s: s[0])[2]; o = [None] * len(L)
    while x: i, f, e, r, p = x; o[i] = (own[f], own[e], round(r, 2)); x = p[2]
    for i in range(len(o)):
        if o[i] is None and (i == 0 or o[i - 1]) and (i + 1 == len(o) or o[i + 1]) and any(o):
            a = o[i - 1][1] + 1 if i else 0; b = o[i + 1][0] - 1 if i + 1 < len(o) else len(W) - 1; n = len(toks(L[i]["text"])) or 1
            if a <= b and (b - a + 1) <= 2.5 * n + 2:
                z = lambda q: "".join(toks(q)); w = [W[j][2] for j in range(a, b + 1)]; q = max(((difflib.SequenceMatcher(None, z(L[i]["text"]), z(" ".join(w[g:])), autojunk=False).ratio(), g) for g in range(len(w))), default=(0, 0))
                if q[0] >= .55: o[i] = (a + q[1], b, .5)
    return o
def trim(x, sr, last=False):
    """(from, to) in samples: where the voice really starts and ends. Whisper's first word often swallows the silence before it. last = only what comes after the last silence of 0.7 s (a line found by its neighbours)"""
    import numpy as np; h = int(.02 * sr); n = len(x) // h
    if n < 6: return 0, len(x)
    e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(1)) + 1e-7); loud = np.where(e > max(np.percentile(e, 10) + 9, e.max() - 34))[0]
    if len(loud) < 4: return 0, len(x)
    a, b = loud[0], loud[-1]
    if last:
        g = np.where(np.diff(loud) > .7 / .02)[0]
        for q in g[::-1]:
            if (b - loud[q + 1]) * .02 >= .35: a = loud[q + 1]; break
    return max(0, a * h - int(.08 * sr)), min(len(x), (b + 1) * h + int(.14 * sr))
def place(out, pairs):
    import numpy as np, cv2; L, D = lines(); sr = 48000; used = [None] * len(L); au = {}
    def load(p): r = subprocess.run([FF, "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True); return np.frombuffer(r.stdout, np.float32)
    for q in pairs:
        c, _, raw = q.partition("="); W = json.load(open((raw or c) + ".words.json", encoding="utf8")); au[c] = load(c); m = match(L, W)
        for i, x in enumerate(m):
            if x and (used[i] is None or x[2] >= used[i][3] - .15): used[i] = (c, max(0, W[x[0]][0] - .12), W[x[1]][1] + .18, x[2])      # a later file wins
    o = np.zeros(int((D + 5) * sr), np.float32); late = 0.; rep = {}; t = 0.
    for i, l in enumerate(L):
        r = rep.setdefault(l["k"], [0, 0, 0., 0., 0.]); r[1] += 1; r[3] += l["b"] - l["a"]
        if not used[i]: print("NOT FOUND", l["k"], "%d:%05.2f" % (l["a"] // 60, l["a"] % 60), l["text"]); continue
        c, a, b, s = used[i]; w = au[c][int(a * sr):int(b * sr)].copy(); p, q = trim(w, sr, s == .5); w = w[p:q]; a, b = a + p / sr, a + q / sr; n = int(.03 * sr); w[:n] *= np.linspace(0, 1, n); w[-n:] *= np.linspace(1, 0, n); at = max(l["a"], t); q = int(at * sr); o[q:q + len(w)] += w[:max(0, len(o) - q)]; t = at + len(w) / sr - .10; r[0] += 1; r[2] += b - a - .22; r[4] = max(r[4], at - l["a"])
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", out], input=o.tobytes(), check=True)
    for k, r in rep.items(): print(f"{k:5} lines {r[0]:3} of {r[1]:3} | spoken {r[2]:6.1f} s, planned {r[3]:6.1f} s ({r[2] / r[3] * 100 if r[3] else 0:.0f} %) | latest start {r[4]:.1f} s behind its picture")
def film(v, f, o): subprocess.run([FF, "-v", "error", "-y", "-i", f, "-i", v, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", o], check=True); print("film", o)
if __name__ == "__main__": {"words": lambda a: words(a), "place": lambda a: place(a[0], a[1:]), "film": lambda a: film(*a)}[sys.argv[1]](sys.argv[2:])
