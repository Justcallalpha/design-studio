# 3D Objects, solid words and panels, made of code

The quick kind of 3D (`kinds-of-3d.md` has the names of all five).

When someone names a thing, a solid, lit thing can arrive on that word. It is drawn by code inside the film: no download, no picture rights, almost no space, and it takes the film's own colours by itself.

## Choose in this order

1. **What they gave you.** A real product, person, place or screen of theirs: use their photo or clip in a `card` shot. Never rebuild their product in 3D when a real picture exists.
2. **A ready object.** `python scripts/edit.py thing` lists all names and the words that call them. In the plan: `{"say": "I looked at the *clock*", "shot": "object"}`. The word finds its object; `"object": "clock"` names it when the word does not.
3. **The word itself, solid:** `{"say": "it was *free*", "shot": "object", "object": "words"}`. For one short word that carries the film, eight letters at most. Not for Urdu, Arabic or Hindi letters.
4. **A new object made of code**, when a clear, physical thing matters to the story and is not in the list (a tower, a tool, a shoe). See below.
5. **An idea needs a picture too.** Choose the thing everyone connects with it: skill = tools, opportunity = a door that opens, being stuck = a lock, focus = a target, value = a diamond, learning = a graduation cap. If nothing fits at a glance, the word alone in a strong shot.

**No clip at all?** Objects carry the film, best one that lives through all of it and changes with the story. One with a face that acts and speaks: only when they ask (`character.md`).

## A film drawn by hand has solid things too

Kinetic type, flat drawing and the panel engine never replace solid things: a film without a single one feels empty to people who liked them. Leaving them out is the person's choice, not yours. Say it before you build if a look seems to need none.

- **Where:** go through the scenes and ask of each one: does the line name or mean a thing you could hold? Then it gets one. A scene that already has a strong idea of its own (a drawn line, a giant number, a wall of flowers) stays without. About five to seven solid objects in 50 seconds, fewer when fewer lines earn one, never two scenes in a row with the same kind of entrance.
- **New before old.** For a new film build new models first; the ready ones are a store, not a menu. Never the same set as in this person's last film.
- **Find the thing that says the line, not the word.** "But the result?" = a present that opens and is empty. "No expertise in any" = a pocket knife whose blades all droop. "Only collecting skills" = a jar filling up. "Earn" = a plant that grows coins. "Something valuable" = a flower that opens round a diamond. It has to **do** that, not just turn.
- **The film's own colours**, one studio light for all, and look at every model large on a test sheet before it goes into a scene.
- **Four terms in one breath** ("functionality, responsiveness, security, performance"): one solid thing each, **in the room where the film already is**: same ground, same light, the figure or page they belong to still in the picture. They come out of it (the page's own button, its own window that narrows, its own lock) instead of standing alone on a new colour. Large, two or more in view at a time, the last still leaving when the next lands. Each one does its word: a switch flips, a page lays itself out again from wide to phone, a padlock shuts, a gauge runs up. three.js with rounded boxes, one light and a soft shadow on the wall draws them live in the film page, no 3D render needed.

## How many: often, but one at a time

No fixed limit and no filling up: two to four in a whole film was boring, 45 in 48 seconds was tiring. The film must be easy to understand at first sight:

- **Something to look at in almost every scene (an object, a panel or a solid word), normally one thing for one idea**: the one that shows the word being said. Two when the line names two ("practice plus consistency"). Three or four only for a real list, once in a film.
- Ask of each: would the line lose something without it? A second thing that says the same (lock beside the loop, medal beside the hourglass) goes.
- After a full-screen object, or before one, the person may stand alone for a moment: that is rest, not a hole.

- **The first one within the first second.**
- **In a lively film no stretch longer than about 3 seconds without something solid or a panel.** In a calm one never add a thing to fill time.
- Lists get their things one by one ("jack of all trades": camera, palette, microphone, tools), and may lose them again: `"off": "none"` makes them fall on that word.
- **Not always one left, one right.** That is a template by the fourth time. Change it: one large thing alone (`"top"`, or `"size": 1.4`), two at different heights (`left` + `lowright`, `lowleft` + `topright`) when the line names two, four corners for the one list.
- **A black screen is never empty.** The object is there from the first frame by itself; only a word made solid waits until it is spoken, so give the words before it to the shot before.
- Search, slider, counter and other small panels have room below: `"with"` puts one thing there.
- **Things act for as long as they are seen**, not once at the start: the phone rings again, the camera turns and flashes, the brush takes the next colour and paints, leaves turn, the clock rattles.
- **Bring things back with a meaning.** What fell at the start can return where the story picks it up. Otherwise do not show the same object again.
- Full screen for the few that carry the story, beside the person for all others.

## Beside the person, in the room

Any shot with the person in it takes `"with"`:

```json
{"say": "Jack of all *trades* master of none", "shot": "orbit", "with": [
  {"object": "camera", "at": "topleft", "on": "jack", "off": "none"},
  {"object": "tools", "at": "lowright", "on": "trades", "off": "none"}]}
```

`at`: left right (beside the head) topleft topright top (above, behind the hair) lowleft lowright (before the body). `on`: the word it arrives with, `off`: the word it falls on. `size` 1 is a third of the width, `wait` some seconds later, `dx` `dy` move it by a share of the picture. `"object": "words", "text": "?"` makes a sign solid. They stand behind the person, float, and cast a shadow by themselves. Look at `stills`: none may cover the face, the hands or a word.

## What it always does by itself

Arrives a moment before the word is heard, through the words before it, with real blur of movement. Takes accent, light and dark colour from the look; in a black and white film it is black and white too. Has its own small action (hands turn, days are ringed, a lid lifts) and its own sound. Comes slowly closer while it stays. Do not recolour it or add effects. It needs about a second on screen after its word; `check` says when it has less.

## Making a new object

Only for a solid thing with a shape everyone knows. Look at real pictures of it first if you can, and write down its three or four telling features (Eiffel tower: curved legs, arch, two platforms, lattice, thin top). Then `things/NAME.js` beside the plan:

```js
addThing('rocket', (m, o) => {
  const {T, V, put, round, slab, bars, ease, spring, again, hump} = THING_KIT, g = new T.Group();
  put(g, round([[0, -.85], [.42, -.4], [.44, .1], [.16, 1], [0, 1.2]]), m.body);   // turned round its middle: [radius, height]
  put(g, slab(.5, .3, .1, .04), m.accent, 0, -.5, .4);                             // a soft-edged block: width, height, depth, corner
  return {g, tick(t) { g.position.y = Math.sin(t * 3) * .07; }};                    // t = seconds since it arrived
// It must do what the real thing does, again and again: again(t, .4, 1.3) = seconds since the action last began (first at .4 s, then every 1.3 s),
// hump(h, .6) = up and down once within .6 s. e.g. g.rotation.z = Math.sin(t * 80) * .07 * hump(again(t, .4, 1.3), .6)   rings. The test refuses a thing that stands still after its first second
});
```

About 2.4 units high, in the middle, front towards +z. Materials only from `m`: `body` (light), `dark`, `accent`, `deep` (dark accent), `metal`, `gold`, `glass`, `clear`. Something must move. No `Math.random`, no dates, nothing loaded. `scripts/things.js` holds good examples.

Its sound: `"sound": "a few words for it"` in the shot, otherwise a soft pop.

Then `python scripts/edit.py thing things/NAME.js`. It draws the object in three colourings, and answers USABLE or says what is wrong. **A film refuses an object that has not passed.** Look at the picture once: would a stranger name it at a glance? If not after two improvements, drop it and use the word alone. Tell the user in one line that you made it from code.

## Panels: a piece of interface instead of an object

When the line is about a message, order, search, price, growth, list, place, year or button, a panel shows it better than an object. 17 are ready: `python scripts/panels.py` lists them with their options and an example. In the plan:

`{"say": "we got *forty five thousand* in one month", "shot": "panel", "panel": "counter", "value": 45000, "unit": "$"}`

- **Every text and number in it was spoken or given by the user.** A chart needs real values, a chat needs real messages, a price card needs both prices. If you do not have them, choose another panel or shot. Never fill one with likely numbers; ask, or leave it out. The editor stops when something needed is missing.
- Give it the time `check` asks for (1.2 to 2.2 s): put more of the sentence in the shot.
- Each kind once in a film, the map above all. Never two full-screen shots of the same kind in a row.
- `"words_on": false` hides the spoken line when the panel already says it.
- No real app's name, logo or exact look. It is a clean panel in the film's own colours.

## Extra pictures and clips (b-roll): never fill a gap with what is lying around

1. **Before building, one line for every place that needs a picture**: what is being said there, and what must therefore be seen. "Three people watching" is three people.
2. **Ask once where pictures come from**, when the work needs any: **their own, Pinterest, or copyright-free**. They choose, you follow it for the whole job. Drawing the person, food or place instead is not one of the choices, unless they want an illustrated look.
   - *Their own:* ask for the files, and say which ones are needed ("a face from the side, three thumbnails").
   - *Pinterest:* find the pictures in the browser, show them on one sheet with their links, download the ones they pick. Say once, in one line, that the makers still own them, which matters in paid adverts; then it is their decision.
   - *Copyright-free:* `scripts/pictures.py`, then the places in step 3.
3. **Search for exactly what the line says.** When the daily searches of `scripts/pictures.py` are used up: Flickr with the licence filter (CC BY or public domain), Unsplash or Pexels for photos, Mixkit or Pexels for clips. Ask before downloading, and write every source and licence into `credits.txt`.
4. **The person who speaks is never the stand-in** for a guest, a customer, a comment or a figure in the story. They stay in their own place.
5. **One face is one person.** The same face never appears as two different people; look at all small pictures side by side.
6. **What is named is what is seen.** Under the name of a film, place or thing stands exactly that, or the name goes. No lookalike, and no altered photo of a real person: show what belongs to them instead (the suit, the car, the poster, the object).
7. A moving clip is better than a still in a card that stands longer than a second. Give them all the light and colour of the film.
8. Nothing fits: leave the place out or ask. **Never put something else in silently.** Say it with the film, not after the user finds it.
9. Before showing: one sheet of every picture in the film. Who is that, and why is it here?

## Honest limits

- Code makes things: objects, buildings, simple figures, letters, panels, charts, maps. It does not make a believable real person, a face, an animal with fur, a street scene or a film of something happening. For those ask for a clip or photo, find one with `scripts/pictures.py`, or do without. Do not promise them.
- Never a likeness of a real person, and never a brand's logo unless the user gave you the file.
- An object shows what was said. It never adds a fact: no number, price, date or name on it that is not spoken or given (`"text"` on the coin or calendar, `"days"` ringed).
- A black and white film stays black and white: gold turns silver, and the look takes no colour unless the user asks for one (`"palette": 3` in `mono` is its single red).
