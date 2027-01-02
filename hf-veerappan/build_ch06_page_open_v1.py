"""Chapter VI, 30:09 (2 Jan 2027, user: "The red tape is still covered"): the sheet with the 10 demands once more, now WITHOUT the red strip, because line 6 was uncovered in Chapter III.
The whole sheet stands unmarked first ("No ransom. No pardon. No film."), then the marker follows the voice: rivers (1), language (3), wages (10), prisoners (6); the camera ends near line 6.
  python -I build_ch06_page_open_v1.py        writes ch06-pages/S34-demands-open-v1 (12.5 s: 1 s spare in front, 1 s after)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, "build_ch02_pages_v2.py"), encoding="utf-8").read().split("# S06 v4 (32 s + 2)")[0]; exec(compile(src, "pages", "exec")); OUT = os.path.join(HERE, "ch06-pages")
A, B_, C_ = "scale: .70, x: 0, y: -232, rotationZ: -.9, rotationY: 5, rotationX: 4", "scale: .80, x: 10, y: -214, rotationZ: -.5, rotationY: 0, rotationX: 0", "scale: 1.34, x: 128, y: -330, rotationZ: .5, rotationY: 0, rotationX: 0"
sheet("S34-demands-open-v1", 12.5, 'gsap.set("#strip, #ta, #tb", {display: "none"});' + cam(A, B_, 0, 7.9, "sine.inOut") + cam(B_, C_, 7.9, 4.6, "power2.inOut") + "mark(1, 5.95); mark(3, 6.75); mark(10, 7.55); mark(6, 9.25);")
