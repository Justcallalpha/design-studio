# Fast, the same every time, never worse

For every video. Mistakes are found while they cost seconds.

| Step | Finds |
|---|---|
| `edit.py check`, a second | words that match nothing, shots too short, missing facts, a late or flat opening |
| **harsh review 1**: `edit.py stills`, one picture of every shot | covered words, hidden things, empty or repeated shots, dirty edges |
| `edit.py film`: tests first, then renders **once** | scenes that flash early, words over each other, felt cuts, stillness, sounds nobody hears |
| **harsh review 2**: `NAME.check.jpg`, the film twice a second | boring stretches, sameness |

- Repair every `LOOK:` line **before** rendering. Never render "to see what it looks like". Change several things in one go, then render once; two renders at most for a normal film.
- `NOT READY` is not finished. The same line twice after a repair: take another shot or way in, and tell the user if something stays.
- Do not delete the files beside the clip while the job runs (`.words.json`, `.faces.json`, `.cut.webm`, `.joins.json`): they save the slow work.
- **Speed never comes from quality**: no lower resolution or frame rate, no skipped checks, no simpler shot because it is quicker.

## The harsh review

Look as a stranger with a thumb on the screen who owes this film nothing. Twice, one picture each, never a third round.

**1. On the stills, before the render: the important one.** For every shot:
- Does each word read at once on a phone? Is a word, a face or a hand covered? Are hands, hair and edges clean?
- What is this, in one second? Where does the light come from, and does the eye go there? Does the first shot stop the thumb?
- **Take the shot away in your head. Nothing lost: take it away.** Could it stand in any other film? Make it belong or cut it.
- Same layout as its neighbour? "One thing left, one right" three times is a template.
- What was made only for this film? "Nothing" means not ready, even after `PASSED`.
- Is anything here that this user has already rejected (`look.txt`, `me.md`)?

**2. On the finished film.** Go along the seconds: where would I scroll away? What feels cheap, late, empty, the same as before?

- **Write down the five weakest places with times.** "Looks good" is not an answer. Then decide which are real mistakes and repair those **together**. After review 1 draw the stills again only if something moved; after review 2 at most one more render. Tell the user honestly what was not worth one.
- When small repairs hardly help, ask which **one decision** would change most: light, framing, or taking it out.
- **No review where it finds nothing new**: not for a changed word, colour or sound, not twice on the same pictures.
- **A fresh reviewer only when the user asks** (offer it in one line for a paid job). It takes the place of review 2: one agent, once, given only the check picture and the script, not your plan. Ask for the five weakest places and why a stranger would leave there; check each yourself. It sees no movement and hears nothing: say so.

## Listen, and do not drift

Learned the hard way; these cost more than any technical mistake.

- **What they reject goes into `look.txt` in the job folder under Forbidden, at once, in their words**, and what they like under Liked. Read it before every new still. A rejected look that comes back in another shot is the worst mistake there is.
- **Hear the whole complaint.** "The doll in the room is slop" means the doll, its hands, and the room. Look at each new picture and ask: is any of it still there?
- When the direction was wrong, start again from what they want. Do not patch the old thing.
- **Say what you see.** Before you tell them something is removed, done or from the library, look at the picture or the file. An imitation of a style is called an imitation.

## What turned a poor copy into a film they approved

One reel was rebuilt over a day of complaints. These are the changes that really made it better, and they hold for any style. (Its glow, its red, its rings and its figure were that film's taste, **not rules**. Each new film gets its own.)

1. **"Like this one" is a measurement, not a mood.** The first version was "in that style" and had nothing of it. Take it apart, build three seconds, compare, then the rest (`video-looks.md`, "The fixed order").
2. **Everything on screen is made by one hand.** The copy looked cheap because soft letters stood beside hard boxes. Choose for this film: soft or hard, matt or shining, heavy or light. Then letters, shapes, light, movement and sounds all obey. Letters get as much care as the picture: a real pair of types, found by comparing shapes, never one default font.
3. **Something always goes across.** No scene ends and another begins; a thing, a line or a movement carries over, also in the middle of a list.
4. **What is said is what is seen**, exactly that person, place or thing, and nobody twice (`objects.md`, Extra pictures).
5. **The lead is a host.** Whoever or whatever carries the film steps back in about a third of it, and pages, things and words take over. It looks at the viewer when it speaks, and the camera comes to it for the strongest line.
6. **Only what has a reason moves.** The voice moves the mouth, not the body; the figure moves, not its chair.
7. **Pace belongs to the line.** Fast where it is easy, slow where it hurts, a rest after the big word. A speed that worked once is no setting.
8. **A sound nobody hears is no sound.** Measure every effect beside the voice, not only count them.
9. **What replaces something takes its exact place**: same spot, size, distance and light. Then check what it now covers.
10. **Too basic to show:** one plain font, empty tiles, one lonely object on a flat colour. Give it real material, three depths and a word that is a picture, before the user has to say it.

## When they say "it still feels wrong"

- **Find the cause before you change anything.** Measure the parts apart: camera, figure, ground, light, letters, sound. One complaint usually has two or three causes. Name them, then repair all of them in one go.
- **The same complaint twice means the method is wrong, not the setting.** A trembling cut-out was smoothed, then smoothed again, and still trembled; replacing it cured it. After one failed repair change the way it is made.
- **A check that passed while they still see it is a bad check.** Trust their eye and repair the check.
- **Slow work:** draw only the part of the picture that changes, keep what is finished, draw only the wrong pictures again. Before a long render draw the most extreme poses and positions first.

## What may become a rule

Not every sentence of theirs. Ask: did the film get better **because of it**, and would it help a film with another subject, colour and mood? Twice yes: write it here, general and short, **without the colour, font or thing of the film it came from**. An example film is an idea; "red text" in it is never the lesson, "one word stands out clearly" may be. Only this film: `look.txt`. Only this person's taste: `me.md`. An example they gave while thinking aloud is none of the three.

## Do not touch the scripts for one film

Everything is in the plan's options; if one is missing, say so.

## Rules left by real mistakes

The tools take care of much of this. Keep to it whenever you build or change something by hand.

**Scenes and changes**
- Never cross-fade two full scenes, and let nothing open over a face. A full scene rises, slides, or passes through the dark.
- A scene is switched on and hidden at the same instant, or it flashes early.
- One world for the whole film. With objects in it panels are dark too. Black and white takes no colour unless asked.
- Strong changes in the first 15 seconds and on the two or three biggest words; everywhere else `"in": "glide"`.
- Before editing a film that is already approved, write `"in"` on every shot, or all later changes move.
- Raw clips have cuts inside them: `cuts.py` finds every jump. Over a jump only a full scene or a move of the whole picture counts.
- A finished clip must be longer than its line.

**Words**
- Words that stand alone fill the screen, two lines at most. Big words need clear contrast, otherwise the light colour.
- No word crosses a face. How much the head may cover: `craft.md`; no room above the head means another shot.
- Busy, bright place: darken the room behind the person and keep it recognisable. Light clothes: a soft shade under the words.
- Languages the listener is weak in: put the script's spelling on the heard times. Never show a word that was not said.

**Objects**
- Only words that mean the thing itself call one ("key point" is no key). Nothing on it that was not said: no $ for rupees.
- One thing for one idea; `check` counts. Its action repeats and is large enough for a phone. On a dark ground it needs something that lifts it off: light from one side, a lit edge, or a soft glow.
- Small panels and their words stand together near the middle.

**Person and picture**
- **Nothing trembles.** `python scripts/shake.py finished.mp4` on every film, before it is shown. A person cut out frame by frame sits a few pixels off in each picture: line all frames up on what must stand still (chair, feet, table). Camera values that were measured are smoothed before use, and no picture of a moving person is shown twice in a row. Single stills never show this.
- After a cutout look at the hands at several moments, and at mirrors. For a cutout from elsewhere: `python cutout.py clip.mp4 cut.webm --test`, or skin turns pink.
- iPhone clips are HDR: `clips.py` converts them. Look at the skin in the first picture before planning. Joined clips are matched by the face, not the room.
- Clips made by code: test the first, middle and **last** frame before the long render, and limit every size that comes out of a division.

**Sound**
- Every object has its own real sound, another one when it returns. Typing takes keyboard sounds.
- People drop their voice at the end of a line: mark strong lines in the plan.

- **You cannot hear, so never explain a sound away.** Something is heard where no word stands: look it up in the original, or tell the user. Once two such spots were called breaths; it was the last word, played twice, and the user found it in the finished film.
- Cutting a voice: a pause is made longer with silence, never with a piece of the recording. After every cut `python scripts/ears.py voice voice.wav words.json`, with words made from the cut file. It must find nothing played twice.
- "No sound twice" is about the sound, not the name: two names can be one recording. `python scripts/ears.py sounds used.json` before the mix.
- Speech recognition can write a word a fifth of a second too early after a pause. `ears.py` names those words; picture and effect follow the sound.

**Checks and the last step**
- **A check that says something strange is tested first**, on a case where the answer is known. A filter that measured the wrong pitches once called clear words covered.
- Every finishing step (glow, curves, grain) can move the brand colour. Measure one brand surface before and after it. Light and glow are blended in RGB (`format=gbrp` in FFmpeg), never in YUV.
- A hit shakes once and swings out, two to three swings a second at most. Faster than that, 30 pictures a second turn it into trembling.
- Word times, checks and looks are made again after **every** later change of the voice, not carried over.
- `used.py`: `[x]` only for what was opened in this work. It checks.
- Every number you report or write into a rule was measured in this work and can be found again. Not found: leave it out.

**Order on the disk**
- Look whether a file name is taken before you write.
- Rendering by hand: set `HYPERFRAMES_EXTRACT_CACHE_DIR` to a folder of your own (a 49 s film unpacks 6 GB) and delete it afterwards. Close every job by deleting the test files you made, never the user's; ask when unsure.

`PASSED` measures movement, not interest: it is the beginning of the review. When the user points out a mistake: repair it everywhere, find **why** it was possible, and save one general rule, not a note about that film.
