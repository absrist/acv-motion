"""Every date, clock and typed label on screen beside the words said from 9 seconds before to 9 seconds after it. Read it once from top to bottom. (28 Dec 2026: the picture said ABOUT 9 PM, 7 seconds later the voice said "a little after 8.30".)
  python checks/dates.py [CH ...]            from the folder silent_test. Labels that are baked into older clips aren't in this list"""
import sys, os, importlib
sys.path.insert(0, os.getcwd()); V6 = importlib.import_module(os.environ.get("MOD", "silent_test_v6")); B, N, T3 = V6.V5.B, V6.V5.N, V6.V5.T3; fmt = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
for ch in sys.argv[1:] or list(N.OVER):
    T, S = V6.timed6(ch), T3.segs(ch)
    for first, off, dur, what in (r[:4] for r in N.OVER.get(ch, [])):
        l = next((x for x in T if x[2] and x[2].startswith(first)), None)
        if not l: print(ch, "NO LINE STARTS WITH", first, what); continue
        t0 = l[0] + off; seg = next((s for s in S if s[0] - .01 <= t0 < s[1]), None); t1 = t0 + dur if dur else (seg[1] if seg else t0 + 5)
        print(f"{ch:4} {fmt(t0)}-{fmt(t1)}  {what[:70]:70} | " + " / ".join(x[2] for x in T if x[2] and x[1] > t0 - 9 and x[0] < t1 + 9))
