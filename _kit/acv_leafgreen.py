"""Give the grey trees of a finished picture the film's half green (user, 23 Dec), with a cutout from flashback/leaf_matte.py. Same colours and the same
tree-by-tree mix as acv_recolour.green_leaves(.5). Everything outside the leaves stays exactly as it was."""
import numpy as np
GREEN, OLIVE, SPREAD = (0.66, 1.12, 0.42), (0.95, 1.06, 0.40), 0.35
_lum = np.array([0.2126, 0.7152, 0.0722], np.float32)


def green(rgb, matte, amount=0.5):
    """rgb: float 0..1, display values, RGB; matte: float 0..1 picture from leaf_matte.py (R = leaf, G = tree number x leaf)"""
    m = np.clip(matte[..., 0:1], 0, 1); a = np.clip((m - .12) / .88, 0, 1); r = np.where(m > .02, matte[..., 1:2] / np.maximum(m, .02), .5)      # the first 12% is only mist noise
    r = np.clip(r, 0, 1)
    g, o = (np.array(c, np.float32) / np.dot(c, _lum) for c in (GREEN, OLIVE)); tint = 1 + amount * (g * (1 - r) + o * r - 1); br = 1 - SPREAD / 2 + SPREAD * np.modf(r * 7.31)[0]
    lin = np.clip(rgb, 0, 1) ** 2.2; y = lin @ _lum; grey = y[..., None] * .25 + lin * .75                     # the leaf keeps its cold light, as in the new shots
    new = np.clip(grey * tint * br, 0, 1) ** (1 / 2.2); return (rgb * (1 - a) + new * a).astype(np.float32)
