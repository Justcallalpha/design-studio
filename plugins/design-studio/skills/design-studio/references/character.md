# No raw clip: who carries the film, and the Talking Object

**Talking Object** is the name for a thing with a face that speaks (`kinds-of-3d.md`). A human figure is a 3D Person and belongs to Cinema Mode.

## Choose in this order

1. **Their own footage** of a person, place or product. Nothing below replaces it.
2. **3D objects that move with the words**: the motion engine (`motion-design/`), `things.js`, solid words, panels. This is the normal answer when there is no clip, unless they chose only words and pictures. The lead can be one object that lives through the whole film and changes with the story.
3. **A character: a thing with a face, or one that acts and speaks. Only when the person asks for one.** Otherwise offer it in one line and go on with 2. Never build it unasked: it takes long, and a weak one spoils the film.

Never a cut-out person who sits a little differently in every frame, and never a doll or mannequin.

## Which character

- **A thing from the film's own subject**, not a body: a film about video gets a television, one about coffee a cup. Give it a screen, lamps, a lid, a cable, whatever it can speak with. No hands, shoulders or human body unless asked.
- Real material and light: glass, metal, wear, a shadow on the ground, reflections of the place it is in.
- Show stills of two or three versions, each **inside the film's picture**, before anything moves. It takes the place of a person: the same spot on the floor and the same width as their chair, not the size of their face.
- **Before the first still, write down which skill makes which part.** 3D software makes only the character (cut out, transparent). The world, the camera and the words come from the motion engine (`motion-design/`), `glow.js` and HyperFrames blocks. A whole film set built by hand looks plain and takes longest.
- **A still is too basic to show** when it has one plain font, empty tiles or invented boxes. It needs: a strong type pair or one very large shaped word that passes behind the character, real material (designed pages, free photos), and three depths (near and soft, sharp, far).
- **It faces the camera when it speaks.** A side view is for looking at something, not the resting pose.
- Render without a "fast" noise filter on glass: it leaves grain that crawls.

## Alive: five layers

A character that only opens its mouth is a picture. One that shakes with every syllable is broken. Alive means that it **wants something in every scene**.

| Layer | What it does | How often |
|---|---|---|
| Face | mouth, lamps and screen follow the voice | every syllable. **Nothing else follows the voice** |
| Eyes | look at the viewer for what is said to them, at a thing **before** it arrives; blink on a change of thought | every 1-3 s |
| Body | turns, leans in for a secret, sinks at a loss, rises at an idea | one clear pose for one thought, 2-4 s |
| Place | floats up, flies round a word, jumps onto a picture, looks out from behind a card, leaves and returns | every scene or second scene |
| World | what it touches answers: the card tips under its weight, the word makes room, light falls on it | at every contact |

- **Write one line per scene before animating: where it is, what it wants, what it looks at, what it touches, how it gets to the next place.** "It talks" is no answer. Two scenes with the same line: change one.
- **It travels through the film in one flow.** It is not glued to one spot. The end of a move is the start of the next, and its path can be the join between two scenes: it jumps from the chair onto a photo, the camera goes with it, the photo is the new scene.
- **A jump has five parts:** look there, sink a little, fly in an arc, land with weight and one soft give, look back at the viewer. Without the look it is teleporting, without the landing it is a sticker.
- **Floating** is one slow wave of 3-5 s, up and down, with a slight lean that comes a little later. Its shadow gets softer and smaller as it rises.
- **Only what moves, moves.** It floats: the chair stays where it is. A chair, table or floor that goes along is the first thing people see.
- **It is the host, not the whole film.** A user feared a film in which the character "only flies and turns". In about a third of the time it is small or gone, and what the line names carries the scene: pages, solid things, big words. It goes with a reason (hidden by what it threw, dropped out of the picture) and comes back with one.
- **Rest.** After a big move it is calm for a second or more, with only eyes and face. Moving all the time is as dead as never moving.
- **The camera comes to its face for the one or two strongest lines**, slowly, and stays there for the words. Not on every sentence.

## Never a wobble

What went wrong in a real film: nod, tilt and stretch of the body tied to the loudness of the voice (4-6 turns a second), small endless sine waves on several parts at once, springs that swing on, and a camera path measured from another film.

- Body and place run on eased curves that arrive once. At most one small overshoot, only on a landing. Loose parts (antenna, cable) stop after two swings.
- One slow wave for the float, never three small ones added together.
- The camera path is drawn by you: one move a scene, one direction. A measured path is a sketch, never the path itself.
- **Prove the movement before the long render.** Write the path of the top, the bottom and one loose part into a file, from the same numbers that move it, and run `python scripts/shake.py --path path.json`. It counts how often each turns round. More than twice a second: find the cause first. Then a small test of the hardest three seconds, looked at as a film.
- **Render the body once, without its face**, transparent, and note for every picture where the screen lies. The face is drawn in the film page: a new look, blink or mouth costs no new render. Equal poses share one picture, and poses that nobody sees are left out (one film: 683 pictures for 1428 frames). **Before all of them, render the five most extreme poses** (lowest, highest, widest, most turned) and look at each edge and at the face: a hanging plug was cut off in 109 pictures, and a lamp's reflection lay over the eyes.
- **`shake.py film.mp4` finds only fast trembling. It cannot see a slow wobble**: that is what the path is for. In the film compare the figure with what it stands on, frame by frame, in one spoken line.
