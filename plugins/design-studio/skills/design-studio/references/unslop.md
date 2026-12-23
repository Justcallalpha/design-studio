# Un-slop: from AI-looking to designed

For: "this looks AI", "make this poster premium", "fix this site". Fix the craft and keep what it says.

## Which skill

- **Unslop** (`/unslop`): an existing website, app or dashboard. Main tool. Audit, direction, nine passes. Credit its author, Damir Sokolovsky, if any of it is copied.
  It comes with Design Studio. If it is missing, ask the user to run the installer again.
- **frontend-design**: anything new, and the first screen of a rebuild.
- **Impeccable**: critique, polish and audit once the design has a direction.
- **Hallmark**: only when the user names it. Run one of these at a time; stacked, they undo each other.
- Words that sound like AI: `/humanizer` if installed, otherwise rewrite plainly.

First list what is wrong, where, in one line each. If little is wrong, say so and stop. Show the audit and direction, wait for yes, then fix spacing → colour → icons → words → type → layout → details → image → motion.

## The signs

Purple-blue gradients, glow, glass on everything. Emoji or sparkle icons. Small spaced capitals above every heading. Three equal cards. Pills everywhere. Centred everything. "Unlock, elevate, seamless". Invented figures and reviews. Fake "AI insights". Every block fading up. One radius and one shadow for all things. Cream background with a serif and terracotta: that is the new default, so it needs a reason too.

Clean is not the finish. If another company's logo would fit just as well, it needs one idea only this subject could have.

## Posters

An AI-looking poster shouts from every corner: flames, gold, bursts, five badges, three fonts, a glossy button nobody can press.

1. **Look at the thing itself.** Material, shape, its best feature, who buys it, its name and when it is used. Write the idea as one sentence that would be false for a competitor.
2. **Keep the product true.** Same shape, colours, label and logo, letter for letter. Never invent a claim, price or award. If the photo is poor, say so and ask for a better one.
3. **One idea, one hero.** The hero and its type together fill fifty to seventy percent of the poster. Remove everything that does not serve it.
4. **One colour world** taken from the product: two to four colours, one accent.
5. **Type does the design.** Two families at most. The headline is enormous, cropped, behind the product or running up the side; the details are small and quiet. Few words: about fifteen in total for a product ad. Choose very condensed type for a tall space and very wide for a short one instead of stretching letters. Read the headline aloud once the product covers part of it: it must not have become another word.
6. **One light.** One direction, a real contact shadow, a reflection only if the surface would have one. Metal and glass show their surroundings: give them one large soft light, a white card and dark sides. A shadow on coloured ground is a darker, warmer version of that colour, never grey.
7. **Composition with tension.** Off centre, tilted, or breaking the edge on purpose, with one large empty area. Things either overlap clearly or leave a clear gap; edges that just touch look like mistakes. Keep a 6% margin on all four sides for anything that must be read.
8. **Finish.** Correct spelling, real contact details, 3 mm bleed and CMYK if printed, sharp at full size and readable as a thumbnail. Do at least three rounds, naming the worst thing each time.

Give four that differ in idea and in camera (standing, lying, from above, at the surface), not in colour. Good starting families: huge type behind the object; quiet studio with one beam; editorial grid; the ingredient world around it; a cultural or printed style that belongs to the product.

Build the type, layout and colour as real editable layers (Illustrator, Figma or HTML). Words that catch light or shadow may live in the 3D scene if its source stays editable. No product photo: model it in 3D (Three.js or Blender) from real sizes, because CSS gradients look like clip art; for soft shadows average many renders with the light moved slightly. Use an image generator only for a background the user agreed to, never for the words or the product.

A finished poster can move: see `video.md`. Light crosses once, the product settles, the headline locks. Three to six seconds, clean loop. Choose the poster whose idea is already about time or change. Compare the first and last frames, and check that the middle really differs: GSAP's `seek()` can skip `onUpdate`, so draw custom scenes from the animated value itself.
