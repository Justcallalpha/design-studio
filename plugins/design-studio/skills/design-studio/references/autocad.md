# AutoCAD plans, and Blender from a plan

## AutoCAD 2D plans
- The questions stand in `brief.txt`: plot size, storeys, room sizes, wall thickness, door and window sizes, north, and whether sizes and names should show. Repeat unclear numbers back before drawing.
- Set up first: architectural units, the requested precision and insertion scale, then limits (for example 0,0 to 100',100') and zoom all.
- Separate layers with clear colours: outer walls, inner walls, doors, windows, stairs, furniture, dimensions, text. Keep dimensions and text on their own layers so they can be turned off.
- Each room and wall should select on its own. Do not join everything into one long line. Close gaps, and remove duplicates and overlaps.
- Check with numbers: rooms plus walls must add up to the outside size, doors must swing clear, stairs must line up between floors.
- Deliver a DXF in the units of the plan, one in metres for Blender, and a picture, named so they cannot be mixed up, one set for each floor. DWG and a PDF to scale come from AutoCAD (below); without it, say that they are missing.
- This is a design drawing. Structure and safety need a qualified engineer.

### How to draw it

**`python scripts/plan.py plan.json out`** turns rooms, doors and windows into `out.dxf` (opens in AutoCAD, every wall its own object, layers, sizes, names), `out.png` to look at, and checks the numbers: do rooms and walls add up, do rooms overlap, does every room have a door, does a door stand outside its wall. `-h` shows the format. It needs no AutoCAD. Show the picture first, then deliver.

- **A sketch, photo or PDF of a plan:** read the written sizes first; they win over what the picture looks like. List every size as read, worked out, or guessed, and ask about the guessed ones in one message. Then plan.json. A size that contradicts another is named, never quietly chosen.
- **A DWG they already have:** ask for "Save as DXF", or do it through AutoCAD itself in PowerShell (`$a = New-Object -ComObject AutoCAD.Application; $d = $a.Documents.Open("C:\full\path.dwg"); $d.SaveAs("C:\full\path.dxf", 61)`; 61 = DXF 2013). Always work on a copy. Python's `ezdxf` reads and changes the DXF: list layers and counts before and after, so nothing gets lost.
- **DWG at the end:** the same way back (`SaveAs` with 60 = DWG 2013). Without AutoCAD the DXF is the deliverable; say so.
- Commands the course requires (LINE, OFFSET, TRIM, HATCH ...): give the drawing *and* the short list of steps by hand, so the student can do and explain it.

## Blender from a plan
- Import the DXF at true scale, set units, and snap walls to the plan. Merged points, no hidden inner faces. Keep each wall and each floor a separate object that selects on its own, unless one joined shell is wanted.
- Look for flicker where two faces share one plane, and move one apart. Ask which Blender version will open the file and save for it.
- Name collections by room. Bevel visible edges slightly unless the brief wants plain shapes.
- Use free textures from Poly Haven or ambientCG, sized to real-world scale. Pack them into the file.
- Test renders small and fast first. Check scale with a 1.7 m figure, then light, then materials, then the final render.
- Use `blender`, `blender-modeling` and `blender-materials` if available.
