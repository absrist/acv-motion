#!/bin/bash
# Extra photos for the Set 1 lyric videos (Real Photo Look recipe). 4 seeds each.
cd /d/Comfy-Desktop/ACV-Tools/scripts
PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/standalone-env/python.exe
C="Candid 35mm film photograph, real photo, natural colours, 50mm lens, eye level."
F="Realistic skin and cloth texture, natural proportions, correct hands with five fingers, photorealistic, no text, no logo, no signboards."
S="101 202 303 404"
run() { $PY -I zimage_t2i_job.py "$C $2 $F" 1920 1088 kk/$1 $S && echo "done $1"; }

# Appana Hegalu: warm golden village, people from behind
run ap_chappal "Close-up at ground level of a pair of old worn brown leather chappals, one strap torn, left side by side on the stone doorstep of a village house in Karnataka, red oxide floor, a brass pot softly out of focus behind, warm morning light, empty space on the left side of the frame." &
run ap_wall "The inside of an old village house in Karnataka, a plain lime-washed wall in soft warm window light, faded and slightly uneven, a wooden door frame painted faded blue on the right edge, a small wooden shelf with a brass lamp near the top right, a large plain area of wall on the left half of the frame." &
run ap_busstand "A small village bus stand on a dusty road in rural Karnataka at dusk, a simple concrete shelter, a middle-aged father in a white shirt and white dhoti standing by the road seen from behind, his right hand raised in a wave, a bus very far away down the road as a small blur, warm orange and pink sky, coconut palms." &
run ap_steps "Sunset at the stone steps of a small old village temple in Karnataka, a young man in his twenties in a white shirt and his elderly father with grey hair in a white dhoti sitting side by side on the steps, seen from behind, warm golden light, a tall coconut palm, long shadows." &
run ap_together "A dusty village market road in Karnataka at golden hour, coconut palms and market stalls with cloth awnings, a young man in a white shirt walking slowly beside his elderly grey-haired thin father in a white dhoti, the father's arm resting on his son's shoulders, both seen from behind walking away down the middle of the road, warm low sun, dust in the air." &

# Ilkal Seeri Hudugi: North Karnataka, bright and festive
run il_jaatre "A village jaatre fair in North Karnataka at dusk, a small colourful giant wheel lit with bulbs, sweet stalls with piles of orange jalebi and colourful toys and balloons, strings of small lights, a crowd of people far away, dusty ground, festive warm light." &
run il_doorway "A beautiful curvy young woman in a traditional red Ilkal saree with a small checked pattern and a broad dark maroon border, the saree draped to show her slim waist, a fitted short-sleeved maroon blouse with a deeper neckline, leaning playfully on the wooden door frame of a traditional North Karnataka stone house, a colourful rangoli on the ground in front of the door, her face turned three-quarters away with a teasing smile so half her face is visible, jasmine in her long braid, green glass bangles, bright morning sun, empty space on the right side of the frame." &
run il_lamps "A narrow lane beside an old stone temple in North Karnataka at night during a festival, many small glowing oil lamps along the temple wall and strings of warm paper lanterns overhead, the carved temple tower softly lit, a few people far away, festive and warm." &
run il_chariot "A temple chariot festival in Badami in North Karnataka, a tall carved wooden temple chariot decorated with colourful flags, flowers and cloth, a large crowd pulling thick ropes, seen from far away, red sandstone cliffs behind, dust and marigold petals in the air, bright afternoon light." &

# Kannalle Ondu Kavithe: monsoon Bengaluru, soft and dreamy
run kn_window "Raindrops on a glass window at dusk in Bengaluru, seen from inside a dark room, blurred warm street lights and a green tree outside, soft bokeh, cozy and quiet, no people." &
run kn_cafe "Two small steel tumblers and davaras of South Indian filter coffee on an old wooden table by a rain-streaked window in an old Bengaluru cafe, warm light inside, green trees outside in the rain, thin steam rising from the coffee, empty space on the left side of the frame." &
run kn_lake "A red and orange sunset over a calm lake in Bengaluru with rain trees around it, a young man in a casual shirt sitting alone on a wooden bench by the walking path, seen from behind, waiting, the sky reflected in the water." &
run kn_boat "A low angle close-up of a small white paper boat floating on a rain puddle on a Bengaluru street, the puddle reflecting trees and a pale sky, a few fallen yellow copper pod flowers floating on the water, soft overcast light." &
run kn_umbrella "Night in Bengaluru in light rain, a young couple standing close together under one black umbrella beneath an old street lamp on a quiet tree-lined road, seen from behind, the woman curvy in a fitted kurta leaning her head on the man's shoulder, wet road shining in the warm lamp light." &
wait; echo ALLDONE
