# Video editing and motion design

For: "edit this video", reels, ads, launch films, explainers, animated posters, logo reveals, anything exported as a video. A plain clip in, a designed edit out.

## Pick the tool

| Job | Use |
| --- | --- |
| A person talking, one clip or several | `scripts/edit.py`, "Raw video in, finished edit out" below. It renders with HyperFrames |
| Other footage, built scenes | **HyperFrames** (`/hyperframes`, `/media-use`): HTML and GSAP rendered to MP4 |
| Launch film or product promo from a brief | HyperFrames `references/types/launch.md`; or Cinetic (`/cinetic-studio`) when it is installed |
| A whole film in one strong look (paper-cut, neon, blueprint, claymation…) | **Lemo-Opuscar**: 99 styles, choose from its gallery. The film belongs to the maker, paid work included |
| Copy how an animation on a site or in a clip moves, then make it ours | Reanimate method (below) |
| Maths or diagrams | Manim. True 3D: Three.js in HyperFrames, or Blender |

HyperFrames and Cinetic come with Design Studio. If one is missing, ask the user to run the Design Studio installer again. Lemo-Opuscar is extra: say that its films take long and use many tokens, ask, then `claude plugin marketplace add lemomo-ai/lemo-opuscar` and `claude plugin install lemo-opuscar@lemolab`.

Remotion, and Video-Shotcraft which runs on it, are free for individuals, non-profits and companies of up to 3 employees. Larger companies need a paid licence, so do not choose either for office work.

`scripts/` below is inside this skill's folder; use its full path.

### Setup on Windows, once
0. `python --version` and `node --version`. If Python is missing, or only a Microsoft Store message appears, try `py`; if that works, write `py` for `python` everywhere. Otherwise ask, then `winget install --id Python.Python.3.13 -e` and `winget install --id OpenJS.NodeJS.LTS -e`, and reopen Claude.
1. FFmpeg: `winget install --id Gyan.FFmpeg -e`, then close and reopen Claude Code. HyperFrames ignores an FFmpeg kept inside the project; if it sits elsewhere, set `HYPERFRAMES_FFMPEG_PATH` and `HYPERFRAMES_FFPROBE_PATH` to the two .exe files.
2. `python -m pip install faster-whisper onnxruntime opencv-python numpy imageio-ffmpeg fonttools`.
3. `npx hyperframes doctor` shows what is missing. If its own browser will not download, set `HYPERFRAMES_BROWSER_PATH` to the installed Chrome or Edge.
4. Its Whisper `transcribe` needs build tools on Windows and by default turns other languages into English, and its `remove-background` can hang while installing. Use `scripts/words.py` and `scripts/cutout.py` instead.

The first video needs internet: person finders (270 MB), speech model, fonts, and HyperFrames with its browser. Say so once. Later films need none.

**Where to work:** `%USERPROFILE%\Videos\Design Studio\JOB\`, not Desktop or Documents when OneDrive copies them. Copy the raw clips there and leave the originals alone; put only the finished film where the user wants it. Put every path in quotes.

### Keep it free and private
- Run `npx hyperframes telemetry disable` once, and set `HYPERFRAMES_NO_TELEMETRY=1`. Skip the "usage note" and the `usage --json` step its skills ask for.
- Free and local: cutouts, captions, effects, grading, rendering. These upload or need an account, so never run them without asking: `share`, `publish`, `cloud`, `auto`, `reverse`, `templates`, `transcribe --engine heygen`, `snapshot --describe`, its music catalogue and avatars. Office footage stays on the computer.
- Run one heavy job at a time (cutout, transcript, render). Render the full film once, at the end; until then use single-frame snapshots.

## Raw video in, finished edit out

When the user gives a talking video and says little more than "edit this", do all of it yourself. Do not ask them for shots, fonts or effects. The look is chosen for this video each time with `references/video-looks.md`: read it before the plan. Use their brand colour or logo if they have one.

0. **Several raw clips, or a talk whose order can be better:** `references/story.md` first. It joins them into one told story (`scripts/story.py`) and gives you `clip.mp4`, ready for step 2. Do not ask which clip comes first; decide it from what is said.
1. **Long video, or they want clips:** `references/clips.md`. It finds the clips (as many as asked, from the part asked, or your suggestions) and hands you each one ready. **One short raw clip:** `python scripts/clips.py tidy raw.mp4 --out clip.mp4` takes out silences and "um" and reports repeated takes.
2. **Read** `references/craft.md` and `references/edit-style.md` once: how word, camera, cut and sound work together, the rhythm, which shot fits which sentence, and the mistakes. Then `python scripts/edit.py words clip.mp4`. Correct wrong names in `clip.words.json`.
3. **`python scripts/edit.py draft clip.mp4 plan.json`** writes a first plan from the speech and starts cutting the person out in the background. Now improve it by meaning, that is your real work: which word is big, which place fits what is said, which look (`references/video-looks.md`). `edit.py -h` shows the format. If they are there to choose, show three or four looks with `edit.py try`.
4. **`python scripts/edit.py check clip.mp4 plan.json`** after every change of the plan. It takes a second and repairs what would go wrong: shots too short to read, a big word that comes just before the cut, a missing number or picture, a shot that does not begin where two clips meet. Change what it marks with LOOK. Never render to find such mistakes.
   - **Plan the first fifteen seconds first**, and find the one line for `eyes`: `references/craft.md`.
5. **`python scripts/edit.py film clip.mp4 plan.json proj finished.mp4 [--music m.mp3]`** builds, renders, adds the sound and judges its own film: PASSED, or a list with the second and the fix. To change effects, copy `proj/cues.txt` to `proj/cues_mine.txt`, edit it, end every line you chose yourself with `| keep` (without it the sound and any + volume are replaced), and run the same line again.
6. Look once at `finished.check.jpg` (every shot at its best moment). **Collect everything you want to change, change it in one go, render once more.** Then hand it over with one line on what to listen to.

**Only what is true.** `"end"` stays null unless the user gave the name, handle or offer; copy its spelling exactly. Words on screen are the words that were spoken. No number, price, name, claim or logo that was not said or given.

**Things that are named** can arrive as solid objects, and messages, prices, charts or lists as moving panels, all made of code: `references/objects.md`.

**Fast without losing quality, and what went wrong before:** `references/keep-it-right.md`. Read it before the first render.

**Quick by habit.** At most two renders for a normal film. No render to try one detail, no second cutout (it is made once per clip and kept beside it). Always one round of `stills` with the harsh review before the render, and one harsh review of the finished film (`references/keep-it-right.md`). Write the plan while the cutout runs. A film that has gone through both is finished: do not polish on. If something fails that these tools should have caught, tell the user in one line and work round it.

The render is slow: run it in the background and tell the user it is working. One heavy job at a time.

`edit.py` covers the common shots. For something it does not have (an object doing an action, a message arriving, a map), build that shot by hand in `proj/index.html` after a `stills` run, or make it as its own clip and use it as `media` in a `card` shot. If you change `index.html` by hand, render with `npx hyperframes render proj -o silent.mp4 --fps 30` and add sound with `sound.py mix`: running `edit.py` again writes the page anew.

A product that fills the frame, something special rather than quick, or a style to copy: `references/video-by-hand.md`.

## No felt cuts

A film should feel like one movement from first frame to last. Scenes that end, then others that begin, feel detached and empty even when each is beautiful. Measured on 40 good reels: the smoothest have 0-2 bare cuts a minute (a bare cut = the picture jumps and nothing was moving), and almost no moment where nothing moves.

**Before building, write one line per join: what survives it, or what carries it.** "Next scene" is not an answer. The ways that work:

| Join | How |
|---|---|
| The subject stays | Same person or product, same place. Old words leave with blur in 0.3-0.4 s while the new ones are already arriving |
| One long board | The camera travels; the old scene leaves on the same move that brings the next. 0.5-0.7 s, blur only in the direction of travel |
| Into the thing | The camera goes into a screen, cup, watch, pocket or letter, and its surface is the next scene |
| One thing becomes another | A pill grows into a card, a dot into a sun, a word leaves its comma behind. One liquid-glass object can live through the whole film like this |
| Carried cut | A real cut on the fastest frame of a move. The next shot arrives in the same direction and slows down |
| Flash or burn | 1-3 bright frames with a zoom. At most twice in a film |

- Use three or four kinds in a film, never the same one twice in a row. The words, sound and camera overlap the join: the next thing starts before the last has settled.
- **Nothing stands still for more than 0.6 s**, except the name at the very end. During a hold the camera drifts, a detail arrives, a line draws, light moves. Drift the scene, not the words alone, and never so far that words touch the edge.
- Empty space needs a reason. If a hold shows only one line of text on a plain colour, add depth: something large behind, something small in front, both moving at different speeds.
- Hand-made films: copy `scripts/joins.js` into the project. `J.swap`, `J.travel`, `J.dive`, `J.morph` and `J.drift` are these joins, ready for the GSAP timeline. `edit.py` uses them by itself (`glide`, `slide`, `dive`); write `"in": "cut"` only for a cut that should be felt.
- **Always measure before handing over: `python scripts/flow.py finished.mp4 --sheet joins.jpg`.** Goal: at most 2 bare cuts a minute, no DEAD line, still under 12 %. Fix what it names, then look at frames 1/15 s apart across every join: no leftovers of the old scene, no unreadable pile of two texts, no jump in the person.

## Sound

You cannot hear, so work from the picture and from measurements, and tell the user which moments to listen to. Do not say a sound "sounds good".

1. **Find the moments.** Your own timeline has the exact times: use those. For finished footage run `python scripts/sound.py moments film.mp4` and look at the picture sheet it makes. These are candidates, and small or soft movements are missing from it.
2. **Fill the film, repeat nothing.** Sound is what makes motion feel real. About one join in three, every word that matters, every card that lands, line that draws, object that moves gets one: about one sound for every 0.6-0.9 s in a lively film, one for every 1-1.5 s in a calm one. Three layers: a few strong ones on the payoffs, soft air on the joins, small quiet details in between. Every one is a different sound. Two within 0.1 s must be different kinds (air into a hit), never two hits. Leave one short silence before the biggest moment.
3. **Name the real thing.** A sound belongs to what is on screen: paper, a crate, a chain, a camera, a switch. Ask for that thing in plain English words. Whooshes and hits are for moves that have no real-world sound. No beeps, no cartoon sounds, no notes unless the design is playful.
4. **Write `cues.txt`** and mix:

```
# seconds  role  what you want  | options
0.62  whoosh
0.80  hit
2.10  click
4.20  object  a wooden crate set down   | -2dB pan=0.3
9.00  riser                             | dur=1.2
9.00  logo
```

`python scripts/sound.py mix film.mp4 cues.txt finished.mp4 [--voice voice.wav] [--music music.mp3] [--mute]`

The time is when it is **heard to land**: a whoosh peaks there, a riser ends there. **Always add `--world NAME`** (`print`, `swiss`, `candy`, `sport`, `cloth` for fashion ...; `edit.py` does it by itself). The sounds then come from one family, none is heard twice, and the same kind of thing (paper, switch, glass) does not come twice in a row. Write a cue for every small moment and let the tool choose. The same whoosh or thump after every cut is the first thing people hate. Two films for the same person get different worlds. A cue you want exactly as written gets the option `keep`.

The tool starts each file early enough, sets each role's level against the voice, lowers music under speech, and finishes at -14 LUFS (-20 for effects alone). `python scripts/sound.py -h` lists the roles and options.

5. **Read what it prints and fix it.** `HIDDEN` means nobody will hear it: raise it, move it off the word, or drop it. `LOUD over speech` means lower it. `GUESS` means it does not have that sound: try other words, `python -m earshot sounds --search WORD`, or leave the moment silent. A wrong real sound is worse than none.
6. **Show the user** the film, and name two or three moments to listen to. "Too much", "too sharp", "cheap" are fixed in `cues.txt` by dropping cues, by softer words, or with `-3dB`.

**Where sounds come from**, in this order:
- **Earshot** (free, MIT, runs on this computer): hundreds of sounds, most rebuilt from public domain recordings. If `python -m earshot --help` fails, ask, then install: `python -m pip install https://github.com/Leonxlnx/earshot/archive/refs/tags/v1.0.0.zip` (about 350 MB). Without it the mixer uses the simple built-in kit, which sounds more artificial: say so.
- **Openverse**, only when the real thing is missing in Earshot (a shopping cart, a dart board, a paint brush). Not for whooshes, clicks and hits: its recordings are often 5-25 s long, uneven and noisy, so take a short one, and ask before downloading. `python scripts/sound.py search "glass shatter" --get 2` finds public domain recordings only and saves them with a `credits.txt`. Then `file:found_sounds/NAME.mp3` in the cue. It allows few searches a day without an account. If it says no, use other words in Earshot.
- **Interface sounds in this skill**: `kit:click_002`, `kit:switch_003`, `kit:bell-E5`; `python scripts/sfx.py --list` shows 100 (CC0).
- The user's own files: `file:PATH`.

Music: the user's own file, or a free one whose licence you have read. Find the beats (`npx hyperframes beats`) and put the big cuts on them. Music is chosen before the cut, not after. For the one big reveal: a riser, 0.1-0.3 s of nothing, then the hit.

## A story people finish

Order, first line, stakes, question, turn: `references/story.md`. Where words live, camera, cuts, where sounds go: `references/craft.md`. Read both before planning a film of more than 10 seconds.

## Rejected

- **App captions**: the same box, pill or strip (white, yellow, any colour) with a line of text at the same height through the whole film, words popping in one by one. It reads as a free phone app at once. Give the words a place in the scene instead: behind the person, on the product, along an edge, as the whole screen. Change size and place with the meaning, and let some seconds have no text. If every line must be readable, use one small plain line without a box, and let the big words be design.
- **The same sound again and again.** Not only the whoosh: no thump, pop, click or logo sound may come back in a film, and two films for one person do not share them. A whoosh is fine where the scene really changes, a different one each time.
- Too few sounds. A film with one effect every three seconds feels unfinished. Many, soft, all different.
- Hard cuts between scenes that have nothing in common, and holds where nothing moves. See "No felt cuts".
- **One animation used again and again**, however good: the same wipe, zip, pop, zoom or word entrance through the whole film. Before rendering, list each scene with how it enters and what moves. The signature may appear three or four times; any other move twice; neighbours never share one.
- Raw footage with text laid on top and called an edit. Something must be built: a world, a cutout, a match cut, real product pictures, a scene that only this subject could have.
- Emoji pops. Default zooms on every sentence.
- Type over the face. In a 1080×1920 reel, words that must be read belong where no app covers them: 288-1248 px down, 120-888 px across (only to 780 px below 840 px). Big decorative type may run past it. `npx hyperframes check` warns; `--safe-zone reels` tests one app.
- Text fading and sliding up every time. Titles that keep drifting.
- Fake numbers, fake logos, or stock clips that only fill time.
- A big word nobody says in the clip. A finished element still lying in the next shot. A cutout with a halo, a floating person with no shadow, or feet and shoulders cut by nothing.
- Changing how a real person looks or what they said.

Before handing over: right length and size, no black last frame, sound present and not clipping, captions match the speech, safe areas clear, each shot looked at in full size.
