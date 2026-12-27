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

THE FULL-SIZE PASS (27 Dec, night): look at every waiting scene twice, big, before it costs hours
full_two.py    -- <out prefix> <frame> <frame>: 1280x720, 40 samples, 2 frames of the scene that is open
full_run.py    goes through every free scene of the render list with full_two.py (20% and 80% of its length); waits while the graphics card is full or a music or editing app is open
full_sheet.py  OUT_PREFIX first count: 3 scenes a sheet, in the order they were made
full_jolts.py  runs ../jolt_check_v1.py over every packed scene (a camera that jumps in 1 frame)
full_strip.py  <clip.mp4> <out.png>: 6 pictures of a clip and how much changes between them
full_grab.py   <out.png> <clip.mp4>@<frame> ...: frames of finished clips side by side
full_smpinfo.py  samples, noise limit, blur, textures of the scene that is open (compare version 2 with version 1 before it goes on the list)
cpu1080.py     like cpu1.py, at 1920x1080
