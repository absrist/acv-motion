# Flashback 1, v3 work notes (Mac, started 21 Dec 2026)

Live handover file: if Claude stops (usage limit), a new chat on either machine reads this first and carries on.
Folder: `ACV-CLAUDE-Tools/motion/blender/veerappan/flashback/` (synced by the motion repo; .blend over 50 MB and frames are not).
Film folder (Mac): `~/ACViO/Veerappan - The Man The Forest Hid/` (PC: `S:\ACViO\...`).

## The user's notes being done (21 Dec 2026)
1. Elephants: right shape, a little motion (tail wiggle, trunk). DONE as a build; rendering.
2. Sandalwood hut: bigger logs, not empty, grey/white hut, logs and main subjects lit in our colours. DONE as a build; render queued.
3. Camera motion on FB1 shots (subtle pans, cinematic push, aerial looks) + very subtle depth blur. BUILT + TESTED for dam, village, tusks, checkpost; renders queued.
4. Subtle glossy look: surfaces shine a little where light hits them (user, 21 Dec ~16:50). DONE in all six scenes (coat 0.12, rough 0.32 on supports; subject +0.12).
5. Whole-film storyboard from ChatGPT. DONE: `03 Storyboard/GPT References/11 Whole-film storyboard v1/` (14 sheets, README, `_Overview_whole_film_v1.jpg`).

## Look rules (keep)
- Whites/greys (#F2F0E9 to #303532) under a dark teal-green night with mist; warm light only from the subject's own lamp/fire.
- Glow and gloss ONLY on the main subject; supporting elements matte and darker. Gloss is subtle: coat 0.1-0.25, roughness 0.3-0.5 on the subject, wet sheen on ground near water.
- Grain light (<= 15-18%), no sharp edges (small bevels).

## Shots and status
| Shot | Builder | .blend | Output | Status |
|---|---|---|---|---|
| S06a elephants at the waterhole | build_fb1_elephants.py (+ fb1_elephant_rig.py) | fb1_elephants_v2.blend | Flashback 1 v2/FB1_S06a_elephants_anim_v2_frames | DONE 21 Dec 18:34, 1080p, on Mac + S: |
| S06 sandalwood hut | build_fb1_hideout_v3.py | fb1_hideout_v3.blend | Flashback 1 v2/FB1_S06_hideout_v3_frames | RE-RENDERING at 1080p on the Mac since 22 Dec 15:55 (~22 s/frame, ready ~18:20). The 21 Dec version was 960x540 by mistake (blend saved with FB1_RES=960x540); kept as FB1_S06_hideout_v3_anim_540p_draft.mp4 |
| dam | build_fb1_dam.py | fb1_dam_v2.blend (1920) | Flashback 1 v2/FB1_S01_dam_anim_v2_frames | DONE 21 Dec 20:17, 1080p, on Mac + S: |
| village | build_fb1_village.py | fb1_village_v2.blend (1920) | Flashback 1 v2/FB1_S05_village_anim_v2_frames | DONE 22 Dec 08:00, 1080p, on Mac + S: |
| tusks | build_fb1_scenes.py tusks | fb1_tusks_v3.blend (1920) | Flashback 1 v2/FB1_S07_tusks_anim_v3_frames | DONE on the PC 22 Dec 01:32, 1080p, on Mac + S:. Look: ground upper left shines like wet plastic with the gloss; consider FB1_GLOSS lower for the ground |
| checkpost | build_fb1_checkpost.py | fb1_checkpost_v2.blend (1920) | Flashback 1 v2/FB1_S08_checkpost_anim_v2_frames | DONE on the PC 21 Dec 23:28, 1080p, on Mac + S:. Look: very dark, last third is mostly the lorry's dark side |

Render command (Mac, GPU, skips frames already on disk, so a stopped render resumes):
`/Applications/Blender.app/Contents/MacOS/Blender -b <scene>.blend --python render_frames_mac.py -- "<frames dir>/f_" 1 384 48 100`
Only ONE Blender on the Mac GPU at a time (two ran out of GPU memory). Test stills on the CPU: `VEER_GPU=0 FB1_RES=960x540 Blender -b --factory-startup --python <builder> -- <blend> <still.png> 24`.
Encode when frames are done: ffmpeg, x264 crf 14 `-tune grain`, light noise (see working-notes "Blender day look"). Progress-bar job files: `~/.claude/progress-jobs/veer_fb1_*.json`.

## Mac changes to the PC's scripts (Windows unchanged)
- build_fb1_scenes.py: `ACV` root (S:/ACViO on Windows, ~/ACViO on Mac), KIT path relative. Elephants/dam use `FB.ACV`.
- fb1_common.finish(): METAL on darwin, OPTIX otherwise; new `fix_paths()` remaps appended S:/ image paths.
- Backups of the originals: `/private/tmp/claude-501/s/712565198575/bak_*.py` (temporary) and `build_fb1_elephants_v1_PC.py`.

## Render queue (Mac)
`render_fb1_moves_mac.sh` (started 21 Dec 16:19, restarted 17:33 with dam + village only; background task; log `/private/tmp/claude-501/s/712565198575/fb1_moves_queue.log`):
waits for the elephants and the hut to finish, encodes both MP4s (`FB1_S06a_elephants_anim_v2.mp4`, `FB1_S06_hideout_v3_anim.mp4`),
then renders S01 dam and S05 village (384 frames, 48 samples) one at a time and encodes each to
`Flashback 1 v2/<name>.mp4`. If stopped: just run `bash render_fb1_moves_mac.sh` again (skips frames and MP4s already there).
S08 checkpost + S07 tusks render on the PC GPU instead (PC's render_fb1_pc_lane.sh, frames straight to S:, PC side in FB1_v3_PC_LANE.md; PC est. checkpost ~midnight, tusks ~06:00-07:00 22 Dec). The PC re-tracked the S01 overlay to the dam move: Graphics/Flashback 1 v2/Overlays/FB1_S01_dam_anim_v2_overlay_v1.mov (same start as FB1_S01_dam_anim_v2.mp4).
If the PC lane stalls: add the two shots back to SHOTS here, acvio_pull first (frames already on S: are skipped).
After it: swap the new MP4s into the review cut (FB1_review_cut_v2) in place of the old pushes, show the user.

## Kit changes 21 Dec (backups in /private/tmp/claude-501/s/712565198575/bak_*)
- _kit/acv_recolour.py: new `gloss=` (soft coat on supporting materials, subject coat +gloss). Default 0 = old behaviour.
- fb1_common.py: every RC.recolour call gets gloss 0.12 (env FB1_GLOSS); new `camera_move(name, loc0, loc1, look0, look1, lens, focus, fstop, frames, mid)` (eased Bezier, Track-To an empty, focus on a fixed empty); new `animate_noise({material prefix: rate}, frames)` (4D noise W keyed, for moving water/spray).
- Each builder reads FB1_FRAMES (default 384 = 16 s at 24 fps).

## Log (newest first)
- 22 Dec 23:05: user chose the film-rewind switch (PC 21:47). I-10 full render STOPPED at frame 350 (frames kept, shot not used), no FB1-S10. DONE: `build_ch01_fb1_joined_cut_v1.sh` -> `10 Exports/Review Drafts/CH01-FB1_joined_cut_v1.mp4` (9,028 frames, switch in at 4740, back at 8790); small map layer (`kidnap/locator_gajanur_v1.py` with a third argument); INTRO_S02 places v4; S15 places v4; 12 counters (`render_layers_mac.sh switch`). Nothing running. LESSON: grab check frames by frame number (`select`), not by `-ss` on plate and layer: the layer can come one frame late and look empty.
- 22 Dec 20:54: DONE and on S:, PC told: hut v4, FB1_review_cut_v4 (`build_fb1_review_cut_v4.sh`), all overlay layers v3 + maps + 6 glow plates (`hf-veerappan/render_layers_mac.sh <group>`), digits fix (places v4: S09, I-02, S11b; riots news v3), CH01_review_cut_v1 (`chapter1/build_ch01_review_cut_v1.sh`), stills INTRO S06 record card (Remotion `VeerIntroRecord.tsx`, has plate + dates layers) and S02 locator (`kidnap/locator_gajanur_v1.py`).
  RUNNING: I-10 rewind, `chapter1/run_i10_rewind_mac.sh` (half-size preview, then the full plate about 25 s a frame, 408 frames). If stopped: run it again, finished frames are skipped. THEN copy to S: `05 Videos/Blender/CH01_I10_rewind_v1/` (dates_v1.mov, quick-preview, plate_v1, preview_v1) and message the PC. FB1-S10 on hold: the user is choosing how to enter the flashback. The two stills wait for the user's yes.
- 22 Dec 19:05: user's notes on cut v3 (PC 18:48) being done. S09 map v2 DONE (Mac + S:). Hut v4 frames 1-210 rendering at **48 samples** (what v3 really used; the .blend's 96 gives a visible change), then `finish_fb1_cut_v4.sh` encodes the hut, builds S06 + S09 and joins FB1_review_cut_v4.mp4. If stopped: run `bash finish_fb1_cut_v4.sh` again. THEN: look at frame 210/211 and the joins, copy hut v4 + cut v4 to S:, update Shot List, message the PC. I-01 DONE and on S:. I-10 + FB1-S10: stills ready (`03 Storyboard/Review sheets/CH01_I10_FB1_S10_rewind_stills_v1.png`), waiting for the user's yes; scenes `chapter1/i10_rewind_v1.blend` (408 frames) + `s10_play_v1.blend` (288), overlays in `hf-veerappan/ch01-i10-ov/*/renders/`.
- 22 Dec 18:13: I-01 chapter opener rendering on the Mac GPU (192 frames, 1080p): title typed on the cassette's own label, from `chapter1/build_i01_opener_v1.py` + `i01_opener_v1.blend`. Output `05 Videos/Blender/CH01_I01_opener_v1/CH01_I01_opener_v1.mp4`. If stopped: rerun `render_metal.py -- "<dir>/frames/f_" all 96` (skips finished frames), encode, scp to S:. NEXT: I-10 + FB1-S10 (rewind), same cassette scene.
- 22 Dec 18:07: FB1_review_cut_v3.mp4 DONE (2:51, 4104 frames, 1080p, picture only), on the Mac and S:, PC told. Hut full size done and on S:. Joins checked, no black or frozen stretches. Waiting for the user's review. Mac now: I-01, then I-10 + FB1-S10.
- 22 Dec 16:09: user (via the PC, 16:03): finish pending work, make cut v3; PC stays idle today (FL Studio); fix S07 shine + S08 dark end in the grade, no re-render. FB1_review_cut_v3: 9 of 10 segments built and checked (`build_fb1_review_cut_v3.sh`, segments in `Flashback 1 v2/_review_cut_v3_segments/`). `finish_fb1_cut_v3.sh` waits for the hut MP4, adds it, joins (2:51, 4104 frames), copies to S: and messages the PC. If stopped: finish the hut render + encode, then run it again. AFTER: I-01, I-10 + FB1-S10.
- 22 Dec 15:58: all six clips checked (start/middle/end). Hut found at 540p, .blend rebuilt at 1920 and re-rendering (task log /private/tmp/claude-501/s/712565198575/s06_hut_full.log; to resume use the render command above, then encode). render_fb1_moves_mac.sh queue is finished. LESSON: after a test build with FB1_RES, rebuild and check resolution_x before queueing.
- NEXT: when the hut is done, scp it to S:, build FB1_review_cut_v3 with the new clips + dam overlay, show the user.
- 21 Dec 17:33 (times from `date` from now on; the stamps below were estimates): PC on, took S08 + S07 renders; Mac SHOTS cut to dam + village; storyboard folder (18 files) scp'd to S:. Elephants 267/384.
- 21 Dec 16:19: tusks + checkpost moves tested; all four rebuilt at 1920; queue started; progress job veer_fb1_moves.json. Elephants 127/384.
- 21 Dec ~16:05: dam + village camera moves tested (ends checked at 960x540, 16 samples). Hut rebuilt with gloss 0.12 (fb1_hideout_v3.blend, full res) before its render starts.
- 21 Dec ~15:50 (Mac): user: keep detailed notes (usage may run out); start camera moves for dam/village/tusks/checkpost; add subtle gloss. This file made.
- 21 Dec ~15:45: storyboard sheets done; hut v3 tested (end frame clean after removing the front-middle pole); elephants 68/384.
