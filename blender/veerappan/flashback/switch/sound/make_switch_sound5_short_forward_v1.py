"""Sound 5, the video recorder (the user's pick, 23 Dec 2026: "Old video recorder sound"), for the two other switches:
the SHORT rewind (96 frames: STOP 0, winding from 6, PLAY 54) and the way back, FORWARD (90 frames: winding from 6, PLAY 58).
Same parts as SWITCH_rewind-long_option5_vcr_v1.json; the forward one starts higher and settles down."""
import json, os
OUT = os.path.dirname(os.path.abspath(__file__)); f = lambda n: round(n / 24, 3)
def recipe(name, says, start, play, total, drills, bend):
    A, P = f(start), f(play); D = round(P - A, 3); run = dict(at=A, fade_in=.05, fade_out=.10)
    L = [{"sound": "switch/push", "pitch": -8, "at": 0, "gain": -1}, {"sound": "lock/latch", "pitch": -6, "at": .08, "gain": -6, "lowpass": 5000},
         *[{"sound": "drill/electric", "seed": k % 2, "cut": [.5, 2.1], "pitch": pi, "at": round(A + t, 3), "gain": -6, "lowpass": 4800, "highpass": 350, "fade_in": .2, "fade_out": .2} for k, (t, pi) in enumerate(drills)],
         {"sound": "vacuum/cleaner", "dur": D, "pitch": 2, "gain": -4, "lowpass": 4200, "highpass": 200, "bend": [[round(x * D, 3), y] for x, y in bend], "level": [[0, -12], [round(D * .2, 3), -1], [round(D * .8, 3), 0], [D, -8]], **run},
         {"sound": "switch/push", "pitch": -6, "at": P, "gain": 0}, {"sound": "lock/latch", "pitch": -5, "at": round(P + .05, 3), "gain": -5, "lowpass": 5000}]
    json.dump({"name": name.lower().replace("-", "_"), "says": says, "space": "booth", "dur": f(total), "layers": L}, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
recipe("SWITCH_rewind-short_option5_vcr_v1", "a VHS video recorder stopped, rewound for two seconds, then PLAY", 6, 54, 96, [(0, 2), (.72, 5), (1.0, 3)], [[0, -4], [.3, 2.4], [.72, 4], [1, -5]])
recipe("SWITCH_forward_option5_vcr_v1", "a VHS video recorder stopped, wound forward for two seconds, then PLAY", 6, 58, 90, [(0, 5), (.80, 5), (1.12, 3)], [[0, -2], [.2, 5], [.7, 5], [1, -4]])
