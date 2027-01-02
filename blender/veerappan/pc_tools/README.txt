Copies (27 Dec 2026) of the small tools of the PC chat "VEERAPPAN DOC": the render loop (queue_pc.sh, guard.sh), clip finishing (fin.sh, master.sh), checks (th.py, seqcheck.py), previews (few.py, quick.py, strip7.sh, run.sh). They still point to the chat's scratch folder; the originals live there. If that folder is gone, change S= at the top of each script.

27 Dec, night:
  few.py        only some frames of a small preview (640x360): -- <out prefix> "a-b/step,..."
  cpu1.py       1 small picture of a scene on the processor: -- <out.png> <frame> blur|no   (is the test the same as the packed scene? then same.py)
  same.py       compares those pictures with the moving tests (edit its list P)
  seqcheck.py   <folder> <sheet.png> <cols> [every n-th]: broken pictures, brightness, jumps
  join2.py      <folder of f_XXXX.png> <out.mp4> <step>: small preview at 24 fps
  crops.py      OUT.png SIZE picture:x,y ...: details at full size
  fq.sh, fq.py  FILE:frame ...: chosen frames of packed scenes at final quality (WAITFOR=0 starts at once)
  sheets.py     CHAPTER ...: every picture of a chapter of the silent test in film order, on sheets
  rows.py       CHAPTER [from] [to]: each picture with the exact words said over it, in seconds
  addq.py       puts scenes on the shared render list

MEN AND THEIR CLOTHES (27 and 28 Dec, night)
walkers.py     who walks in the open scene and how large he gets (pixels of his height)
man_crop.py    -- <prefix> <root> <frames 5,9,13> [samples]: cuts 1 man out of the picture at 1080p ("Image too small" = he's outside the picture then)
zoomin.py      -- OUT.png FRAME x0 y0 x1 y1 SCALE [samples]: a small part of 1 picture, much larger; CPU=1 for the processor
what_is_there.py  -- FRAME x y [x y ...]: which object and material fills a spot of the picture (0 to 1, y from the top) (29 Dec)
joinpv.sh        FOLDER PICTURES OUT.mp4 SHEET.jpg "sec sec ...": every-2nd-picture preview (640x360) -> a smooth 24 fps clip in Review sheets + a sheet of moments; paths inside (29 Dec)
cow_dent.py      -- OUT_PREFIX: how deep is the dent in front of a cow's hind leg over 1 step; cow_hooves.py: does every hoof stay on its leg (29 Dec)
heads.sh, headsheet.py   every near head of a scene, cut out, on 1 sheet
view.py        -- <glb> <out.png>: a model from 4 sides
sheet.py       <folder> <prefix> <out.png> <brightness> [cols]: cut-outs on 1 sheet
whatchanged.py -- <out.json>: a scene as numbers; wcdiff.py OLD.json NEW.json: only what differs

THE FULL-SIZE PASS (27 Dec, night): look at every waiting scene twice, big, before it costs hours
full_two.py    -- <out prefix> <frame> <frame>: 1280x720, 40 samples, 2 frames of the scene that is open
full_run.py    goes through every free scene of the render list with full_two.py (20% and 80% of its length); waits while the graphics card is full or a music or editing app is open
full_sheet.py  OUT_PREFIX first count: 3 scenes a sheet, in the order they were made
full_jolts.py  runs ../jolt_check_v1.py over every packed scene (a camera that jumps in 1 frame)
full_strip.py  <clip.mp4> <out.png>: 6 pictures of a clip and how much changes between them
full_grab.py   <out.png> <clip.mp4>@<frame> ...: frames of finished clips side by side
full_smpinfo.py  samples, noise limit, blur, textures of the scene that is open (compare version 2 with version 1 before it goes on the list)
cpu1080.py     like cpu1.py, at 1920x1080

THE LOOP, VERSION 2 (28 Dec)
queue_pc_v2.sh  the same loop, and the temple flame (Ending S13, "byhand" on the list) is its last job
queue_pc_v3.sh  START THIS ONE (28 Dec): v2, and it also gives way while a watching page plays in the browser (title begins with PLAYING); 29 Dec: also while VLC or another video player is open
guard2.sh       guard.sh with the same new rule
rest2_28dec.sh  new road edge of VIII: packed scene S03, 2 stills of S21 in 4K, newer film parts
flame_pc.sh    the flame: day still + 718 flame pictures as 2 layers of light, mixed to 1000 pictures, then clip, master and "done" like every scene. Can be started again at any time

post.sh        <name> <frames>: the step after Blender for scenes with a <name>.post file beside the packed scene (the farm at night: 2 tones, rain). The loop calls it by itself
fin.sh         new on 28 Dec: no extra grain when there is a .post file

THE 5 MEN ON THE ROAD (28 Dec)
five_r.sh      SHOT frames [VAR=VAL ...]: builds WALK or SIT, stills, the 2-tone step, 1 sheet
five_look.py   -- <prefix> w h samples name:px,py,pz:lx,ly,lz:lens ...: the open scene from any side
five_post.py   OUT.jpg COLS raw.png ...: the 2-tone step for a few stills, on 1 sheet
five_pre.sh    FOLDER NAME FRAMES: a small preview with every 3rd picture gets all of them, then the 2-tone step
five_sh.py     OUT COLS WIDTH pictures ...: contact sheet
feet_on_ground.py   -- 20,200: how far every figure's soles are above or in the ground, at these frames (farm scenes)
feet_heel.py   is a shoe flat? lowest point from heel to toe

FASTER? (28 Dec: tested, nothing to gain without changing the picture)
ab.py          -- <out prefix> <frame> "name:attr=val,..." ...: the same picture with other render settings, timed
ab_cmp.py      A.png B.png ...: how far those pictures are apart
scan_queue.py  -- k n: what is in every open scene of the list (mist, leaves, lamps)
swap_repaired.sh NAME ...   a repaired scene (renders/final/_new) takes the old one's place, here and on S:; the old file goes to renders/final/before_folds
figure_alone.py -- OUT FRAME ROOT x0 y0 x1 y1 SCALE   1 figure alone in even light: before and after clean_folds (28 Dec)
scene_same.py -- NAME a|b   is a repaired scene file the same as the old one? settings, small picture, biggest man
blink_check.py OUT.jpg STEP FOLDER|master.mov ...   does something blink from picture to picture? The movement is taken out first; under 0.05 % over 8 = calm (28 Dec)
region.py -- PREFIX x0 y0 x1 y1 f,f,f   a part of the picture at real full quality, for many pictures in a row: seconds instead of minutes
flickvar.py -- PREFIX x0 y0 x1 y1 f,f,f base,noglow,onlymine,dry,smp384,sampnone   which light makes the noise? the same pictures, each time with something switched off
glow_scan.py   which glowing shapes does Blender treat as lamps in a packed scene?
glow_ab.py -- PREFIX f,f,f base,none 50   old and new setting for them, then glow_measure.py PREFIX f,f,f; the fix is ../glow_not_a_lamp_v1.py
seed.py -- PREFIX FRAME [50] [sss0,coat0,matt,nomoon,nokeys]   the same picture with 3 seeds: what differs is pure noise; with a list: which lamp or material makes it; one.py PREFIX 1,2,3 NAME measures it
patch_nightpath.sh   next start: the men in pictures 1 to 350 of the night path

29 Dec, night:
  flat_bed.py     -- <out.blend | -> <stone> <box> [margin .010] [soft edge .10]: a rounded stone gets a flat bed under a box
  what_is_there.py -- FRAME x y [x y ...]: which object and material stands at this point of the picture
  joinpv.sh       small preview from every 2nd picture; its in-between pictures are computed (ghosts there aren't in the scene)
  tmax_test.py    -- OUT_FOLDER picture ...: does this scene have black specks from too few transparent bounces? The same picture with 32 and 128
  flame_pc.sh     the film's last picture, version 2 (brass lamp that stands on its stone): 1 day still, 124 pictures of the lamp, mix by flame_standing_v1.py, clip. Last job of the loop. Tested from start to end in small on 29 Dec
  flame_pc_v2-circles.sh   the same with the lamp moved in circles (594 pictures, flame_comp_v2.py): only if the user prefers it

2 Jan 2027:
  smear_check.py  -- clip [clip ...]: finds single pictures in which 1 man or thing is suddenly smeared (something jumps inside the open shutter). Found the 125 smeared pictures of the 5-men walk. Run it on every new clip with people
