"""Veerappan Chapter I, I-07 (PC, 2026-12-20 23:15; the Mac handed it over at 23:02): Bengaluru riots, 31 Jul 2000.
Newspaper pages in the I-06 look (acv_news: our own words on an old newsprint page, no masthead, unreadable columns),
one fact a page with the amber marker swipe. Facts from the research docs, both [2+]:
  "Rajkumar Kidnap - How It Happened v1" step 9 (Frontline): Bengaluru rioted: one man stabbed to death, four Tamil
  newspaper offices attacked, schools shut, Kannada films stopped.
  "Veerappan Research v2 - Timeline" row 2: 1 dead, 15 buses burnt, 4 Tamil newspaper offices attacked, schools shut,
  the film industry stops.
No archive footage: the only "real footage" upload found (Media House, 2021) re-posts other channels' news with no
source, so it is not used. No source numbers on screen (they go in the description). 47 s = 45 s + 1 s handles.
  python -I build_ch01_i07_v1.py      then render in ch01-final/I07-news
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_news as N

pages = [
    dict(kind="fact", motion="push", dur=11.0, hl_at=3.0,
         text="31 July 2000. By morning, the news is out. <hl>Bengaluru riots.</hl>"),
    dict(kind="fact", motion="turn", dur=12.0, hl_at=3.0,
         text="In the violence that follows, <hl>one man is stabbed to death.</hl>"),
    dict(kind="fact", motion="push", dur=12.0, hl_at=2.6,
         text="<hl>Four Tamil newspaper offices are attacked.</hl> 15&nbsp;buses are set on fire."),
    dict(kind="fact", motion="turn", dur=12.0, hl_at=2.6,
         text="Schools are shut. <hl>Kannada films stop.</hl>"),
]
ROOT = "S:/ACViO" if os.name == "nt" else os.path.expanduser("~/ACViO")
DOC = os.path.join(ROOT, "Veerappan - The Man The Forest Hid", "01 Research", "Documents", "Rajkumar Kidnap - How It Happened v1.md")
txt = open(DOC, encoding="utf-8").read()
txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", txt)
NOTES = re.compile(r"film|Frame Rules|screen|our reading|Our rule|check|Coordinates|guess|pins?\b|dotted|zone|For the|\bPC\b|\bMac\b|shot|source", re.I)
txt = " ".join(l.strip("#|-* ") for l in txt.splitlines() if len(l) > 60 and not l.startswith("|") and not NOTES.search(l))
out = os.path.join(HERE, "ch01-final", "I07-news")
path, total = N.build(pages, out, title="Veerappan CH01 I-07 riots newspaper (build_ch01_i07_v1.py)", filler=txt, seed=31)
# These facts are short, so they are set larger and centred in the middle column instead of sitting at its top
# with empty paper below (this project only; the kit is unchanged).
html = open(path, encoding="utf-8").read()
CSS = "<style>.ntext { font-size: 62px; line-height: 1.30; top: 470px; transform: translateY(-50%); }</style>\n"
assert "</head>" in html
open(path, "w", encoding="utf-8").write(html.replace("</head>", CSS + "</head>", 1))
print("built", path, total)
