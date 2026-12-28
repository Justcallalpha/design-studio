# The design book

34 whole designs for films without a talking person, taken from films a user collected and loved, looked at frame by frame. **Options come from here first, not out of your head.** A user sent about 50 reels as examples, was then shown three designs made up on the spot, and refused them: "Why did I give you the references?" An idea of your own may stand beside the book's, named as your own, never instead of it.

**They are ideas, not rules.** A row says what made one film good. Its colours, fonts, words and things are examples: red in one reference is that film's red, no more. Change any of them for the person, the brand and the subject, and say what you changed.

## Use it

1. `python scripts/designs.py list voice` (or words, product, shop, talk). Pick three to five that fit **what is said and how**, and that differ in ground, letters and movement. A design they praised before (`~/.design-studio/me.md`, Likes) comes first. Not the one of the last film.
2. `python scripts/designs.py show sheet.jpg "small words|BIG|after" ... --only rings,line,pages --pics a.jpg,b.jpg` with **their real lines** and pictures. Look at the sheet, send it, say your pick and why in two sentences.
3. They choose. Then read the row below, open the tools it names, and make **one moving test of 3 to 5 seconds with one join** before the whole film. A still does not show whether a design flows.
4. **Make it theirs before you build:** their colours, a font that suits their words, their things and pictures. Show one still again in that dress. From then on keep to it until the end: one ground, one family of letters, one main move. If they want to mix two designs, take one as the base and say which part comes from the other.

The stills are a promise about the look, not finished film scenes: build richer than the still, with depth, real pictures and their subject.

**A user sends or praises a film:** `scripts/xray.py` and its spec (`video-looks.md`, "The fixed order"), and **save its design the same day**, not only what you learned from it: ground, letters, signature move, joins, trap, and a still drawn in code. On a user's computer into `~/.design-studio/designs.js` (one line, as in `scripts/designs.js`; updates never touch it; it shows up in `list` and `show`). Take the way it is made, never names, logos, people, words or music.

## The designs

*Move* = the signature, what the viewer remembers. *Join* = how one scene becomes the next. *With* = what builds it. "Engine" is `motion-design/` (`gl3d.js`), "glow" `scripts/glow.js`, "kinetic" `scripts/kinetic.js`, "joins" `scripts/joins.js`, "moves" `scripts/moves.js`, "parts" `scripts/parts.py` (working code by name).

### Words lead

| Design | Suits | Move | Join | With | Trap |
|---|---|---|---|---|---|
| **rings** | songs, a list of thoughts, energy | The sentence runs on bands round the camera, each band another type and speed; the spoken word stands in front, large, on the light band | Dark world and pale world of the **same** hue swap; the camera falls from band to band, shapes burst out at the end | engine, kinetic `ring` | A second hue kills it. Bands behind must be fainter than the one being read |
| **scraps** | memory, gossip, crime, youth | Cut-out letters fall in one by one and are pushed about by the next word | The pile tips out of the picture | engine or glow | Same size and angle for all: it must look cut by hand |
| **house** | rap, anger, speed | Words are laid under each other on two walls, the camera turns round the corner at the hit | The house grows until the last word stands alone, slanted, too large, on the same ground | kinetic `tower`, `slam` | More than about 14 words at once cannot be read |
| **block** | advice, how-to, humour | Each new word docks onto the last, the camera moves and grows with it; one flat coloured shape pushes along | The block flies past the lens, the next word sits in the gap | kinetic `board` | Every word the same size |
| **apps** | love, daily life, modern stories | Every line lives in the app that fits it: selected text, route on a map, chat, camera, search | One part is handed on: the pin becomes the send button, the photo the chat picture | `panels.py`, joins | An app that has nothing to do with the line |
| **typewriter** | thoughts on work and art, calm voice | One line, one plain font. A word rolls through its alternatives and stops; once the line repeats down the screen in colours | White flips to black, the line stays where it is | kinetic `wheel` | Any second font or effect: the poverty is the point |
| **flip** | short encouragement, quotes | Two flat colours swap exactly on the beat; one word is handwritten | The swap itself | kinetic, joins | More than two colours. Longer than 15 s |
| **collage** | music, fashion, street | Round letters far larger than the screen slide against each other, a halftone figure cuts through | Letters close like shutters | glow, `pictures.py` | Tidy margins. Letters must be cut off, the read word whole |
| **archive** | history, big ideas, a brand's belief | Quiet page with an old photo, then ONE word fills everything on one strong colour, cut by hand | Hard change on the hit, silence before it | `pictures.py`, glow | The strong colour more than two or three times |
| **things** | wit, objects, food, tools | A letter or word turns out to be a thing that means it: a tin is "can", a wheel the o | The thing rolls or falls into the next word | `objects.md`, engine | A picture beside the word instead of in it |
| **measure** | precision, watches, architecture | Hair lines and circles fit themselves to each new word | Lines run on, only the word changes | glow | Fine lines vanish on a phone: 1.5 px at least on 1080 |
| **standing** | energy, youth, jokes, launches with a voice | Each word stands in the room on its own four corners (tilt 2-19 degrees, a solid side of 6-10 px, no glow); colour runs through its letters | Squares in the film's colours cover the picture in 6 frames; the word falls apart into the same squares | parts `standing`, `crumble`, `squares`, `sprite` | Every word tilted the same way. One basic shape (the square) must make figure, room and join |
| **room** | anger, pressure, a claim that surrounds you | Walls and ceiling are the sentence; the camera goes in | A letter wall swings past and is the next scene's ground | parts `room`, `pinch`, `wall` | More than 5-6 letters on a wall. A second strong colour beside the accent |

### A voice explains

| Design | Suits | Move | Join | With | Trap |
|---|---|---|---|---|---|
| **line** | how something works, science, psychology | One bright point with one glowing line draws each idea, and undraws it into the next | The line never ends: clock hand becomes road, road becomes curve | glow (draw the path by hand) | Two objects at once. Small caption stays at one height all film |
| **threads** | several steps or features | A line of light comes from the edge and the phrase begins where it ends | Lines gather in a point, the next bundle leaves from there | glow `light`, `path` | The glow on the floor must breathe, not flicker |
| **pages** | a brand with an argument | Plain word plus one italic word; pages turn like a card index until one opens into a landscape | We go into the page | engine | Italic on more than one or two words |
| **ember** | tech, courage, night | A small burning ball leads: it underlines, becomes the full stop, the cursor, the button | The ball hits the next thing and lights it | parts `leader`, `silk`, `curve`; glow | Glow under every scene: let it go out once. The point hops in .255 s on a curve, the word dips and is back after .155 s, yellow to white in .3 s |
| **stage** | a story told by someone, a turn | Letters come one by one, swell and glow; loose rings and stars point at the word | Everything melts, sharp within .35 s | glow, `glow.md` | Hard edges anywhere |
| **theatre** | essays on film, culture, methods | Black and white wall of pictures, one lights up; a line in the accent colour joins the ideas | Camera goes into the lit picture | engine, `pictures.py` | The accent twice in one scene |
| **curve** | big claims, portraits | The sentence swims round the figure on a curve, in front and behind | The curve straightens into the next line | glow `path` | Words crossing the face |
| **desktop** | teaching, nostalgia | An old window in a meadow: each lesson plays inside, very simply | Title bar changes, the thing in the window stays and gets the next task | joins, `panels.py` | Real brands' marks and wallpapers: draw your own |
| **flower** | beauty, health, calm voices | One hue from white to near black, one living motif grows through every scene | Petals close over the picture and open on the next | glow, `craft.md` (one motif) | A second motif |
| **lamp** | value, money, a single thing | One lamp cone, the thing sits in it. One word turns from grey to the accent when the meaning turns | The lamp goes out and on | engine, glow | Lime on black is worn out: take the thing's own colour |
| **pale** | software, health, calm explanations | The ground moves like slow light, a band of light runs through the resting word, lists turn like a wheel with one sharp line | The word goes out of focus and the next stands in its place; one dark scene in the middle | parts `sweep`, `wheel`, `picked`, `planet` | White on white: the word needs a strong or a dark colour |
| **carrier** | apps, search, anything with one clear action | One mark is line, dot, caret and frame in turn; pictures rise out of it and sink back | The mark itself. Write the hand-over table first (`craft.md`) | parts `carrier`, `fan`, `search` | A second thing moving while the mark changes |

### A product or brand

| Design | Suits | Move | Join | With | Trap |
|---|---|---|---|---|---|
| **marker** | developer tools, facts, prices | A marker strip of squares grows behind the one fact, squares fall off its end | The squares become the next page's frame | engine, joins | Three marked places at once |
| **bloom** | friendly apps, first ideas | Colour clouds walk in from the edge, the pointer does everything | A click spreads its colour over the picture | engine, `ground.js` | Purple alone. Keep the ground warm and mostly empty |
| **manual** | machines, cars, watches, engines | Giant numbers count behind thin drawings; at the turn the real thing appears, lit from the edge | White flash or the drawing filling up | engine, `pictures.py` | Invented data. Without true numbers use its names and parts |
| **wheel** | cards, books, bottles, anything in numbers | Many of one thing become a ring; a few lift out in colour; faster until it is a streak | The end is the beginning: loop | engine | Text on every piece |
| **sky** | travel, software, launches | Glass panels stand in clear air, clouds pass between them and the lens | Through a cloud | engine | A white, empty stretch in the middle |
| **wall** | photos, ideas, shops | A small search field, then the wall rushes past and one picture is taken out | The picture taken out is the next scene | engine `field` | Fewer than twelve different pictures |
| **widget** | apps, health, music | One black tile changes size and content without ever leaving | The tile itself: it stretches into the next | joins `morph` | Two tiles moving at once |
| **dots** | AI, data, sound | Little lamps form letters, then a wave, then a figure | The dots regroup | glow | More than one word at a time |
| **desk** | software, tools, services without a picture | A real lens: one glossy thing sharp, all else soft; coloured shadows, never black | The sharp thing changes: pointer, then pen, then paper; black bars close in for one click | `scripts/parts3d.js` (slow: hero shots only) | Everything sharp: then it is a cheap render |

"Talk" designs for a person on camera are the 13 looks (`video-looks.md`); `lamp`, `stage`, `curve`, `theatre` and `flower` also work with a cut-out person.

## Good in all of them

- **One world from start to end.** One ground (or its light and dark twin in the same hue), one family of letters, one move that returns changed. The world may change once, for the turn of the story, and then something visible carries over.
- One thing leads at each moment. Often that is a large word; just as often it is a small quiet line in much empty space, a picture, a thing or a movement. **The size of the words comes from the moment**: a whisper, a list, an explanation or a strong picture wants them small. The sheet draws one word large only because a still has to show the letters; the film changes size from scene to scene.
- Something from the old scene is still there when the new one stands.
- One accent, for one idea.

**Why the good ones hold the eye** (all designs of the book laid beside the films they came from; use the reasons, not the looks):
- How they move, and which movement suits which moment: `moves.md`.
- **You want to see the end of it.** Something is begun and not finished: a line on its way, a word that still turns, a thing cut by the edge. The next moment finishes it and begins another.
- **The eye never has to search.** The new thing appears where you were looking already.
- **Where big and small stand together, they sit tight.** The small line touches the big word, they are one shape. Three lines with even gaps are a list.
- **Letters nearly touch and never collide.** Heavy big words -1 to -3 % spacing; at -6 % they read as a mistake.
- **When a design plays with sizes, they jump** (four to one, not 1.3 to one). When it does not, all words keep one size and the movement does the work.
- **Things have a real detail that a sign for them lacks**: streets at an angle, a key with a side, print in dots that follow the picture, cards that stand in the room. A grey box in place of a picture ruins every design: ask for the picture (`objects.md`).
- **The joke never costs the word.** A letter may become a thing only while the word still reads at once.
- **Empty is a decision**: one large quiet field, never several left over ones.

Look at the sheet with their real words before you send it. A short and a very long word need different handling: a long one goes on several rows or gets smaller neighbours, it is not only shrunk.

## Not proved

Each still (only `sky` without a certain source) was laid beside frames of its original, repaired where it was weaker, and tried with short and long words. **They are stills in the spirit of a style, not copies, and not measured.** A design becomes proved when its film went through `xray.py`, a moving test was compared with `--against`, and the user approved it. Then its row gets the measured values (glow, edge, frames of blur, time between letters). `standing`, `room`, `pale`, `carrier`, `desk` and `ember` were rebuilt still by still beside their originals: their looks are measured, a whole moving film is not. **Only `stage` (and its green sister) has been built as a whole film that a user approved.** Say so when they pick another, make the short moving test first, and write what you learn into its row.
