# Flying Screens: an app, website, brand or logo as a short film

**Flying Screens** is the name for this kind of 3D (`kinds-of-3d.md`).

No footage, no person: the real interface, logo or product moves through space. 8-20 seconds. For a launch, an app, a website, a logo sting. A talking video is `video.md`; a place, a character or a story is Cinema Mode, and only when the user switches that on by its name.

**Tool: the Motion Design engine by PYNK Society, in `motion-design/` beside this skill's `scripts/`** (included with permission, original files; never edit them there). Read `motion-design/references/style-rules.md` before the storyboard, `engine-3d.md` before you build, `pitfalls.md` when something looks wrong. **The order below replaces the workflow in its `SKILL.md`: do not read that file.** Sound: ours (`scripts/sound.py`, about -14 LUFS), not its mixer. Its guides mention `blender.md`, `engine-2d-puppet.md`, `tracks.py` and a cut-out tool: they are not included, so do not look for them or say you used them.

- Project folder: one of its own beside the user's files (`<name>/assets`, `sounds`, `out`), never inside the skill. Copy `motion-design/templates/` and `motion-design/scripts/` into it and work on the copies.
- Where it and Design Studio differ, Design Studio wins: plain English without the emoji status line, the user's taste file, no time estimates, one render at a time, no sound used again and again, no paid tools.
- On Windows `python`, not `python3`. Stills and video with `--gpu`. Check: `node -v` is 22 or newer, `python -c "import PIL, numpy, scipy, cv2"`, `ffmpeg -version`. Missing: ask, then install.
- First a preview at `--scale 1`; 4K (`--scale 2`) only after their yes.

## Order, with their yes at two places

1. **One line back to them:** product, who watches, length, where it plays, what the viewer does at the end. It comes from `brief.txt`.
2. **Real material:** logo as SVG or large PNG, real screens, brand font and colours. Search their folder and website first. Too small for how near the camera comes: ask, or redraw it as shapes and lay both side by side. Never a logo from memory. Remove names, photos and notification dots of real people from screens.
3. **The ending first:** site, store, sign-up, a search box that types the address. The film is built backwards from it.
4. **Storyboard as a picture:** 5-10 numbered frames made with the real material, and under each: what moves, and **what it turns into**. *Wait for their yes.* Nothing is cheaper to change than this.
5. All beat times in one block at the top of the file, and from the same block a list of events (`card.open`, `logo.land`). Stills at three or four points of **every change**, not only of the holds. One harsh review. *Wait for their yes*, then one render.
6. **Sound last**, placed on the events by name, never by hand: when a time changes, its sound moves with it. `sound.py` and the part "Sound" in `video.md` apply.

## What makes it look expensive

- **Every shot becomes the next.** Something in this shot (the round logo, a card, a button, a file) grows, flattens or turns until it *is* the next shot. No cross-fades. Before it grows it draws back a little. Let the growing shape fill with the next shot's colour first, then let the content settle in.
- **One camera, one direction.** Quick at first, then slow for a long time. It never goes in and straight out again, never swings back, never speeds up in the middle. One curve for the whole move: two joined ones show a kink.
- **The eye never searches.** What matters stands in the exact centre, also at the moment of change. The end card is centred by what is visible, not by the edges of the file, and stands still.
- **Default: one unbroken flight through real pictures** (`moves.md`, `assets/flight.html`), never a bare word on a flat ground.
- **Something always lives**, if only a slow drift. The end card is the exception.
- **Slower than the first draft.** The first version is nearly always too fast to read.
- **Swap things when they cannot be seen:** go round a card and change it while it stands edge-on.
- **Depth by focus:** the subject sharp, what is behind and in front soft. One light. Motion blur from about twelve steps in each frame; five show ghosts.
- **Few words**, in the brand's font, word by word from soft to sharp with a small rise. No bounce, no letter-by-letter (here this wins over `craft.md`), no hard edge that uncovers them.
- **Shapes keep their character:** a curve never turns inside out, parts that travel together keep one speed and one distance.
- **A series:** each film gets its own kind of camera and its own turn. The same move again with another logo is a template.

## More from 17 product films

- **The words argue, the product proves.** The best ones have one sentence with a turn, not a list of functions: a trouble ("too many tasks, too many goals"), or the same sentence twice with another end. Write that line first. Three functions are enough.
- **Stay on one screen and travel in it.** From the post to its likes in about .15 s, then stop: the same card gives the next fact. New screens for every point tire.
- **A press is the best join.** Pointer arrives, button gives way, and out of that point the next scene opens: a ring, a burst, a hole. Cause and effect in one second. One pointer, one hand, and it travels in curves.
- **A letter, a pill, a dot becomes the window.** The o of a word swells into a pill, the pill into the browser.
- **Interface needs a place.** A dark or white screen before a real landscape, soft and far away, looks more costly than another gradient. Use a photo the user owns or a free one.
- **Slow is allowed.** One film stands 30 s without a single cut and holds, because each sentence gets about four seconds and its own form.
- **Many of one thing:** cards or pages in a ring or fan; the group turns, a few lift out and take the colour. For anything that comes in numbers. Speed it up until it is only a streak, slow down, and the end is the beginning again.
- **A real object** (watch, engine, bottle): its parts fly together, near, nearer, then the whole thing at rest. Black ground, one narrow light that travels along the edges. It needs a real 3D model or the user's photos: without them do not promise it. Check the movement first with grey shapes, light and material after.
- Numbers and data beside it only when they are true. Invented figures as decoration are the sign of a template.
- **Too small on a phone:** nearly all are wide films, and their interface texts cannot be read in a feed. For upright video build upright, one card filling the width.

**What this engine is for:** panels, cards, logos, interface, rings of cards, one camera. **Not for:** a talking person (`edit.py`), words only (`kinetic.js`), rooms and figures (Cinema Mode).

## A film about a company

- **It shows what they do, for whom, and what somebody gets**, with their own facts, places and people. A logo that moves is a sting, not an introduction. Take the logo away in your head: is it still clearly about them?
- **The first moving test already stands beside what they admire.** One still of it and one of their reference, same size, before anybody sees it. Clearly weaker: do not show it, change the way it is made. A test that is far below costs their trust, not only time.
- A promise in the script is only as strong as on their own site: "can lead to", not "you get".

## Which design

`designs.md`, "A product or brand": eight designs ready to show with the user's own words and pictures. Choose there before the storyboard.

## With a voice

- **Voice first, picture second.** Write the start and end of every line into a file; every movement in the page reads its time from there. A faster voice then moves the whole film, and nothing is timed twice.
- A free computer voice (`scripts/speak.py`, only when they ask for one, see `video.md`) is often too slow as it comes: about 3.4 spoken words a second, measured on the finished voice, suits a short film (a person: `story.md`). That is an average, not a setting: **every line gets its own speed and its own pause before it**. Lists and action run fast, the sad or surprising line slower, a rest before the turn. One speed for the whole script is what sounds like a machine. **Feeling comes from choosing:** speak each line by itself, 4 to 8 takes (`speak.py` does this and sorts them), throw out the ones speech recognition gets wrong, and take the one whose pitch moves most and whose length fits. Let speech recognition write it down afterwards; a word it mishears, a listener mishears too ("A.I." was heard as "a I", "AI" was right).
- The user brings the voice: `words.py`, then `ears.py voice`, before anything is timed to it. Again after every cut.
- A place without words, about 2.5 seconds, belongs to the strongest picture.
- Effects 6-11 dB under the voice, the strong ones 1-5 dB: fainter is not heard (`video.md`, "Loud enough").

## Sound for this kind

Movement gets a soft whoosh, far back. A change of shape or a landing gets a pop, a tick or a soft hit, never a whoosh. A low bed in one key, one riser that ends on the last reveal. Vary pitch and level of anything heard twice.

## Honest

- Only what the product really does: no invented numbers, reviews, badges or store ratings.
- A brand that is not theirs: a practice piece. Small line at the end "Spec film. Not affiliated with [brand]", never published as if official.

## Goes wrong

| You see | Do |
|---|---|
| Black frames with 3D | The browser needs the graphics card switched on (`--gpu`, `--enable-gpu`) |
| Text behind its own card | Give it a draw order of its own |
| Icon blurs when the camera comes near | Redraw that one as shapes and lay it over the picture |
| Thin grid lines flicker | 3-4 px, paler |
| Logo looks off centre | Measure its visible box |
| Rings in a soft, blurred background | Average the in-between pictures in a float16 canvas, then a very fine grain on top |
| Ghost copies of a picture in a fast dive | 24-40 in-between pictures for that half second only; 12 are enough elsewhere |
| A box or card arrives on words that are still standing | The words leave first: their last frame is before its first |
| The voice says "four" and three and a half are seen | Whatever is counted stands there whole, inside the picture, at the moment it is said |
| A photo ends in a hard line behind the subject | Carry its last row of pixels on to the edge, or fade it before the frame |

Engine and many of these rules: PYNK Society, see `motion-design/NOTICE.md`.
