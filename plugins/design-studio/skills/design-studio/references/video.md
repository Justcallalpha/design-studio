# Video editing and motion design

For: "edit this video", reels, ads, launch films, explainers, animated posters, logo reveals, anything exported as a video. A plain clip in, a designed edit out.

This guide is for a person who talks, and for films without footage. All other films: the table in `SKILL.md`. Maths or diagrams: Manim. True 3D that `things.js` does not have: Three.js in HyperFrames, or Blender (optional; on Windows usually `C:\Program Files\Blender Foundation\*\blender.exe`, not on the PATH; missing: ask, then `winget install --id BlenderFoundation.Blender -e`).

`scripts/` below is inside this skill's folder; use its full path.

**First video on this computer, or a tool is missing:** `video-setup.md`. Work in `%USERPROFILE%\Videos\Design Studio\JOB\`, leave the originals alone, put every path in quotes. Never without asking, because they upload or need an account: HyperFrames `share`, `publish`, `cloud`, `auto`, `reverse`, `templates`, `transcribe --engine heygen`, `snapshot --describe`, its music catalogue and avatars. Set `HYPERFRAMES_NO_TELEMETRY=1`; skip the "usage note" and `usage --json` its skills ask for: the answer is no unless the user says yes. Office footage stays on the computer.

## Raw video in, finished edit out

A talking video and little more than "edit this": first the questions of `brief.txt` (what for, feeling, how much may be added, length, sound), in one message with your guesses; then do all of it yourself. Do not ask for shots, fonts or effects (showing finished looks to choose from is not asking). The look is chosen for this video each time (`video-looks.md`, before the plan). Use their brand colour or logo if they have one.

0. **Several raw clips, or a talk whose order can be better:** `story.md` first. It gives you `clip.mp4`. Decide the order yourself from what is said.
1. **Long video, or they want clips:** `clips.md`. **One short raw clip:** `python scripts/clips.py tidy raw.mp4 --out clip.mp4` takes out silences and "um" and reports repeated takes.
2. **Read** `craft.md` and `keep-it-right.md` once; `edit-style.md` only for a quick, loud film (looks `studio`, `sport`, `print`); for a calm one its "Calm variant", for a name at the end its "End card". Then `python scripts/edit.py words clip.mp4`; correct wrong names in `clip.words.json`.
3. **`python scripts/edit.py draft clip.mp4 plan.json`** writes a first plan and starts cutting the person out in the background. Improve it by meaning, that is your real work: which word is big, which place fits, which picture. **Plan the first fifteen seconds first**, and find the one line for `eyes` (`craft.md`). `edit.py -h` shows the format. If they are there to choose, show looks with `edit.py try`.
4. **`python scripts/edit.py check clip.mp4 plan.json`** after every change of the plan. It repairs what it can; change what it marks with LOOK.
5. **`python scripts/edit.py stills clip.mp4 plan.json proj`** and harsh review 1.
6. **`python scripts/edit.py film clip.mp4 plan.json proj finished.mp4 [--music m.mp3]`** builds, renders, adds the sound and judges its own film: PASSED, or a list with the second and the fix. It is slow: run it in the background, one heavy job at a time, and say it is working. To change effects, copy `proj/cues.txt` to `proj/cues_mine.txt`, edit it, end every line you chose yourself with `| keep` (without it the sound and any + volume are replaced), and run the same line again.
7. Harsh review 2 on `finished.check.jpg`, all changes in one go, at most one more render. Then hand it over with one line on what to listen to. Do not polish on.

**Only what is true.** `"end"` stays null unless the user gave the name, handle or offer; copy its spelling exactly. Words on screen were spoken. No number, price, name, claim or logo that was not said or given.

`edit.py` does not have the shot you need (an object doing an action, a map)? Make it as its own clip and use it as `"media"` in a `card` shot, or look in HyperFrames' 450 ready blocks (skill `hyperframes-registry`: `catalog --query "what it should do"`, then `add NAME --no-clipboard`, or it replaces what the user has copied), or build it in `proj/index.html` after a `stills` run, then `npx hyperframes render proj -o silent.mp4 --fps 30` and `sound.py mix`: running `edit.py` again writes the page anew. A product that fills the frame, or something special: `video-by-hand.md`.

### Which picture for this line?

A raw clip is material, not a duty. For every line ask what makes it hardest to scroll on: **the person, big words, a panel, or an object (`objects.md`).** The voice goes on underneath.

- The person stays the hero when they are the reason to watch: trust, feeling, a demonstration.
- Weak raw clip (dark, one angle, long)? Keep the voice and let words, panels and objects carry more of it; show stills first.
- **Whole animated scenes are not part of a normal edit.** They belong to `cinema-mode` and only to a user who switches it on by its name; `edit.py` refuses them otherwise. "More exciting" is answered here: better first seconds, objects, panels, sound.

### No footage at all

| They have | Do |
|---|---|
| A voice recording and a script | `edit.py blank base.mp4 --voice voice.m4a`. The voice leads |
| Only a script | Read it once against `story.md`, suggest at most three better lines. Then `edit.py blank base.mp4 --script script.txt` (one screen a line, 3 to 9 words). Offer once that they can record it on a phone; a film to be read is a finished film too |
| Only a topic | **Ask for something that really happened to them** ("When did this last go wrong for you? What did you see, hear, do?"). An idea out of your head is the one everybody gets. Only if they have none: three ideas, two lines each: who, what goes wrong, what turns |
| Nothing ("make me a video") | One question: "What should someone feel or do after it?" with your best guess |

**How it looks:** options come from the design book, `designs.md`: 34 whole designs, drawn with the user's own lines by `scripts/designs.py`. Not three ideas of your own.

**Who carries a film without a clip:** 3D objects that move with the words, from the motion engine or `things.js`. A character that acts and speaks only when they ask for one (`character.md`).

No computer voice unless they ask; offer to work with their own recording first. When they ask: `scripts/speak.py` (optional, English, 16 ready voices; let them choose with `try`), each line with its own pause and speed as in `product-motion.md`. Never copy a real person's voice, also not the user's own: they record it. Facts, studies and quotes need a source you opened; without one tell a small invented story and do not call it true. A line that sounds famous probably is: search it, and write your own.

`edit.py blank` makes the base; words (`line`, `behind`, `outline`, `count`, `strike`, `stack`), panels, solid objects **and real pictures** (`"shot": "card", "media": "photo.jpg"`) then stand on a plain lit ground. A script about something alive (bees, a sea, a street) with only words and icons is a weak film: find two to five pictures with `scripts/pictures.py`. Show the script and three stills with different ideas and wait for a yes. **Mention Cinema Mode once, in one line** ("I can also make this as an animated film in Cinema Mode, but that takes much longer"), and do nothing about it until they say yes.

## First: what only this film does

Write one sentence before building: **what does this film have that no other could?** Put another brand, person or subject in its place. If it still works, the idea is not there yet: change the idea, not the effects. The best films let the material speak about the subject (a life told only through pieces of paper; a video for spreadsheet people made inside a spreadsheet). Beautiful things floating through beautiful light have no idea, however well made.

**Then choose the pace.** Many numbers in these guides were measured on one kind of film: quick, talking, for a feed. They are not laws for all film.

| | Lively: tips, ads, claims, a talking head | Calm: a story, a memory, luxury, craft, grief, a film to be read |
|---|---|---|
| Change | something about every 0.6 s, a new world every 4-5 s at the start | long holds are right when there is something to look at, feel or wait for. Know why each one is there |
| Things that arrive | in almost every scene | only what the story needs; one picture left alone is stronger |
| Sounds | one for about every 0.6-1 s | few, each belonging to one thing. Silence is a sound |
| Joins | hidden, carried | fewer; one long take, darkness, or a cut that carries a look, a movement or a thought |

In both: jumps inside one recording are always covered, the first three seconds hold the trouble or the strangest picture, **the moment before the biggest one gets quieter**, the accent colour has one job, and the last shot pays back something seen earlier and could not end any other film.

## No felt cuts

A film should feel like one movement from first frame to last. In 40 good reels the smoothest have 0-2 bare cuts a minute (the picture jumps and nothing was moving) and almost no still moment.

**Before building, write one line per join: what survives it, or what carries it.** "Next scene" is not an answer. The ways that work:

| Join | How |
|---|---|
| The subject stays | Same person or product, same place. Old words leave with blur in 0.3-0.4 s while the new ones are already arriving |
| One long board | The camera travels; the old scene leaves on the same move that brings the next. 0.5-0.7 s, blur only in the direction of travel |
| Into the thing | The camera goes into a screen, cup, watch, pocket or letter, and its surface is the next scene |
| One thing becomes another | A pill grows into a card, a dot into a sun, a word leaves its comma behind. One liquid-glass object can live through the whole film like this |
| Carried cut | A real cut on the fastest frame of a move. The next shot arrives in the same direction and slows down |
| The film's own colour | The accent rises from below, fills the screen, and the next scene comes out of it: `"in": "bloom"`. For a new chapter. At most twice |
| Flash or burn | 1-3 bright frames with a zoom. At most twice in a film |

### Cuts of the footage itself

Several clips, or one clip that was cut before you got it, must look like one take. The viewer never sees the person or the room jump.

- **Find them all first.** `python scripts/cuts.py clip.mp4` lists every jump, also those already inside a raw clip (`edit.py` does it by itself).
- **Every jump gets a cover, placed exactly on it.** Best first: a full-screen scene (object, panel, words) that lies over the jump; a new shot that begins on it with a move of the whole picture (`zoom`, `whip`, `push`) or something that covers it (`wipe`, `blink`, `bubble`, `pixels`). Vary them.
- A fade or slide of the words hides nothing: the footage under them still jumps. A cover that ends 0.1 s before the jump is useless.
- Afterwards `python scripts/cuts.py clip.mp4 --film finished.mp4` looks at every jump in the finished film. One still seen means not finished.

- Use three or four kinds in a film, never the same one twice in a row. The words, sound and camera overlap the join: the next thing starts before the last has settled.
- **No dead time.** In a lively film nothing stands still for more than 0.6 s, except the name at the very end. During a hold the camera drifts, a detail arrives, a line draws, light moves. Drift the scene, not the words alone, and never so far that words touch the edge.
- Empty space needs a reason. If a hold shows only one line of text on a plain colour, add depth: something large behind, something small in front, both moving at different speeds.
- Which movement suits which moment, and when a plain cut is better: `references/moves.md`.
- Hand-made films: copy `scripts/joins.js` into the project. `J.swap`, `J.travel`, `J.dive`, `J.morph` and `J.drift` are these joins, ready for the GSAP timeline. `edit.py` uses them by itself (`glide`, `slide`, `dive`); write `"in": "cut"` only for a cut that should be felt.
- **Always measure before handing over: `python scripts/flow.py finished.mp4 --sheet joins.jpg`.** Goal for a lively film: at most 2 bare cuts a minute, no DEAD line, still under 12 %. **Films of words only may stand still for up to a third of the time, calm films as the pace table says: there only the bare cuts count.** Never repair a rest away that has a reason. Fix what it names, then look at frames 1/15 s apart across every join: no leftovers of the old scene, no unreadable pile of two texts, no jump in the person.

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

The time is when it is **heard to land**: a whoosh peaks there, a riser ends there. **Always add `--world NAME`** (`print`, `swiss`, `candy`, `sport`, `cloth` for fashion ...; `edit.py` does it by itself). The sounds then come from one family, none is heard twice, and the same kind of thing (paper, switch, glass) does not come twice in a row. Write a cue for every small moment and let the tool choose. Two films for the same person get different worlds. A cue you want exactly as written gets the option `keep`.

The tool starts each file early enough, sets each role's level against the voice, lowers music under speech, and finishes at -14 LUFS (-20 for effects alone). `python scripts/sound.py -h` lists the roles and options.

5. **Read what it prints and fix it.** `HIDDEN` means nobody will hear it: raise it, move it off the word, or drop it. `LOUD over speech` means lower it. `GUESS` means it does not have that sound: try other words, `python -m earshot sounds --search WORD`, or leave the moment silent. A wrong real sound is worse than none.
6. **Loud enough.** A user heard "far too few sounds" in a film that had 24 in 13.8 s: they lay 13-25 dB under the voice. **Measure before you count.** Small ones 6-11 dB under the voice at that moment, the few strong ones 1-5 dB under it, in a pause as loud as the voice. After a mix made elsewhere: `python scripts/sound.py heard voice.wav effects.wav` (the effects at their level in the film; Real SFX writes that as `..._sfx_ducked.wav` when there is a voice, as `..._in_mix_level.wav` when there is none; delete the files of an earlier mix first, or you measure the old one). It names every faint one and the longest empty stretch.
7. **Enough, but not blindly.** Go along the picture and give each of these its sound: every new scene, every big word, every thing that arrives, lands, opens, is drawn or pressed, every move of a character. In a lively film that is about one every 0.5-0.8 s, none missing for longer than 1.5 s, except the one silence that is meant. Not every letter, not every helper word, not two for one event. Each belongs to something that is seen: "what makes this noise?" without an answer means take it out.
8. **Show the user** the film, and name two or three moments to listen to. "Too much", "too sharp", "cheap" are fixed in `cues.txt` by dropping cues, by softer words, or with `-3dB`.

**Soft films get soft sounds.** Take the sharp top off (`lowpass` 1500-2600 Hz), let every sound rise and fade instead of starting hard, and keep heavy hits off the bass of the music. Never build effects from tones and noise in code: they sound like a machine.

**Real SFX** (skill `real-sfx`) does the placing when it is installed. Once: `python scripts/setup.py init --library NAME=FOLDER ... --index` in its folder, with every sound folder there is. Its `--voice-safe` pushed a whole film out of hearing: use `--voice-depth light` or none, then `sound.py heard`. Then write the cue sheet, mix, and read `verify.py` and `critique.py`: everything on its frame, nothing over the voice. Its "too busy" is no fault when the film they admire is that busy.

**Where sounds come from**, in this order:
- **Earshot** (free, MIT, runs on this computer): hundreds of sounds, most rebuilt from public domain recordings. If `python -m earshot --help` fails, ask, then install: `python -m pip install https://github.com/Leonxlnx/earshot/archive/refs/tags/v1.0.0.zip` (about 350 MB). Without it the mixer uses the simple built-in kit, which sounds more artificial: say so.
- **Only the voice of a finished film stays**, music and effects are new: `scripts/vocals.py film.mp4` (optional) gives `voice.wav` and `rest.wav`. Then mix our effects under `voice.wav`. For a film the user may use.
- **Openverse**, only when the real thing is missing in Earshot (a shopping cart, a dart board, a paint brush). Not for whooshes, clicks and hits: its recordings are often 5-25 s long, uneven and noisy, so take a short one, and ask before downloading. `python scripts/sound.py search "glass shatter" --get 2` finds public domain recordings only and saves them with a `credits.txt`. Then `file:found_sounds/NAME.mp3` in the cue. It allows few searches a day without an account. If it says no, use other words in Earshot.
- **Interface sounds in this skill**: `kit:click_002`, `kit:switch_003`, `kit:bell-E5`; `python scripts/sfx.py --list` shows 100 (CC0).
- The user's own files: `file:PATH`.

### The voice

**Judge a recorded voice before you build on it**: dull room, music baked in, mumbled or read off flatly? Say so at once, kindly and in one line, and offer a new recording with two tips (a small room with curtains, the phone a hand's width away). The best picture does not save a poor voice. If they stay with it, go on.

People say the most important words too softly and swallow the ends of lines. `edit.py film` repairs that by itself (`scripts/voice.py`); your part is the meaning.

- **Mark the lines while planning.** `"tone": "strong"`: the hook, the punchline, a number, the promise, about one line in five. `"tone": "soft"`: a feeling, a secret, a doubt. All others stay normal. When everything is strong, nothing is.
- What it does: strong lines come up 2-3 dB and soft ones go down, swallowed words come back, breaths and room are not lifted, a little warmth or clearness only where it is measured to be missing. On strong lines the camera comes closer and the music steps back.
- What it never does: another voice, a clone, changed pitch or speed, heavy noise removal. Those are what sounds like a robot or like water. Small words inside a line stay soft; a voice where every word is equally loud is just as artificial.
- **A retake is an offer, never a condition.** Lines marked `OPTIONAL` could be stronger recorded again. Finish the film with what you have, then say it in one friendly sentence with the exact line and how to say it: "This works as it is. If you like, record 'master of none' once more, slower and firmer, and I will swap it in." Do not wait for it, do not repeat it, and never more than two lines.
- Listen for them: `python scripts/voice.py clip.mp4 plan.json` writes a short before/after sample. Offer it when the change is large.

### Music under a talking film

**No music unless the user gives a song or asks for one.** Never compose or generate it yourself: it sounds cheap and spoils a good film. Hand over voice and sounds, and say that a song can go under it.

The user's own file, or a free one whose licence you have read. Give it to `edit.py check` and `film` with `--music song.mp3`, or write `"music": "song.mp3"` in the plan, before the timing is final: the film follows the song.

- **Volume.** The voice is 100. The song is measured: a loud, dense one gets 60 %, a normal or soft one 70 %, in between in between. That is its level while nobody speaks; under the voice it goes 8 to 18 dB lower, as much as the words need to stay clear. Another wish: `"music": {"file": "song.mp3", "level": 65}`. The effects set themselves against both.
- **Where the song begins** is chosen: cuts of the footage and big changes fall on beats, and its strongest moment on the first big change after second 3. Write `"drop": true` on another shot if that is the great moment, or `"start": 42.5` in `music` for a part the user wants.
- **Changes move to the beat** when they are near one. The words stay with the voice, always: when speech and beat disagree, speech wins. A film without speech is cut on the beats altogether.
- **Somewhat fewer effects than without music.** Small ones on a beat stay under it; big ones get a little room in the song.
- A song with singing fights with speech. Say so once and offer the instrumental version.
- For the one big reveal: a riser, 0.1-0.3 s of nothing, then the hit.

**How the whole becomes one movement, with letters that glow and pull the eye: `glow.md`.** More than 10 seconds of film: read `story.md` (order, first line, stakes, turn) and `craft.md` (words, camera, cuts, sounds) before planning.

## Rejected

- **App captions**: the same box, pill or strip (white, yellow, any colour) with a line of text at the same height through the whole film, words popping in one by one. It reads as a free phone app at once. Give the words a place in the scene instead: behind the person, on the product, along an edge, as the whole screen. Change size and place with the meaning, and let some seconds have no text. If every line must be readable, use one small plain line without a box, and let the big words be design.
- **The same sound again and again.** (One exception: a sound that belongs to one thing in the story, like a certain door, may return with it on purpose.) That goes for thumps, pops, clicks and logo sounds too, and across two films for one person.
- In a lively film: too few sounds. Many, soft, all different.
- Generated people or places passed off as filmed; smooth, weightless pictures full of detail with no decision in them.
- **One animation used again and again**, however good: the same wipe, zip, pop, zoom or word entrance through the whole film. Before rendering, list each scene with how it enters and what moves. The signature may appear three or four times; any other move twice; neighbours never share one.
- Raw footage with text laid on top and called an edit. Something must be built: a world, a cutout, a match cut, real product pictures, a scene that only this subject could have.
- Emoji pops. Default zooms on every sentence.
- Type over the face. In a 1080×1920 reel, words that must be read belong where no app covers them: 288-1248 px down, 120-888 px across (only to 780 px below 840 px). Big decorative type may run past it. `npx hyperframes check` warns; `--safe-zone reels` tests one app.
- Text fading and sliding up every time. Titles that keep drifting.
- Stock clips that only fill time.
- A big word nobody says in the clip. A finished element still lying in the next shot. A cutout with a halo, a floating person with no shadow, or feet and shoulders cut by nothing.
- Changing how a real person looks or what they said.

Before handing over: right length and size, no black last frame, sound present and not clipping, captions match the speech, safe areas clear, each shot looked at in full size.
