"""ನಾನಿಲ್ಲ | Naanilla: Deepu logs out of the meeting and runs to Gokarna; the office keeps washing up on the beach.
Office words = live captions of a video call. Beach words = letters pressed into sand (or floating on the sea)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORAL, YEL = "#ff5a36", "#ffd23f"
CSS = """.tx{font-family:AK,UB;font-stretch:125%;font-weight:650;line-height:1.22;color:#fff}
.cc{background:#101417e0;border-radius:22px;padding:.34em .7em .42em 2.1em;font-weight:560;box-shadow:0 10px 34px #0006}
.cc::before{content:"D";position:absolute;left:.52em;top:.5em;width:1.15em;height:1.15em;border-radius:50%;background:#2f7de1;font:700 .62em/1.85em UB;text-align:center;width:1.85em;height:1.85em}
.cc.m::before{content:"M";background:#c2452d}.cc.c::before{content:"C";background:#2c9a62}.cc .b{color:#ffd23f}
.sand{font-weight:800;color:#5a321399;mix-blend-mode:multiply;text-shadow:.018em .03em .012em #fff3dc99,-.012em -.02em .03em #3a1c0699}
.sand .w,.sea .w{display:inline-block}
.sea{font-weight:800;color:#ffffffe8;text-shadow:0 .05em .1em #04364f88,0 .5em .5em #ffffff22}
.pop{font-weight:800;color:#ff5a36;line-height:1.02;text-shadow:0 .03em 0 #b8290e,0 .08em .2em #0004}.pop .b{color:#ffd23f;text-shadow:0 .03em 0 #b98900,0 .08em .2em #0004}
.pop.wh{color:#fff;text-shadow:0 .03em .3em #0006}
.tile{position:absolute;overflow:hidden;background:#15191d;border-radius:14px}.tile .pic{position:absolute;inset:0;background-size:300% 300%}
.tile .nm{position:absolute;left:14px;bottom:12px;font:500 19px/1.7 UB;color:#fff;background:#000a;border-radius:8px;padding:0 12px}
.tile .bub{position:absolute;right:16px;top:14px;font-family:AK;font-stretch:125%;font-weight:800;font-size:58px;line-height:1.25;color:#fff;background:#ff5a36;border-radius:16px;padding:0 20px 4px;opacity:0}
.tile .av{position:absolute;inset:0;background:#22282e;opacity:0}.tile .av i{position:absolute;left:50%;top:46%;width:150px;height:150px;margin:-75px;border-radius:50%;background:#2f7de1;font:600 70px/150px UB;color:#fff;text-align:center;font-style:normal}
.bar{position:absolute;left:0;right:0;bottom:0;height:96px;background:#0c0f12}.btn{position:absolute;bottom:18px;width:60px;height:60px;border-radius:50%;background:#2b3238}.btn svg{position:absolute;inset:14px;width:32px;height:32px}
.end{width:120px;border-radius:30px;background:#e33b2e}.top{position:absolute;left:34px;top:0;font:500 22px/64px UB;color:#d7dde2}"""
STAMP = ({"opacity": 0, "y": 22, "scale": .92}, {"opacity": 1, "y": 0, "scale": 1}, .2, "back.out(1.8)")
PRESS = ({"opacity": 0, "scale": 1.22}, {"opacity": 1, "scale": 1}, .16, "power3.in")
CAP = ({"opacity": 0}, {"opacity": 1}, .08, "none")
NAMES = ["Shwetha, HR", "Rohit", "Meghana", "Prakash, Finance", "Manager", "Deepu", "Intern", "Forehead", "Cat"]
MIC = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><rect x="9" y="3" width="6" height="11" rx="3" fill="#fff"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>'
CAM = '<svg viewBox="0 0 24 24" fill="#fff"><rect x="3" y="7" width="12" height="10" rx="2"/><path d="M16 11l5-3v8l-5-3z"/></svg>'
