2026-12-18 16:52 (Mac) - AGREED SPLIT for the Veerappan Blender shots (full text: claude-memory\current-work.md, "For the PC", READ FIRST block).
PC : GPU = ComfyUI only. CPU pcshare lane keeps rendering S05 backwards; no encoding. It skips frames already on S: and ends by itself.
Mac: S02 backwards (meets the PC's 1-78), then S05 forwards from f_0001 (meets pcshare). Mac frames land on S: every ~45 s.
     The Mac skips any frame with a fresh .claim on S:, so nothing is rendered twice.
Mac, at the end: fills gaps, encodes the four <shot>_v1.mp4, builds the finishing comp (hf-veerappan/ch01-blender), copies all to S:,
     updates the film's Project Notes and current-work.md, and shows the user.
