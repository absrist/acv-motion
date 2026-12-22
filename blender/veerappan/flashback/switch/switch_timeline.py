"""The flashback switch, frame by frame (24 fps). One place for the timing: the picture, the tape lines and the counter all read it.
Approved by the user, 22 Dec 2026 ("Switch rewind thing looks perfect, lets apply it"). No cassette or log on screen: the film itself winds.
A frame = dict(a=tape amount 0-1, txt=year, icon=pause|rew|ff|play|"", ic=icon opacity, slide=year beside the icon 1 / in the date slot 0, op=opacity, src=(clip, frame) or None)
"""
FPS = 24
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.), 1.))
TAIL_IN, TAIL_BACK = 42, 32
LEAVE_I09, LEAVE_S09 = 468, 1040                      # Flashback 1: the frame we leave from (and come back to), the frame it ends on

# flashback: present year, first year, last year, present year on return (the present years of 6 and 7 are our reading of the outline)
YEARS = {1: (2000, 1934, 1990, 2000), 2: (2000, 1993, 1993, 2000), 3: (2000, 1992, 1992, 2000), 4: (2000, 1991, 1991, 2000),
         5: (2000, 1993, 1997, 2000), 6: (2002, 1986, 1986, 2002), 7: (2004, 1990, 1990, 2004)}


def F(a, txt, icon, src=None, ic=1., slide=1., op=1.): return dict(a=a, txt=str(txt), icon=icon, src=src, ic=ic, slide=slide, op=op)


def tail_in(y, clip, n=TAIL_IN):
    return [F(max(0, .25 - i * .035), y, "play", (clip, i) if clip else None, ic=1 - ease((i - 24) / 7), slide=1 - ease((i - 26) / 14)) for i in range(n)]


def fb1_in():
    L, T, p = LEAVE_I09, [], LEAVE_I09
    for i in range(8): T.append(F(.18 + .05 * i, 2000, "pause", ("i09", L), op=ease(i / 4)))
    for i in range(20):
        p -= 1.5 * 1.28 ** i if i < 15 else 34; T.append(F(.55 + .45 * ease(i / 12), 2000, "rew", ("i09", int(max(p, 24)))))
    for s, f0 in (("i08", 400), ("i05", 360), ("i04", 200), ("i02", 600)):
        for i in range(5): T.append(F(1, 2000, "rew", (s, f0 - i * 14)))
    # the flashback's own shots, last to first, each with the years it stands for
    for s, f0, y0, y1, m in (("s09", 1000, 1998, 1983, 9), ("s06", 300, 1982, 1979, 5), ("s08", 300, 1978, 1975, 5), ("s07", 300, 1974, 1969, 5),
                             ("s6a", 300, 1968, 1962, 6), ("s05", 300, 1961, 1950, 6), ("s04", 240, 1948, 1944, 5), ("s02", 240, 1943, 1939, 5)):
        for i in range(m): T.append(F(1, round(y0 + (y1 - y0) * i / (m - 1)), "rew", (s, f0 - i * 14)))
    for i in range(12): T.append(F(1 - .75 * ease(i / 11), round(1938 - 4 * ease(i / 8)), "rew", ("s01", int(70 * (1 - ease(i / 11))))))
    return T + tail_in(1934, "s01")


def back(n, end=None):
    """every return is this long; end = the clip the flashback stops on (Flashback 1: s09)"""
    y0, y1 = YEARS[n][2:]; L, T = LEAVE_I09, []; e = lambda f: (end, int(f)) if end else None; h = lambda f: ("i09", int(f)) if n == 1 else None
    for i in range(6): T.append(F(.2 + .06 * i, y0, "pause", e(LEAVE_S09)))
    for i in range(20): T.append(F(min(1, .6 + .05 * i), y0 + round((y1 - y0) * min(1, max(0, i - 6) / 10)), "ff", e(LEAVE_S09 + min(150, 2 * 1.35 ** i))))
    for s, f0 in (("i02", 600), ("i04", 200), ("i05", 360), ("i08", 400)):
        for i in range(4): T.append(F(1, y1, "ff", (s, f0 - 42 + i * 14) if n == 1 else None))
    for i in range(16): T.append(F(1 - .78 * ease(i / 15), y1, "ff", h(L - 300 * (1 - ease(i / 15)))))
    for i in range(TAIL_BACK): T.append(F(max(0, .22 - i * .035), y1, "play", h(L + i), op=1 - ease((i - 20) / 12)))
    return T


def short_in(n):
    """flashbacks 2 to 7: the same switch in 2.25 s, then 1.75 s of PLAY. The shots are filled in when they exist."""
    y0, y1 = YEARS[n][:2]; T = []
    for i in range(6): T.append(F(.18 + .06 * i, y0, "pause", op=ease(i / 4)))
    for i in range(14): T.append(F(.55 + .45 * ease(i / 8), y0, "rew"))
    for i in range(24): T.append(F(1, round(y0 + (y1 - y0) * ease((i + 1) / 24)), "rew"))
    for i in range(10): T.append(F(1 - .75 * ease(i / 9), y1, "rew"))
    return T + tail_in(y1, None)


def get(n, way): return (fb1_in() if n == 1 else short_in(n)) if way == "in" else back(n, "s09" if n == 1 else None)


PHASE = {"in": 36, "back": 268}                       # where the noise bars stand on the first frame (the approved test's)
if __name__ == "__main__":
    for n in YEARS: print(n, YEARS[n], "in", len(get(n, "in")), "back", len(get(n, "back")))
