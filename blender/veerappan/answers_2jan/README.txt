The job of 2 January 2027: the user's answers on version 8 (55 scenes) and their first inputs (cards, dates, quotes, books, his photo, flowers).
What was made for which scene, with the base file and the command: S:\ACViO\Veerappan - The Man The Forest Hid\03 Storyboard\Build list after the answers of 2 January v1.md
Copied from Claude's scratch folder, so S = "...scratchpad/" inside the scripts: set it to the folder that has data.json, film_v3.mp4 and so on, or ask the chat VEERAPPAN DOC.

cards/kit.py        the look of the new cards: date, person, place, quote (HTML -> see-through 1920 x 1080 picture, with shot.mjs)
cards/v9.py         all cards for the answers on their pictures: python v9.py [name ...] (run it inside its folder)
cards/list/cues.py, cues_v2.py   the whole card list of the film (227); writes cards_v2.json and the page "Cards for the screen - list v1.md"
cards/cal71.py      the calendar of December 2002 (scene 71)
cards/campmap.py, campmap/camp_map.py   Kamagere, Gundal Dam and the task force camp (scene 67)
cards/smoke85.py    the smoky road behind the statements (scenes 85, 86)
cards/sample.py     how the cards come and go, with the voice (41:32 to 42:34)
cards/clean.py      clean film pictures without overlays, out of the Premiere timeline
cards/grab.py       contact sheet out of the finished test film
cards/seek.mjs      pictures of a HyperFrames page at given seconds
rewind/make.py      the rewind into 1992 with our own scenes (scene 7): clip with voice and the picture layer
rewind/eyes.py      the forest through his failing eyes (scene 78)
book/book_cover_v1.py   a real cover on our book on the desk
flowers/            white flowers at the temple (scene 96), mix.py puts day and lamp together
people/             his real photo on the police board and on the film strips
cow/                looking at a picture-to-3D animal from 6 sides, measuring it
walk5/clip.py       before and after of the 5-men walk
page/               the page "Your answers - what changes": texts (plan.py), all new words (newlines.py), builder, look
