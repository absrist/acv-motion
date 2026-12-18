2026-12-18 15:32 - The Mac is rendering these shots too (user: "go for the full generation ... Tell that to pc").
The Mac renders each shot from its LAST frame backwards (order S04, S03, S05, S02) on Metal, ~4 s a frame,
and copies its finished frames into the same S:\ACViO\...\05 Videos\Blender\<shot>_v1\frames\ folders every ~45 s.
The PC lanes skip those frames by themselves. Keep both PC lanes running; don't delete or re-render frames you
didn't make. render_night.py encodes each MP4 when all frames exist. Details: claude-memory\current-work.md, "For the PC".
