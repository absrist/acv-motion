# Remix film shots in HyperFrames (Mac)

Film: "Why Every Bollywood Hit Is Now a Remix" (@acvbeats). Look map: `~/ACViO/<film>/03 Storyboard/Prompts/Remix_look_map_v2.md`.
Script: v3. Storyboard v2 sheet: `03 Storyboard/Frames/Storyboard v2/`. Storyboard source code to reuse: `03 Storyboard/Prompts/themes_mix.html`, `Remix_storyboard_frames_v1.html`.

## Done
- `_kit/data/rxw.js`: real data of Ranjha x Waalian: 1400-bin peak + RMS waveform (335.97 s) and YouTube's real "most replayed" heatmap (100 points; peak after the intro is at 67 s = 1:07, so label it "MOST REPLAYED · 1:07" instead of the storyboard's "1:04 best drop").

## First batch = cold open (stills first, video only after the user's yes, Frame Rules 12)
- **CH00_S01** (15 s): black -> real waveform rises, playhead over the 1:07 drop (played part yellow), heatmap curve above it, counter rolls up to 27,410,597 (keep that number; re-check before final), "UPLOADED 11 MAR 2022". Session bar "● RANJHA x WAALIAN · ACV MASHUP ... CH 00 / 08".
- **CH00_S02**: real capture of the @acvbeats videos page (not built yet).
- **CH00_S03** (20 s): timeline clip "Ishq Jalakar (Karvaan) · 2025" opens; inside it the old song "Na To Caravan Ki Talash Hai · Barsaat Ki Raat · 1960" ("old songs, wearing new clothes"). Waveform of the 1960 song = stand-in until the real clip is picked.
- **CH00_S04** (20 s): our own chart list (no Spotify UI), Dhurandhar's 11 tracks in album order light up one by one; the 6 built on old songs get a tag: Title Track <- Na Dil De Pardesi Nu 1995 (+ Jogi 2003); Ishq Jalakar <- Barsaat Ki Raat 1960; Teri Ni Kararan <- Lal Chand Yamla Jatt (year unknown); Run Down the City - Monica <- Piya Tu Ab To Aja, Caravan 1971; Move - Yeh Ishq Ishq <- Barsaat Ki Raat 1960; Ramba Ho <- Rambha Ho Ho Ho, Armaan 1981. No chart positions (none found). CHECK: does "every track" mean the 11-track extended album or the 6-track standard one? (Wikipedia, Dhurandhar (soundtrack); Times of India 19 Dec 2025, News18 18 Dec 2025.)
- **CH00_S05** (~8 s): plain title card; then the logo triangles (theme.tsx `Logo` polygons) as transport buttons, middle one lights yellow = rewind, year counter 2026 -> 1994, into CH01 (this is storyboard frame 01 "logo rewind").

## Setup notes
- One project per shot under `hf-remix/<shot>/`, shared `_kit` copied in by a small builder. Pattern: `hf-shots/ch03-s03-builtmap/index.html` (data-composition-id root, clips, `hf-seek` listener, `window.__timelines["main"]`).
- Fonts in `assets/fonts`: Fraunces + IBM Plex Sans (copy from hf-shots), Caveat (hf-kk) for FEED handwriting. No IBM Plex Mono file on the Mac: try HyperFrames' built-in one, check in a snapshot.
- Colours: bg #0b0b0c, ink #ece6da, yellow #ffd900, paper #efe5d3. Grain total <= 15-18 %.
- CLI on the Mac: `HYPERFRAMES_TELEMETRY_DISABLED=1 npx --yes hyperframes@0.10.33 snapshot --at ... -o snaps/x`, `check --json`, `render -o renders/x.mp4 --fps 24`.
- User, 2026-12-17: don't touch the PC while this runs (no ssh). Project Notes on the PC need these decisions copied in later.

## Status 2026-12-17 (resumed, matched to script v4)
- Built: `ch00-s01-counter` (9 s), `ch00-s03-new-clothes` (23 s), `ch00-s04-dhurandhar-chart` (34 s, ends on the session timeline: playhead at 1994, flag 21 AUG 2026, five empty lanes), `ch00-s05-title` (6 s, plain title + the drop's waveform as the small moving picture; follows the light intro). Logo rewind dropped (v4: the light intro carries the logo).
- Edit shots in `_src/<shot>.html` (and `_kit/`), then `python3 build.py` makes the projects.
- Stills v1 shown: `~/ACViO/<film>/05 Videos/Motion Graphics/Tests/CH00_coldopen_stills_v1/` (+ `CH00_coldopen_sheet_v1.jpg`). Videos not rendered yet: waiting for the user's yes (Frame Rules 12).
- S03 waveforms inside the clips are stand-ins (drawn), replace with the real songs' waveforms once the clips are picked. S04 "11 / 11" still to CHECK (extended 11 tracks or standard 6).
- S02 (channel grid) not built: needs a capture of the @acvbeats videos page.
- HyperFrames check: remaining notes are by design (labels under 28 px / 3.5:1 contrast, old songs hidden under the new skins until they open).
- **Song clips: 3-5 s at most (user, 2026-12-17, copyright safety).** Plan every scene where a song plays around a short clip of that length (the S01 drop is 2.6 s + fade).
- Review video with the script lines on screen: `~/ACViO/<film>/10 Exports/Review Drafts/Remix_coldopen_review_v1.mp4` (project `review-coldopen`, 99 s: S01, S02 card, S03, S04, light intro v3r3 + chimes, S05). Shot renders (review quality) in each project's `renders/`.
- **One music-instrument theme on every element (user, 2026-12-17):** the S04 year line becomes an instrument, and the same instrument carries through the whole film. Options v1 (`_src/opt-s04-instruments.html`, stills in `03 Storyboard/Frames/Options v2/CH00_S04_instrument_*`): A piano keys (one key = one year), B FL-style piano roll (lanes = kinds of song, one bar = one year), C guitar neck (strings = kinds of song, one fret = one year). Waiting for the user's pick, then restyle S01/S03/S05 to match.
- Moving samples of the three instruments (user asked to see samples before choosing): `sample-instruments/` (`_src/sample-instruments.html`), 27 s = 9 s each, same real story (1995 Na Dil De Pardesi Nu -> 11 Mar 2022 Ranjha x Waalian -> Dec 2025 Dhurandhar built on the 1995 song -> 21 Aug 2026). Grey notes are placeholders. Video: `03 Storyboard/Frames/Options v2/CH00_S04_instrument_samples_v1.mp4`. Browser player: launch config `remix-instrument-samples` (port 3017).

## Decisions 2026-12-17 (later)
- **Theme picked: A, piano keys (user).** Rule for every element: the keyboard is the clock, the yellow pressed key is "now". Shared `K.piano / K.pianoSet / K.pianoGlow / K.pianoX` in `_kit/kit.js`. S01: 34-key keyboard under the waveform (key = ~10 s of the song, playhead key goes down, played keys tinted). S03: the ruler is a 36-key keyboard (key = 10 s). S04: the 11 track rows sit on a keyboard on its side (a key goes down as each track enters the chart); the ending is the 33-key year keyboard 1994-2026 with the 1994 key down. S05: two octaves under the title, the first key goes down. Backups before this: `_src_bak_pre_piano/`, `_kit/kit.js.bak_pre_piano`.
- **Personal things go in the VO, not on screen (user):** no "last upload" date/flag, no "uploaded 11 Mar 2022", no likes; bar says "SESSION · 1994 → 2026". Kept on screen: the 27,410,597 counter (user confirmed 2026-12-17: keep it) and the song name RANJHA x WAALIAN. S02 (own channel grid) to be re-thought under this rule.
- Review with the piano look: `10 Exports/Review Drafts/Remix_coldopen_review_v2.mp4`.
- **Script v5 (2026-12-17, user direction):** `02 Script/Drafts/Remix_script_v5.md` (v4 untouched). The film is about what's happening to Bollywood music, not why I stopped; remixing isn't wrong and the film is not a cry for help (cold open says "Remixing isn't wrong. / Music has always borrowed from music."); new CH05_S08 "where remixes live" (clubs, sangeet/baraat, college fests, concerts, gym, long drives) with real crowd footage in boxes. Cold-open captions in the review follow v5 (`review-coldopen/tools/make_review.py`).
- **Font: Poppins everywhere, ExtraBold (800) for titles (user).** Poppins TTFs in `_kit/fonts`; `.mono` labels are Poppins 500 now. Old css: `_kit/kit.css.bak_pre_poppins`.
- Review v3 (Poppins + piano + v5 lines): `10 Exports/Review Drafts/Remix_coldopen_review_v3.mp4`.
- **S02 built (2026-12-17):** `ch00-s02-keys` (16 s): keys throw up a wall of remix clips; two songs cut into pieces and rebuilt as one glowing mashup ("taken apart / put back together"); the clips fall back into the keys and leave faint marks (my work on the same keys as everyone's: the subtle me-and-industry hint). Bar: "SESSION · REMIXES AND MASHUPS". Review v4 (all five shots): `10 Exports/Review Drafts/Remix_coldopen_review_v4.mp4`.
- Script v5 edits (user): CH04_S07 keeps "And I'm not proud of all of them." + "Not every remix has to be art. / But the ones people remember always start with an idea."; ending is heavy, a cliffhanger ("For now.", next key past 2026 starts to go down, cut to black); film = fusion of me and the industry, subtle (one small first-person moment per chapter at most).
