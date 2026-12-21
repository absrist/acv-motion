# Flashback 1 v3, the PC's part (PC, 21 Dec 2026)

Kept apart from `FB1_v3_WORK_NOTES.md` (the Mac's live handover) so the two machines never edit the same lines.

## Renders on the PC GPU (OptiX)
The last two shots of the Mac's queue, same settings as the Mac (384 frames, 48 samples, 100 %, same x264 encode):
- S08 checkpost (`fb1_checkpost_v2.blend`) -> `Flashback 1 v2/FB1_S08_checkpost_anim_v2_frames/` -> `FB1_S08_checkpost_anim_v2.mp4`
- S07 tusks (`fb1_tusks_v3.blend`) -> `Flashback 1 v2/FB1_S07_tusks_anim_v3_frames/` -> `FB1_S07_tusks_anim_v3.mp4`
Started 21 Dec 16:40 with `bash render_fb1_pc_lane.sh` (frames straight to S:, skips frames already there, so it resumes;
log `renders/logs/fb1_pc_lane.log`). About 55 s a frame on the 3060 at 48 samples (the checkpost, tested at frames 1/192/383).
- `render_frames_pc.py` = the PC copy of `render_frames_mac.py`. The .blends saved on the Mac hold image paths relative
  to ~/ACViO (18-22 missing on the PC); it points them back at S:/ACViO and stops if any is still missing.
  `VEER_GPU=0` renders on the CPU (test frames beside the GPU lane).
- The Mac was asked to drop these two from `SHOTS` in `render_fb1_moves_mac.sh` (or acvio_pull before it reaches them:
  its renderer then skips every frame already pulled).

## Overlay for the new dam move
`FB1_S01_dam_anim_v2_overlay_v1.mov` (Graphics/Flashback 1 v2/Overlays): same cards as v1 (1934, red dot + "Mettur Dam",
then "Villages under the lake"), the points now follow the moving camera. Track: `track_fb1_s01_dam_v2.py` ->
`tracks/FB1_S01_dam_anim_v2_track.json` (frame 1 of the move = the old still's camera, so the v1 picks were cast into the
scene there and projected every frame; both visible all 384 frames). Built by `hf-veerappan/build_fb1_overlays_v1.py S01move`.
Checked on two CPU test frames (96, 300): dot on the crest, label beside the drowned temple.
The other FB1 overlays (S03 tracked on the unchanged CH01 render; S05 dates, S06 and S07 counters fixed on screen) fit the
new moves as they are. In Premiere: `FB1_S01_dam_anim_v2.mp4` on V1, this overlay on V2, same start.
