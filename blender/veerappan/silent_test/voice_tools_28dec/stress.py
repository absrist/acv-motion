"""Does voice_on_film_v1.match find every line of the whole film in a messy reading? No sound: made-up word lists with known answers. false starts, lines said twice, left out, chatter in between, misheard words, numbers in other forms"""
import sys, os, random, time; D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; os.chdir(D); sys.path.insert(0, D)
import voice_on_film_v1 as F
seed = int(sys.argv[1]); random.seed(seed); L, _ = F.lines(); GARB = "the a river and so then man again light it he was they".split(); CHAT = ["okay", "wait let me say that again", "sorry", "one more time", "hmm", "no no", "alright next one", "can you hear me"]
W = []; truth = []; t = 0.
def put(ws):
    global t
    a = len(W)
    for w in ws: W.append([t, t + .3, w]); t += .36
    t += .8; return a, len(W) - 1
def heard(x):
    o = []
    for w in x.split():
        r = random.random()
        if r < .04: o.append(random.choice(GARB))
        elif r < .055: continue
        elif r < .07: o += [w, w]
        else: o.append(w.replace("Rs", "rupees") if random.random() < .7 else w)
    return o or x.split()
for l in L:
    x = l["text"]; n = x.split(); r = random.random()
    if random.random() < .05: put(random.choice(CHAT).split())
    if r < .03: truth.append(None); continue                     # left out
    if r < .10 and len(n) > 5: put(n[:random.randint(2, len(n) - 2)])      # broken off, then said whole
    elif r < .16: put(heard(x))                                   # twice: the second one counts
    truth.append(put(heard(x)))
a = time.time(); m = F.match(L, W); s = time.time() - a; ok = near = miss = wrong = ghost = 0; bad = []
for i, (l, tr, x) in enumerate(zip(L, truth, m)):
    if tr is None: ghost += x is not None; (x is not None) and bad.append(("GHOST", l["text"], " ".join(w[2] for w in W[x[0]:x[1] + 1]))); continue
    if x is None: miss += 1; bad.append(("MISSED", l["text"], " ".join(w[2] for w in W[tr[0]:tr[1] + 1]))); continue
    d0, d1 = x[0] - tr[0], x[1] - tr[1]
    if d0 == d1 == 0: ok += 1
    elif abs(d0) <= 2 and abs(d1) <= 2: near += 1
    else: wrong += 1; bad.append((f"WRONG {d0} {d1}", l["text"], " ".join(w[2] for w in W[x[0]:x[1] + 1])))
print(f"seed {seed}: {len(L)} lines, {len(W)} words, {s:.1f} s | exact {ok}, 1-2 words off {near}, missed {miss}, wrong take {wrong}, left-out line 'found' anyway {ghost} of {sum(t is None for t in truth)}")
for b in bad[:int(sys.argv[2]) if len(sys.argv) > 2 else 0]: print("  ", b)
