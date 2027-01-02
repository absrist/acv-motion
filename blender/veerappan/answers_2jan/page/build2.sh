#!/bin/bash
# builds the page into web2 (needs the clips there)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
export WALK="Found it. In 125 pictures, 1 of the 5 men was smeared, because his step jumped. The clip also ran 1.22 times too fast. Both are fixed, and no face is left in it. It's still rendering, so you see the first 9 seconds."
export WALKCLIP="walk.mp4|First the old one, then the new one (18 seconds)"
export COWS="Not only the faces. A real head looked wrong on the old body, so I built new animals from head to tail. They walk the same way as before."
export COWCLIP="cows.mp4|How they walk: a small, rough test (12 seconds)"
$PY -I $S/marks/build2.py $S $S/marks/web2/index.html
