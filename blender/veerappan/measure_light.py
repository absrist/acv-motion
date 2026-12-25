"""how dark a night still is, against LOOK_01 (39 average, brightest 5 % from 71): python -I measure_light.py <png> ..."""
import sys, numpy as np
from PIL import Image
for q in sys.argv[1:]: a = np.asarray(Image.open(q).convert("RGB"), float) @ [.2126, .7152, .0722]; print(q.split("/")[-1], "average %.0f  middle %.0f  brightest 5 %% from %.0f" % (a.mean(), np.median(a), np.percentile(a, 95)))
