---
name: cinema-mode
description: Full animated scenes and films made by code - 630 film styles, 3D places, painted characters, story worlds. Slow, so it is switched on ONLY by the user naming it ("Cinema Mode", "Cinema Mode on"), or by their yes to a question that named it. Not for "animated scene", "3D", "animated film", an ordinary video edit, reel, ad, captions, motion graphics or "make this video better": those belong to design-studio.
---

# Cinema Mode

Whole pictures made by code: a place, a thing or a figure in one of 630 styles, moving, telling a story.

## The wall between this and the normal edit

- **Off until the user switches it on by its name**: "Cinema Mode", "Cinema Mode on", in any language or spelling. A film made here takes far longer than a normal edit, so nobody gets it by surprise.
- **They ask for an animated scene, an animated film or a 3D world without the name:** say one line and wait: "That needs Cinema Mode, which takes much longer than a normal edit. Shall I switch Cinema Mode on?" Only a clear yes to that counts, or choosing it by name or number from the five kinds of 3D (`../design-studio/references/kinds-of-3d.md`), where its slowness stands. No answer: the normal edit. "Make it better", "more exciting", "3D objects", "motion graphics" are not even worth the question: solid objects, panels and big words belong to the normal edit (`design-studio`).
- **Only where they asked.** One scene asked for one place in a talking video: that place gets it, every other shot stays exactly what the normal edit made it. Do not restyle, recolour or shorten the rest.
- **Rare, and where the video is weak.** They asked for scenes but not where? Look for the worst places first: a bad shot, a rough cut, an ugly or empty stretch. Suggest one or two, with the time and the reason, and leave good footage alone. The scene must fit the line spoken there, else it looks like a patch; does no line fit, repair the cut the normal way. This never opens Cinema Mode by itself.
- **It ends with the job.** The next video is a normal edit again, for the same person too, unless they ask again.
- The editor is locked: a plan with a scene needs `"cinema": "the user's own words"`, and the name must be in them (for a yes: `"Shall I switch Cinema Mode on? - yes please"`). Quote them really; never write them yourself to open the lock.
- Never change `design-studio`'s guides, looks or scripts for the sake of a scene.

## Guides

| For | Read |
|---|---|
| Choosing the look, light, movement, slop or craft | `references/look.md`, always first |
| Making the scene, films without footage, plan format | `references/scenes.md` |
| One spoken line becomes pictures; must it look real; things already made (`night`) | the parts with these names in `references/scenes.md` |
| **3D Person**: a face, only when they ask for one | `references/people.md` |

Story, craft, sound and the harsh review are shared: `../design-studio/references/` holds `story.md`, `craft.md`, `video.md`, `keep-it-right.md` and `objects.md`; `edit.py` and the sound tools are in `../design-studio/scripts/`. Here: `scripts/styles.py` (the library) and `scripts/scenes.js` (a kit for scenes of your own).

## The way

1. One line: what should the viewer feel, and when does it turn?
   For a line somebody says, take it apart first: who, what, when, and what is **not** said. Each gets a thing you can see.
2. Search the library, show three or four looks from different families as one sheet, say they are the library's pictures and not yet theirs. Wait for the choice; "choose yourself" means you choose and say why.
3. One still of **their** story in that style, really made with its code. A filter over other pictures is not the style. Wait for a yes. **Asked only for stills? Then stills are the job**: no film, and look at each at full size, cropped on the hero, before showing it.
4. Stills of every beat (`--beats`), the measured check (`--check`) and the table "Before anybody sees a still" in `scenes.md`; then one harsh review, all repairs together, then one render.
5. Put the clip into the film: `{"say": "...", "shot": "scene", "media": "clip.mp4"}`.

Reply in English. Say what is weak, do not call it professional. **Say the limit before you start**: weather, water, stone, cloth, paper, clay and shadows can come near to real; people, hands, cars and animals close by stay animation, there real footage is better. What they reject goes into `look.txt` in the job folder at once and is read before every new still. **A fault found once must not come back**: when it could happen in any film, it also goes into the table in `scenes.md` as a general rule, and into the scene's own check when it can be measured.
