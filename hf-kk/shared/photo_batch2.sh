#!/bin/bash
# Appana: two more takes of the father carrying his son (user, Dec 14), same clothes as the hero
cd /d/Comfy-Desktop/ACV-Tools/scripts
PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/standalone-env/python.exe
C="Candid 35mm film photograph, real photo, natural colours, 50mm lens."
F="Realistic skin and cloth texture, natural proportions, correct hands with five fingers, photorealistic, no text, no logo, no signboards."
WHO="a lean Indian father in his thirties in a plain cream-white half-sleeve cotton shirt and a white dhoti, carrying his five-year-old son on his shoulders, the boy in a cream half-sleeve shirt with short black hair"
S="111 222 333 444 555 666"
run() { $PY -I zimage_t2i_job.py "$C $2 $F" 1920 1088 kk/$1 $S && echo "done $1"; }
run ap_shoulders_side "Three-quarter side view at eye level from the right, $WHO, the boy smiling with both small hands resting on top of his father's head, the father holding the boy's two ankles at his chest, the father's face half turned away, walking along a dusty village market road in Karnataka, market stalls with cloth awnings and coconut palms softly out of focus, warm golden late-afternoon light, dust in the air, medium shot from the waist up, plain sky on the right side of the frame." 
run ap_shoulders_low "Low camera close to the ground behind them on a dusty village road in Karnataka, $WHO, both seen from behind walking away, the father's bare heels and old worn brown leather chappals sharp in the foreground, the rest of them rising tall against a warm golden sky, coconut palms and market stalls far away out of focus, long shadows, dust in the low sun, empty road on the left side of the frame."
