"""The flashback switch's sound, one file per switch, frame 0 = the first frame of the picture (22 Dec 2026).
STOP button, the tape winding, PLAY button on the frame where the picture settles. Built from earshot's public-domain
recordings (a push button, a latch, an electric drill and a vacuum cleaner as the motor, a freewheel as the plastic reels).
It stands in for a real cassette recorder until we have a recording. Writes the recipes; then: earshot make --recipe X.json -o X.wav"""
import json, os
OUT = os.path.dirname(os.path.abspath(__file__)); f = lambda n: round(n / 24, 3)


def recipe(name, says, start, play, total, up):
    d = play - start; top = 5. if up else 6.5
    arc = [[0, -7], [d * .3, top * .6], [d * .72, top], [d, -5]]; lev = [[0, -12], [d * .2, -1], [d * .8, 0], [d, -9]]; take = 3.6
    mot = dict(at=start, fade_in=.05, fade_out=.10); wind = {"bend": arc, "level": lev}
    n = 2 if d > 3.3 else 1; L = [
        {"sound": "switch/push", "pitch": -5, "at": 0, "gain": -1}, {"sound": "lock/latch", "pitch": -4, "at": .03, "gain": -9, "lowpass": 5000},
        {"sound": "vacuum/cleaner", "dur": round(d, 3), "pitch": -4, "gain": -7, "lowpass": 2600, **mot, **wind},
        {"source": "noise", "color": "pink", "dur": round(d, 3), "highpass": 2500, "gain": -21, **mot, "level": lev}]
    for i in range(n):                                          # the drill's take is 3.9 s: two overlapping pieces for the long one
        a = start + i * (d - (d / n + .15) if n > 1 else 0); w = d / n + (.15 if n > 1 else 0)
        sub = [[round(x, 3), y] for x, y in ([[0, -7], [w * .6, top * .7], [w, top * .9]] if i == 0 and n > 1 else [[0, top * .8], [w * .45, top], [w, -5]] if n > 1 else arc)]
        L.append({"sound": "drill/electric", "cut": [.4, round(.4 + min(w, 3.2), 3)], "pitch": 1, "at": round(a, 3), "gain": -9, "lowpass": 3800, "highpass": 250, "fade_in": .12, "fade_out": .15, "bend": sub})
        L.append({"sound": "bicycle/freewheel", "cut": [.1, round(.1 + min(w, 2.2), 3)], "pitch": 7, "at": round(a, 3), "gain": -11, "lowpass": 6000, "fade_in": .1, "fade_out": .15, "bend": sub})
    L += [{"sound": "switch/push", "pitch": -3, "at": round(play, 3), "gain": 0}, {"sound": "lock/latch", "pitch": -2, "at": round(play + .02, 3), "gain": -7, "lowpass": 6000}]
    json.dump({"name": name.lower().replace("-", "_"), "says": says, "space": "booth", "dur": total, "layers": L}, open(os.path.join(OUT, name + ".json"), "w"), indent=1)


recipe("SWITCH_rewind-long_sound_v1", "a cassette stopped, rewound for four seconds, then PLAY pressed", f(8), f(106), f(148), True)
recipe("SWITCH_rewind-short_sound_v1", "a cassette stopped, rewound for two seconds, then PLAY pressed", f(6), f(54), f(96), True)
recipe("SWITCH_forward_sound_v1", "a cassette stopped, wound forward for two seconds, then PLAY pressed", f(6), f(58), f(90), False)
