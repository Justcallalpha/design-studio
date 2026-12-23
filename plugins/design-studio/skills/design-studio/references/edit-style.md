# Editing a talking video in the fast studio style

This is one style, measured closely. The rhythm, the shot list and the mistakes help every video; its type, grade and colours belong to the `studio` look. For the others see `video-looks.md`.

Learned from nine finished reels (30-53 s, vertical). **(M)** = measured, the rest is judgement from looking. Technique only: the words, colours, logo and pictures are always the user's own. "Accent" is their one brand colour.

## Rhythm

- A cut every 1.1 s (M, middle value; half fall between 0.8 and 1.8 s; 0.4-0.8 cuts a second). One hold of 3-8 s is normal when a scene keeps changing inside.
- One idea = one shot. Cut where the sentence turns, not on a grid.
- First type within 0.4 s. No intro, no logo first.
- A word starts to appear as it is spoken (M: 15 of 19 words checked began 0.1 s before to 0.25 s after) and is complete 0.15-0.3 s later. Never show a punch line early.
- Every hold drifts 3-8% in scale. Only the end card rests.
- About half person with type, half built scenes. Never three shots of one kind in a row.

## Pick the shot from what is said

| They say | Show |
|---|---|
| The key word | 1 Hit word |
| Number, money, time | 11 Counter, 12 Giant number |
| List of 3-5 | 8 Same frame, 13 Card carousel, 9 Follow the thread |
| Contrast, "but" | 14 Two-colour swap, or change world from dark to light |
| A thing | 16 The object itself |
| A place | 18 Place card |
| Someone's words | 17 Message or call |
| Loss, failure | 15 Break it, 10 Silhouette |
| Quiet or honest line | 5 Chest caption, nothing else |
| Call to action | 6 Chip with the word to comment, then the end card |

## Shots

Seconds are for the entrance. Layers: background, type, `cut.webm` on top. Sounds are roles of `sound.py`.

| # | Shot | Build and timing | Sound |
|---|---|---|---|
| 1 | Hit word behind head | Extra-condensed caps, 60-86% wide, 17-32% high (M). Letters wipe left to right in 0.2-0.35 s (M), soft edge. Linking words small in script on top. Hold 0.7-1.3 s while the camera pulls back | hit |
| 2 | Light-bar reveal | A glowing white bar crosses in 0.2 s and leaves the hit word behind it | whoosh, hit |
| 3 | Word on a curve | SVG `textPath` round head, shoulder or arm. Letters 6-8% high, 0.15-0.25 s a word, blur to sharp | slide |
| 4 | Stack beside or down the body | 2-7 short lines, a new one per spoken word, white and accent in turn | tick on two or three |
| 5 | Chest caption | One spoken word, 3-5% high, swaps in place | none |
| 6 | Chip | Rounded label, tilt up to 4°, scale 0.6 to 1 with overshoot, 0.15 s | pop |
| 7 | Paper strip | Torn paper, bold condensed or serif type, slides in 0.2 s | object paper |
| 8 | Same frame, three steps | Light studio, small full figure, huge face, long shadow. Mirror it each step, 0.75 s each | slide, tick |
| 9 | Follow the thread | Cutouts on pale ground, a drawn line leads the camera to the next, 0.9 s each | slide |
| 10 | Silhouette | Cutout at `brightness(0)` on accent, sentence along its edge. One per film | sub |
| 11 | Counter | Digits run about 1 s, a ring draws round them | tick, then hit |
| 12 | Giant number | Bigger than the person, in front of the legs or in perspective, scale 0.3 to 1 in 0.35 s | hit |
| 13 | Card carousel | Rounded card on black, headline crosses its edge, picture changes every 1.1-1.5 s | slide |
| 14 | Two-colour swap | Letters flip accent to black, or the word is replaced in place every 0.25-0.4 s | click |
| 15 | Break it | Word cracks in SVG pieces, or neon letters die, 0.3 s | object glass |
| 16 | The object | The named thing, large, doing one action: days crossed off, lid lifting, graph drawing | object |
| 17 | Message or call | Phone card slides in, text types | object phone, type |
| 18 | Place card | Name in neon or script over a halftone map or photo, 0.5-0.8 s each | whoosh |
| 19 | Poster grid | Three stacked panels, black condensed words, one picture | hit on the first |
| 20 | Halftone photo | Dot-screened picture, accent grid, slow push | slide |
| 21 | Pinned board | Photos and scraps on a wall, camera pushes to one | whoosh |
| 22 | Ring of cards | Cards circle the person in 3D, in front and behind | whoosh |
| 23 | Porthole | Person shrinks into a circle on black, words follow its rim | slide |
| 24 | Block dissolve | Accent silhouette breaks into squares and shows the person, 0-0.6 s. An opening | riser, short |

Exit: words leave with their scene, never one by one.

## Type

- **Hit:** extra-condensed heavy caps, one word, accent, thin light edge, dark extruded shadow.
- **Voice:** rounded or geometric sans, bold on curves, light for captions, white.
- **Feeling:** script or italic serif for one or two words.
- Three voices at most, two in a shot, one accent word in a phrase.
- The head may hide 15-30% of a word. If it no longer reads, move or stretch it.
- Keep words inside the middle 85%, unless a giant blurred one runs off on purpose.

## Transitions

0.08-0.25 s for a carried cut, 0.3-0.6 s when one scene turns into the next. No plain cuts: see "No felt cuts" in `video.md`. Three or four kinds per film.

| Kind | Use |
|---|---|
| Glide: the person stays, old words leave with blur as new ones come, the camera swings a little | Default |
| Slide: both scenes travel together like one long board | Into and out of a full-screen scene |
| Whip: move 15-25% with blur, both sides the same direction | A jump in energy, once or twice |
| White over-exposure falling to normal in 0.2 s | A new world |
| Accent wipe, soft edge, diagonal | Next list item |
| Orange film burn | Memory, humour |
| Halftone or blocks | Into posters |
| Push into a card until it fills the frame | Going into an example |

Alternate two framings of the person at cuts: full and 1.3x closer. This replaces a second camera.

## Grade

Darker, more contrast, colours pulled down except the accent; vignette, a little floor haze. Skin stays natural. A pale scene every few shots rests the eye.

## Sound

- Measured round 221 cuts: airy sound (above 9 kHz) rises 0.1 s before the cut, peaks on it or up to 0.1 s after at 3-5 dB over its surroundings, and is gone 0.3 s later. Low thump rises only 1-2 dB: most cuts get air, not a boom.
- In pauses the sound left sits 9-15 dB below the voice in most reels (M), peaks near voice level: music, effects and room together, not separable.
- Loudness: -14 LUFS, all nine (M).
- Music: one reel has a steady pulse every 0.52 s under the voice, the calm one cuts its montage exactly on a 0.54 s beat (M). The rest show no clear beat, so music under speech is a choice.
- About one effect for every 0.6-0.9 s, every one a different sound: strong on the payoffs, soft air on the joins, small details between. Repeats are what hurts, not the number: `sound.py mix --world` never uses a sound twice.
- `sound.py` holds the levels; keep them.

## Calm variant

For homes, food, fashion, travel, weddings, or a soft voice. Natural daylight grade. Real shots of 0.5-1.1 s, cut to music. One thin italic word on the chest per spoken word; at most three hit words, in a soft gradient, 40-85% wide. One or two gentle warps, few effects, long slow last shot, fade 0.8 s. The user must supply the shots of the place.

## End card

Sound and picture run 2.9-3.9 s past the last word (M). Picture goes dark in 0.3 s, name slides in with blur, mark lands above, contact line wipes in. Then hold still at least 1.5 s. Logo sound on the mark.

## What raw footage cannot give

The references also use generated scenes, props, several cameras and extra filming. Free replacements:

| They had | Use |
|---|---|
| Built or generated room | Person cut out on an accent, paper or black world, with a shadow |
| Props | SVG or CSS objects, drawn simply |
| Second camera | Two framings of the same shot |
| Extra shots | The user's photos; free-licence or public domain images, checked |
| Full-body poses | Only if filmed. Otherwise crop at the chest behind a card or the frame edge |

Do not fake a person's pose, clothes or place.

## A 30 second plan

| Time | Said | Shot |
|---|---|---|
| 0-2 | Surprising claim | 1, camera pulls back |
| 2-4 | Who it is about | 3, closer framing |
| 4-7 | The problem | 16, then 15 |
| 7-9 | "But" | Flash to a pale world, 14 |
| 9-15 | Three steps | 8, three times |
| 15-18 | The number | 11 into 12 |
| 18-21 | Honest line | 5, no effects |
| 21-24 | The answer | 2, biggest hit |
| 24-27 | What to do | 6 |
| 27-30 | Name | End card |

## Mistakes

- Every word big. If all shout, none does.
- An object that is not in the sentence.
- Type over the eyes or mouth, or a hit word hidden by the head.
- A cutout with a halo, no shadow, or a cut edge in open space.
- Late words, more than 0.3 s behind the voice.
- A new font or transition in every shot.
- Text on screen that nobody said, or a number the user did not give.
