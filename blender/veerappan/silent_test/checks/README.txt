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
timeline_pairs.py OUT.jpg COLS second ...   film (left) and Premiere timeline (right) at these seconds; reads ../timeline_every_shot_v1.py

WHEN THE USER'S MARKS ARRIVE (28 Dec, V8 = the film at their own pace, 1:02:55):
1. paste them into a text file, checks/marks.py <file> V8          words and picture at every mark, expected or not
2. compare with my_weak_spots_28dec.md and their_reading_28dec.md, talk about it
3. shorter without a new recording: cuts_v1.json holds 9 tested groups of lines that can go (I, III, IV, VI, VII, VIII, X, XI, XII; all but IV = 1:00:28).
   CUTS=VI,XII OUT=<folder> silent_test_v9.py plan | parts (JOBS=4, about 7 minutes) | join <mp4> | voice <cleaned wav> <wav> | page <V8's page> <out> <mp4> <title> <key>
   then voice_on_film_v1.py film <wav> <mp4> <out>. Extra lines: CUT=425,443. Leave a loose "And" out: SKIP=231:0.3. Line numbers: voice_tools_28dec/num.py VI
   The cleaned voice: 04 Voiceover/Cleaned/Rough reading 28 Dec_Silent V7_cleaned_v1.wav
