# How the smooth ones move

69 admired films were measured. Their scene changes were looked at frame by frame, the arrivals of words in part; the best were rebuilt beside the original. These are the reasons, not their looks. **Nothing here is a must:** take the one that says what the line says, or none.

## First: something real, always moving

- **A plain word alone on a flat or empty ground is not a scene.** It was built once, move for move like the admired film, and rejected at first sight: without the person, the cards and the light of the original, only a sliding word was left. Copy a movement together with what gave it a reason. Every scene holds real material: the user's screens, posters, products, footage, a room with depth. A design whose idea is type itself (`designs.md`) is the exception, and there the type builds something.
- **Without footage, default to one unbroken flight** instead of separate scenes: a camera that never stops, one guide (a point of light) on screen from the first frame to the last, and places that open out of each other: words we fly past, a spiral of pictures, one is taken out and turns, it finds its place in a wall of many, a word is seen from inside its own letter, and through that letter we leave. `assets/flight.html` is that film with the content left open.
- Constant does not mean equally fast: rush, slow down enough to read, rush again. The slowest second still drifts. Pictures that rush by must be recognisable: about three a second, not six.

## What makes it feel smooth

- **One thing never leaves.** A dot, a line, a card, a letter stays on screen and everything else changes round it. The eye has something to hold, so the change is felt as movement, not as a cut.
- **The change itself happens in the two or three fastest frames**, when nobody can read anything: the card is empty while it turns, the ground flips on the most smeared frame.
- **Move 3-8 frames, then rest.** Large steps first, small ones last (30 frames a second). The rest matters as much as the move. New things about once a second; a sentence may bring its words 3-4 frames apart.
- **Leaving speeds up, arriving slows down.** The other way round looks like a slide show.
- **Something approaching grows by the same factor each frame** (about 1.6), not by the same number of pixels. That is what "flying into it" is.
- **Rest is not still**: a turn, a drift, a float of a fraction of a percent per frame. Not on small text somebody has to read.
- **Blur follows speed.** Fast sideways things smear sideways. Very fast growing shapes keep a crisp edge: a long blur there shows steps.
- **Bare cuts are fine** when a beat, a new sentence or the same person nearer or further carries them. One admired film has nothing else. About a third of all changes were bare.

## Which one for what

| The moment | What moves | Not for | Tool |
|---|---|---|---|
| An idea opens, a new chapter, after a click | A dot or a pressed button grows, faster and faster, until it is the next world | every change; a thing nobody was looking at; in the middle of a sentence | `M.seed` |
| One line answers the other | A dot runs round the old line, the new words come up behind it one by one | a second moving thing beside it | `M.lead` |
| From examples to an action | Pictures rise from behind a line, sink, and the line becomes a field, a button or a cursor | long texts | `M.shelf` |
| Terms or steps that belong together | One line drawing becomes the next, its trace fades, a dot runs on through all of them | photos; more than about four in a row | `M.wire` |
| The same product, other state or size | The card turns over a corner; in the middle it is empty | things people must compare side by side | `M.turn` |
| One word, then its answer or its opposite | The next word is so near that we look through its letter, then it falls into place | long sentences; calm subjects | `M.through` |
| Title, end, a quiet clean brand | One line parts and the word stands up in the gap | fast speech | `M.open` |
| Song or speech, earlier words still count | The words build a house, the camera turns round its corner, 4-6 frames a turn | more than about six turns running | `K.tower` |
| Related steps in one place | One object stays, words round it change; or it grows into the next layout | when the subject really changes | `J.swap`, `J.morph` |
| Better version of the same picture | A thin bright line crosses at even speed, both sides exactly aligned | a camera that moved | clip-path along the line |
| Variants: flavours, colours | Old one drifts off, two frames of empty new colour, the new one comes in and goes a little too far | more than a few in a row | `J.swap`, colour behind |
| Unrelated scenes | Old one goes soft in 3-6 frames, change at the softest, new one sharp after 4-8 | every change | `J.travel`, glow `melt` |
| Teaching, screen recording | One card or caption stands still while pictures change behind it | when it covers the subject | fixed layer |
| A punch, a turn in the mood | One flash or one inverted frame | more than once or twice; people get ill from flicker | a white layer, 3 up, 3 down |

**Size of the words**: small when a picture, a thing or a movement leads, when it is quiet or explains; large for one punch, a title or a song. In most of these films it changes from scene to scene.

## Build it

**The flight:** copy `assets/flight.html`, `scripts/glow.js`, `motion-design/scripts/gl3d.js`, `motion-design/scripts/render.mjs` and a font into one folder, fill the block at the top (pictures, words, colours), then `node render.mjs video flight.html out.mp4 --fps 60 --scale 1.5 --gpu`. The path of the camera is `cam`, the path of the light `DOT`: change them for each film, or two films look like one. Measure afterwards: the picture changes in every single frame, and no frame changes far more than its neighbours (a flash). Captions stand clear of the cards.

`scripts/moves.js` stands on `scripts/glow.js` (drawn on a canvas, every frame alone, real motion blur). Its head shows every call. `{steps: 12, bloom: 0, grain: 0}` gives clean, matt films; the glow is a choice, not part of the movement. Colours, font, words, pictures, card contents and stroke drawings are given from outside: **never deliver the sample values.**

- One or two of these in a film, not all. The one that says the idea is the signature; the others stay quiet.
- After building: twelve frames in a row on one sheet, beside the admired film if there is one. Look for a thing that crosses the words, an odd shape in a single frame, steps in the blur, a word that touches the edge.
- Then look at it at normal speed. A sheet cannot show whether it feels right.
