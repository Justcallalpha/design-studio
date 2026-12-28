# Which look for this video

These thirteen looks dress type, colour and joins of a talking video. Two videos should not come out alike unless it is a series.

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

**The fixed order. It is the same every time, and no step is skipped because the film "is clear".** A film was once copied after a quick look; the first copy was poor, and glow, soft joins, letter timing, shaking and faint effects were found one after the other by the user, over many hours. All of that can be measured before the first line of code.

1. **Many films, to choose from: `study.py`** (below). One chosen film, a copy, or a design for the book: straight to 2.
2. **`python scripts/xray.py reel.mp4`**, well under a minute for a short reel. Read report.md and look at every sheet: `film_*` (the whole), `joins_*` (every change frame by frame), `arrivals_*` (every new word or thing, enlarged, frame by frame).
3. **Fill in spec.md**, 14 points with numbers, then `xray.py --check FOLDER`. Nothing is built before it says yes. A point you cannot answer means: look at those frames again, not guess.
4. **Build the hardest three seconds only**, small and quick to draw. `xray.py reel.mp4 --against test.mp4 --from 3.2` names what differs, worst first. Repair all of it in one go, compare again. Usually two or three rounds.
5. **Only then the whole film**, with the values that won. One more `--against` over all of it, look at every `side_*` sheet, repair, then the real render. The user sees the first version after this, never before.

What differs on purpose (their own words, figure, pictures) is written in the spec under "Ours is different" and may stay in the list. Everything else goes to zero. For a film that is only *inspired* by theirs: steps 2 and 3 fully, in step 4 only glow, edges, joins, movement and shaking count.

**A new kind of mistake the user finds** that the comparison did not name: add the measurement to `xray.py`, or a point to its spec list, the same day. (On a user's computer: a line in `~/.design-studio/me.md`.)

**`python scripts/study.py reel.mp4`** (several files at once work too) is the quick look. It makes the whole film as one sheet, the strongest changes frame by frame, and a report: real cuts apart from blur and flashes, where the loudness tells something, and whether the changes are cut to the beat or only seem so. A file they have is best; do not get round a login.

Then, in this order:
1. **Look at every picture of the sheet**, then at the moments. The numbers say when, only the eye says what and why.
2. **Find the one idea** that holds the film together, then the 5 to 10 things it repeats: how a word arrives, how scenes change, what the camera does, how it opens and how it ends. Write each with its length and size, never "dynamic" or "smooth".
3. **Read the loudness beside the pictures.** Quiet before the turn? The voice coming back together with a new scene? Calm when the name appears? This is what is easiest to miss.
4. **Follow the beat as much as they did.** The report says "cut to the beat": put your changes on it too. Otherwise only the three to six largest moments. The speed of a song can be read wrong; check it by ear or by counting.
5. **Build theirs with our tools**: the kind of film decides the JOB (`SKILL.md`, table). Before that say in three lines what makes it good and what you would leave out. Ask what theirs is about. Take over the way it is made, never the words, marks, music or people.

**"Exactly like this one", for themselves:** then it is a copy, not something similar.
- The fixed order above, all five steps. The font is found by the proportions of its letters (`scripts/lettering.py font`), how the letters sit in the picture by measuring (`lettering.py blend`), glass and shine with `scripts/glass.js` (`craft.md`, "Why letters look stuck on"). Compare full size, one moment at a time, theirs beside yours: small tiles side by side hide every fault. Never judge from memory.
- What you change (another picture, a corrected word, a blurred face) you say at once, not when they find it. Someone else's film stays private; made public it needs the maker's yes.

`reverse-engineer-reel`, when installed, adds one thing: the exact time of each caption change in a chosen band of the picture (`region_changes.py`). Not for the cuts (it counts blur and flashes too), and its paid sound and video services are never needed. `reanimate` rebuilds a movement exactly.

Before building:
1. Write down: room kept, darkened or removed; how the big word is made and how it arrives; what the small words look like; what stands round the word; the one accent colour; how shots change; how much of the time there is no type.
2. Start from the nearest look, change it through the plan, and put a still of yours beside a still of theirs before rendering.

Leave behind what does not suit this video. Several edits in one message mean "I like this range", not "mix them all".

On Windows `reanimate` needs Bun (`npm install -g bun` or `winget install --id Oven-sh.Bun -e`, ask first), and if it says "ffmpeg not installed" after its setup, change `"ffmpeg"` to `"ffmpeg.exe"` in `ffmpegPath()` in its `scripts/lib.ts`.

**Save it.** Notes about a film are not enough: its whole design goes into the book the same day (`designs.md`, "A user sends or praises a film").

## Let them choose

When the user has not named a style and is there to answer, make the plan once and show it in three or four looks that really differ:

`python scripts/edit.py try clip.mp4 plan.json proj --looks print,editorial:2,sport,film`

Look at the sheet before you send it: words readable, nothing on the face, nothing cut off. Send it, say in one line which you would take and why, and let them pick. "Just do it": pick one yourself. Then write `"look": {"style": "film", "palette": 2}` in the plan. Brand colours go on top: `"accent"`, `"alt"` (second colour), `"light"`, `"dark"`.

## Seen too often (December 2026)

In 47 admired films from the same weeks these came again and again. Each was good once; now it says "template". Use at most one in a film, and only when the subject asks for it:

- A selection frame with corner dots and a mouse pointer round a word. Right for a film about design or software, empty anywhere else.
- Yellow-green on black. A blurred coloured glow along the lower edge.
- Squares or pixels that dissolve the picture.
- Letters that scramble before they settle. A light grid with tiny coordinates that mean nothing.
- "Before / after" in one frame with "Comment WORD" below: that sells an editor, not the user's subject.

What did not look like the others had **one idea from its own subject**: a watch that builds itself, bank cards turning into a ring, one glowing line that draws every thought, a tin can standing for the word "can".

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
