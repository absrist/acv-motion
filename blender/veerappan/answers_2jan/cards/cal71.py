"""Scene 71 (47:26 to 47:45): one sheet, December 2002, in the look of the 108-day calendar. 1 December 2002 was a Sunday; 25 August 2002 = day 1, 4 December = day 102, 8 December = day 106."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit as K
CW, CH, X0, Y0 = 142, 106, 196, 420
CSS = f"""<style>#r {{ background: #0a1210; }} .sh {{ left:0; right:0; top:196px; bottom:0; background: radial-gradient(ellipse 70% 90% at 42% 30%, #2b3633 0%, #222c29 45%, #151d1b 100%); box-shadow: 0 -2px 0 rgba(160,170,165,.20); }}
.vg {{ inset:0; background: radial-gradient(ellipse 72% 80% at 46% 50%, rgba(0,0,0,0) 40%, rgba(2,6,5,.62) 100%); }}
.mo {{ left:{X0}px; width:{7 * CW}px; top:300px; text-align:center; font:700 38px/1 "Courier Prime"; letter-spacing:.20em; color:#E5E3DC; }} .wk {{ top:374px; width:{CW}px; text-align:center; font:700 20px/1 "Courier Prime"; color:#7d8580; }}
.c {{ box-sizing:border-box; width:{CW - 10}px; height:{CH - 10}px; border-radius:4px; border:1.5px solid rgba(168,170,165,.13); font:700 27px/1 "Courier Prime"; color:#8b928d; padding:14px 0 0 15px; }}
.c.p {{ background: rgba(140,112,48,.30); border-color: rgba(190,150,70,.26); color:#E5E3DC; }} .c.h {{ background: rgba(190,128,60,.42); border:2.5px solid #FFB35A; color:#FFD49A; box-shadow: 0 0 14px rgba(255,150,50,.55), inset 0 0 16px rgba(255,160,70,.28); text-shadow:0 0 8px rgba(255,160,60,.7); }}
.cd {{ width:520px; }} .cd .nm {{ font-size:40px; }} .cd .dt {{ font:700 25px/1 "Courier Prime"; letter-spacing:.09em; color:#FFD49A; text-shadow:0 0 8px rgba(255,150,50,.55); margin-bottom:12px; }} .off {{ opacity:.45; }}</style>"""
def wires(): return '<svg style="left:0;top:150px" width="1920" height="110">' + "".join(f'<circle cx="{x + 15}" cy="92" r="7" fill="#050907"/><path d="M{x} 14 C {x - 6} 2, {x + 2} -2, {x + 6} 14 C {x + 12} 40, {x + 14} 66, {x + 15} 90" fill="none" stroke="#8f9893" stroke-width="5" stroke-linecap="round"/><path d="M{x + 1} 14 C {x - 4} 4, {x + 2} 2, {x + 5} 16 C {x + 10} 40, {x + 12} 66, {x + 14} 88" fill="none" stroke="#d8dcd8" stroke-width="1.3" stroke-linecap="round" opacity=".7"/>' for x in range(18, 1920, 76)) + '</svg>'
def cal(upto, hot):
    h = '<div class="sh"></div>' + wires() + '<div class="mo">DECEMBER 2002</div>' + "".join(f'<div class="wk" style="left:{X0 + i * CW - 5}px">{w}</div>' for i, w in enumerate("SMTWTFS"))
    for d in range(1, 32): i = d - 1; h += f'<div class="c {"h" if d in hot else "p" if d <= upto else ""}" style="left:{X0 + (i % 7) * CW}px;top:{Y0 + i // 7 * CH}px">{d}</div>'
    return h + '<div class="vg"></div>'
def card(y, dt, ls, off=False): return f'<div class="box cd {"off" if off else ""}" style="left:1268px;top:{y}px"><div class="dt">{dt}</div><div class="nm" style="line-height:1.28">' + "<br>".join(ls) + '</div></div>'
PAGES = {"cal_a": CSS + cal(4, [4]) + K.date("4 DECEMBER 2002", "DAY 102 / 106", back=False) + card(392, "4 DECEMBER", ["His last prayer"]),
         "cal_b": CSS + cal(8, [8]) + K.date("8 DECEMBER 2002", "DAY 106 / 106", back=False) + card(392, "4 DECEMBER", ["His last prayer"], True) + card(560, "8 DECEMBER", ["The 6th cassette"]),
         "cal_c": CSS + cal(8, [8]) + K.date("8 DECEMBER 2002", "DAY 106 / 106", back=False) + card(392, "4 DECEMBER", ["His last prayer"], True) + card(560, "8 DECEMBER", ["The 6th cassette", "In the evening,", "his body is found"])}
if __name__ == "__main__": K.render(PAGES, "v9/cal71")
