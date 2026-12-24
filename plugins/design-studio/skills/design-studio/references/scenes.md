# A film without footage

Only a script, a voice, or not even that. The picture is made by code. It must still tell a story a stranger would finish.

## What did they give you?

| They have | Do |
|---|---|
| A voice recording and a script | `edit.py blank base.mp4 --voice voice.m4a`. The voice leads |
| Only a script | Read it once against `story.md`, suggest at most three better lines. Then `edit.py blank base.mp4 --script script.txt` (one screen a line, 3 to 9 words). Offer once that they can record it on a phone; a film to be read is a finished film too |
| Only a topic | **Ask for something that really happened to them** ("When did this last go wrong for you? What did you see, hear, do?"). An idea out of your head is the one everybody gets. Only if they have none: three ideas, two lines each: who, what goes wrong, what turns |
| Nothing ("make me a video") | One question: "What should someone feel or do after it?" with your best guess |

No computer voice unless they ask. Facts, studies and quotes need a source you opened; without one tell a small invented story and do not call it true. A line that sounds famous probably is: search it, and write your own.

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
3. **Change it into your story**: subject, place, action, camera. A film that still shows the library's own scene is somebody else's film. A filter laid over other pictures is not that style.
4. **They were composed for wide pictures.** Upright the subject shrinks and the set may simply end. Move the camera nearer or lower and stack things in depth; the calm top is for the words.
5. Small single pictures first, one for each beat. Time one second at full size before you promise the whole.
6. The clip has no words or sound: it goes into the plan as `"media"`.

**Choose what code does well**: objects, paper, hands seen small, outlines, places, weather. Close human faces and full figures cost most and look weakest.

## Plan

As in `video.md`:

```json
{"look": {"style": "film", "palette": 1}, "music": "song.mp3",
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
4. `edit.py scene scenes/NAME.js` tests it and saves a picture. **Look at it**: would I believe this place? Films use only scenes that passed.

**The ready room (`writer`, `letter`) and the kit's `figure` are the last resort.** The doll-like person, plump hands and smooth furniture look generated; users called it slop. The tool refuses the room until the plan's `"last_resort"` says why nothing else can work. Views and options are in the source.

## Rejected

A person standing still in a pretty room. A camera that never rests. Text over a moving background with no story. The same scene for every topic. Glowing brains, chess pieces, masks and hooded men for "psychology". A sentence of wisdom at the end that nobody in the story earned.
