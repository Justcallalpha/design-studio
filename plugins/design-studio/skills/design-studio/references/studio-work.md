# Studio work beyond websites

For every job: read the brief twice, list its exact sizes, counts, tools and file formats, and check the result against that list at the end.
Keep editable originals. Deliver one clearly named folder, with only final files in it and a one-line note on what each file is for.

## Coursework
- Ask for the brief, marking points, deadline and level. Match the level of the course: offer a simpler version if the polished one goes past what was taught.
- Follow the teacher's required tools and method, even when another way is faster. Say plainly if a required tool cannot be driven by script, and guide the user through that part.
- Check what the course allows for AI help. Do not disguise how work was made or invent process evidence.
- Add a short plain-English walkthrough of the steps and choices so the user can learn it and explain it.

## Logo and brand guide
- Start with the name, meaning, audience and three words for its character. Sketch five different ideas in black first. Colour comes after the choice.
- Deliver SVG with real shapes, plus PNG. Test at 16 and 24 px, enlarged so you can see the pixels, on black, on white and on a photo. Leave room in the SVG viewBox below the baseline, because round letters dip under it and get cut.
- Usual guide pages: cover, meaning and vision, primary and secondary logo, tertiary logo and mark, colour versions (full, single colour, white), palette with HEX, RGB and CMYK, typefaces, then use on real items.
- Feminine and premium does not have to mean pink script and generic flowers. Draw curves from the product itself.
- Use free fonts with a licence that allows the use. If a requested font is paid, suggest the closest free one.

## Slides
- Ask which program will open them and keep the text editable. One idea per slide, large type, strong pictures, the same margins throughout.
- Export a PDF too and look at every slide. No PowerPoint or LibreOffice here? Read the file back, redraw it from the stored positions, and say plainly that it was not seen in PowerPoint. Put any fonts it needs in a folder beside the deck.

## Poster and Illustrator
- Confirm paper size, bleed, colour mode and required tools. Print work: CMYK, 3 mm bleed, 300 dpi images.
- Build in named layers: background, middle, subject, details, text. Keep live shapes where the marker needs to see them.
- If a reference photo is given, match its real place, plants, light and perspective. Do not swap in a generic scene.
- Use `adobe-illustrator-scripting` or `flue` if available. Save AI, PDF and PNG.

## Figma
- Use the exact frame size given. Name every layer by its job, keep each element separately editable, and use auto layout, components, colour and text styles.
- For scrolling screens, keep the frame at the given size, let content run longer, clip it, set vertical scrolling and fix the header.
- Load `figma-use` before writing to a file and `figma-generate-design` for full screens. The Figma app must be connected by the user, and free plans have a small call limit, so plan first and write in a few large batches.
- Before deleting or replacing frames, save a copy. To share, give the link or a saved .fig file.
- Recreating a known site for practice is fine. Label it as a study and do not publish it as the real service.

## AutoCAD 2D plans
- Ask for plot size, storeys, room sizes, wall thickness, door and window sizes, north, and whether sizes and names should show. Repeat unclear numbers back before drawing.
- Set up first: architectural units, the requested precision and insertion scale, then limits (for example 0,0 to 100',100') and zoom all.
- Separate layers with clear colours: outer walls, inner walls, doors, windows, stairs, furniture, dimensions, text. Keep dimensions and text on their own layers so they can be turned off.
- Each room and wall should select on its own. Do not join everything into one long line. Close gaps, and remove duplicates and overlaps.
- Check with numbers: rooms plus walls must add up to the outside size, doors must swing clear, stairs must line up between floors.
- Deliver DWG for editing, DXF for Blender in metres and for AutoCAD in feet, named so they cannot be mixed up (one per floor, or merged if asked) and a PDF for viewing. Use `autocad-dwg-redraw` for drawings and `autocad-image-redraw` for sketches or photos.
- This is a design drawing. Structure and safety need a qualified engineer.

## Blender from a plan
- Import the DXF at true scale, set units, and snap walls to the plan. Merged points, no hidden inner faces. Keep each wall and each floor a separate object that selects on its own, unless one joined shell is wanted.
- Look for flicker where two faces share one plane, and move one apart. Ask which Blender version will open the file and save for it.
- Name collections by room. Bevel visible edges slightly unless the brief wants plain shapes.
- Use free textures from Poly Haven or ambientCG, sized to real-world scale. Pack them into the file.
- Test renders small and fast first. Check scale with a 1.7 m figure, then light, then materials, then the final render.
- Use `blender`, `blender-modeling` and `blender-materials` if available.

## Portfolio
- Lead with the three strongest projects. For each: the problem, the user's own role, two or three decisions, the result.
- Show real screens, drawings and renders. State team or AI help honestly. No skill bars, invented clients or fake numbers.
- Test on a phone first, because that is where links get opened. Ask before showing a phone number, address or CV.

## Office documents
- Use the Word, PowerPoint, Excel or PDF skill. Match the organisation's template if there is one. Check page breaks, spelling and names, then deliver the requested format.
