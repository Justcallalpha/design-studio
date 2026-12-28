# Video by hand

For product films, one-off scenes and copying a style, when `scripts/edit.py` is not enough. From `references/video.md` read three parts, not the whole file: "No felt cuts", "Sound", "Rejected".

## Someone showing a product (shop, clothes, food)

`edit.py` follows a face, so when the product fills the frame build it by hand:
- **Look for the brand's own pictures first** (their shop, their folder). Studio photos of the same product, in the same pose, give match cuts the phone footage cannot: one model changing colour on the spoken word. Only products that are in the video.
- **One signature idea from the product, used three or four times at most**: a zip that opens a tracksuit film, reveals the offer, changes the colour and closes the end. All other scenes are built another way, and at least a third of the film is the real footage left alone.
- For such a film draw everything above the footage on one canvas as a function `draw(t)`, driven by a setter on one linear tween, and keep the footage as one video underneath. Every frame is then exact, and stills at any second are cheap.
- Look at stills for: the first frame (it is the thumbnail: face visible, mouth and eyes open), closed eyes, a head cut by an edge, words over a face, a hanger or a label, and two equal facts shown at unequal size (30% and 50%).
- **Show directions before building.** Three or four finished stills with different ideas, then the film.
- **Captions in another language than the voice** (Urdu voice, English text): translate the meaning in short phrases, 2-5 words, and start each when that phrase is spoken. Never word for word. Ask which language only if they have not said.
- **Colours and type from the product and brand**: sample the cloth for the wipes, use their logo and font.
- **Big words behind the product**: the cutout tool also cuts a garment held up close, but fades its lower part. Keep the real picture underneath, darken only the top where the words are, and put the cutout above the words. Cut out only those stretches.
- A one-take video gets its rhythm from punch-ins on what is being said (collar, pocket, label), and a wipe each time the product changes.
- The product is the hero: no caption over its logo, collar or label, and no darkening over it. Offers, sizes and prices exactly as spoken, once big and again on the end card with the address.

## Words and music: type carries the film

A song, a voice or a script, no person. From 16 such films (3-69 s), taken apart.

**1. The times come first.** A voice: `words.py`. A song: `music.py` for beats and the strongest moment; `words.py` often fails on singing, so ask for the lyrics or set the words by the beats, and check them against the song. Lyrics on screen need the user's right to use the song: say so once.

**2. One idea for the whole film, taken from the words.** Not a new effect for every word. Ideas that held:

| Idea | Good for | Tool |
|---|---|---|
| The words build a house, the camera turns round the corner | rap, anger, a list that grows | `K.tower` |
| All words grow into one block, the camera lives on the newest | an explanation, a fast voice | `K.board` |
| One slot in a sentence, words roll through it | "to *play / build / fail* is ..." | `K.wheel` |
| A sentence circles one thing | a thought that will not stop | `K.ring` |
| Picture for a word: a tin can for "can", a target for "aimed" | wordplay, humour, a love song | an object (`objects.md`) or a simple drawing |
| Every line lives in an interface that fits it: map for "where", message for "we both" | a personal song | `panels.py` |
| One glowing dot draws every idea; the same line becomes the next drawing | explaining, calm, abstract | SVG paths with the same number of points |
| Two flat colours change places, one typeface, nothing else | a short, quiet thought | two layers and `tl.set`, never faster than three changes a second |

`scripts/kinetic.js`: copy it into the project, call it after the fonts are ready (`document.fonts.ready`); the top of the file shows every call. All of it stands on the paused timeline.

Ready to copy, each with working code: `python scripts/parts.py show sheet.jpg`, then `code NAME`. Look there before you draw a word, a light or a join yourself.

**3. Build it like music.** Small and alone at the start; it grows; just before the end nearly nothing; then the largest word (`K.slam`) on the strongest beat, and a hold. A film that is full from the first second has nowhere to go.

**4. What makes it look made by hand**
- **Size is the voice.** The strong word 4 to 8 times the weak one. All words equally large is a subtitle.
- The camera moves in .15-.4 s, then **waits** until the next word. In these films about a third of all frames are still: rest is part of the rhythm.
- The new word enters where the eye already is: under or beside the last one. Old words stay as the shape of the film, smaller and further away.
- One colour world. Many typefaces work only when everything has one colour; many colours only with one typeface.
- A word does what it means, once or twice: "shot" flies, "around" turns, "darkness" goes dark. When every word does it, it is a children's programme.
- Through a letter: the camera goes into the O and the next scene is inside. Lay an empty box over the hole and give it to `J.dive`. Once.
- A film that ends on its first frame can run in a loop: for short ones, plan it.

**5. The beat, honestly.** Measured: of 34 admired text and product films one has its changes clearly on the beat; the rest are hardly nearer to it than chance. So do not chase every beat. Set the three to six largest moments exactly, let the words follow the voice, leave the rest free. **A film to a song may be stricter:** that one, the best lyric film, has 74 % of its changes on the half beat (48 % by luck), and they reach their peak a few hundredths of a second before it. `music.py` gives the beats, `study.py` checks a finished film.

**Loudness tells the story more than the beat does.** Seen in the three films measured for it, each in its own way:
- **Quiet before the turn.** The sound sinks for about a second until it is nearly gone, then the loudest moment of the film lands on the word that changes the meaning ("price" becomes "value").
- **No words, no crowd.** Where nobody sings, no text: for four seconds the camera goes down through an empty world that builds itself, the sound 7-10 dB lower. Voice, loudness and the first word come back in the same moment.
- **The name comes when it gets calm.** At the product's name the music falls by about 10 dB and stays down. The logo stands in the quiet, not in the bang.

Plan it before drawing: write under each sentence loud, quiet or silent.

**6. Look at stills** at each word +.25 s: is the newest word whole and the largest thing? Show three of these stills with different ideas before building the whole film. Then the usual end of every film: sound, `flow.py` (rest is allowed here, see `video.md`), harsh review.

## By hand: a special edit

1. **Look and listen.** Contact sheet of the whole clip (`ffmpeg -i in.mp4 -vf "fps=24/DURATION,scale=300:-2,tile=6x4" -frames:v 1 sheet.jpg`, DURATION in seconds), then `python scripts/words.py in.mp4`. Read both. For Urdu or mixed Urdu/English the small model gives the meaning; do not download a bigger one without asking (1.5 GB). Cut out the unclear seconds (numbers, names, sizes, prices) and run each again with `--lang ur`, `hi` and `en`: what all three agree on is right. Check facts against their website or ask. Leave an unsure name off the screen.
2. **Fix the story first** (`story.md`). Remove silences, repeats and "umm". Put the strongest line first. Mark one or two words in each sentence that carry it; only those get big type.
3. **Offer directions as stills.** Three or four finished frames in different looks, not descriptions. The user picks one. For a short job, two.
4. **Take the colours from the footage.** One world colour from the clothes or set, a dark, a light, one accent. Three typefaces at most, each with one role: a heavy condensed for the hit word, a clean sans for linking words, a script or italic for one emotional word.
5. **Cut the person out.** Trim to the shots that need it first, because this is the slow step (up to a second a frame on a laptop), and make phone video regular: `ffmpeg -ss START -i in.mp4 -t SECONDS -vf "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 14 -g 30 -pix_fmt yuv420p -c:a aac shot.mp4`. Use this `shot.mp4` for the background, the sound and the cutout, all starting at 0, never the original phone file, or they drift apart. Then `python scripts/cutout.py shot.mp4 cut.webm --check check.jpg`, and look at hair, hands, shoulders and skin colour in the check picture. A chair or bag that comes along is removed with a CSS `clip-path` on the video; check the ears after. Now type can sit behind them. If the edge shows a halo, raise `--tight`.
6. **Shot list** by word timing: each line gets a different idea from the list below. No two shots in a row built the same way.
7. **Build** (`scripts/edit_example.py` is a finished, working example of six of these shots: read it for the construction, then write your own), snapshot the landing frame of every shot, look at each one, fix, and only then render.
8. **Sound**: render the picture silent, write the cue list, run `scripts/sound.py mix`. See "Sound" in `video.md`. **Never put an `<audio>` element in the page**: download managers such as IDM pop up for every sound file the browser loads. Then watch the render as a contact sheet and check the last frame.

## Shots worth building

Taken from edits that work, measured frame by frame. They are ideas: colour, font and size become those of the film you make.

| Shot | How |
| --- | --- |
| Hit word behind the head | World, then huge condensed word 60-86% of the width, then the cutout in front. The word still reads (`craft.md`). Put `data-layout-allow-occlusion` on the cutout so `check` accepts it |
| Room of letters | The word stretched along the left wall, right wall and ceiling in perspective, person in the middle, slow push in |
| Silhouette | Cutout at `brightness(0)` on one flat colour that suits the film, one line of type. One per film |
| Card fan | 5-14 cards spring out in an arc from behind the shoulders, each carrying something real |
| Words on a curve | Linking words follow an arc round the person, one per spoken word |
| Subtitle to scene | The spoken word becomes the next set: it grows until its letter is the new background |
| Object metaphor | One real object makes the line visible: a photocopier for "copies", a dial for "secret" |
| World flip | Same person, whole colour world changes on one word, on the beat |
| Phone or panel behind | A soft glass card behind the person holds the headline; one small chip breaks its edge |
| Strike-through | The old word is struck out by hand and the new one replaces it |
| Extreme empty | After two busy shots: one word, black, half a second |
| Solid word on the wall | Condensed letters with lit sides on the wall behind the person, about 67 % wide, one lamp over the whole word, one letter a frame. It cracks when the meaning breaks. A small thin helper word sits on its top edge (`parts.py code wall`) |
| Cards round the body | Real pictures or thumbnails in a ring at the waist: back cards, person, front cards. Says "many" and leaves the face free (`parts.py code ring`) |
| Paper face | The face cut into pieces (eye, eye, mouth), a clean cut edge about 5 px wide, soft shadow, on a quiet ground with a huge blurred word behind. Only the user's own photo or one they chose |
| Huge profile, tiny people | A face in profile fills one edge, three or four whole figures stand small on the other side, the words between them. A pale rest after dark shots |
| Words from blocks | The word builds itself out of small squares of its own colour in .3-.6 s, a few stray ones vanish (`parts.py code built`) |

**Three whole films with one person**, as starting points (seen in admired edits, rebuilt as stills; no full film made yet):

| Film | Suits | How it holds together |
| --- | --- | --- |
| **On the set** | business, a story of quitting and starting | The same words at three depths: on the wall, in front, on the chest or the road. World changes hide under a light streak of 3-7 frames, brightest one frame before the next word |
| **A material for each line** | creative work, "everyone does the same" | Every sentence has its own stuff: cards, paper, glass folders, tiny people. One accent colour and one person carry it all. Joins of 2-4 frames (`parts.py code joins`) |
| **Four looks at once** | designers, "same words, other style" | A 2×2 wall, the same seated person, thin line over a heavy word (3:1 to 6:1), one accent each. Something lands in one corner at a time, never in all; it loops instead of growing to one ad |

**Four ads at once** (a 2×2 wall): build each ad as its own scene with its own idea, camera, colour world and type, and the same product or person recognisable in all four. Start them together, but land the hits at different moments so there is always one thing arriving. About two thirds of the way through, let all four hit on one beat and let that hit start the ending: one ad grows to the full frame. Every headline finishes at least 1 s before it. Small round logo on the centre crossing. Keep every ad's text big enough to read at half size. Render each alone first, then the wall. 3D panels: render to frames, then a clip; the ad that takes over at full size. Take a still that turns into a clip from the clip's own first frame, or the colour jumps.

## Movement

- Arrive fast and land softly: 0.2-0.4 s, `expo.out`, with 10-25 px blur clearing by the landing. Leave in about half that, `power3.in`.
- Type lands on the word being spoken or just before it (`craft.md`, When a word lands).
- Once a title has landed it does not wander by itself. The camera, the person or the next thing moves.
- Cut on the fastest frame of a move, and keep the direction across the cut.
- Weight: heavy things start slowly and overshoot little; light things flick. Eyes and head lead, the body follows.
- **Before you animate a thing, say what it is.** That decides how it moves, and one film needs only two or three of these:

| It is | It moves | It never |
|---|---|---|
| A panel, screen, card in a layout | Straight, quick, soft landing | Bounces or bends |
| An object with weight (box, bottle, coin) | Falls, gives as it touches, stands (`J.land`) | Stops dead, or wobbles like jelly |
| Thrown, handed over, flying | Along a curve (`arc` in `J.morph`) | A straight line at one speed |
| Something with loose parts (tag, strap, hair, a row of icons) | The body stops first, the parts swing out after it (`J.follow`) | Everything stopping on one frame |

- A large move gets a small one against it first (3 to 8% of the way, 2 to 5 frames). Small moves do not, or the film turns nervous.
- One thing leads at a time. When a word names it, the others step back (`J.stage`); a second movement may support it, but smaller and a little later.
- The most important move of a scene goes further than feels right, all others stay modest.
- Something solid keeps its size, its light side and its vanishing point through the whole film, also across cuts.
- **Before a cut something is already moving.** A scene that has come to rest and is then cut away is the most common broken flow: start the way out (or the next thing's way in) before the last word ends. `scripts/flow.py` lists these as BARE.
- In a composed video every move sits on the paused GSAP timeline, with no timers, no unseeded random and no `motion-kit.js`.
- To film a real web page, keep its own code and the kit. Before the page loads, replace `performance.now`, `Date`, `requestAnimationFrame` and `setTimeout` with a clock you step 1/30 s at a time, pause every `document.getAnimations()` and advance its `currentTime`, send real mouse events, and take one headless Chrome screenshot per step. `scripts/clock.js` is that clock: add it before the page's own scripts, then call `__step(1000/30)` and `await __settle()` before each screenshot.
- Turning or scaling an SVG group: set `svgOrigin` first, or it lands far from its target.
- A real fall or bounce: x with `none`, y with `power1.in` going down and `power1.out` going up.
- One main light direction in a scene, and a contact shadow under anything that stands on something.

## Match a style the user likes

The user sends one or more clips. Make contact sheets at 10-15 fps around the best moments. Write the numbers: seconds per shot, type size as a share of the frame, colours as hex, blur, easing, how things enter and leave. Build one shot, put it beside the original, list what differs, fix, repeat until the difference is taste and not craft. Take the rhythm and technique; the words, footage, logo and characters must be their own. Reanimate does this by measurement for web animations, but its author has not tested it on Windows: if its setup fails, do it by hand as above.
