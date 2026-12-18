"""Veerappan: first test of the newspaper pages (user, 2026-12-19: "Lets use the newspaper approach for showing the
facts, images, statements (exactly like how the ChatGPT has given)... with some motion of the paper, slow zoom or slow
turns whichever is suitable"). Three pages, 7 s each: photo (push), statement (turn), fact (push + marker).

Words on the pages come from the research doc "Rajkumar Kidnap - How It Happened v1" (lines on the 108 days, the
"shirt and a dhoti" joke, the 8 Jul 1999 warning). Footnote numbers are placeholders until the source list is numbered.
The photo is a STAND-IN (ComfyUI Z-Image, forest road); real archive photos replace it in the film.
  python -I build_news_test_v1.py        then snapshot / render in news-test-v1
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_news as N

PHOTO = r"D:/Comfy-Desktop/ComfyUI-Shared/output/veerappan/news/forest_road_s23_00001_.png"
pages = [
    dict(kind="photo", photo=PHOTO, caption="The release after 108 days", motion="push", dur=7, crop=(0.5, 0.55)),
    dict(kind="quote", motion="turn", dur=7, fn=3,
         kicker="Told to stay away from Gajanur, he joked that Veerappan would get only",
         quote="a shirt and a dhoti",
         who="Dr Rajkumar, as reported by The Hindu, 1 August 2000"),
    dict(kind="fact", motion="push", dur=7, fn=4, hl_at=2.4,
         text="8 July 1999. Karnataka&rsquo;s police chief warned Tamil Nadu that Veerappan planned to kidnap Rajkumar at Gajanur. "
              "<hl>No guard was posted.</hl>",
         src="Supreme Court of India, 7 November 2000"),
]
# the small print around the content: our own research text, out of focus (unreadable), never an invented article
import re
DOC = r"S:/ACViO/Veerappan - The Man The Forest Hid/01 Research/Documents/Rajkumar Kidnap - How It Happened v1.md"
txt = open(DOC, encoding="utf-8").read()
txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", txt)                    # links -> their words
NOTES = re.compile(r"film|Frame Rules|screen|our reading|Our rule|check|Coordinates|guess|pins?\b|dotted|zone|For the|\bPC\b|\bMac\b|shot|source", re.I)
txt = " ".join(l.strip("#|-* ") for l in txt.splitlines() if len(l) > 60 and not l.startswith("|") and not NOTES.search(l))
out = os.path.join(HERE, "news-test-v1")
path, total = N.build(pages, out, title="Veerappan newspaper pages test v1", filler=txt)
print("built", path, total)
