# Words, camera, cuts and sound together

What 40 finished films do, each compared frame by frame (about 30,000 frames; camera and sound measured by computer). **(M)** = measured. The rest was seen. Technique only: never copy anyone's words, mark or pictures.

The main thing: **voice, word, camera and sound are one event.** The word appears as it is spoken, the camera is already moving toward it, one small sound lands with it. When one of the four comes alone, it feels cheap.

## Where a word lives

A word belongs to the place, not to the screen. Choose by meaning, and change the place in every shot.

| Place | When | Shot in `edit.py` |
|---|---|---|
| Huge, behind the head | The one word of the sentence | `behind` |
| Along a curve over the head and shoulders | A thought, something said to someone | `arc` |
| All round the person: over the head behind them, back across the chest in front | A whole line with one strong word at the end | `orbit` |
| One word over the head, another across the chest | Two halves: "you think ... but" | `pair` |
| Small on the chest, changing in place | Quiet, honest, fast speech | `caption` |
| On the floor in perspective, on a wall, a board, a paper in the scene | A fact, a place | `floor`, `news` |
| Down one side, each word its own chip, stepping | A list, several short words | `chips`, `stack` |
| Along the edge of a black figure | A feeling, a secret | `silhouette` |
| In the thing it names: a phone, a calendar, a search field | An action, a time, a message | `card`, or built by hand |
| Alone on an empty screen | The point of the whole film, once | `card`, `ticker` |

The head may cover up to a third of a word behind it. Hair, hands and shoulders in front of letters are what make it look filmed. Curved text is never closer to the face than a hand's width and always reads left to right.

## The first fifteen seconds come first

They decide whether anyone sees the rest, so **the biggest things go there**, not after them. Plan them before everything else:

- The first full change of world (a solid object alone on the screen, a solid word) within the **first 3 seconds**, on the first strong word.
- Then another about every 4-5 seconds until second 15, always **between** shots of the person. The jump between face and other world is the surprise; objects without the face in between tire just as fast as a face alone.
- No two of these openings alike: a solid object, eye to eye, a solid word, a panel.
- `edit.py check` says `LOOK` when the opening is late or goes flat. Repair that first.

## Eye to eye

Shot `eyes`: the room goes dark, everything falls away, the camera jumps to the face and creeps nearer, one short line, a low sound. It feels like being spoken to alone.

- For a sentence said **straight to the viewer**: a question ("do you even know?"), a hard truth, the last line. Not for facts or lists.
- **Once or twice in a film.** The third time it is only a zoom.
- The person must look into the camera there. Look at the still: eyes open, not turned away. Otherwise choose another line.
- Nothing beside the face. A loud, full shot before it makes it stronger.

## Type

- **Two voices in one phrase**: the hit word heavy and very large, the words around it small and light or in italic or script. Large to small is 4:1 or more. 2:1 looks like a mistake.
- Small words sit **in the gaps of the big one**: top left before it, bottom right after it. Together they form one shape, tight, almost touching.
- Tight letters, tight lines (line height .85 to .95 for big caps).
- **Colour on one word only**, the one with the meaning. White or black for the rest.
- One family of forms for the film: condensed caps with script, or grotesque with italic serif, or pixel with a marker. A new pair in every shot looks like a template pack.
- Dark film: soft light from the letters. Pale film: black letters, hardly any shadow. Never outline plus shadow plus glow.

## What is written

- Only what is being said, 1 to 4 words at a time. Nobody reads a sentence and listens to it.
- The big word is a noun, a verb or a number. Never "the", "very" or "really".
- Not A but B: A is crossed out in front of the viewer, B takes its place.
- Three things: three objects or cards arriving one by one, not three lines of text.
- Numbers run up to the value and stop on the word.
- The ending asks for one action and shows it: the word being typed into the comment field.

## How a word arrives and leaves

- From left to right, letter by letter or as one sweep, blurred to sharp, in .15 to .35 s, together with the voice. Hit words may come from below or grow from 1.3; small words just appear.
- One kind for hit words, one for small words. A third only for one special moment (scrambled letters, blocks, a light running over).
- While it stays, it moves with the camera at its own depth: words behind slower than the person, words in front faster.
- **It leaves with the scene.** The whole layer blurs and travels as the next one comes. Words that fade out politely one by one stop the film.

## Camera

(M, over all films): the picture stands really still only about a tenth of the time. A third of the time it falls back, a quarter it pushes in, a third it drifts sideways, and it travels up or down in more than a third of the seconds. So:

- **Open close, fall back.** Start on the face or the object and pull out in the first .3 to .5 s, with a little blur, then drift. The first shot of `edit.py` does this.
- **Every hold drifts** (about 4 to 6% a second in most films, 1% in calm ones), and never the same way twice in a row.
- **Pull back to reveal, push in to insist.** A list, a place, a result: back. A secret, a number, a face: in.
- **Up and down for things in order**: steps, a list, a journey, a fall. The scenes lie under each other on one tall board and the camera goes down it (`"cam": "down"`, or `J.travel` for built scenes). Sideways for time and comparison.
- **Dive through things**: into a screen, a letter, a pupil, and the next scene is inside. Once or twice in a film (`dive`).
- A turn of 2 to 6 degrees in fast moves, always coming to rest level.
- Three sizes of the person, changed at the sense breaks: whole, half, close. The same size twice in a row is a jump.

## Cuts

- The cut falls on the first word of the new thought (M, 327 cuts: the middle value is exactly on a word's start, half within .09 s). In the small pause before it is just as good. Never on the last syllable.
- Something always carries over it: the direction of the movement, an object, a colour, a line running on, or the person staying while the world changes round them.
- A flash of white (1 to 4 frames, falling back in .2 s) means "new chapter". Two in a film at most.
- World changes alternate: dark, pale, coloured. Neighbours of one brightness melt together.
- Fast, fast, fast, **hold**. After three quick shots one of two seconds or longer, with less in it. That is where the point goes.

## Where sounds go

(M, in the 19 films where the effects could be told from voice and music): about one a second. **Only a quarter belong to a cut. Another quarter land with a clear change inside a scene, and half go with small things**: a word arriving, a card touching, a line being drawn, a hand moving. And only one cut in three has a sound of its own that stands out. So a whoosh on each cut and nothing between is exactly the wrong way round.

- **On words**: the hit word gets the weight (low, short). Other words get a tick or a soft tap, not all of them.
- **On things**: the sound of the material. Paper rustles, glass rings, a key clicks.
- **On moves**: soft air, starting up to .15 s before and loudest in the middle of the move, gone when it stops.
- Around a cut most sounds begin between .09 s before and .05 s after. Late is worse than early.
- **A rise before the turn, then nothing** for a quarter of a second, then the hit. Silence is what makes it big.
- More sounds in the fast parts, almost none under the honest line.
- No sound twice in a film; `sound.py mix --world` takes care of it and of the levels.

## Last look

Watch it once without sound: is the story still clear? Listen once without picture: does it have a shape, or is it evenly busy? Then step through the three fastest seconds: at every point one thing leads the eye, and nothing arrives out of nowhere.

## Objects that arrive on their word

Someone says "clock" and a real, lit, solid clock comes through the words before it. In a lively film this happens all the time: full screen for what the story turns on, beside the person for everything else, from the first second on. Each object does its own small thing: hands turn, days are ringed, a watch closes layer by layer. All of it, how to choose and how to make a new one: `references/objects.md`.
