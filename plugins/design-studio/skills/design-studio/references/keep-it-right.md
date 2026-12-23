# Fast, the same every time, never worse

For every video. The order below is what makes a film quick: mistakes are found while they cost seconds.

| Step | Costs | Finds |
|---|---|---|
| `edit.py check` | about a second | words that match nothing, shots too short, missing facts for a panel |
| test before the render, done by `edit.py film` itself | a few seconds | a scene that shows too early or comes back, words over each other or outside the picture |
| render | the slow part, **once** | |
| verdict after the render, done by itself | seconds | felt cuts, stillness, sounds nobody hears |
| your own look at `NAME.check.jpg` | one picture | colour, taste, sense |

- Repair every `LOOK:` line of the first two steps **before** rendering. Never render "to see what it looks like"; `edit.py stills` shows that.
- Change several things in one go, then render once.
- Faces, cutouts, letters and sounds are kept after the first time. Do not delete the files beside the clip while the job runs (`.words.json`, `.faces.json`, `.cut.webm`, `.joins.json`).
- **Speed never comes from quality.** Not allowed: lower resolution or frame rate, no motion blur, skipped checks, fewer sounds, a simpler shot because it is quicker.
- `NOT READY` is not finished. Repair what it names. The same line twice after a repair: use another shot or another way in, do not try a third time the same way, and tell the user if something stays.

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
| New parts worked alone and failed together | each was tested by itself | new parts are tested in every combination |

When the user points out a mistake: repair it, find **why** it was possible, and save one general rule for it in your memory, not a note about that one film.
