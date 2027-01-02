Checks for the silent film (28 Dec 2026, PC). Run them from the folder silent_test with ComfyUI's python and -I (Tools/Blender.md says which one); PYTHONUTF8=1. They read the newest silent film (MOD=silent_test_v6; another version: set MOD).

  need.py                    every open scene of the render list: how many pictures it has, which seconds the film really shows, what nobody would see. need_map.json = film code -> scene name
  reveal.py OUT.jpg [s]      for clips longer than their place: start, middle, LAST SEEN picture, halfway, real end. Has the point arrived before the cut?
  short.py                   passages that are longer than their clip (the picture would stand still)
  longenough.py              seconds of every passage against seconds of its clip
  unused.py                  where each clip is used, and which stretch nobody has seen yet (a 2nd picture for free)
  perline.py CH [from to]    1 picture for every spoken line, with its words (PARTS=folder of the finished chapters)
  rowsof.py CH:from:to       which picture stands on which words, with times
  lines.py CH:from:to        the timed words
word_at.py CH "word" ...    when exactly a word is spoken (chapter, film, seconds into its line), to put a label on it
  look.py OUT.jpg COLS clip@s,s,s    pictures out of clips (film codes or paths); W=360 = width
  moments.py                 exact seconds of the moments the music plays to
  quotes.py <music sheet>    are the quotes on the music sheet still at the times it says?
  fresh.py                   is every working copy newer than the picture or clip it was made from? (28 Dec: 7 stills and 4 clips were old copies) Run it before every join
  dates.py [CH]              every date, clock and label on screen beside the words around it
  onblack.py [CH]            labels that stand on a black picture
  final_share.py             how much of every chapter is finished (its scene isn't open on the render list any more); LIST=1 names the open scenes with their seconds
marks.py <marks.txt> [V8|V7]   (28 Dec) reads the marks the user copied from the watching page: words and picture at each one, and if it was expected (my_weak_spots_28dec.md, moved to V8's times)
their_reading_28dec.md, their_reading_differences_28dec.txt   (28 Dec) what the user's own reading showed: words they change, speed, the heavy lines they read too fast

two_chapters.py <timeline> <film> <out prefix>    every scene that stands in 2 chapters: 3 pictures of each use with the words spoken there. After every newly finished scene with people
people_uses.py  <timeline> <film> <out prefix>    the same for every scene with people
blind_sheet.py OUTFOLDER    (29 Dec) 1 numbered picture of every waiting scene, no words, for somebody who knows nothing about the film. Where 2 strangers can't say what it is: look again
shots_with_words.py <timeline> <film> OUTFOLDER [CH,CH]   (29 Dec) every shot beside exactly its own words, 20 a sheet: for a stranger who only looks for contradictions
typed_in_time.py <timeline> [least seconds=.6]    (29 Dec) is the last typed word of every text layer there long enough before its cut? About 3 minutes the first time. Run it again after the final voice
motion_sheets.py OUTFOLDER    (29 Dec) 9 moments of the movement of every waiting scene, for a stranger who looks for things that hang, sink or tear
cut_off_end.py OUT.jpg [least seconds left=1] [least difference=9]    (29 Dec, env MOD, default silent_test_v8) does the film leave a scene before its planned last moment? Left = the last picture shown, right = the clip's own last picture. Also names newspaper pages whose marker comes after the cut. Run it again after the final voice; repairs go into even_v1.py (PLACE, WHOLE) and, for the film's very last picture, TAIL in premiere_timeline_v1.py
timeline_pairs.py OUT.jpg COLS second ...   film (left) and Premiere timeline (right) at these seconds; reads ../timeline_every_shot_v1.py
two_films.py OLD.mp4 NEW.mp4    (29 Dec) where 2 versions of the test film differ, picture and sound; two_films_sheet.py OUT.jpg COLS OLD NEW 1:20 7:18 ... = the same moments side by side
../changed_film_v1.py OUT.mp4 SHEET.jpg    (29 Dec) a small film of only the changed passages, with their voice and a label

After every rebuild of the test film: two_films.py old new, then two_films_sheet.py with a moment out of EVERY place it names, and look at each pair with its line. On 29 Dec a man walked under "Alone." because the working clip was older than the finished scene; silent_test_v9.py now makes such clips again by itself (its function fresh()). Folders of preview pictures have their own step (1, 2, 3 or 4 pictures): only silent_test_v5.clip() reads it, T3.make() counts every picture as 2 and plays them at the wrong speed.

Version 8 exists 3 times: v1 = silent_test_v8.py (28 Dec); v2 = silent_test_v9.py without CUTS, ENDTAIL=6.58, OUT=S/v9c (29 Dec); v3 = the same with all finished pictures, OUT=S/v10 (2 Jan; about 6 minutes with JOBS=4; `parts` now renews old working clips first). Same lines, same times, so marks and tools with V8 fit both.

AFTER A SCENE IS FINISHED (29 Dec): new_in_timeline.py OUT.jpg NAME ... shows every use of it, film V8 v2 beside the Premiere timeline (difference under about 9 = same moment). If it differs and the clip has another length than its preview:
even_or_cut.py PREVIEW FINISHED says whether it's evenly slower (then its code goes into EVEN in ../silent_test_v7.py) or only cut at the end. In EVEN: notebook (984 -> 1344, tested), answers (720 -> 1200), razor (384 -> 576).

WHEN THE USER'S MARKS ARRIVE (28 Dec, V8 = the film at their own pace, 1:02:55):
1. paste them into a text file, checks/marks.py <file> V8          words and picture at every mark, expected or not
2. compare with my_weak_spots_28dec.md and their_reading_28dec.md, talk about it
3. shorter without a new recording: cuts_v1.json holds 9 tested groups of lines that can go (I, III, IV, VI, VII, VIII, X, XI, XII; all but IV = 1:00:28).
   CUTS=VI,XII OUT=<folder> silent_test_v9.py plan | parts (JOBS=4, about 7 minutes) | join <mp4> | voice <cleaned wav> <wav> | page <V8's page> <out> <mp4> <title> <key>
   then voice_on_film_v1.py film <wav> <mp4> <out>. Extra lines: CUT=425,443. Leave a loose "And" out: SKIP=231:0.3. Line numbers: voice_tools_28dec/num.py VI
   The cleaned voice: 04 Voiceover/Cleaned/Rough reading 28 Dec_Silent V7_cleaned_v1.wav

path_kept_render.sh + path_kept_match.py (30 Dec): scenes that were made longer or shorter: 9 small pictures of the final scene file against the approved preview. Is the whole camera path still there? About 2 minutes for 7 scenes.

cut_only.py (30 Dec): the user's rule: full-length shots, cut in the edit, normal speed. Which shots are too short for their words then, at pace 1, 1.1 and 1.2? Reads the timeline's _cut-list.csv. (ENDING_S13 shows 5.2 s: wrong alarm, the lamp's 544 pictures are put together from 125.)
THE NEXT TIMELINE (after the final voice): normal speed instead of the *1.2 / *1.3 of V8; the in-point puts the key moment on its word.

missed_moments.py OUT.jpg [NAME ...]   (1 Jan 2027) planned moments that the cut loses: sudden changes in a finished clip outside the part the timeline uses (a lamp goes out, a stroke, a sheet lands). About 5 minutes for all: in the background, JOBS=8.
   Passing trees and bars show up too: look at the picture. It doesn't find slow changes. First run: XI S03 and X S05 were real, XII's 2 stacks lose their 3rd sheet on both sides alike (left so). RUN IT AGAIN when all scenes are in, and for the cut with the final recording.
   For slow moments: cut_off_end.py OUT.jpg .6 3.5 (1 minute, 98 pairs, look at all). 1 Jan: 3 real ones (IV S12, VIII S07, XI S04), put right.

BEGINNING AND END OF EVERY SHOT (1 Jan, 23:55): ../timeline_every_shot_v1.py with AT=.07 and AT=.93 (about 70 to 95 s each) shows a shot that begins or ends at another moment than in V8 v2; the middle (AT=.5) alone misses it. timeline_pairs.py compares with V8 v2 (S/v9c/film_silent.mp4) since then; before, it used an older film (28 Dec), where XII G shows no player.

marks_page/  The page "Your marks on version 8" (2 Jan 2027). data.py = marks to shots and lines; content.py = what is seen, ideas, patterns, new lines; cuts.py = seconds every cut saves; num.py = samples of the [1] mark; build.py <scratchpad> <out.html> puts them into page.html (needs the film and data.json in the scratchpad).

page_v9.py OUT.html VIDEO.mp4 KEY "TITLE" "HINT html"     the watch page of version 9 (3 Jan 2027): V8's page with new times and chapters; lines without a voice stand in gold below the picture
new_lines_page.py PAGE.html SCRIPT.md     all lines without a voice as a page to tick off while recording, and the whole script with times (run it again after every change of words)
