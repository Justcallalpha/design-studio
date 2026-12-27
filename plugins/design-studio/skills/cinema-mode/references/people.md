# 3D Person: a person, close, the face kit

**Only when they ask for a face, or the story dies without one.** A back, an outline, an object or a library style (`look.md`) is quicker and mostly stronger. Honest level: 5.5 out of 10 beside a film that gets 9. The lowered, half-dark face holds for a second or two; raised and fully lit it looks like a hobby project. Use it short and dark, say so when you offer it, and never build another person from nothing.

```
python scripts/styles.py person scenes/her          a folder of your own, ready to change
python scripts/styles.py make scenes/her still.png --size 540x960 --still 78       seconds
python scripts/styles.py make scenes/her her.mp4 --size 1080x1920 --frames 0-159    the slow part, once, in the background
```

Needs `python -m pip install ziglang` once (ask first, about 100 MB). The clip is silent and has no words: put it into a film as a `scene` shot with `"media"`.

## Change these four in main.cpp, nothing else at first

| Where | What |
|---|---|
| `cast()` | who it is: skin, flush, lips, hair, iris, clothes; `wide`, `jawWide`, `nose`, `full` (lips), `stubble`, `browThick`, `browLift`, `lashes`, `age` (lines) and `longHair`. **Change eight or more together, a little each.** Never the same person in two films, never a real person's likeness |
| `act()` | what happens inside them, in seconds |
| `run()` | `pA`, `kA`: the cold light and its place; `pB`, `kB`: the warm one; the camera and how far it creeps in |
| `room()` | where they are: two or three soft, dark shapes and one source of light |

Example, a young woman: `nose .74, jawWide .90, full 1.35, stubble 0, browThick .72, lashes 1.5, age .45, longHair 1`. Known weak: long hair hangs straight like a curtain and the bones stay rather manly, so keep hair dark and partly out of the picture; full front view; laughing; speaking (there is no lip movement).

## Acting: thought first, then the face

1. The eyes move in **jumps**, never smoothly, and rest between them. Reading: four short jumps along the line, one back.
2. Something is understood in this order: the eyes stop (nothing else moves for half a second), the inner brows rise, the lips part, a slow blink, then the head moves.
3. **The eyes change their target only while the lids are shut** or in a single jump. Half-closed lids with a moving eye look ill.
4. Look at a thing with the head **and** the eyes: the head turns two thirds of the way. Eyes in the corner of the lids mean suspicion.
5. The light of the room changes with the thought: the window grows brighter as they look up.
6. Breathing never stops. One swallow says more than an open mouth.

## What made it look cheap before, and the cure

**Light first**: a single strong side light, the other half of the face truly dark, the camera close, so clothes and hairline are only an edge. An evenly lit face shows every weakness.

| Seen | Cure |
|---|---|
| The dark side is pale, blotchy or striped | light leaks into the shadow: no wrap, no noise and no shine where the light cannot reach. **Draw one frame with each light switched off in turn**; that names the guilty one in seconds |
| Small dark dots on lips or lids | a tiny shadow of the form on itself; keep it off where the light really reaches |
| Neck like a pale pipe | it lies in the shadow of the jaw, half as bright as the cheek, no bright edge |
| Orange, patchy skin | shadows go towards red-violet and lose a quarter of their colour; strong red only where light meets shadow |
| Hair like a cap or sausages | flat grooved locks that lie over each other, short fine hairs over the edge of the skin, gaps closed, one broken lock |
| Clothes like a machine part | uneven widths, a sag, a lean; the knit shows only in the light |
| Noise instead of paint | one direction of strokes along the form, small near the eyes, large and calm behind |
| Plastic | light in three or four flat steps with a soft border, no smooth ramps |

One harsh look at four stills (start, turn, blink, end), all points repaired together, then one render.
