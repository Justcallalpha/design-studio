# Things made of code: objects, solid words, panels

When someone names a thing, a solid, lit thing can arrive on that word. It is drawn by code inside the film: no download, no picture rights, almost no space, and it takes the film's own colours by itself.

## Choose in this order

1. **What they gave you.** A real product, person, place or screen of theirs: use their photo or clip in a `card` shot. Never rebuild their product in 3D when a real picture exists.
2. **A ready object.** `python scripts/edit.py thing` lists all names and the words that call them. In the plan: `{"say": "I looked at the *clock*", "shot": "object"}`. The word finds its object; `"object": "clock"` names it when the word does not.
3. **The word itself, solid:** `{"say": "it was *free*", "shot": "object", "object": "words"}`. For one short word that carries the film, eight letters at most. Not for Urdu, Arabic or Hindi letters.
4. **A new object made of code**, when a clear, physical thing matters to the story and is not in the list (a tower, a tool, a shoe). See below.
5. **Otherwise nothing.** The word alone in a strong shot is better than an object that almost fits. Feelings and ideas have no object unless the list has one.

`draft` already puts in at most three, each once. Keep to two to four in a film, never two in a row, and never one that only decorates.

## What it always does by itself

Arrives a moment before the word is heard, through the words before it, with real blur of movement. Takes accent, light and dark colour from the look; in a black and white film it is black and white too. Has its own small action (hands turn, days are ringed, a lid lifts) and its own sound. Comes slowly closer while it stays. Do not recolour it and do not add effects on top.

What you decide: which word, and enough time. The object needs about a second on screen after its word; `check` says when it has less.

## Making a new object

Only for a solid thing with a shape everyone knows. Look at real pictures of it first if you can, and write down its three or four telling features (Eiffel tower: curved legs, arch, two platforms, lattice, thin top). Then `things/NAME.js` beside the plan:

```js
addThing('rocket', (m, o) => {
  const {T, V, put, round, slab, bars, ease, spring} = THING_KIT, g = new T.Group();
  put(g, round([[0, -.85], [.42, -.4], [.44, .1], [.16, 1], [0, 1.2]]), m.body);   // turned round its middle: [radius, height]
  put(g, slab(.5, .3, .1, .04), m.accent, 0, -.5, .4);                             // a soft-edged block: width, height, depth, corner
  return {g, tick(t) { g.position.y = Math.sin(t * 3) * .07; }};                    // t = seconds since it arrived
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
- Each kind once in a film, the map above all. Objects and panels together: about one for every four or five seconds, never two full-screen shots of the same kind in a row.
- `"words_on": false` hides the spoken line when the panel already says it.
- No real app's name, logo or exact look. It is a clean panel in the film's own colours.

## Honest limits

- Code makes things: objects, buildings, simple figures, letters, panels, charts, maps. It does not make a believable real person, a face, an animal with fur, a street scene or a film of something happening. For those ask for a clip or photo, or do without. Do not promise them.
- Never a likeness of a real person, and never a brand's logo unless the user gave you the file.
- An object shows what was said. It never adds a fact: no number, price, date or name on it that is not spoken or given (`"text"` on the coin or calendar, `"days"` ringed).
- A black and white film stays black and white: gold turns silver, and the look takes no colour unless the user asks for one (`"palette": 3` in `mono` is its single red).
