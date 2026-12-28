# One movement from the first frame to the last

Taken apart from a film the user approved ("this is what a good edit looks like"): 13.8 s, six scenes, frame by frame and in its source. **The construction is the rule, not the look**: its dark red, its stars and its pictures belong to that film. The next one gets its own colour, place, things and signature.

Tool: `scripts/glow.js` draws all of this on a canvas (letters, line of light, rings, labels, soft joins, motion blur, bloom, grain). A film built by hand starts with it. In `edit.py` choose the shots that come nearest and follow the same rules.

## Why it flows

1. **One place, one figure, and the words change around them.** Four of six scenes stay in the same room. The eye keeps its hold, so everything else may move. One scene is the opposite (white paper after dark red): that contrast refreshes the eye. Once, at the **turn of the story**, and something of the old scene lies on it. **Never for a list in the middle of a thought:** a film in a green room jumped into a yellow one for four terms, with a lone button on it, and the user said "the flow breaks". Other ground, no host, one small thing: three changes at once is another film.
2. **Every scene hands something to the next.** A ring opens out of the number, the next line runs along that ring and settles; a card sinks, and a light rises where it was; the corner marks of one title grow into those of the next. **Before building, write for each join which thing goes across.**
3. **Blur is the glue.** The old scene goes out of focus in its last .2 s, the new one is sharp after .35 s, and it already moves when it appears. No fade to black, no wipe. **When a figure stands in both scenes, it must not blur with the rest:** give the scene `{keep: 1}`. The figure runs on one path through the whole film and stays sharp, only words and light dissolve round it. This needs a scene that fills the whole picture.
4. **Overlap.** The next word starts before the last has settled. At every moment something is just ending, something is at its fastest, something waits.
5. **A new scene every 1.6-2.9 s**, not in even steps: long, short, long. Inside a scene a new word or thing every .2-.6 s, then half a second of rest to read.
6. **Rest is alive.** While you read, a ring breathes, a star turns slowly, a sound wave beats, the camera creeps. Small and slow, never the words themselves.

## Letters that hold the eye

- **When one word is the picture, the others help** (not every scene has one). It is 14-23 % of the width high (100-166 on 720), the helpers a third of that. Three sizes on one screen, not more.
- **One family, four weights**, tight letters (space -4 to -5 % of the size). The helper sits in a small filled label in the film's colour, or thin above it, near enough to touch. The block reads as one shape.
- **Letters come one after the other, .035-.07 s apart**, from small, turned and out of focus. Then a swell runs through the word: each letter grows to 1.27-1.36 for a moment and settles. That wave is what pulls the eye.
- **Not the same way twice in a row.** Swell for the word of the scene, drop, swing, a run along a curve, one word replacing another on the same spot for quick speech ("I'll - show - you - exactly").
- **If this film glows at all** (many should not): in its own colour, wide and faint, **deeper in colour the further out**, whatever the colour is (a warm example: white, cream, yellow, orange, brown, black, measured in `PARTS.dot.RAMP`; a blue one goes white, pale blue, blue, navy, black; one pale colour fading out looks like fog), stronger where the accent shines from inside the word. **The accent light belongs to one idea** (in that film: the change) and comes only where that idea is spoken: at the turn and at the end. The end then answers the turn.
- **Words on pictures**: draw them last, with a soft dark patch of the room's colour behind them. Pages that fly past the lens cover every word drawn before them.
- The word lands on the voice, never after it. Its size follows its meaning, not its length.

## Around the words

- Two or three small families that return changed: soft loose rings, little stars, corner marks, squares that hop along. They point at the word or lead to the next. A shape that does neither goes.
- What the line names is seen: the comments arrive as faces with their text, the sound as a wave, the poor opening as a poster. Every picture belongs to its word (`objects.md`, Extra pictures).
- One light for the room and all that is in it, a bloom over what is bright, fine grain, real motion blur. It makes drawn things sit together.
- The first half second is the loudest change of the film: another colour, another material, falling apart into the room. No logo, no greeting, no slow build.

## Then look

One sheet of the whole film at 7-8 pictures a second. Follow **one** point with your eye through it: does it always lead on? Where does it jump? Two neighbouring scenes of the same shape? A picture in which nothing is being said, shown or prepared? Then the same sheet with the words covered: does it still have a place, a rhythm, a turn?

## Not from this film

Its sounds were too faint (`video.md`, "Loud enough"), its figure wobbled (`character.md`). Both rules were made from it.
