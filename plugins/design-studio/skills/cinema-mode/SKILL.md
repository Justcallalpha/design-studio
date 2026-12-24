---
name: cinema-mode
description: Full animated scenes and films made by code - 630 film styles, 3D places, painted characters, story worlds. Use ONLY when the user says "Cinema Mode", or clearly asks for an animated scene, an animated film, a 3D world or one of these film styles. Never for an ordinary video edit, reel, ad, captions, motion graphics or "make this video better", and never as your own idea - those belong to design-studio.
---

# Cinema Mode

Whole pictures made by code: a place, a thing or a figure in one of 630 styles, moving, telling a story.

## The wall between this and the normal edit

- **It starts only when the user asks for it**: "Cinema Mode", "add an animated scene here", "make an animated film". "Make it better", "more exciting", "3D objects", "motion graphics" do not count: solid objects, panels and big words belong to the normal edit (`design-studio`).
- Not sure whether they mean it? One short question, and until they answer, the normal edit.
- **Only where they asked.** One scene asked for one place in a talking video: that place gets it, every other shot stays exactly what the normal edit made it. Do not restyle, recolour or shorten the rest.
- **It ends with the job.** The next video is a normal edit again, for the same person too, unless they ask again.
- The editor is locked: a plan with a scene needs `"cinema": "the user's own words asking for it"`. Quote them really; never write them yourself to open the lock.
- Never change `design-studio`'s guides, looks or scripts for the sake of a scene.

## Guides

| For | Read |
|---|---|
| Choosing the look, light, movement, slop or craft | `references/look.md`, always first |
| Making the scene, films without footage, plan format | `references/scenes.md` |
| A face, only when they ask for one | `references/people.md` |

Story, craft, sound and the harsh review are shared: `../design-studio/references/` holds `story.md`, `craft.md`, `video.md`, `keep-it-right.md` and `objects.md`; `edit.py` and the sound tools are in `../design-studio/scripts/`. Here: `scripts/styles.py` (the library) and `scripts/scenes.js` (a kit for scenes of your own).

## The way

1. One line: what should the viewer feel, and when does it turn?
2. Search the library, show three or four looks from different families as one sheet, say they are the library's pictures and not yet theirs. Wait for the choice.
3. One still of **their** story in that style, really made with its code. A filter over other pictures is not the style. Wait for a yes.
4. Stills of every beat, one harsh review, all repairs together, then one render.
5. Put the clip into the film: `{"say": "...", "shot": "scene", "media": "clip.mp4"}`.

Reply in English. Say what is weak, do not call it professional. What they reject goes into `look.txt` in the job folder at once and is read before every new still.
