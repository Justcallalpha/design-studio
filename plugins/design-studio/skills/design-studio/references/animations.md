# Animation library

Choose by what the moment needs to say, not by what looks impressive.
**Budget per project: one signature, three to five supporting, quiet feedback on every control.**

How to read the "Build" column:
- `Kit.x` is finished code in `assets/motion-kit.js`. Markup is in `assets/gallery.html`, except `Kit.scrub(el, (p) => {…}, {from: 1, to: 0})`, where p runs 0 to 1 as `el` crosses the screen.
- **Recipe** means write it with the kit's `Spring`, `drag`, `scrub` and `flip`, following the note.
- **GSAP** means load the matching `gsap-*` skill. GSAP and its plugins are free to use on websites.
- **GL** means a WebGL shader. One per page, capped pixel ratio, paused off screen, still image as fallback.

## Good combinations

| Project | Signature | Supporting |
|---|---|---|
| Shop | Card to page | Fly to bag, dynamic island cart, filter glide, rolling total |
| Luxury or perfume brand | Light passing over the product (GL) | Masked headline, slow image parallax, mask reveal |
| Portfolio | Image handoff between list and project | Hover image preview, stacking cards, masked headline |
| Food ordering | Dish card to sheet | Dynamic island cart, swipe row, button to progress |
| Phone app | A navigation idea built on drag | Bottom sheet, tab pill, toggle squash, toast stack |
| Dashboard | Chart draws and morphs between ranges | Rolling number, tab pill, skeleton handoff |
| Event or invitation | Envelope or curtain opening | Queued reveal, countdown flip, gentle particles |
| Fashion or closet | Swipe deck or garment rail | Before and after, velocity tilt, card to page |

## 1. Touch and buttons

| Effect | Use it for | Build |
|---|---|---|
| Press squash | Every button | `Kit.press` |
| Magnetic pull | One main button | `Kit.magnetic` plus press for touch |
| Hold to confirm | Delete, pay, send | `Kit.hold` |
| Slide to commit | One serious action | `Kit.slideCommit` |
| Button to progress | Save, upload, order | `Kit.progress` |
| Button to panel | Small form growing from its button | `Kit.morph` with a small panel |
| Directional fill | Text links, large buttons | Recipe: circle scales from the point the pointer entered |
| Icon swap | Play and pause, copy and tick | Recipe: cross-fade with 4 px blur and scale .8 |
| Label roll | Navigation links | Recipe: two stacked copies in a mask, move up 100% |
| Liquid fill | Like, favourite, goal reached | Recipe: a wave path rises inside the icon's clip-path, tilts with a spring, then settles flat |
| Burst | Like, favourite, finished | Recipe: 8 to 12 shapes with the Web Animations API, once |
| Elastic pulse | Attention after an error or change | Recipe: spring scale with starting speed, never loops |
| Changing bullet glyph | Between two short words | Recipe: a small shape between the words morphs square to diamond to line to dot, slowly, on a loop |
| Ripple from touch | Large tappable tiles | Recipe: circle from the touch point, fades in 400 ms |
| Liquid button | One playful brand button | Recipe: SVG blob edge driven by two springs |
| Sling button | Playful send or launch | Recipe: pull back with rubber band, release with stored speed |
| Fuse or timer edge | Undo time running out | Recipe: stroke-dashoffset around the button |
| Pointer becomes the highlight | Small text menus on desktop | Recipe: a dot follows with a spring, takes the link's box on hover, gives it back on leave |
| Pill opens to a note | Product features, short answers | `Kit.flip`: the pill grows into a card, the others make room, the picture beside it changes |
| Arrow leaves and returns | Links and buttons with an arrow | Recipe: arrow exits in its own direction while a copy enters from behind, both clipped |
| Glow under the button | One main call to action | Recipe: blurred colour patch behind the lower edge, follows pointer x with a spring, fades out on leave |

## 2. Controls and forms

| Effect | Use it for | Build |
|---|---|---|
| Toggle squash | Settings | `Kit.toggle` |
| Tab pill glide | Two to five views | `Kit.tabs` |
| Elastic slider | Volume, budget, size | `Kit.slider` |
| Before and after | Edits, renders, retouching | `Kit.compare` |
| Jelly radio | Short choices | Recipe: dot travels between options and stretches with speed |
| Drawn checkbox | Lists, consent | Recipe: tick path drawn in 180 ms, box squashes |
| Floating label | Short forms | Recipe: label scales and moves, input never shifts |
| Error nudge | Wrong input | Recipe: one small shake, then a message that stays |
| Password unveil | Password field | Recipe: characters uncover left to right with clip-path |
| Code slots | One-time code | Recipe: active slot highlight glides, digits pop in |
| Step form | Long forms | Recipe: next step slides in travel direction, height handled with `Kit.flip` |
| Time wheel | Time, size, quantity | Recipe: drag with projection, snap, rotateX by distance |
| Dial | Temperature, mood, range | Recipe: angle from pointer, spring to nearest mark |
| Trim range | Dates, price, video | Recipe: two handles that push each other |
| Star rating peek | Reviews | Recipe: stars fill under the finger, settle on release |
| Voice pill | Recording | Recipe: bars scaleY from sound level, pill grows from the mic |
| Form that writes a summary | Enquiries, orders | Recipe: one question at a time; each answer also appears in a card beside it |
| Rules that tick off | New password | Recipe: rules tick as they are met, a bar fills in parts, text says what is missing |
| Own select | Short choice lists | Recipe: `Kit.menu` over a real select; many choices stay open and show a count |
| Date to events | Venues, classes | Recipe: chosen day glides like a tab pill, matching cards slide in the time direction |
| Add becomes a stepper | Cart, tickets, guests | Recipe: Add widens into minus, number, plus; the number rolls; back to Add at zero |
| Live search | Shops, help pages | `Kit.flip` on results, matches marked, count announced, nothing moves while typing fast |
| Search that suggests | Empty search field | Recipe: example searches change every 3 s, stop on focus. Use a real label too |
| Chips gather into a summary | Shop and catalogue filters | Recipe: a chosen chip glides into one dark summary pill with a live result count and "Clear all"; the rest close the gap with `Kit.flip` |
| Ruler slider with a bend | Amount, price, length | Recipe: tick ruler under an SVG line that bulges beneath the handle, deeper with drag speed, springs flat on release |

## 3. Navigation and menus

| Effect | Use it for | Build |
|---|---|---|
| Origin-aware menu | Any dropdown | `Kit.menu`. No `Kit.press` on the same button: the menu would measure it while squashed |
| Search expand | Tight headers | `Kit.search` |
| Dock magnify | Desktop-style navigation | `Kit.dock` |
| Dynamic island | Cart, player, live status | `Kit.island` |
| Hide on scroll header | Long pages | Recipe: translateY by direction, returns at once on scroll up |
| Shrinking header | Brand sites | `Kit.scrub`, scale the logo only |
| Mega menu with direction | Large shops | Recipe: panel content slides toward the item hovered, plus a safe triangle |
| Full-screen menu | Portfolios, fashion | Recipe: clip-path opens from the button, links rise in a queue |
| Drawer with levels | Phone shops | Recipe: next level pushes, previous moves 25% back |
| Bubble menu | Playful phone app | Recipe: items spring out along an arc from the button |
| Gooey navigation | Playful brand | Recipe: SVG blur and contrast filter on blobs only, never on text |
| Expanding bottom bar | Phone app | `Kit.island` anchored to the bottom |
| Chapter rail | Long stories | `Kit.scrub`, marks grow near the current section |
| Command menu | Tools, dashboards | Recipe: appears in 120 ms, no list animation while typing |
| Theme circle | Light and dark | `Kit.circle` |
| Section pill | Long pages on phones | Recipe: a small fixed pill rolls to the current section name, tap opens all of them |
| Bar grows into menu | Small sites | `Kit.island`: width first, then height, links rise in a queue, same way back |
| Contents that follow | Articles | Recipe: IntersectionObserver marks the current heading, marker glides between lines |
| Outline focus ring | Text navigation, tab bars | Recipe: a thin rectangle outline glides between words as the pointer or selection moves, no fill behind it |
| Wheel icon opens menu | Compact nav, phone apps | Recipe: a round icon turns and unfolds into a vertical list of links; turns back to close |
| Reading progress | Articles, case studies | CSS `animation-timeline: scroll()` or `Kit.scrub`: thin line or ring near the edge |
| Warm tooltips | Icon toolbars | Recipe: first one waits 500 ms, its neighbours open at once and glide while still warm |
| Bending highlight in a list | Big vertical menus | Recipe: a solid bar springs between rows; its top and bottom edges curve with the spring's speed (SVG path or clip-path), flat at rest; text flips colour under it |
| Page overview zoom-out | Portfolio or small-site navigation | Recipe: current page scales into a thumbnail beside the others; choosing one grows it back to full screen |
| Header becomes floating pill | Long landing pages | Recipe: past the hero, the full-width header narrows into a centred pill (FLIP or clip-path), widens again at the top |

## 4. Panels, cards and lists

| Effect | Use it for | Build |
|---|---|---|
| Card to page | Product, project, story | `Kit.morph` for a page shaped like its card (phones). Wide page: open a clip-path from the card's rectangle and move the picture and title separately with `Kit.Spring` |
| Bottom sheet | Details, filters, cart | `Kit.sheet` |
| Swipe deck | Looks, reviews, study cards | `Kit.deck` |
| Swipe row | Inbox, cart lines | `Kit.swipeRow` |
| Toast stack | Saved, sent, undone | `Kit.toast` |
| Accordion | Questions, specs | `Kit.accordion` |
| Layout glide | Sort, filter, reorder | `Kit.flip`. Items that leave vanish at once, so fade a copy out where they stood |
| Grid and list switch | Catalogues | `Kit.flip`, change the class inside it |
| Tilt with glare | Product, ticket, pass | `Kit.tilt` |
| Velocity tilt | Things being dragged | Recipe: rotate by drag speed / 60, cap 12 degrees |
| Spotlight border | Pricing, features | `Kit.spotlight` |
| Icon enlarges in a tab bar | Five or fewer modes | Recipe: the chosen icon scales up and shows its label, the rest shrink and dim |
| Card flip | Two real sides | Recipe: rotateY spring, drag to turn, hidden side inert |
| Card fan | Hand of options | Recipe: rotate about a point below, hovered card rises |
| Expanding strip | Four to six pictures | `Kit.flip` with flex-basis changed inside it |
| Stack to grid | Photo piles | `Kit.flip` from piled to grid positions |
| Drag to reorder | Personal lists | Recipe: lifted item follows 1:1, others move with `Kit.flip` |
| Folder open | Files, collections | Recipe: front flap rotateX, papers rise in a queue |
| Ticket tear | Bookings, coupons | Recipe: drag past the notch, halves separate with speed |
| Torn edge reveal | Rugged, outdoor, handmade brands | Recipe: the picture grows out from behind an irregular torn-paper mask, never a straight edge |
| Sticker peel | Playful brand | Recipe: clip-path fold line plus a mirrored back side |
| Pull to refresh | Phone feeds | Recipe: rubber band, brand shape draws with distance |
| Folder tabs | Services, chapters | Recipe: tabs overlap like dividers, the chosen panel comes to the front in its own colour |
| Searchable questions | Long help pages | `Kit.accordion` plus `Kit.flip`; matches open by themselves |
| Quote change by line | Reviews | Recipe: lines leave up and enter from below, 40 ms apart, card height with `Kit.flip` |
| Collage focus | Five to ten photos | Recipe: chosen photo grows, neighbours move away by distance. Tap on phones |
| List and map together | Shops, offices | Recipe: choosing a row moves the map, choosing a pin scrolls the list. MapLibre is free |
| Scatter settles to grid | Catalogues, team pages | `Kit.flip` from scattered, randomly turned positions to a neat grid as the section arrives |
| Plan compare swap | Pricing, memberships | Recipe: the chosen plan card grows and takes the brand colour, the rest shrink and grey, a toggle above switches the set |
| Side panel | Product details, cart on wide screens | Recipe: panel slides in with a spring, page behind dims and moves 3%; becomes `Kit.sheet` on phones |
| Logos take turns | Clients, partners | Recipe: fixed grid, one cell at a time swaps with a short blur; never two neighbours together |
| Steps that advance themselves | Process, features | Recipe: numbered list, a line beside the current step fills with time, its picture cross-fades; tap to choose, pause on hover and off screen |
| Linked panels pull apart | Membership cards, staged info | Recipe: stacked cards joined by gooey necks (SVG goo filter on the shapes only); they separate and rejoin on tap or scroll |
| Column opens to full screen | Three to five categories or services | Recipe: each column reveals its own picture on hover or tap; choosing it widens clip-path to the whole stage, then title and text enter |

## 5. Text

Use one text effect per page. Reading text never animates letter by letter.

| Effect | Use it for | Build |
|---|---|---|
| Masked headline | Main headline | `Kit.split` |
| Scramble | Short technical label | `Kit.scramble` |
| Rolling number | Totals, prices, stats, but not one that changes more than once a second | `Kit.odometer` |
| Word swap | One changing word | Recipe: old word leaves up, new one enters, width moved with `Kit.flip` |
| Reading highlight | One strong paragraph | `Kit.scrub`, word opacity .2 to 1 |
| Marker highlight | Key phrase | Recipe: background-size 0 to 100% once |
| Underline draw | Links | Recipe: scaleX, enters left, leaves right |
| Text behind subject | Portrait or product hero | Recipe: cut-out image above the text layer |
| Variable weight wave | Type-led brand | Recipe: font weight by pointer distance, short words only |
| Text on a path | Badge, seal | Recipe: SVG textPath, slow turn, pauses off screen |
| Split flap | Travel, countdown | Recipe: two halves rotateX, 60 ms each |
| Line shine | Status label | Recipe: moving gradient mask, one pass |
| Zoom through letter | Film-like opening | `Kit.scrub`, scale from inside a letter, then show the scene |
| Picture inside headline | Fashion, food | Recipe: inline image grows from zero width with clip-path |
| Letters part | Dramatic opening | `Kit.scrub`, two halves move apart to show an image |
| Wave fill text | One strong statement, once | Recipe: a diagonal band of colour sweeps once across the line and fills it permanently as it passes |
| Colour wave reading | One statement | `Kit.scrub`: a coloured edge three to five letters wide passes, then the text settles |
| Hand-drawn circle | One word that matters | `rough-notation` (MIT) or a drawn SVG path with uneven ends, once |
| Block passes over text | Short bold lines | Recipe: a solid bar grows over the line, text appears underneath, bar leaves the other side |
| Type leans with speed | Sport, cars | Recipe: variable font weight and slant from smoothed scroll speed, back to normal at rest |
| Typed line that rewrites | One changing ending of a headline | Recipe: type, pause, delete, type the next; reserve the height, give screen readers one static sentence |
| Letters pop in | Short playful headlines | Recipe: split letters, each springs from scale .6 and 0 opacity, 30 ms apart, once |
| Folding lines | Short headline or product names | `Kit.scrub` or once: each line rotateX from 90 degrees at its top edge with perspective, a soft shade while folded |
| Emphasis takes turns | A short slogan | Recipe: the dark tone moves from one word group to the other while the rest stays grey; two or three turns, then rest |
| Focus-pull reading | One short paragraph | `Kit.scrub`: words start soft and sharpen one by one. Cross-fade from a blurred copy, do not animate blur |
| Word roller | A list of things beside one fixed phrase | `Kit.scrub` or a slow timer: words move in a masked column, the centre one solid, neighbours faded |
| Name stream settles on one | Cities, clients, members | Recipe: a paragraph of names rolls upward with blur and fade at its edges, then all but one dim away and its detail and photo appear |

## 6. Scroll stories

Never slow, block or take over the user's scrolling. Works the same with a finger.

| Effect | Use it for | Build |
|---|---|---|
| Queued reveal | Lists, sections | `Kit.reveal`, not on everything |
| Stacking cards | Case studies, steps | `Kit.stack` |
| Velocity marquee | One line per page | `Kit.marquee` |
| Velocity clip reveal | Sport, speed, cars | Recipe: the picture reveals through a skewed clip-path; skew angle follows scroll speed and flattens at rest |
| Phrase and photo strip | Journals, lookbooks | Recipe: alternating text-and-photo tiles scroll sideways together, slower than a marquee, one idea per tile |
| Mask reveal | Large photos | `Kit.scrub` with clip-path inset 12% to 0 |
| Window to full screen | Hero video or photo | `Kit.scrub`, clip-path opens to the edges |
| Gentle parallax | Photo sections | `Kit.scrub`, 6 to 10% inside a clipped frame |
| Sticky product story | Three to five features | CSS sticky, product changes with progress |
| Horizontal chapter | One gallery | GSAP ScrollTrigger; plain swipe row on phones |
| Image sequence | Product turning | Canvas, decode ahead, under 60 frames on phones |
| Line drawn along a path | Process, journey | `Kit.scrub` with stroke-dashoffset |
| Step timeline | History, how it works | `Kit.scrub`, fill line plus active step |
| Column drift | Photo walls | `Kit.scrub`, columns in opposite directions, 5% |
| Curtain footer | Page ending | CSS sticky footer under the page |
| Colour room change | Collections | Recipe: background cross-fade when a section owns the centre |
| 3D card tunnel | Event, gallery | Recipe: perspective with translateZ by progress |
| Dome or globe gallery | Large archives | GL or CSS 3D, drag with momentum |
| Page bends with speed | Photo grids | GL, or CSS skew under 3 degrees: rows curve while scrolling, flat at rest |
| Curved section edge | Between two scenes | `Kit.scrub`: clip-path ellipse flattens as the section arrives |
| Pictures come toward you | Opening of a gallery | Recipe: translateZ by progress, blur only when very near, the middle stays clear for words |
| Focus travels in depth | Selected work | Recipe: next picture comes sharp from behind while the last leaves blurred. Animate opacity of a ready blurred copy, not blur |
| Picture stays, words pass | Features, steps | CSS sticky picture; cross-fade when a text owns the centre |
| Floating name bubbles | Team, credits, testimonials | Recipe: round portraits drift slowly and loop; the name label cross-fades to match whichever is nearest the centre |
| Orbiting stat ring | A count with its parts | Recipe: small icons sit in a ring around a number; turning the ring brings one to the top and updates the number |
| Year or season line | Changelog, history | Recipe: a line of years or seasons, a dot marks the current one and glides when it changes |
| Cards dropped on a pile | Services, steps | Recipe: `Kit.stack` with a small different turn for each, one soft bounce |
| Scroll on to the next | Case studies | Recipe: a ring fills while the user keeps scrolling at the end, then `Kit.morph` to the next page. Always add a normal link |
| Screen lifts to face you | App or dashboard picture | `Kit.scrub`: rotateX from 25 degrees to 0 while it grows to full width |
| Curtain or doors | Openings, invitations | `Kit.scrub` or one tap: two halves part and the scene behind settles from 1.08 to 1 |
| Noise edge reveal | Mist, torn paper, ink, water | GL: one noise mask with a moving threshold; soft edge is mist, hard edge is paper |
| Huge name at the end | Footer | Recipe: brand name fills the full width and rises slowly as the footer arrives |
| Words open around a picture | Brand statement | `Kit.scrub`: the two halves of a centred paragraph move apart and settle on both sides of a fixed picture |
| Things cross the headline | Product names, big numbers | `Kit.scrub`: a few small cut-out objects pass the huge words at different speeds, some in front and some behind |
| Project wheel | Portfolio index | Recipe: names sit on a curve and turn with scroll or drag, the one at centre swaps the large picture. Keep plain links |
| Loose pictures drifting past | Gallery intro, lookbook | `Kit.scrub`: scattered pictures of different sizes rise at different speeds, smaller ones slower |

## 7. Pictures, galleries and pointer

| Effect | Use it for | Build |
|---|---|---|
| Fly to bag | Add to cart | `Kit.fly` |
| Momentum slider | Products, reviews | `smooothy` (MIT), or `drag` plus `project` |
| Parallax slider | Editorial photos | smooothy, image moves 12% inside its frame |
| Arc or fan slider | Covers, posters | Recipe: rotate about a far centre by slide position |
| Depth carousel | Five to nine items | Recipe: translateZ and rotateY by distance from centre |
| Endless canvas | Big photo collections | Recipe: drag both ways, wrap tiles, load near ones |
| Hover image preview | Text lists | Recipe: image follows with a spring; on touch show it in the row |
| Image handoff | List to project | `Kit.morph` or View Transitions |
| Image trail | One playful hero | Recipe: reuse 6 images, spawn by distance, not time |
| Zoom in place | Products, art | `Kit.morph`, pinch and pan with `drag` |
| Glass magnifier | Fabric, detail, maps | `Kit.glass` on a draggable lens |
| Pixel or dither reveal | Games, tech, retro | Canvas at low size scaled up, once |
| Ripple picture | One hero photo | GL: displacement from pointer speed |
| Custom pointer | Creative portfolio only | Recipe: label near the real cursor; keep the real cursor |
| Hotspot tour | Products, rooms | Recipe: pins queue in, card grows from its pin |
| Bending strip | Four to seven covers | Recipe: chosen panel widens with a spring; edges curve by the spring's speed, straight at rest |
| Ring of pictures | Small collections | Recipe: pictures build a circle one by one, drag turns it with momentum |
| Overlapping carousel | Three to six covers | Recipe: neighbours sit behind, slightly turned, swap order at the halfway point |
| Curved ends slider | Travel, film | GL: slides stretch only near the screen edges |
| Broken blocks under pointer | Music, tech | GL: blocks near the pointer shift by its speed, then return |
| Light follows pointer | Product launch | Recipe: dark and lit renders of the same picture, soft mask at the pointer; moves by itself on phones |
| Stamp stickers | Playful brand | Recipe: each click places the next sticker with a small turn and squash, at most eight |
| Pointer draws a line | Creative portfolio | Canvas: smoothed line that thins and fades in one second, only while moving |
| Logos on a wave | Clients, partners | `Kit.marquee` with y from a slow sine of x; drag to push it |
| Icon inline with text | A sentence naming several things | Recipe: a small icon sits on the text baseline and swaps as the subject of the sentence changes |
| Rolling credits highlight | Team pages, thank-yous | Recipe: columns of small names, one highlighted at a time in a travelling pattern, never random |
| Voice message bubble | Chat, voice notes | Recipe: a waveform animates while "playing", a timestamp sits beside it, bars are still at rest |
| Photo sphere | Testimonials, quotes, team | Recipe: many small square photos placed on a sphere that turns slowly and pauses on hover |
| Drawn figure wakes up | Team, children, games | Rive or Lottie, one short reaction on hover or tap, still otherwise |
| List drives the backdrop | Projects, places | Recipe: chosen name brightens, full-screen picture behind cross-fades. Load neighbours first |
| Story bars | Three to six full-screen pictures | Recipe: thin bars fill with time, hold to pause, tap the sides to move; stop for reduced motion |
| Photos in shapes | Playful or organic brands | CSS `mask` or clip-path with one family of shapes; corners change slightly with scroll |
| Own video player | Brand film | Recipe: big play button shrinks into the bar, controls hide after 2 s, film shrinks to a corner when scrolled past. Keep keyboard control and captions |
| Globe with places | Offices, shipping, travel | `cobe` (MIT, small): dots, markers, drag to turn; also list the places as text |
| Opposite slide change | Fashion, sport slideshows | Recipe: full-screen picture and small framed picture wipe vertically in opposite directions, title and number roll with them |
| Paint to reveal | One hero picture, art, travel | Canvas: pointer or finger lays soft blobs into a mask that joins like liquid and slowly closes again; offer a button that shows it all |
| Pictures breathe around a headline | Quiet editorial hero | Recipe: a few small pictures fade and blur in and out at fixed spots around still text, never over it, two or three visible |
| Marquee bumps under the pointer | Product strips | `Kit.marquee` plus a spring per tile: lift by closeness to the pointer, settle after it passes |
| Next picture rises over | Small showcase slider | Recipe: the new picture slides up over the old, which shrinks slightly; a counter and dashes show the place |
| Staircase strip | Lookbook, series | Recipe: neighbouring pictures share a baseline with rising heights; arrows or drag shift one step and heights spring to their new place |
| Picture made of dots | Art, culture, tech hero | Canvas: sample the image on a grid and draw dots sized by brightness; dots near the pointer grow or take colour |
| Picture helix | Large showcase | CSS 3D: tiles placed by angle and height on a spiral that turns with drag or scroll; far tiles dimmed |
| Colour-split glitch screen | Music, games, night events | GL: offset the red and blue channels and shift thin slices briefly near the pointer, under a slight screen curve. No flashing |
| Bubble cluster filter | Categories, clubs, team | Recipe: circles of mixed size packed by a simple collision loop; changing category shrinks the old out and springs the new in |
| Circles stretch with drag | Product or category row | Recipe: round pictures elongate along the drag direction by speed, round again at rest |
| Tracking boxes on footage | Sport, tech, data brands | Canvas over video: thin boxes with small labels follow points, joined by lines; follow the pointer or set keyframes |
| Stream of cards along an arc | Journal, season recap | Recipe: scroll moves cards along a curve from tiny and far to large and near, headline stays still in the middle |
| Score dots on rails | Survey results by year | Recipe: numbered circles on vertical tracks spring to new heights when the year changes, numbers count with them |
| Focus follows pointer | One still life or product photo | Recipe: a blurred copy on top with a soft radial mask hole at the pointer, so only that spot is sharp; scroll-driven on touch |

## 8. Loading, waiting and change

| Effect | Use it for | Build |
|---|---|---|
| Skeleton handoff | Loading content | `Kit.skeleton` |
| Logo draw loader | First visit only | Recipe: real progress, skip if ready within 400 ms |
| Designed long wait | AI work, uploads | Recipe: show true stages, let the user keep browsing |
| Shared page change | Page to page | View Transitions API, normal page load as fallback |
| Curtain wipe | Fashion, film | Recipe: clip-path panel, under 600 ms in total |
| Column or shutter wipe | Editorial | Recipe: five columns scaleY in a queue |
| Depth page change | App screens | Recipe: old page to .96 and dimmer, new one slides over |
| Success moment | Order placed, submitted | Tick draws, then one brand detail moves |
| Empty state idle | Empty cart or inbox | Small drawing, one slow movement, stops after three loops |
| Chart morph | Changing date range | Recipe: move points between values, keep the axis still |
| Undo collapse | Deleted item | `Kit.flip` for neighbours plus a toast with Undo |
| Scratch card | Vouchers, prizes, launches, invitations | `Kit.scratch` in `assets/scratch-card.js` (load it after the kit). Foil takes any three colours, the prize is any HTML, sound is made live. Keep the "Reveal" button, and decide real prizes on the server |
| Logo fills as it loads | First visit only | Recipe: clip-path follows real progress, then the page rises over it |
| Logo with echoes | Film, music openings | Recipe: 6 to 8 fading copies trail behind, then close into one |
| Pile opens to hero | First visit only | Recipe: photos land in a pile, the last one grows to the full screen |
| Window page change | Editorial | Recipe: the new page opens from a smaller frame while the old one steps back |
| Slats page change | Fashion, architecture | Recipe: 6 to 10 strips turn in a queue, under 700 ms in total |
| Pixel wave page change | Games, tech | Canvas blocks cross in a brand colour, a little random at the edge |
| Reading a chart | Dashboards | Recipe: line and dots snap to the nearest date, the label glides and stays inside the chart |
| Dots merge loader | First visit only | SVG goo filter: scattered dots drift into one as real progress counts up, then the circle grows to reveal the page |
| Circle page change | Playful or brand sites | View Transitions or clip-path: a circle grows from the tapped control, covers, and opens on the new page |
| Picture preview page change | Portfolios, catalogues | Recipe: old page leaves, the next page's picture appears small in the centre, then grows into its hero |
| Staircase wipe | Architecture, fashion | Recipe: a panel with a stepped edge (clip-path polygon) sweeps diagonally across, then off |
| Ring of steps | A process of four to six steps | Recipe: circle outline fills to the next label on a ring around a changing picture, number and text swap with it |

## 9. Backgrounds and materials

Backgrounds sit still behind reading text. One moving background per site.

| Effect | Use it for | Build |
|---|---|---|
| Liquid glass control | Buttons over photo or video | `Kit.glass` |
| Liquid glass world | One full concept | `assets/liquid-glass-webgl.js` |
| Dappled light | Home, skincare, food | GL or blurred leaf shapes moving slowly |
| Silk or fabric | Fashion, perfume | GL: layered sine folds with soft highlight |
| Liquid metal logo | Music, cars, events | GL: logo as mask, moving reflection |
| Soft mesh colour | Quiet brand hero | GL with brand colours, no default purple |
| Ink bloom | Art, writing | GL: noise edge growing from a point |
| Topographic lines | Travel, maps, outdoors | Canvas contour lines, very slow |
| Lines pushed by the pointer | Sound, sea, wind | Canvas: 40 lines at most, moved by pointer speed, each springs back |
| Line that rings | Between two sections | Recipe: SVG curve pulled by pointer speed, damped spring like a guitar string |
| Dot field | Tools, data | Canvas, dots move near the pointer or touch |
| Film grain | Editorial, film | Tiny repeating tile, opacity below 6% |
| Progressive blur edge | Content under a floating bar | Three or four masked blur layers, small area |
| Particles with meaning | Snow, petals, embers | Canvas, under 60, stop after the opening |
| Wipe the misted glass | Weather, outdoor, bath and beauty | Canvas: a fogged, droplet layer cleared by the pointer or finger, slowly misting back |

## Phone versions of mouse effects

| With a mouse | With a finger |
|---|---|
| Magnetic | Press squash and light vibration where supported |
| Tilt follows pointer | Tilt while dragging or by scroll position |
| Hover image preview | Picture opens in the row as it reaches the centre |
| Spotlight border | Light sweeps once when the card enters |
| Dock magnify | Slide a finger along the dock |
| Custom pointer | Leave it out |

## Free sources

React project, or a page that needs a newer showpiece: `react-motion.md` has the picks and the command to fetch each one.

| Source | Licence | Good for |
|---|---|---|
| Kit in this skill | Free to use | First choice |
| GSAP with all plugins | Free on websites, own licence | Long timelines, scroll stories, split text, shape changes |
| Motion | MIT | React layout and gestures |
| Motion Primitives, Magic UI | MIT | React starting points, restyle them fully |
| smooothy | MIT | Sliders |
| Lenis | MIT | Smooth scrolling, only if the design needs it. Off on touch |
| React Bits, Animate UI | MIT with Commons Clause | The newest ideas. Fine inside a finished site. Never re-share their components as a kit or template |
| three.js, OGL | MIT, Unlicense | GL work |

### Find an effect online, without asking the user to search

Do this yourself when neither this list nor `react-motion.md` has what the design needs, at most twice in a project:

1. Name the need in one line, such as "a menu that opens like a folding map".
2. Look at two or three public previews or articles about that kind of effect, with the browser or web search. Prefer open code with an MIT licence.
3. Note only the mechanics: what moves, what starts it, how it slows, how it is interrupted.
4. Write your own version with the kit, in this project's shapes, colours and timing. If someone could name the original, change it further or drop it.
5. Keep it in this project. Never add it to this skill or to a shared kit.

The user may also give a link, video or screen recording. Start at step 3.

**Rules for the libraries**
- **Never** go through a whole library, save its videos or rebuild its set.
- **Osmo:** some items are free with an account. Offer it once, only if one of them really fits. The user makes the account and signs in themselves. Then open the page of that one item in their browser, take its code and restyle it for this project. If the site blocks this, ask them to paste the code.
- **Annnimate:** do not use its previews as a source, because its terms forbid scraping and using AI to reproduce the library. Allowed ways: the user's own free starter pack put in the project folder, or their paid plan through the official connection: `claude mcp add --transport http annnimate https://annnimate.com/api/mcp`, then `/mcp` to sign in.
- **Details:** public previews for ideas only.
- Code from these sites goes only inside finished work, never into a kit, template, public repository or this skill, not even changed. Terms: osmo.supply/legal/licensing-agreement and annnimate.com/terms.

Check a licence again before using a new source, because terms change.

## Finish checks
- Interrupt it, reverse it, double tap it, resize during it.
- Try it with reduced motion, with a keyboard, and on a 4x slowed processor.
- Watch it ten times. If it becomes annoying, shorten it or remove it.
