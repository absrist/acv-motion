"""Veerappan Chapter I, I-06 part 1 (Mac, 2026-12-20): the newspaper page, morning of 31 Jul 2000, before the
Bengaluru -> Chennai map (acv-remotion VEER-CH01-I06-Chennai-v1). Words are ours, from the research doc
"Rajkumar Kidnap - How It Happened v1" step 9 (Frontline): Krishna announced it; the tape named no demands, it asked for
an emissary. No masthead, no source numbers on screen (they go in the description). 10 s = 9 s + handles.
  python3 -I build_ch01_i06_v1.py      then render in ch01-final/I06-news
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_news as N

pages = [
    dict(kind="fact", motion="push", dur=10, hl_at=3.2,
         text="31 July 2000. The Chief Minister, S. M. Krishna, tells the state that Rajkumar has been taken. "
              "<hl>The tape names no demands. It asks for an emissary.</hl>"),
]
DOC = os.path.expanduser("~/ACViO/Veerappan - The Man The Forest Hid/01 Research/Documents/Rajkumar Kidnap - How It Happened v1.md")
txt = open(DOC, encoding="utf-8").read()
txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", txt)
NOTES = re.compile(r"film|Frame Rules|screen|our reading|Our rule|check|Coordinates|guess|pins?\b|dotted|zone|For the|\bPC\b|\bMac\b|shot|source", re.I)
txt = " ".join(l.strip("#|-* ") for l in txt.splitlines() if len(l) > 60 and not l.startswith("|") and not NOTES.search(l))
out = os.path.join(HERE, "ch01-final", "I06-news")
path, total = N.build(pages, out, title="Veerappan CH01 I-06 newspaper (build_ch01_i06_v1.py)", filler=txt)
print("built", path, total)
