# Posters, flyers and print

For a new poster, flyer, banner, menu, card or book cover, and for improving one that exists. The user's own words, prices and logo stay exactly as given.

## Start

1. Know the **size, where it hangs or gets seen, the one thing people should do, and whether it is printed or posted**. Missing: put your guess in the question (A3 upright for a wall, 1080 x 1350 for a feed). Venue, times and prices are never guessed: [VENUE].
2. **Show four small sketches, not four finished posters**: one picture with four numbered thumbnails, each a different idea, real headline, each poster about 600 px high. With a product or object also a different camera; with type only, a different way the words behave (overprinted, peeled, pressed, stacked). Make them in one HTML page and take a picture with the browser that is there (Chrome or Edge: `--headless --screenshot=sheet.png --window-size=1840,700 page.html`). At least one of the four has no picture and no trick, only type and space. The title must be the first thing read in all four, also in the quiet one. The user picks, or mixes two. Only the winner is built in full.
3. Build it large, look at it full size and as a thumbnail, do three rounds, then deliver.

## What makes one good

An AI-looking poster shouts from every corner: flames, gold, bursts, five badges, three fonts, a glossy button nobody can press.

1. **Look at the thing itself.** Material, shape, its best feature, who buys it, its name and when it is used. Write the idea as one sentence that would be false for a competitor.
2. **Keep the product true.** Same shape, colours, label and logo, letter for letter. Never invent a claim, price or award. If the photo is poor, say so and ask for a better one.
3. **One idea, one hero.** The hero and its type together fill fifty to seventy percent of the poster. Remove everything that does not serve it.
4. **One colour world** taken from the product: two to four colours, one accent.
5. **Type does the design.** Two families at most. The headline is enormous, cropped, behind the product or running up the side; the details are small and quiet. Few words: about fifteen in total for a product ad. Choose very condensed type for a tall space and very wide for a short one instead of stretching letters. Read the headline aloud once the product covers part of it: it must not have become another word.
6. **One light.** One direction, a real contact shadow, a reflection only if the surface would have one. Metal and glass show their surroundings: give them one large soft light, a white card and dark sides. A shadow on coloured ground is a darker, warmer version of that colour, never grey.
7. **Composition with tension.** Off centre, tilted, or breaking the edge on purpose, with one large empty area. Things either overlap clearly or leave a clear gap; edges that just touch look like mistakes. Keep a 6% margin on all four sides for anything that must be read.
8. **Finish.** Correct spelling, real contact details, 3 mm bleed and CMYK if printed, sharp at full size and readable as a thumbnail. Do at least three rounds, naming the worst thing each time.

The four sketches differ in idea and in camera (standing, lying, from above, at the surface), not in colour. Good starting families: huge type behind the object; quiet studio with one beam; editorial grid; the ingredient world around it; a cultural or printed style that belongs to the product.

Build the type, layout and colour as real editable layers (Illustrator, Figma or HTML). Words that catch light or shadow may live in the 3D scene if its source stays editable. No product photo: model it in 3D (Three.js or Blender) from real sizes, because CSS gradients look like clip art; for soft shadows average many renders with the light moved slightly. Use an image generator only for a background the user agreed to, never for the words or the product.

A finished poster can move: see `video.md`. Light crosses once, the product settles, the headline locks. Three to six seconds, clean loop. Choose the poster whose idea is already about time or change. Compare the first and last frames, and check that the middle really differs. For WhatsApp or a story: 1080 x 1920, MP4 (H.264), readable without sound, plus a still picture. Note: GSAP's `seek()` can skip `onUpdate`, so draw custom scenes from the animated value itself.

## Without a photo

Type, shapes, paper, cut-outs, a drawn or 3D object, or a pattern taken from the subject can carry a whole poster. That beats a weak stock picture. For an exhibition, concert or talk, make the *subject* visible in the letters or the layout itself (a print exhibition: overprinted inks; a sound night: type spaced like a rhythm).

## Packaging

Ask for the measured product (height, width, round or flat), how it is closed, and what the law wants on it (weight, ingredients, maker, date): the user supplies those words, never you. The printer supplies the cutting template; without one draw a simple flat layout and mark it "not for cutting". Design the front for two metres away, then show it wrapped on a plain 3D shape beside two neighbours on the shelf. Seams, folds and the curve hide the edges: keep words in the middle 60% of a round label.

## Files

- **HTML, Figma and most free tools give an RGB PDF.** Say so. For most digital and copy-shop printing that is accepted. When the printer asks for CMYK, make the final file in Illustrator (below) and have the printer's proof checked; colours like bright blue, green and pink get duller.
- Printed: 3 mm bleed on all sides, nothing important within 5 mm of the edge, pictures 300 dpi at final size (a picture 3000 px wide is sharp up to 25 cm). Count it, do not guess.
- Fonts: the sketches may use what is installed; the final uses fonts whose licence allows it (Google Fonts are fine), and you name them.
- Deliver: the editable original, a PDF for print, a PNG for sending.

## Illustrator

- Build in named layers: background, middle, subject, details, text. Keep live shapes where a teacher or printer needs to see them. Save AI, PDF and PNG.
- If a reference photo is given, match its real place, plants, light and perspective.
- Illustrator on Windows is driven by a script file, no extra program needed: write `work.jsx`, then in PowerShell `$ai = New-Object -ComObject Illustrator.Application; $ai.DoJavaScriptFile("C:\full\path\work.jsx")`. Export a PNG at the end of the script and look at it. Colours for print: `CMYKColor`, document made with `DocumentColorSpace.CMYK`. The skill `adobe-illustrator-scripting` has the commands.
- No Illustrator here? Make an SVG with real text and named groups; Illustrator opens it as editable layers.
