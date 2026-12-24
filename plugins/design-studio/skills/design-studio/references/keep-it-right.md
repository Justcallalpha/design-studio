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
- **"Continue" or "ok" is not a choice** between options. Say which one you take it for.
- **Ready-made is not a reason.** Never take a scene, look or object because it already exists.
- When the direction was wrong, start again from what they want. Do not patch the old thing.
- **Say what you see.** Before you tell them something is removed, done or from the library, look at the picture or the file. An imitation of a style is called an imitation.
- **Have an opinion.** If their idea or complaint looks wrong to you, say so with the reason, once; then do what they decide.
- One job at a time. The next one starts when they say so.

## Do not touch the scripts for one film

Everything is in the plan's options; if one is missing, say so. If a script really has a mistake: keep a copy, change the smallest thing, then **`python scripts/proof.py any-talking-clip.mp4`**, which plays every kind of scene into every other. Only "all clean" counts. New parts are tested together, not only alone. A mistake a script could have seen becomes a check in the script.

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
- No word crosses a face. The head may cover up to a third of a big word behind it, at its feet; no room above the head means another shot.
- Busy, bright place: darken the room behind the person and keep it recognisable. Light clothes: a soft shade under the words.
- Languages the listener is weak in: put the script's spelling on the heard times. Never show a word that was not said.

**Objects**
- Only words that mean the thing itself call one ("key point" is no key). Nothing on it that was not said: no $ for rupees.
- One thing for one idea; `check` counts. Its action repeats and is large enough for a phone. Always a soft glow behind it on black.
- Small panels and their words stand together near the middle.

**Person and picture**
- After a cutout look at the hands at several moments, and at mirrors. For a cutout from elsewhere: `python cutout.py clip.mp4 cut.webm --test`, or skin turns pink.
- iPhone clips are HDR: `clips.py` converts them. Look at the skin in the first picture before planning. Joined clips are matched by the face, not the room.
- Clips made by code: test the first, middle and **last** frame before the long render, and limit every size that comes out of a division.

**Sound**
- Every object has its own real sound, another one when it returns. Typing takes keyboard sounds.
- People drop their voice at the end of a line: mark strong lines in the plan.

**Order on the disk**
- Look whether a file name is taken before you write.
- Rendering by hand: set `HYPERFRAMES_EXTRACT_CACHE_DIR` to a folder of your own (a 49 s film unpacks 6 GB) and delete it afterwards. Close every job by deleting the test files you made, never the user's; ask when unsure.

`PASSED` measures movement, not interest: it is the beginning of the review. When the user points out a mistake: repair it everywhere, find **why** it was possible, and save one general rule, not a note about that film.
