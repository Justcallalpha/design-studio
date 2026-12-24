# Product motion: an app, website, brand or logo as a short film

No footage, no person: the real interface, logo or product moves through space. 8-20 seconds. For a launch, an app, a website, a logo sting. A talking video is `video.md`; a place, a character or a story is Cinema Mode and only when asked.

**Tool: the Motion Design engine by PYNK Society, in `motion-design/` beside this skill's `scripts/`** (included with permission, original files; never edit them there). Read `motion-design/references/engine-3d.md` and `style-rules.md` before the storyboard, `sound-and-music.md` before the sound, `pitfalls.md` when something looks wrong. Its `SKILL.md` is the author's own step-by-step workflow: follow its seven steps and its waiting points.

- Project folder: one of its own beside the user's files (`<name>/assets`, `sounds`, `out`), never inside the skill. Copy `motion-design/templates/` and `motion-design/scripts/` into it and work on the copies.
- Where it and Design Studio differ, Design Studio wins: plain English without the emoji status line, the user's taste file, no time estimates, one render at a time, no sound used again and again, no paid tools.
- On Windows `python`, not `python3`. Stills and video with `--gpu`. Check: `node -v` is 22 or newer, `python -c "import PIL, numpy, scipy, cv2"`, `ffmpeg -version`. Missing: ask, then install.
- First a preview at `--scale 1`; 4K (`--scale 2`) only after their yes.

## Order, with their yes at two places

1. **One line back to them:** product, who watches, length, where it plays, what the viewer does at the end. Guess what is missing and say so.
2. **Real material:** logo as SVG or large PNG, real screens, brand font and colours. Search their folder and website first. Too small for how near the camera comes: ask, or redraw it as shapes and lay both side by side. Never a logo from memory. Remove names, photos and notification dots of real people from screens.
3. **The ending first:** site, store, sign-up, a search box that types the address. The film is built backwards from it.
4. **Storyboard as a picture:** 5-10 numbered frames made with the real material, and under each: what moves, and **what it turns into**. *Wait for their yes.* Nothing is cheaper to change than this.
5. All beat times in one block at the top of the file, and from the same block a list of events (`card.open`, `logo.land`). Stills at three or four points of **every change**, not only of the holds. One harsh review. *Wait for their yes*, then one render.
6. **Sound last**, placed on the events by name, never by hand: when a time changes, its sound moves with it. `sound.py` and its rules apply.

## What makes it look expensive

- **Every shot becomes the next.** Something in this shot (the round logo, a card, a button, a file) grows, flattens or turns until it *is* the next shot. No cross-fades. Before it grows it draws back a little. Let the growing shape fill with the next shot's colour first, then let the content settle in.
- **One camera, one direction.** Quick at first, then slow for a long time. It never goes in and straight out again, never swings back, never speeds up in the middle. One curve for the whole move: two joined ones show a kink.
- **The eye never searches.** What matters stands in the exact centre, also at the moment of change. The end card is centred by what is visible, not by the edges of the file, and stands still.
- **Something always lives**, if only a slow drift. The end card is the exception.
- **Slower than the first draft.** The first version is nearly always too fast to read.
- **Swap things when they cannot be seen:** go round a card and change it while it stands edge-on.
- **Depth by focus:** the subject sharp, what is behind and in front soft. One light. Motion blur from about twelve steps in each frame; five show ghosts.
- **Few words**, in the brand's font, word by word from soft to sharp with a small rise. No bounce, no letter-by-letter, no hard edge that uncovers them.
- **Shapes keep their character:** a curve never turns inside out, parts that travel together keep one speed and one distance.
- **A series:** each film gets its own kind of camera and its own turn. The same move again with another logo is a template.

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

Engine and many of these rules: PYNK Society, see `motion-design/NOTICE.md`.
