# A film without footage

The picture is made by code. It must still tell a story a stranger would finish. Guides not in this folder (`story.md`, `video.md`, `objects.md`) and `edit.py` belong to `design-studio`.

What to ask, and how a script or voice becomes `base.mp4`: `../../design-studio/references/video.md`, "No footage at all".

## Order of work

1. **Look first**: `look.md`. Search the library, show three or four looks, let them choose. **3D is one possibility, never a duty**: words, panels, photos or flat drawing may tell it better.
2. **Script and four to six stills in that one look, then wait for a yes.** Every shot from the same material and light.
3. Then the whole film.

## One idea for the eye

- **One thing you can hold** carries the story (a crumpled page, a key, a cold cup of tea), changes its state with it, and comes back at the end with a new meaning.
- **One place, seen from several sides.** Two scenes in 30 seconds are plenty, three the most.
- **Someone wants something and can lose it**, before the turn. Begin in the middle of an action.
- Every picture answers "what is happening now?". A camera flying round an empty room is a screensaver.
- Words say what the picture cannot.

## A scene from the library: the normal way

1. It needs a C++ compiler. Without one, ask once, then `python -m pip install ziglang` (free, 102 MB; the first build is slower).
2. `styles.py code 453 myscene` fetches the source. `styles.py make myscene out.png --size 1080x1920 --still 76` saves one picture; without `--still` it films `--frames 0-143` (24 a second).
3. **Change it into your story**: action, camera, place, and only then things ("Keep what makes it good", below). A film that still shows the library's own scene is somebody else's film. A filter laid over other pictures is not that style.
4. **They were composed for wide pictures.** Upright the subject shrinks and the set may simply end. Move the camera nearer or lower and stack things in depth; the calm top is for the words.
5. Small pictures first, all beats at once: `styles.py make myscene beats.jpg --size 540x960 --beats 60,160,250`. Look at the large row for faults and at the phone row for the story. Then "Before anybody sees a still", below. Time one second at full size before you promise the whole.
6. The clip has no words or sound: it goes into the plan as `"media"`.

### Keep what makes it good

A boat, a village and rocks quickly built by us, in the library's own fog and light, looked boxy and weird. Real light on toy shapes always does. The library needs no Blender: its makers use the same code, but put far more work into one thing.

1. **Start from their finished model** (MIT allows it). Render their original once and name the one thing that makes it beautiful. Here: a beam on a sail, with a shadow thrown on it. That stays, and **carries your story**: the shadow became the rock's.
2. **Exchange a model only for one as well made.** Put both beside each other at the same size, close. If yours loses, keep theirs and add to it.
3. **Add what hands and weather leave**: planks that overlap with a dark line under each, joints, paint worn to the wood, salt running down, weed at the waterline, ropes that sag, seams, patches, creases from the corners. Each material answers the light differently: cloth lets it through, wet wood shines, rope does not.
4. **The model's best side to the camera**, whole. Not the flat back, close.
5. **Few things, made well**: one hero, one danger, one place. The rest is an outline in the haze.
6. **Look for each part in the whole library**, not only in the chosen style: the boat came from 569, the harbour houses from 32 (`find`, `sheet`, `code`). Its shapes come over, the light and material stay ours.
7. **The hardest close picture first**, never the easy wide one. No second shot before that one stands beside the original.

### When it must look real

"Real" is a choice of style first, repair second. Most of the library is polished animation; toys, clay, felt and faces never turn into a photo. Say so before you start.

- **What comes closest**: wet streets at night (503), mountains at sunrise (12), storm clouds (156), sunlight and leaf shadows on a wall (589), deep water (62). Weather, stone, water, cloth, clay. **What does not**: people near the camera, cars and animals seen close.
- **One new thing in their world**, small or simple enough to be made perfectly: an umbrella on the crossing, a lit tent on the ridge, a bird that is only a shadow. It carries the story; their world does the rest.
- **Hide what you cannot make well**: a car behind its own headlamps, a boat from below against the light, a visitor as a shadow.
- **Put it into their light, not on top**: drawn before their fog, bloom and rain, seen in their reflection, a dark patch where it touches the ground, its own light on what is near.

### One line from a talk, and what we show for it

Tried on "a writer is writing, it is 12 at night". It became three pictures in one look (568, one lamp), and no face:

1. **Take the line apart**: who (writer), what (writing), when (12), and the feeling under it (alone, stuck). Every word gets a thing you can see: a clock that reads 12, a page, crossed out first lines.
2. **Find what is not said.** "Writing" is a stock picture; three first lines crossed out and a fourth that stops is a story.
3. **The person, best way first**: their shadow on the wall; from behind with the lamp in front; only their things. Never the face, never a hand close. The same person in all of them: hair, glasses, collar.
4. **From far to near**: the place and the hour, the person, the thing. Each could stand alone under the voice.
5. **The lamp gives every shadow, in all directions.** One lamp colour, one cold colour (the window), nothing else.
6. **What can be read must be readable**: real handwriting from a script font, drawn as a texture, each letter a little out of line; the clock shows the hour that was said.

### Things that are ready

Made well once, so do not start again: `styles.py night FOLDER --lines "first|second|the one that stops" --time 12:03`. One lamp whose shadows fall in every direction and get softer with distance, plus parts in `main.cpp` that stand a close look: `clock`, `books`, `ball` (crumpled paper), `note`, the pen, the bulb, a desk, a papered wall, a window at night, a person from behind (`Writer`) and a shadow in profile (`Outline`). The words can be read; Latin letters only, about 25 in a line.

**Parts, never the same room for every topic.** Use the lamp and two or three things, and change place, person (hair, clothes, glasses, build) and what lies on the table. Fault still in it: the shoulders from behind are too round, the neck a little long. Keep that picture short or cut it nearer.

### Order of work that held

Stills of all beats, small, until they tell the story; review and repair; full-size stills; `--check` over the whole film; then **the whole film at 360x640 in story order**, laid out as a sheet of every 10th to 15th frame. Stills never show a cut that jumps, a light that comes too late or a hero leaving the frame. Repair only that shot, film it again with a few frames of the shot before it. Full size and sound come last, and only for a film somebody will post.

### One world, many cameras

Build the place **once** and give each shot only its own line: first frame, camera from and to, lens, where the hero is and goes, light, fog. Boat, rocks and houses then stay the same by themselves. A thing that belongs to one shot only is a continuity fault, unless it lies outside every other picture.

### The scene measures itself

What numbers can prove, no eye should have to find. When the environment holds `CHECK`, `draw()` prints one line for the frame to stderr and returns without a picture: `FAULT frame 160: boat 0.10 from rock 11`, or `OK`. `styles.py make myscene - --check --frames 0-575` runs it over the film. Write it together with the scene:

- **Distance** from the hero's outline to every solid thing: never through it, and a gap one can see.
- **Contact**: feet on the floor, wheels on the road, keel under water at front, middle and back. A tilt with the wrong sign shows here, not in a small still.
- **Closed forms**: look at the hero once from the front, the back and above, near. Ends of tubes and hulls are often open.

### Before anybody sees a still

Each of these went wrong once. Go through all four lists for every beat:

**Light and colour**

| Look for | Cure |
|---|---|
| The brightest place is empty air or bare water | light belongs on what the beat is about; halve the glow in the air, more so when a beam points at the lens |
| "The light shows the danger", but it stands behind it | black shape against bright ground, a cold edge, foam or dust round it |
| The hero sinks into the dark | nearer, half the fog on the hero only, a small light of its own. Still its own colour at 200 px wide? |
| The light "dies" but still looks on | the glow in the air goes first, then the lamp, then at least 2 s of real dark. Take the still **in the dark** |
| The story's colour is there before the turn | cut it to a trace; lamps that are off are off, not dim |
| Haze turns brown | warm glow over cold fog: less of the wide glow, keep the small one round each lamp |
| Lamps turn yellow-green | a too strong orange clips; less strength, not another colour |
| A dark disc round the lamp when the beam swings past the camera | the stretch of lit air is estimated: solve the ray against the cone exactly. Look at **every frame** of the sweep, a still never shows it |
| Every wall glows the same | each lamp makes a small pool, a third of the windows stay dark, little glow in the haze |
| All windows lit alike | dark groups, some never wake |
| The lamp dies and nobody feels it | stay beside the hero and let the lamp die in the same picture, never cut to the lamp alone |
| The thing in the beam looks grey | the lit air lies in front of it: let it fade with the distance from the lamp |
| A bright colour goes flat (cyan water) | limit the strongest channel softly and let only the sun itself turn white |
| Cloth glows like a lampshade | less light through it, fading towards the top, whiter; the shadow on it needs the contrast |
| Ears or neck glow red | a trace of light through the ear only, never through the neck |

**Ground, water, weather, houses**

| Look for | Cure |
|---|---|
| Reflections glitter over the whole picture | a path is a lane: 2 to 3 times as bright as beside it, 1.5 times as wide as the hero, bent, ending where the hero must go |
| The sea burns out white, or turns flat grey after the cure | narrow glints with a soft limit, a cool tint, and little lit air close to the lens |
| Waves like tiles from above | bend and swell them with slow noise, large dark patches far away |
| Thin orange outlines on water | wider highlights, calmer ripple |
| Rocks like cones | squarish broken blocks, ledges, one common tilt; fine ridges in the outline, it is what a shadow shows. Does the shadow look like an animal? Another number for the noise |
| Plants like sticks | ten times as many, a fifth as thick, bent, darker at the root; none on the path |
| Square blocks or spikes on near ground | the noise is finer than the grid or the pixel: fewer fine layers close by, several turned layers instead of one |
| A village of boxes | walls that lean a little, stone footing, sagging tiled roofs, shutters each opened differently, curtains, a balcony here and there; full detail only in the front rows |
| Lamps like eggs | a framed lantern with a hot core, and its streak on the water under it |
| A crack on the ground | the shadow of a thin wire: wires cast none |

**Things and people**

| Look for | Cure |
|---|---|
| A rope or spar goes through cloth | cloth bulges: look at every line beside it from each camera, or leave the line out |
| One smooth colour looks like plastic | creases beside the seams, light falling off over each panel, a fine weave, a few drops, not many |
| Crumpled paper like coral or popcorn | few large flat facets and some long folds, no fine noise |
| Writing on a note is squashed | the piece of texture has the same proportions as the note |
| Hair like a wig or a hedgehog | short strands that lie down, in tufts of different length; only the edge against the lamp shines |
| A head on a tube, a hole at the collar | the neck widens into the shoulders and ends inside the cloth |
| A big dark back | a chair with bars across it, knitting just visible, a thin bright edge |
| The new thing is hidden or floating | print its place in the picture and look there; level the ground under it, clear the line to the camera |

**Picture and cut**

| Look for | Cure |
|---|---|
| "Arrives", but at a wall | show the way in: an opening, steps, a lamp on each side |
| The hero touches something behind it | a clear gap of 5% of the width, else it reads as a crash |
| A repair for one shot changes another | render all beats after every change, not only the repaired one |
| The light dies, and the next shot is brighter | carry the darkness over the cut; it lifts only as the new light grows |
| The turning point (first window) hides behind the hero | film the whole shot small and look at that very moment; hero to one side, the event in clear dark space |
| The hero drifts out of the picture | look at the last frame of every shot, not only the beat |
| The hero is soft | focus on the hero's distance, not on the background |
| Upright, the sky ends, goes black or turns to stripes | the set was built for a wide picture: longer lens, a limit on the dark corners, fade thin cloud high up, a larger shadow plane |
| Top or foot touches the edge | tip below 10% of the height, the hero above 80% |
| Good small, false at full size | crop the hero at full size before you call it done |

A repair must not make an approved picture weaker: keep it beside the new one and compare light and strength.

**Choose what code does well**: objects, paper, hands seen small, outlines, places, weather. Close human faces and full figures cost most and look weakest.

## Plan

As in `video.md`:

```json
{"cinema": "Cinema Mode on, make a film of this", "look": {"style": "film", "palette": 1}, "music": "song.mp3",
 "shots": [
  {"say": "Eleven nights. *One* sentence.", "shot": "scene", "media": "desk.mp4", "place": "top"},
  {"say": "It was from *night one*.", "shot": "scene", "media": "page.mp4", "from": 2.5}]}
```

- `"place"`: `top`, `middle`, `low`, with ` ink` for dark words on paper, `none` for no words. The whole sentence stands together, quiet and large; the starred word turns italic. Never on hands, a face or the thing the shot is about.
- For one loud moment: `behind`, `outline`, `count`, `strike`, `stack`; between clips they stand on a plain lit wall (`"scene": "plain"`). `panel` or `object` once or twice, for a turn.
- With a scene of your own (`"shot": "line", "scene": NAME, "view": VIEW`): the same scene in a row is **one take**, the camera travels between the views. Change the view when the thought changes, at least 3 seconds each: wide first, nearer as it gets personal, wide again at the end. `"new": true` starts it afresh, `"scene_options"` go to the scene, `"bed"` changes the quiet sound of the place, or `false`.
- `"bw": true` makes the film black and white; only for a reason. Two shots that say different things must look different.
- Then `edit.py check`, `stills`, harsh review, their yes, `film`.

## Your own scene in three.js

Only when no library style fits. `NAME.js` in a folder `scenes` beside the plan, made with the kit in `scripts/scenes.js` (`SCENE_KIT.help` lists it):

```js
SCENES.winter = (k, o) => {
  const {scene, camera} = k.world(), win = {x: 0, y: 1.45, w: 1.2, h: 1.2, z: -1.3, weather: 'snow'};
  k.room(scene, {win}); k.windowNight(scene, win); k.moonlight(scene);
  const d = k.desk(scene); k.lamp(scene, {x: .5, y: d.h, z: -.6});
  const view = k.path(camera, {wide: {aim: [0, 1.15, -.5], pos: [1.6, 1.7, 4.4], fov: 36}, near: {aim: [-.1, 1.4, -.4], pos: [1, 1.5, 1.4], fov: 34}}, o.views);
  return {scene, camera, tick(t) { view(t); }};
};
```

1. **Light first**: one source that tells the time of day, a weak second one from the other side, the rest dark. At 360 px wide: place and action in one second?
2. Something really happens, slowly, with pauses, never exactly repeated.
3. Everything depends on `t` alone: no random numbers, no clocks. Colours come from the kit. Upper third calm.
4. `edit.py scene scenes/NAME.js` (in `design-studio/scripts`) tests it and saves a picture. **Look at it**: would I believe this place? Films use only scenes that passed.

**The ready room (`writer`, `letter`) and the kit's `figure` are the last resort.** The doll-like person, plump hands and smooth furniture look generated; users called it slop. The tool refuses the room until the plan's `"last_resort"` says why nothing else can work. Views and options are in the source.

## Rejected

A person standing still in a pretty room. A camera that never rests. Text over a moving background with no story. The same scene for every topic. Glowing brains, chess pieces, masks and hooded men for "psychology". A sentence of wisdom at the end that nobody in the story earned.
