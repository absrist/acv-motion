"""PY post.py OUT.jpg COLS raw.png ...   : the farm's 2 tones and rain on each still, side by side"""
import sys, os, subprocess; from PIL import Image
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures/farm_people_post_v1.py"; o, c = sys.argv[1], int(sys.argv[2]); I = []
for i, f in enumerate(sys.argv[3:]): g = f.replace(".png", "_g.png"); subprocess.run([sys.executable, "-I", V, f, g, "--zoom", "1", "1"], check=True); I.append(Image.open(g).convert("RGB"))
w, h = I[0].size; r = -(-len(I) // c); s = Image.new("RGB", (w * c, h * r)); [s.paste(x, ((i % c) * w, (i // c) * h)) for i, x in enumerate(I)]; s.save(o, quality=92)
