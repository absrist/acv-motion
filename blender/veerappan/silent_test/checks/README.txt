Checks for the silent film (28 Dec 2026, PC). Run them from the folder silent_test with ComfyUI's python and -I (Tools/Blender.md says which one); PYTHONUTF8=1. They read the newest silent film (MOD=silent_test_v6; another version: set MOD).

  need.py                    every open scene of the render list: how many pictures it has, which seconds the film really shows, what nobody would see. need_map.json = film code -> scene name
  reveal.py OUT.jpg [s]      for clips longer than their place: start, middle, LAST SEEN picture, halfway, real end. Has the point arrived before the cut?
  short.py                   passages that are longer than their clip (the picture would stand still)
  longenough.py              seconds of every passage against seconds of its clip
  unused.py                  where each clip is used, and which stretch nobody has seen yet (a 2nd picture for free)
  perline.py CH [from to]    1 picture for every spoken line, with its words (PARTS=folder of the finished chapters)
  rowsof.py CH:from:to       which picture stands on which words, with times
  lines.py CH:from:to        the timed words
  look.py OUT.jpg COLS clip@s,s,s    pictures out of clips (film codes or paths); W=360 = width
  moments.py                 exact seconds of the moments the music plays to
  quotes.py <music sheet>    are the quotes on the music sheet still at the times it says?
  fresh.py                   is every working copy newer than the picture or clip it was made from? (28 Dec: 7 stills and 4 clips were old copies) Run it before every join
  dates.py [CH]              every date, clock and label on screen beside the words around it
  onblack.py [CH]            labels that stand on a black picture
  final_share.py             how much of every chapter is finished (its scene isn't open on the render list any more); LIST=1 names the open scenes with their seconds
marks.py <marks.txt> [V8|V7]   (28 Dec) reads the marks the user copied from the watching page: words and picture at each one, and if it was expected (my_weak_spots_28dec.md, moved to V8's times)
their_reading_28dec.md, their_reading_differences_28dec.txt   (28 Dec) what the user's own reading showed: words they change, speed, the heavy lines they read too fast
