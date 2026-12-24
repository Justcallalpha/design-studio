# Which look for this video

These thirteen looks dress type, colour and joins of a talking video; whole pictures made by code: `look.md`. Two videos should not come out alike unless it is a series.

## Choose

1. **What they asked for wins**: "calm", "like a magazine", a brand colour, a reference video. With a reference, take its rhythm, type, colour treatment and transitions from its frames, not its words, logo or pictures (next section). If no look is near it, set colours and fonts in the plan, or add a look (below).
2. **What is it about, and how do they speak?** A soft voice in a loud look feels false. A joke in a documentary look can be the joke.
3. **What does the picture give?** `python scripts/edit.py looks clip.mp4` prints the looks, the ones used last and the main colours of the clip. The accent should repeat a colour that is there (clothes, product, wall) or stand clearly against it.
4. **What was used last?** Do not take the same look, or the same accent, as the last two videos. For a series of clips from one video, keep one look for all.

| Look | For | What makes it |
|---|---|---|
| studio | Claims, business, marketing | Heavy raised letters, dark room, whips and hits |
| editorial | Fashion, beauty, homes, weddings, food, luxury | High-contrast serif, natural colour, soft dissolves, few sounds |
| print | Opinion, culture, events, street, music | Black and white person on one flat ink, a second ink off register, stamped words |
| candy | Food, shops, giveaways, humour, kids | Round letters with a thick outline, bounce, colour bubbles |
| swiss | Software, how-to, finance, numbers | Large plain grotesque, grid, words typed in, cool restraint |
| sport | Gym, cars, games, launches | Slanted letters with speed trails, whips, bright accent on black |
| film | Life stories, travel, documentary | Book serif, warm or cold film colour, black bars, slow camera |
| calm | Founders, advice, coaching, a clean room | The room untouched, one bold word and small italics, checklists and message cards |
| pixel | Design and tech tips, launches, young creators | Person on pure white, pixel letters that scramble into place, a highlighter strip, corner marks |
| duo | Lifestyle, homes, faith, interviews, warm rooms | Plain grotesque against one large italic serif word in a deep colour, words dragged in sideways |
| spotlight | Bold claims, premium products, motivation | Black room, one lamp, glass card, glowing words with one script word in a bright accent |
| mono | Craft, luxury, architecture, essays | Black and white only, one typeface in two weights. Colours 2 (taken when none is asked for): black room, 1: white room, 3: white with one red |
| comic | Storytelling, school, travel, humour | Yellow balloons, outlined comic letters, sun rays, a newspaper page |

`pixel`, `spotlight` and `mono` remove the room, so the person is cut out in every shot: slower to prepare, and hair must stand clear of the wall. They rescue an ugly room. `calm` and `duo` keep it, so the room has to be good.

## They sent an edit they like

**`reverse-engineer-reel` does the measuring**: every cut, the exact time of each caption change, tempo and how many cuts fall on the beat, a sheet of the first three seconds. Take its first four steps (video, picture, sound, repeated patterns) and its teardown; build with our own tools, words, sounds and story. A file they have is best; do not get round a login.
Its scripts call `python3`, which Windows does not have. In Git Bash first: `python3(){ python "$@"; }; export -f python3; export PYTHONUTF8=1`. Its paid sound and video services are never needed: ours is free.

Without it, measure by hand, do not guess from one frame:
1. A contact sheet at 2 frames a second for the layouts, then a strip at 10-15 a second round two or three word entrances and transitions. If `reanimate` is installed its `frames.ts` and `sheet.ts` make both with times on them.
2. The cuts: `ffmpeg -i ref.mp4 -vf "scdet=threshold=12" -an -f null -` prints the time of each. Length divided by cuts gives the rhythm. A reference with no cuts at all lives from its camera and its type.
3. Write down: room kept, darkened or removed; how the big word is made and how it arrives; what the small words look like; what stands round the word; the one accent colour; how shots change; how much of the time there is no type.
4. Start from the nearest look, change it through the plan, and put a still of yours beside a still of theirs before rendering.

Leave behind what does not suit this video. Several edits in one message mean "I like this range", not "mix them all".

On Windows `reanimate` needs Bun (`npm install -g bun`, ask first), and if it says "ffmpeg not installed" after its setup, change `"ffmpeg"` to `"ffmpeg.exe"` in `ffmpegPath()` in its `scripts/lib.ts`.

## Let them choose

When the user has not named a style and is there to answer, make the plan once and show it in three or four looks that really differ:

`python scripts/edit.py try clip.mp4 plan.json proj --looks print,editorial:2,sport,film`

Look at the sheet before you send it: words readable, nothing on the face, nothing cut off. Send it, say in one line which you would take and why, and let them pick. "Just do it": pick one yourself. Then write `"look": {"style": "film", "palette": 2}` in the plan. Brand colours go on top: `"accent"`, `"alt"` (second colour), `"light"`, `"dark"`.

## Change more than the look

The look alone does not make two videos different. Also change:
- **The opening.** Not always the hit word behind the head. Also: a window, one line over a still face, the poster, a silhouette, the object itself, no type at all for the first second.
- **The shots.** Use four to six kinds in a video and not the same set each time. `window` (person steps out of a frame), `ticker` (the word running behind) and `poster` (black and white on flat colour) carry whole scenes; use each once.
  - `pair`: two big words, one behind the head and one on the chest (above the head when the face sits low). Mark one of them `*_like this_*` to get the script face.
  - `ring`: the big word with a hand-drawn loop. `glow`: a lit or glass card stands behind the person and holds the words.
  - `note`: a checklist card; every `*word*` starts a new ticked line. Only for real lists of 2-4 things. `ask`: a text field that types the `*word*` and sends it: search, prompt, "comment X".
  - `strike`: first `*word*` is crossed out, second replaces it. Only when they say "not this, that".
  - `menu` (full screen): the words as a list, the spoken one lit. `news` (full screen): a printed page with the `*word*` ringed; can take a picture as `media`.
  - `speech`: a balloon from the mouth. Mostly for `comic`.
- **The amount.** A calm video may have type on a third of its shots. Loud all the way through is also a sameness.
- **The rhythm.** The cut lengths in `edit-style.md` are for the fast style. In editorial and film let shots run 2-4 s.
- **The last frame.** Loop back to the first image, end on a face, or an end card.

## A look that is not here

Every setting in `scripts/looks.py` can also stand in the plan's `"look"`: start from the nearest style and change fonts (free ones from Google Fonts, by path), `hero` (how the big word is made), `move` (how words arrive), `hit`, `marks`, `tag`, `card`, `grade` (the top of the file explains each), `video` (picture colour), `ins` (transitions), `gain` and the colours. Keep that plan: it is the user's own style for next time. Do not edit `looks.py` on the user's computer, an update would replace it.
