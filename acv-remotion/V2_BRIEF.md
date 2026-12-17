# Review round 2 (11 Dec 2026): shared brief for everyone rebuilding shots

Film: "Bengaluru: The City Running Out of Room", a calm LEMMiNO-style documentary in colour for the YouTube channel ACVIO.
The user reviewed the first graphics and found them **bland**. What they want, in their words:
- "A crisp visual for every frame, detailed, textured and clear."
- "Always we try to get the detailed graphics, textures, like how GTA VI is so detailed."
- "Keep the texts and explaining terms as is" (do NOT reword on-screen text unless your task gives a fact fix).
- "Always use Bengaluru, even when I say Bangalore."
- "The archival footage should look like archival footage... Whenever archival footage is shown, they do not cover the entire frame, but only a part, like in grids or boxes."
- "Whenever you are showing the roads on graphics, show detailed view of the city, cars, bikes, maybe a 3D aerial view, camera panning from right to left like a drone shot."
- "Whenever we show Bengaluru map, show the ring roads, ORR, NICE, also some of the main roads connecting."
- "Use google maps as source for constructing map base." (done: see GMap below)
- They LIKE the Thirst chapter card (`ChapterCardThirst` in src/acv/Ch78.tsx): "it has that motion to show what is about to happen".

## Hard rules
- 1920x1080, 24 fps. No source or credit lines on screen, ever. No people close up, no brand or company names, no logos (except the channel's own `<Logo />`).
- House style: read `S:\ACViO\Assets\_Channel Assets\ACV Style.md` first. Paper look for charts, day look for maps and 3D, warm for the good side, cool and muted for loss. Fonts and colours come from `src/acv/theme.tsx` (`serif`, `sans`, `mono`, `C`, `Paper`, `Logo`) and `src/acv/Ch1Maps.tsx` (`D`, `Tag`, `Header`, `Finish`, `clamp`, `useJson`). `fade(f,a,b)` is exported from `src/acv/Ch5.tsx`. Alarm red is `#C4281C`.
- Count people in lakh and crore, with millions in small type.
- Work ONLY in the files your task names. Other agents are editing other files in this project at the same time. Never edit `src/Root.tsx`, `theme.tsx`, `Ch1Maps.tsx`, `GMap.tsx` or anyone else's file; if you need a change there, say so in your report.
- Do not install packages (no `npm install`, no `remotion add`, no pip). If something would need one, say so in your report and work without it.
- Do not delete or overwrite existing outputs. New versions get a new version number (`_v2`, `_v3`).
- Downloads: only open public data (OpenStreetMap Overpass, Natural Earth, Wikimedia Commons, DataMeet / geoBoundaries on GitHub) with `curl.exe -A "acv-graphics/1.0"`. Put raw downloads in a new folder under `C:\Users\ACV\Documents\ACV-CLAUDE-Tools\motion\data\`. Nothing else.

## Project and commands (Git Bash)
```
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
export PATH="/c/Program Files/nodejs:/c/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
npx tsc --noEmit                       # errors in files that are not yours: ignore them
npx remotion still <CompId> out/v2/<name>_f<frame>.png --frame=<n>          # 3D comps: add --gl=angle
npx remotion render <CompId> out/v2/<name>.mp4 --crf 14 --concurrency=3      # 3D comps: add --gl=angle
```
- Python with PIL / numpy / cv2: `/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe -I script.py`. Plain python for text work: `python -I`. Keep scripts in `D:\Comfy-Desktop\ACV-Tools\scripts\`.
- Your compositions are registered in YOUR file's `Reg...` component (already imported by Root.tsx). Add `<Composition id=... />` lines there.
- Data files go in `public/<your folder>/`. Load JSON with `useJson("folder/file.json")`, pictures with `<Img src={staticFile(...)} />`, video with `<OffthreadVideo src={staticFile(...)} />`.
- Finished mp4s: copy to `S:\ACViO\Bengaluru - The City Running Out Of Room\05 Videos\Graphics\` with the name given in your task.

## How to get detail and texture here (what works in this project)
- Grain and paper: SVG `feTurbulence` overlays (see `Paper` and `Finish`). Layer two scales of noise (fine grain + large soft mottling). Paper fibres: stretched turbulence (`baseFrequency="0.02 0.6"`).
- Hand-drawn edges: `feDisplacementMap` fed by `feTurbulence`, seed stepped every 3 frames for a gentle boil, or fixed for a printed look.
- Depth on flat art: soft drop shadows, inner shadows, a highlight edge, tiny imperfections (misregistered second colour, ink bleed, halftone dots via an SVG pattern).
- Small things make it feel alive: windows that light one by one, birds, dust, heat shimmer, tiny cars moving, water ripples, drifting cloud shadows. Slow and few; this film is calm.
- 3D (`@remotion/three`, three.js): `InstancedMesh` for cars and trees; window grids drawn once on a `CanvasTexture` (use as `map` and `emissiveMap`); darker vertex colours near the ground for fake ambient occlusion; one sun light with soft shadows; `FogExp2` for depth. `@react-three/postprocessing` renders BLANK in Remotion: do not use it. Tilt-shift = CSS `backdrop-filter: blur()` strips with a gradient mask; vignette = CSS gradient. Template to read: `src/acv/LakeToStation3DDay.tsx` (the user approved this day look) and its data script `ACV-CLAUDE-Tools/scripts/prep_majestic_3d.py`.
- Avoid: flat boxes with one-colour fills and nothing else, empty backgrounds, default easing on everything, text that is the only moving thing.

## Google Maps base (`src/acv/GMap.tsx`, read it)
- Aerial pictures captured from Google Maps with labels off live in `public/gmap/<name>.jpg` with `<name>.json` (centre lat/lon, zoom, size). `mkProj(meta)` turns lon/lat into picture pixels (verified: OSM roads land exactly on the picture).
- `<GStage name meta cam grade>` shows the picture with a camera `{cx, cy, s}` in picture pixels and gives you an SVG layer in the same space; `k` is "picture units per screen pixel" so `strokeWidth={2*k}` is 2 px on screen.
- Ready layers for Bengaluru from `public/gmap/citybase.json` (`useCityBase()`): `RoadNet` (road classes), `RingRoads` (Outer Ring Road + NICE Road), `RoadLabels`, `CityLimit`, plus `orr_stretch`, `metro`, `rail`, `outline`. `AerialFinish` adds the vignette. `Callout` is the cream label for aerial shots.
- Capture another view: `node /c/Users/ACV/Documents/ACV-CLAUDE-Tools/scripts/gmap_capture.mjs <name> <lat> <lon> <zoom> <cssW> <cssH> sat 1` (set `GMAP_WAIT=20000` for big ones), then convert the PNG to JPEG (quality 93) next to it. Captures so far: `blr_sat_z13` (city, 3840x3200), `orr_sat_z15` (ORR stretch, 3840x3200), `kaveri_sat_z11` (Mysuru to Bengaluru, 3840x2400), `karnataka_sat_z8` (whole state, 3000x3400).

## Checking your own work (required)
- Render stills at 4 or more frames per shot and LOOK at them (Read the PNG). Check: nothing clipped or overlapping, text readable, the frame is not bland (ask: would a viewer pause to look at the detail?), numbers match your task.
- Then render the mp4 and look at one frame taken from the mp4 itself.
- Report (under 300 words): each file made and where, what it shows second by second in one line, any number or wording you changed and why, anything you could not do or did not check. Do not claim it "looks great"; say what you saw.
