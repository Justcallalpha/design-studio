# Fast, the same every time, never worse

For every video. The order below is what makes a film quick: mistakes are found while they cost seconds.

| Step | Costs | Finds |
|---|---|---|
| `edit.py check` | about a second | words that match nothing, shots too short, missing facts for a panel |
| test before the render, done by `edit.py film` itself | a few seconds | a scene that shows too early or comes back, words over each other or outside the picture |
| **harsh review 1**: `edit.py stills`, one picture of every shot | under a minute | covered words, hidden things, empty or repeated shots, dirty edges |
| render | the slow part, **once** | |
| verdict after the render, done by itself | seconds | felt cuts, stillness, sounds nobody hears |
| **harsh review 2**: `NAME.check.jpg`, the film twice a second | one picture | boring stretches, sameness, whatever only movement shows |

- Repair every `LOOK:` line of the first two steps **before** rendering. Never render "to see what it looks like"; `edit.py stills` shows that.
- Change several things in one go, then render once.
- Faces, cutouts, letters and sounds are kept after the first time. Do not delete the files beside the clip while the job runs (`.words.json`, `.faces.json`, `.cut.webm`, `.joins.json`).
- **Speed never comes from quality.** Not allowed: lower resolution or frame rate, no motion blur, skipped checks, fewer sounds, a simpler shot because it is quicker.
- `NOT READY` is not finished. Repair what it names. The same line twice after a repair: use another shot or another way in, do not try a third time the same way, and tell the user if something stays.

## The harsh review

"Is anything broken?" finds nothing. Look as a stranger with a thumb on the screen who owes this film nothing. Two times only, one picture each, never a third round:

**1. On the stills, before the render. This is the important one.** For every shot:
- Does each word read at once, on a phone? Does anything cover a word, the face or the hands? Is anything half hidden behind hair?
- Hands, hair, edges: clean, or cut by a machine?
- Is there something to look at besides words? Does the first shot stop the thumb?
- Put next to its neighbours: the same layout again? Three times "one thing left, one thing right" is a template.

**2. On the finished film, once.** Go along the seconds: where would I scroll away? What feels cheap, late, empty, the same as before?

Rules for both:
- **Write down the five weakest places with their times.** "Looks good" is not an answer. There are always five weakest; then decide which of them are real mistakes.
- Repair all real ones **together**, in the plan where possible. After review 1 draw the stills once more only if something moved. After review 2 at most one more render. A small thing not worth a render is told to the user honestly.
- **A fresh reviewer, only when the user asks for one** ("fresh review"). Never start one by yourself; for a paid job you may offer it in one line. It takes the place of your own review 2: one agent, one time, given only the `NAME.check.jpg` and the script, not the plan and not what you meant. Ask it for the five weakest places with their times and why a stranger would leave there. Check each one yourself, then repair the real ones together. It sees pictures, not movement or sound: say so. Without agents, skip it.
- `PASSED` from the computer is the beginning of the review, not its result.
- A mistake that a script could have seen becomes a check in the script or a row in the table below.

## Do not touch the scripts for one film

Everything a film needs is in the plan's options. If an option is missing, say so; do not rewrite `edit.py` in the middle of a job. A change made for one film breaks others.

If a script really has a mistake: keep a copy, change the smallest thing, then **`python scripts/proof.py any-talking-clip.mp4`**. It plays every kind of scene into every other one, in all soft ways in and in light, dark and coloured looks, without rendering. Only "all clean" counts.

## Mistakes that were made, and the rule each one left

| It happened | Because | Now |
|---|---|---|
| The next scene flashed up before its transition | it was switched on earlier than its movement began | switched on and hidden at the same instant; tested before each render |
| Two scenes faded through each other into grey mud | two full pictures were half visible together | a full scene opens out of the old one or pushes it away. Never cross-fade two full scenes |
| A black and white film turned red, with a gold cup | the look changed its colour by itself, objects had fixed colours | black and white takes no colour unless asked; everything drawn follows the film |
| A solid word was nearly invisible | the accent colour was as dark as the ground | big words need clear contrast; otherwise they take the light colour |
| A long sentence slid under a panel | the panel had a fixed place | the panel begins below the last line; long sentences get smaller, two lines at most |
| "key point" brought a key | everyday words called objects | only words that mean the thing itself |
| A coin showed $ when rupees were spoken | the drawing had its own idea | nothing on an object that was not said |
| A film jumped between white and black scenes | panels were light, objects lived in the dark | one world for the whole film. With objects in it, panels are dark too; black and white is all dark unless asked otherwise |
| An object looked flat on black | no light behind it | always a soft glow behind the object, in the accent or in white |
| Skin turned pink or purple | the cutout was converted with one colour table and read with another | `cutout.py` keeps the clip's own values and stops by itself when they differ. For a cutout from elsewhere: `python cutout.py clip.mp4 cut.webm --test` |
| A dark box opened over the speaker's face | the next scene grew out of the middle | a full scene rises from below or slides in. Nothing opens over a face, nothing is half visible |
| The screen was nearly empty before an object came | the words waiting there were small | words that stand alone fill the screen, in two lines at most |
| A small panel hung lost, far from its words | everything had the same place | small panels and their words stand together near the middle |
| A test complained about good scenes | it jumped back and forth in the film | a warning must be true; repair the test as carefully as the film |
| iPhone clips looked neon and dark | they are HDR and were squeezed like film HDR | `clips.py` converts them by their own curve. Look at skin and flowers in the first picture before planning |
| Joined clips jumped from warm to cold | colours were matched by the whole picture, and the backgrounds differ | matched by the face; the rooms may differ, the skin may not |
| A line ran across the forehead | the place of the face was guessed from the outline, and long hair spoils that | a real face finder, asked at five moments of each shot. No word ever crosses a face |
| A big word lost its middle behind the head | it stood too low | the head covers only the feet of the letters. A long word needs room above the head; without it, take another shot |
| Words vanished in a busy, bright place | the look left the room as it was | busy ground (flowers, shelves, windows): darken the room behind the person, keep the person bright, light words. Keep the place itself; do not swap it for black when it is pretty |
| Light words were lost on light clothes | nothing lay between them | a soft shade under the words on the chest, put there by itself |
| Captions were misspelt | the listener is weak in some languages | with a script: put the script's spelling on the heard times, word by word. Never show a word that was not said |
| The first fifteen seconds had only words | a rule allowed two to four objects in a film, and only on full screens | something in almost every scene; objects also stand round the person (`"with"`). First one within a second, no gap over 3 s |
| Fingers and half a hand went dark | the photo cutout model saw each picture alone and lost spread fingers | a video model cuts out the person, the photo model only helps with the legs. After a cutout look at the hands at several moments, not only at the face |
| A reflection in a mirror stood in full light | the model takes it for a second person | a figure without a face of its own is left out |
| "Passed" was said of a boring film | the test measures movement, not interest | before showing a film, go through it second by second and ask: would I scroll on here? |
| The strongest effects came after second 14 | they were placed where the story had its turn, not where people leave | the first fifteen seconds are planned first, with a full change of world before second 3 and about every 4-5 seconds |
| Three things made the same little pop | several objects shared one sound | every object has its own real sound and another one when it comes back; the mixer also compares how sounds are shaped and exchanges two that sound alike |
| Typing sounded like heels and ice cubes | small sounds were taken from a mixed list | typing takes keyboard sounds; words get soft, nameless touches, never a thing nobody sees |
| A render ran to the end and then failed at the sound | the sound list was read last | it is read before the render |
| Objects looked like pictures | their action came once, in the first second, and was small | every action repeats and is large enough for a phone; the object test measures the movement after the first second |
| The disk lost 40 GB in a day | the renderer keeps every clip it unpacks (6 GB for a 49 s film), test browsers and look tests stayed behind | `edit.py` deletes the frames after each run and the look projects after the sheet. When you render by hand, set `HYPERFRAMES_EXTRACT_CACHE_DIR` to a folder of your own and delete it afterwards. Close a job by deleting the test files you made yourself; never the user's files, and ask when unsure |
| Too heavy to follow: three or four objects round the person in scene after scene | "no limit" was read as "fill every corner" | one thing for one idea, two when the line names two, more only for one list; `edit.py check` counts them |
| Changes felt hard all the way through | every way into and out of a full-screen scene was a slide or a dive | strong changes in the first 15 seconds and on the two or three biggest words; everywhere else `"in": "glide"`, which works for full-screen scenes too |
| A face seen through a calendar and coins | the soft change laid both scenes over each other | a glide to or from a full-screen scene passes through the dark (`edit.py` does it in dark looks) |
| A hard blink came back after another change had been edited | changes without `"in"` are chosen in turn, so one edit moves all later ones | when a film that is already approved is edited, write `"in"` on every shot first |
| New parts worked alone and failed together | each was tested by itself | new parts are tested in every combination |

When the user points out a mistake: repair it, find **why** it was possible, and save one general rule for it in your memory, not a note about that one film.
