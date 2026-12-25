# Choose the look from the story

For every film made by code. There is no house style; one soft 3D room for every topic is slop. In 40 short 3D films watched frame by frame the best were not the most detailed: a flat drawn film, a grey test set and one without a readable face won, because somebody had decided things.

## 1. Feeling first

Write one line before any geometry: **"The viewer should feel ... , and it turns into ... when ..."** Take it from the script, the audience and what the film is for. Then choose:

| Feeling | Looks that carry it |
|---|---|
| Longing, memory | painted strokes, long lens, warm dream against one cold fact |
| Tired, daily life | even warm room, low contrast, worn objects, heavy eyelids |
| Sleepless, alone | one cold colour, seen from above, nothing moves |
| Stuck, alone at work | one warm lamp in the dark, one cold window, the person only as shadow or from behind |
| Grief, tenderness | black shapes against dusk, one tiny warm light; or a single flat colour with a very small figure |
| Dread | about 80% dark, one sick lamp colour, still lens, silence |
| Panic, chase | side view, dark pillars passing the lens, one colour for each room |
| Power, skill | empty plain set, hard two-tone shadow, long waits and 1-frame hits |
| Awe, size | haze, light from behind, one bright gap, tiny subject |
| Joke | very exact frame, dry stillness, one wrong detail |
| Comic panic | wide lens very near, strong toy colours, sudden stillness |
| Homely, handmade | cut paper, clay, felt; one soft light, short shadows, 12 drawings a second |
| Desire for a thing | black, light along the edges, one colour |
| Explaining | flat shapes or a simple model, few colours, nothing in the picture that is not explained |

### Where the look comes from, in this order

| Way | Take it when |
|---|---|
| **1. A library style, changed into your story** (below) | the normal case. 630 finished techniques, made by people who solved light and material already |
| **2. No scene after all**: big words, panels, their photos. Say so honestly and hand that line back to the normal edit | the line is a claim, a list, a number, or they want it quick |
| **3. Your own scene** (`scenes.md`) | nothing in the library comes near, and you can say why |
| **4. A person built by us** (`people.md`) | they ask for a face, or the story dies without one. Slow and never the best part of a film |

Never build from nothing what the library already does. Movement, light at the turn, depth and story follow this guide and `story.md`: a style changes how things look, never how the film is told.

### Choosing from 630 styles, by yourself

`scripts/styles.py`: paper, print, painting, anime, clay, puppets, product, science, night, type. **The script decides, every time anew.** Nobody has to know a style's name.

1. From the script take the feeling and its turn, the thing that carries the story, and who will watch.
2. **Search at least three times**, in quotes, with different kinds of words, never with the plot: a material (`find "torn paper"`), a light (`"one lamp in the dark"`), a feeling (`"quiet tender"`). `--mood`, `--family` and `--simple` narrow it.
3. `styles.py sheet 453 568 439 ... --out looks.jpg` and **look at the pictures**. Throw out weak ones, ones that fight the script, and the one everybody would take for this topic.
4. Offer 3 or 4 from different families, one line each why it suits **this** script. Say that these are the library's pictures, not yet yours. They choose; "just do it" means you choose and say why.
5. `styles.py show N` gives the recipe: form, surface, light, movement, what to check. Then `scenes.md`, "A scene from the library". Take the **technique** and their finished models as a start, never the story or composition (`scenes.md`, "Keep what makes it good"). You may mix the paper of one with the light of another.
6. Not the style of the last film again, unless they ask. **One film, one look**: every shot from the same material and light.

Say honestly which is quickest to do well by code: paper, flat shapes, hard two-tone, outlines against light and objects are strong; realistic people, hair and crowds are not.

## 2. Write the look down as rules

Five references that agree are better than ten that do not; leave out the one that does not fit. Then fill in, in the plan's folder as `look.txt`:

1. **Material**: how rough, is gloss allowed, size of the grain.
2. **Form**: how edges look, how curves are simplified, the smallest detail.
3. **Shadow**: a second flat tone, a darker sheet, or a soft fall; its colour (never plain black).
4. **Line**: none, or its width and how much it trembles.
5. **Light**: how many sources, hard or soft, how much darker the dark side is.
6. **Colour rule**: how many quiet colours, one accent and its share (under 10%), whose colour it is.
7. **Time**: drawings a second (24 smooth, 12 for paper, clay, drawn). Hold the figure, never the camera. Clay that moves smoothly looks false.
8. **Forbidden**: what would break it.

Rules hold for everything; what belongs to one scene (place, weather, time of day) does not go in. **Test on five stills: a hand, a small object, a portrait or outline, a room, a landscape.** Do they look like one film? If a rule breaks, rewrite the rule. All scenes take their materials, light and colours from this one place.

## 3. Light and colour tell the turn

- **One change of light or colour, at the turn of the story, and it must mean something.** Say it in a sentence: "it goes cold when she cannot sleep". Colour changes when the story changes, not because the place does. Keep the turn's colour out of the film until then, or show it once as a tiny patch.
- One colour belongs to the hero or the thing, and to nothing else in the picture. At 60 px wide you must still find it.
- **Depth is made of three things:** something dark and blurred within half a metre of the lens, light from behind, haze that makes far things paler in three steps. Every wide picture has them.
- Dark parts are never empty: barely visible shapes live in them.
- **Finishing is half the picture**: coloured haze, light spilling from the lamp onto what is near, darker foreground, fine grain, blur of fast things. Compare the raw picture and the finished one side by side.
- **Wear.** Where do hands touch it, where does dust lie? Everything new and clean looks generated.
- One odd detail that belongs to exactly this person (a nose ring, a frown drawn on a box, sandals on a taxi driver).

## 4. Movement

Frames at 24 a second, measured in finished films (by eye, one frame more or less).

| | Before | Fast part | After |
|---|---|---|---|
| Light hit, tap, grab | 3-4 still | 1-2 | 3-6 further, then 6-10 almost still |
| Heavy hit | 12-17 still | 1-2 | everything shakes 4, settles 8-15 |
| Jump, head turn | 2-6 the other way | 3-5 | lowest 2-5 after landing |
| Hand opens | wrist first | thumb, then each finger 4-10 later | slower and slower |

- **Nothing arrives together.** Eyes, head, hips, chest, arm, hand, cloth and hair: each 2-4 frames after the one before.
- Contact changes both sides: paper bends, a cheek flattens, a drop bounces.
- **Fast is short, settling is about ten times longer.** The same speed all the way is a machine. Uneven gaps between repeated things (5, 6, 4, 7 frames).
- Never frozen while waiting: breath, flame, rain, one finger.
- **After the big moment hold at least 1.5 times as long as you built it up, never under 2 seconds.** Before it, stop the camera and leave a gap in sound.
- Wind is one wave travelling through everything, not each blade shaking by itself.

## 5. People

A face that must be **seen** understanding something, close: `people.md` has one ready to change (painted planes, real lids, acting).

A weak face kills a good room. In this order:

1. **Do without the face.** Back, a hand seen small, outline against light, reflection in glasses, a hood, a helmet, a mask, an object in front of the mouth. Many of the strongest films do this and make it their design.
2. **Eyes and brows only**, everything else covered.
3. **A face made of flat planes**, half in shadow, simple and not cute. It needs: a brow that shades the eye, sunk sockets, round eyeballs, **upper and lower lids that cover part of the iris**, lips, a nose with sides, a jaw. Feeling comes from lids and inner brows, not from the mouth. At 200 px wide: can you see where they look?
4. Never: an egg with dots, painted brows and a line for a mouth.

Hands: palm and ball of the thumb are separate forms, fingers 4 to 5 times as long as thick, never parallel.

## 6. Keep one long shot alive

Something new every 1.3 to 1.8 seconds in a lively one: a light, a door, a thing passing the lens, a new room whose colour was already visible. Change the light instead of the place. Join two places on one real thing in the same spot of the screen (a lamp, a hand, a round shape), covered 5 to 9 frames.

## 7. Slop or craft?

**Slop is not "made with AI". Slop is: nobody decided.** One of the good story films was generated, some dull ones were honest handwork.

| Slop | Craft |
|---|---|
| Too perfect: smooth, even, symmetrical | marks of a hand: uneven edges, a crooked eye, grain, a fingerprint, one fold too many |
| Things change by themselves between shots: a cap, a bag, a letter on a shirt | every strap stays the same, or changes for a reason |
| One golden light for every feeling | light changes once, with the story |
| Everything equally sharp, pretty and detailed | one place to look, the rest simplified |
| Faces always at full expression | one small sign of life after stillness |
| Luck arrives from nowhere | the thing that saves them was already in an earlier picture |
| The ready-made kit: rain, neon, petrol station, hooded man, astronaut, turning record | a place and an object only this story has |
| A caption saying what the picture should show | nothing to explain |
| All shots the same length | quick shots, then one that stays |
| Letters that are nearly letters | every sign can be read or is not there |

Test: take the caption away and show it to a stranger. Is something asked, and answered?

## 8. Rough film first

The whole film in grey blocks and stills with real lengths, music and words, before any one shot is made beautiful. It costs minutes and shows a weak story. Put a figure of 1.7 m into each scene for true sizes. Dress only what the camera sees, crude far away, careful where the light falls.
