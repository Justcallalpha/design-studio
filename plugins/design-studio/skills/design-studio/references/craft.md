# Words, camera, cuts and sound together

**(M)** = measured in 40 finished films. The rest was seen. Technique only: never copy anyone's words, mark or pictures. **Numbers and colours here show what worked in those films; start there, then change them for this one.** Only what a viewer would notice as a fault (late words, unreadable type, trembling, covered faces) is fixed. These films are quick and made for a feed; for a calm film read the table "choose the pace" in `video.md` first.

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

The head covers 15-30 % of a word behind it, never more than a third. **When a word lands:** aim at the spoken word or just before it; good films reach 0.25 s after (M); from 0.3 s it is a fault. Hair, hands and shoulders in front of letters are what make it look filmed. Curved text is never closer to the face than a hand's width and always reads left to right.

**A word that stands in the room is not turned text.** It has its own four corners (2-19 degrees of tilt, another for each word), a slight bend and the light of the room; a solid side (6-10 px at 720) only when the style is solid. It is dimmed or blurred by distance like everything else there. Three depths in one shot (word behind, person, word in front) look expensive and cost little. Code: `scripts/parts.py code standing`, `wall`, `room`, `ribbon`.

## Why letters look stuck on

(53 stills rebuilt beside their originals: ours had the right place and colour and still looked like stickers. These were the reasons, most frequent first.)
- **The font is chosen by its telling letters** (t, f, a, e, g, y, the dot, the comma) at three times the size, never by its general air, and **never pressed into a box**: more than 7 % wider or narrower means another font or its own narrow or wide cut. Fit by size and spacing. Fonts with an optical size hold two designs: for big words the large cut (Inter at 32, Bricolage at 96). Nothing fits a loud square word: draw its letters.
- **Glow, outline, shadow, solid side: each is off until you can say why it is there.** Added by habit they are the first sign of a cheap edit. Write one line per word: side, shadow, glow, rim, yes or no, how many px.
- **A letter is as soft as the things at its distance.** Drawn at double size, shrunk once, then blurred to match: 2-3 px from ground to full for the sharp one, 8-20 px for those behind or in front. One word may go from sharp to soft along its length. One razor-sharp letter in a soft picture gives everything away.
- **Order:** ground, light, dust, grain, glass, letters, the one thing in front. No haze, vignette or grain over the letters by accident; grain only as strong as the footage has it, often none.
- **One light over the whole word**, not a gradient that starts again in every letter. The side nearer the lamp is lighter, the shadow has the colour of the ground and lies away from the lamp.
- **Nothing real is even.** A rim, a streak, a trail, a pen line gets its strength from the lamp and its thickness from the form: thin here, gone there, bright in one place.

Copying or matching something: `scripts/lettering.py font` finds the nearest font, `lettering.py blend` measures edge, glow, weight and grain in both pictures. Look at every word at 2-3 times the size **beside** the other; a small overview hides all of this.

## Glass and shine

Glass is seen by what it does to the things behind it. An even fill with an even white outline is a sticker.
- **Something must be behind it.** On an empty ground glass is dull: give it edges and colours to bend.
- **A solid piece** (button, pill, tile, word): `scripts/glass.js` sends light through a real block: bent background, lit edge toward the lamp, deep underside, letters inside with a side. Example: `parts.py code glass`. Websites: `Kit.glass()`.
- **A thin pane seen from the front**: the picture behind it blurred and 4-7 % larger, a little darker or lighter, the border zone 10-14 px paler, the rim 1-2 px and only visible near the lamp.
- **Plastic, chrome, lacquer** mirror a room: one set of soft windows for all objects in the shot. Without it they are painted balls.

## One world, one hand-over

(Nine admired films, rebuilt still by still.)
- **One basic shape builds everything**: the square is figure, floor, letters and join; or the dot; or the line. That holds a film together better than a shared colour.
- **One thing travels through the whole film** and becomes the next thing: line, dot, caret, frame. Before building, write the table: from, to, frames, how it moves. Arriving things slow down at the end, leaving things speed up, one thing that only changes does both.
- **Hide every exchange** under the fastest frame, a flash, a blur or the moving thing itself.
- Ready movements of this kind, and when not to use them: `moves.md`.
- **One change at a time** when several pictures or panels are on screen.
- One thing is sharp. The rest is softer the further it is from it, in pale and in dark films.

## Soft, so that everything melts together

One choice, not the rule for every film. It suits emotion, beauty, stories, premium and night; print, comic, sport, technical and paper styles are clean or hard on purpose and then have **no glow**. The rule behind it holds always: everything on screen shares one material, and soft letters beside hard boxes look cheap. Ready to use: `scripts/glow.js`; a whole film built this way: `glow.md`.

- **At most one or two words give off light**, the ones the light belongs to: wide and faint, on the ground around them, not as an outline. The others have soft edges and no glow. Never a hard shadow or a thick outline.
- **A line of light** is several strokes on each other: very wide and blurred, middle, thin and bright. It tapers at its ends and runs through the words, in front of some letters and behind others.
- **Nothing starts or stops dead.** A letter arrives blurred, turned and small, and becomes sharp as it settles on a spring; it leaves the same way.
- **Scenes flow**: the old one goes out of focus in its last 4-6 frames, the new one arrives out of focus and moving in the same direction, clear after 6-10 frames.
- Real motion blur (several moments inside each frame), a light bloom over everything bright, fine grain, one light for the whole room.
- Rounded letters and corners, loose ring shapes that breathe, no boxes standing beside each other.
- **Sound the same**: rounded, low, never sharp (`video.md`, "Sound").

Test: stop at any frame of a change. Two pictures side by side with an edge between them: not finished.

## The first fifteen seconds come first

They decide whether anyone sees the rest, so **the biggest things go there**, not after them. Plan them before everything else:

- The first full change of world (a solid object alone on the screen, a solid word) within the **first 3 seconds**, on the first strong word.
- Then another about every 4-5 seconds until second 15, always **between** shots of the person. The jump between face and other world is the surprise; objects without the face in between tire just as fast as a face alone.
- No two of these openings alike: a solid object, eye to eye, a solid word, a panel.

## Eye to eye

Shot `eyes`: the room goes dark, everything falls away, the camera jumps to the face and creeps nearer, one short line, a low sound. It feels like being spoken to alone.

- For a sentence said **straight to the viewer**: a question ("do you even know?"), a hard truth, the last line. Not for facts or lists.
- **Once or twice in a film.** The third time it is only a zoom.
- The person must look into the camera there. Look at the still: eyes open, not turned away. Otherwise choose another line.
- Nothing beside the face. A loud, full shot before it makes it stronger.

## Person and built world


- **The picture is made ready first.** Beside the raw clip the finished one has a quieter, darker room, warm skin, and **the lower third falling softly into black or the film's colour**. The words stand there: no box, no outline needed. Only as much as the words need, never over the face or a product.
- **The person comes along into the next world.** On a list or a fact the picture shrinks in about .2 s into a circle or card with the face in it, the ground turns pale, and the points arrive beside it. Better than cutting the person away. Shots `window` and `card` are near it; the circle is built by hand.
- **One motif from the subject**, returning in many jobs: a flower as a bullet, a frame, a background, a logo. That makes a film its own. Five unrelated icons do the opposite.
- **Dropping one tired effect is not dropping a whole kind.** "Too many cards" means fewer cards, not a flat film without solid things. When you take a whole kind of thing out (3D, sound, movement), say so before you build.
- **A motif is a guest, not the furniture.** One strong idea (a card, a flower, a line) stays where the words name it and may come back once, at most twice, in another job. What holds a film together is colour, type and light; every scene still gets its **own** idea and is built another way. Test on one sheet of all stills: cover the words. If two scenes could be mistaken for each other, or one object stands in more than three, replace them before showing anything.
- **Dark room, pale built scene, dark room.** The change of brightness is the surprise. The person may stand in the pale one as a black and white cutout.
- **Wide and close are two voices.** The wide shot, with much empty room, for the honest or large thought; close for the argument.
- **Two lines that touch**: a small plain line tucked into a large heavy or italic word, overlapping a little. Set far apart they read as captions.
- **Quiet before the turn.** The music sinks for about a second before the word that changes the meaning and comes back full on it. In one of the best, the person also leaves the picture for the one question put to the viewer, and returns for the answer.
- A list builds up and stays: the spoken line full, the earlier ones pale. The eye always knows where it is.
- **What they do badly:** three or four effects on one word; tiny labels nobody can read on a phone; a busy frame round the video. Leave it out.

## Type

- **Two voices in one phrase**: the hit word heavy and very large, the words around it small and light or in italic or script. Large to small is 4:1 or more. 2:1 looks like a mistake.
- Small words sit **in the gaps of the big one**: top left before it, bottom right after it. Together they form one shape, tight, almost touching.
- Tight letters, tight lines (line height .85 to .95 for big caps).
- **Colour on one word** is the safe start: the one with the meaning, the rest in one quiet colour that reads well on the ground. More colours are fine when colour itself is the idea.
- One family of forms for the film: condensed caps with script, or grotesque with italic serif, or pixel with a marker. A new pair in every shot looks like a template pack.
- Dark film: light letters. Pale film: dark letters, hardly any shadow. Never outline plus shadow plus glow.

## What is written

- 1 to 4 words at a time, only what is being said. Nobody reads a sentence and listens to it.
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
- A flash of white (1 to 4 frames, falling back in .2 s) means "new chapter". Two in a film at most. Only in fast talking films may a few single words get their own 1-4 frames (light leak, printed dots, negative, white cut-out: `parts.py code joins`), brightest one frame before the word, each kind once.
- World changes alternate: dark, pale, coloured. Neighbours of one brightness melt together.
- Fast, fast, fast, **hold**. After three quick shots one of two seconds or longer, with less in it. That is where the point goes.

## Where sounds go

(M, in the 19 films where the effects could be told from voice and music): about one a second. **Only a quarter belong to a cut. Another quarter land with a clear change inside a scene, and half go with small things**: a word arriving, a card touching, a line being drawn, a hand moving. And only one cut in three has a sound of its own that stands out. A whoosh on each cut and nothing between is the wrong way round.

- **On words**: the hit word gets the weight (low, short). Other words get a tick or a soft tap, not all of them.
- **On things**: the sound of the material. Paper rustles, glass rings, a key clicks.
- **On moves**: soft air, starting up to .15 s before and loudest in the middle of the move, gone when it stops.
- Around a cut most sounds begin between .09 s before and .05 s after. Late is worse than early.
- **A rise before the turn, then nothing** for a quarter of a second, then the hit. Silence is what makes it big.
- More sounds in the fast parts, almost none under the honest line.

## Last look

Watch it once without sound: is the story still clear? Listen once without picture: does it have a shape, or is it evenly busy? Then step through the three fastest seconds: at every point one thing leads the eye, and nothing arrives out of nowhere.

Things that arrive on their word (a solid clock on "clock"): `objects.md`.
