"""Veerappan Chapter V "The New Moon": the 2 newspaper pages (Mac, 24 Dec 2026). Words: the PC, 24 Dec 23:20. Kit style (acv_news), no paper's name, no source on screen, no red.
  S19 his last message, 12 s (1 source, the brochure: no more than the line and the date).   S22 Gopal, 30 September 2000, 20 s, the marker on "But for the escape" (Rediff, 30 Sep 2000; the 3 dots stay).
  python -I build_ch05_pages_v1.py      then render_ch05_pages_mac.sh (24 fps, 1 s spare at both ends)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_kit")); import acv_news as N
OUT = os.path.join(HERE, "ch05-pages"); GREY = "#3a352d"
CSS = f"""<style>.nkick {{ display: none; }} .nquote {{ font-size: 73px; line-height: 1.16; top: 372px; left: 440px; width: 680px; }} .nquote::before {{ color: #1e1b17; left: -66px; font-size: 130px; top: -20px; }}
.nwho, .nsrc {{ font-size: 30px; line-height: 1.3; color: {GREY}; white-space: nowrap; }} .nwho {{ left: 444px; top: 700px; }}
.ntext {{ font-size: 58px; line-height: 1.32; top: 500px; transform: translateY(-50%); }} .nsrc {{ top: 738px; }}</style>\n"""
PAGES = {
 "S19-last-message": (61, [dict(kind="quote", motion="push", dur=12.0, quote="We are hoping for the best.<br>God will help us.", who="His last message, November 1991")]),
 "S22-but-for-the-escape": (62, [dict(kind="fact", motion="turn", dur=20.0, hl_at=14.4, text="&ldquo;<hl>But for the escape,</hl> I would have come back this time with <span style='white-space:nowrap'>Dr Rajkumar...&rdquo;</span>", src="R. R. Gopal, 30 September 2000")]),
}
for name, (seed, pages) in PAGES.items():
    path, total = N.build(pages, os.path.join(OUT, name), title=f"Veerappan CH05 {name} (build_ch05_pages_v1.py)", seed=seed)
    h = open(path, encoding="utf-8").read(); open(path, "w", encoding="utf-8").write(h.replace("</head>", CSS + "</head>", 1)); print(name, total)
