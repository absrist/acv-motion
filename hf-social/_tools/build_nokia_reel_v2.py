"""ACVIO reel: Nokia, the phone left, the company stayed. Version 2 (2026-12-16).

v1 graphics (phone grid, two phones, price cards, end card) stay; the footage scenes now use the slow ComfyUI clips in
the Eleven Days look (Frame Rules 1.10) with the hero word behind objects (1.11): "1865" behind the mill chimney,
"Today" behind the network tower. Apple-style captions at y 1160 (1.9), light glass over the paper cards.

Run: python -I build_nokia_reel_v2.py   -> hf-social/acvio-nokia
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_nokia_reel as nk
import build_doomsday_reel as dm
import captions_apple

REEL = nk.REEL
T2V = pathlib.Path(r"D:\Comfy-Desktop\ComfyUI-Shared\output\nokia\t2v")


def clip(shot, take="A"):
    fs = sorted(T2V.glob(f"{shot}_take{take}_raw_*.mp4"))
    return fs[-1] if fs else T2V / f"{shot}_take{take}_MISSING.mp4"


FOOT = {
    "factory": clip("NK2_factory_hall_lights_off"),
    "mill": clip("NK2_paper_mill_1865_dusk"),
    "tower": clip("NK2_network_tower_blue_hour"),
}

S = {s["id"]: s for s in nk.SCENES}
SCENES = [S["s01"], S["s02"], S["s03"], S["s04"],
          dict(id="s05", kind="deep", start=24.0, dur=3.6, media="factory", kick="MICROSOFT \u00b7 JULY 2015",
               big="7,800", big_top=600, big_size=230, t_big=0.5, count=(0, 7800, "{:,.0f}"), sub="jobs cut", sub_top=880, t_sub=1.2),
          S["s06"],
          dict(id="s07", kind="deep", start=32.6, dur=6.6, media="mill", kick="FINLAND",
               big="1865", big_top=470, big_size=270, t_big=2.4, sub="a paper mill", sub_top=820, t_sub=3.4),
          dict(id="s08", kind="deep", start=39.2, dur=6.6, media="tower", kick="NOKIA TODAY",
               big="Today", big_top=560, big_size=240, t_big=0.4, sub="the mobile networks phones run on", sub_top=880, t_sub=1.6),
          S["s09"]]


def main():
    dm.FGDIR = REEL / "Mattes"
    nk.FOOT, nk.SCENES = FOOT, SCENES
    nk.CFG["music_path"] = str(REEL / "Music" / "nokia_phone_left_score_v1.mp3")
    nk.KINDS.update(deep=dm.deep)
    nk.EXTRA_ASSETS.clear()
    light = [(x["start"], x["start"] + x["dur"]) for x in SCENES if x["kind"] in ("phones", "price")]
    nk.glass_captions = lambda: captions_apple.html_for(nk.CFG, nk.b, top=1160, light=light)
    nk.build()


if __name__ == "__main__":
    main()
