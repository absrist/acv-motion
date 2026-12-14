# Prints the left/right edges of the bright content (text, lines) and how far its middle sits from the frame's middle.
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("L"); W, H = im.size; px = im.load()
th = int(sys.argv[2]) if len(sys.argv) > 2 else 90
cols = [x for x in range(W) if any(px[x, y] > th for y in range(0, H, 2))]
rows = [y for y in range(H) if any(px[x, y] > th for x in range(0, W, 2))]
l, r = min(cols), max(cols); t, b = min(rows), max(rows)
print(f"{sys.argv[1]}: content x {l}-{r} (left margin {l}, right margin {W-1-r}), middle {(l+r)/2:.0f} vs frame {W/2:.0f} -> off by {(l+r)/2 - W/2:+.0f} px; y {t}-{b}")
