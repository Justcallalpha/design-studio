# Animation library

**Which effect for which project: `references/choose.md`, first.** Then `python "<folder of this skill>/scripts/choose.py" find WORDS` prints only the entries that match, so this file need not be read whole.

Choose by what the moment needs to say, not by what looks impressive.
**Budget per project: one signature, three to five supporting, quiet feedback on every control.**

Entries read `Effect (use it for): build`.
- `Kit.x` is finished code in `assets/motion-kit.js`; markup in `assets/gallery.html`, except `Kit.scrub(el, (p) => {…}, {from: 1, to: 0})`, p running 0 to 1 as `el` crosses the screen.
- **Recipe** (also any note naming no tool): write it with the kit's `Spring`, `drag`, `scrub` and `flip`.
- **GSAP**: load the matching `gsap-*` skill (which one when: `tools.txt`). GSAP and its plugins are free on websites.
- **GL**: WebGL shader. One per page, capped pixel ratio, paused off screen, still image as fallback.

## Good supporting sets

The signature is chosen in `choose.md`. These go well beside it.

| Project | Supporting |
|---|---|
| Shop | Fly to bag, dynamic island cart, filter glide, rolling total |
| Luxury or perfume brand | Masked headline, slow image parallax, mask reveal |
| Portfolio | Hover image preview, stacking cards, masked headline |
| Food ordering | Dynamic island cart, swipe row, button to progress |
| Phone app | Bottom sheet, tab pill, toggle squash, toast stack |
| Dashboard | Rolling number, tab pill, skeleton handoff |
| Event or invitation | Queued reveal, countdown flip, gentle particles |
| Fashion or closet | Before and after, velocity tilt, card to page |

## 1. Touch and buttons

- Press squash (every button): `Kit.press`
- Magnetic pull (one main button): `Kit.magnetic`, press on touch
- Hold to confirm (delete, pay, send): `Kit.hold`
- Slide to commit (one serious action): `Kit.slideCommit`
- Button to progress (save, upload, order): `Kit.progress`
- Button to panel (small form growing from its button): `Kit.morph`, small panel
- Directional fill (text links, large buttons): circle scales from pointer entry point
- Icon swap (play/pause, copy/tick): cross-fade, 4 px blur, scale .8
- Label roll (nav links): two stacked copies in a mask, move up 100%
- Liquid fill (like, favourite, goal reached): wave path rises inside icon clip-path, tilts with a spring, settles flat
- Burst (like, favourite, finished): 8 to 12 shapes, Web Animations API, once
- Elastic pulse (attention after error or change): spring scale with starting speed, never loops
- Changing bullet glyph (between two short words): small shape slowly loops square, diamond, line, dot
- Ripple from touch (large tappable tiles): circle from touch point, fades in 400 ms
- Liquid button (one playful brand button): SVG blob edge, two springs
- Sling button (playful send or launch): rubber-band pull back, release with stored speed
- Fuse or timer edge (undo time running out): stroke-dashoffset around button
- Pointer becomes the highlight (small desktop text menus): dot follows on a spring, takes the link's box on hover, returns on leave
- Pill opens to a note (product features, short answers): `Kit.flip`; pill grows to card, others make room, picture beside changes
- Arrow leaves and returns (arrow links, buttons): arrow exits its own way, copy enters from behind, both clipped
- Glow under the button (one main CTA): blurred colour patch behind lower edge, follows pointer x on a spring, fades on leave

## 2. Controls and forms

- Toggle squash (settings): `Kit.toggle`
- Tab pill glide (two to five views): `Kit.tabs`
- Elastic slider (volume, budget, size): `Kit.slider`
- Before and after (edits, renders, retouching): `Kit.compare`
- Jelly radio (short choices): dot travels between options, stretches with speed
- Drawn checkbox (lists, consent): tick path drawn in 180 ms, box squashes
- Floating label (short forms): label scales and moves, input never shifts
- Error nudge (wrong input): one small shake, then a message that stays
- Password unveil (password field): characters uncover left to right, clip-path
- Code slots (one-time code): active-slot highlight glides, digits pop in
- Step form (long forms): next step slides in travel direction; height with `Kit.flip`
- Time wheel (time, size, quantity): drag with projection, snap, rotateX by distance
- Dial (temperature, mood, range): angle from pointer, spring to nearest mark
- Trim range (dates, price, video): two handles that push each other
- Star rating peek (reviews): stars fill under finger, settle on release
- Voice pill (recording): bars scaleY by sound level, pill grows from mic
- Form that writes a summary (enquiries, orders): one question at a time; each answer also appears in a card beside it
- Rules that tick off (new password): rules tick as met, bar fills in parts, text says what is missing
- Own select (short choice lists): `Kit.menu` over a real select; multi-choice stays open and shows a count
- Date to events (venues, classes): chosen day glides like a tab pill, matching cards slide in time direction
- Add becomes a stepper (cart, tickets, guests): Add widens into minus, number, plus; number rolls; back to Add at zero
- Live search (shops, help pages): `Kit.flip` on results, matches marked, count announced, nothing moves while typing fast
- Search that suggests (empty search field): example searches change every 3 s, stop on focus; use a real label too
- Chips gather into a summary (shop, catalogue filters): chosen chip glides into one dark summary pill with live result count and "Clear all"; rest close the gap with `Kit.flip`
- Ruler slider with a bend (amount, price, length): tick ruler under SVG line bulging beneath handle, deeper with drag speed, springs flat on release

## 3. Navigation and menus

- Origin-aware menu (any dropdown): `Kit.menu`; no `Kit.press` on the same button (menu would measure it while squashed)
- Search expand (tight headers): `Kit.search`
- Dock magnify (desktop-style nav): `Kit.dock`
- Dynamic island (cart, player, live status): `Kit.island`
- Hide on scroll header (long pages): translateY by direction, returns at once on scroll up
- Shrinking header (brand sites): `Kit.scrub`, scale logo only
- Mega menu with direction (large shops): panel content slides toward hovered item, plus safe triangle
- Full-screen menu (portfolios, fashion): clip-path opens from button, links rise in a queue
- Drawer with levels (phone shops): next level pushes, previous moves 25% back
- Bubble menu (playful phone app): items spring out along an arc from button
- Gooey navigation (playful brand): SVG blur + contrast filter on blobs only, never on text
- Expanding bottom bar (phone app): `Kit.island` anchored to bottom
- Chapter rail (long stories): `Kit.scrub`, marks grow near current section
- Command menu (tools, dashboards): appears in 120 ms, no list animation while typing
- Theme circle (light and dark): `Kit.circle`
- Section pill (long pages on phones): small fixed pill rolls to current section name, tap opens all
- Bar grows into menu (small sites): `Kit.island`; width first, then height, links rise in a queue, same way back
- Contents that follow (articles): IntersectionObserver marks current heading, marker glides between lines
- Outline focus ring (text nav, tab bars): thin rectangle outline glides between words with pointer or selection, no fill
- Wheel icon opens menu (compact nav, phone apps): round icon turns and unfolds into vertical link list; turns back to close
- Reading progress (articles, case studies): CSS `animation-timeline: scroll()` or `Kit.scrub`; thin line or ring near edge
- Warm tooltips (icon toolbars): first waits 500 ms; neighbours open at once and glide while warm
- Bending highlight in a list (big vertical menus): solid bar springs between rows, top and bottom edges curve with spring speed (SVG path or clip-path), flat at rest; text flips colour under it
- Page overview zoom-out (portfolio, small-site nav): current page scales to a thumbnail beside others; chosen one grows to full screen
- Header becomes floating pill (long landing pages): past hero, full-width header narrows to centred pill (FLIP or clip-path), widens at top

## 4. Panels, cards and lists

- Card to page (product, project, story): `Kit.morph` for a page shaped like its card (phones). Wide page: open clip-path from card rectangle, move picture and title separately with `Kit.Spring`
- Bottom sheet (details, filters, cart): `Kit.sheet`
- Swipe deck (looks, reviews, study cards): `Kit.deck`
- Swipe row (inbox, cart lines): `Kit.swipeRow`
- Toast stack (saved, sent, undone): `Kit.toast`
- Accordion (questions, specs): `Kit.accordion`
- Layout glide (sort, filter, reorder): `Kit.flip`; leaving items vanish at once, so fade a copy out where they stood
- Grid and list switch (catalogues): `Kit.flip`, change class inside it
- Tilt with glare (product, ticket, pass): `Kit.tilt`
- Velocity tilt (dragged things): rotate by drag speed / 60, cap 12 degrees
- Spotlight border (pricing, features): `Kit.spotlight`
- Icon enlarges in a tab bar (five or fewer modes): chosen icon scales up and shows label, rest shrink and dim
- Card flip (two real sides): rotateY spring, drag to turn, hidden side inert
- Card fan (hand of options): rotate about a point below, hovered card rises
- Expanding strip (four to six pictures): `Kit.flip`, flex-basis changed inside it
- Stack to grid (photo piles): `Kit.flip`, piled to grid
- Drag to reorder (personal lists): lifted item follows 1:1, others move with `Kit.flip`
- Folder open (files, collections): front flap rotateX, papers rise in a queue
- Ticket tear (bookings, coupons): drag past notch, halves separate with speed
- Torn edge reveal (rugged, outdoor, handmade brands): picture grows from behind irregular torn-paper mask, never a straight edge
- Sticker peel (playful brand): clip-path fold line plus mirrored back side
- Pull to refresh (phone feeds): rubber band, brand shape draws with distance
- Folder tabs (services, chapters): tabs overlap like dividers, chosen panel comes forward in its own colour
- Cards hang and sway (packages, tags, menus): each card swings a few degrees from its top edge as it arrives, each with its own weight, then rests
- Searchable questions (long help pages): `Kit.accordion` + `Kit.flip`; matches open by themselves
- Quote change by line (reviews): lines leave up, enter from below, 40 ms apart; card height with `Kit.flip`
- Collage focus (five to ten photos): chosen grows, neighbours move away by distance; tap on phones
- List and map together (shops, offices): choosing a row moves map, a pin scrolls list. MapLibre is free
- Scatter settles to grid (catalogues, team pages): `Kit.flip` from scattered, randomly turned to neat grid as section arrives
- Plan compare swap (pricing, memberships): chosen plan grows and takes brand colour, rest shrink and grey; toggle above switches the set
- Side panel (product details, cart on wide screens): springs in, page behind dims and moves 3%; `Kit.sheet` on phones
- Logos take turns (clients, partners): fixed grid, one cell at a time swaps with short blur; never two neighbours together
- Steps that advance themselves (process, features): numbered list, line beside current step fills with time, its picture cross-fades; tap to choose, pause on hover and off screen
- Linked panels pull apart (membership cards, staged info): stacked cards joined by gooey necks (SVG goo filter on shapes only) separate and rejoin on tap or scroll
- Column opens to full screen (three to five categories or services): each column reveals its picture on hover or tap; choosing widens clip-path to whole stage, then title and text enter

## 5. Text

Use one text effect per page. Reading text never animates letter by letter.

- Masked headline (main headline): `Kit.split`
- Scramble (short technical label): `Kit.scramble`
- Rolling number (totals, prices, stats; not ones changing more than once a second): `Kit.odometer`
- Word swap (one changing word): old leaves up, new enters, width with `Kit.flip`
- Reading highlight (one strong paragraph): `Kit.scrub`, word opacity .2 to 1
- Marker highlight (key phrase): background-size 0 to 100% once
- Underline draw (links): scaleX, enters left, leaves right
- Text behind subject (portrait or product hero): cut-out image above text layer
- Variable weight wave (type-led brand): font weight by pointer distance, short words only
- Text on a path (badge, seal): SVG textPath, slow turn, pauses off screen
- Split flap (travel, countdown): two halves rotateX, 60 ms each
- Line shine (status label): moving gradient mask, one pass
- Zoom through letter (film-like opening): `Kit.scrub`, scale from inside a letter, then show scene
- Picture inside headline (fashion, food): inline image grows from zero width, clip-path
- Letters part (dramatic opening): `Kit.scrub`, two halves move apart to show image
- Wave fill text (one strong statement, once): diagonal colour band sweeps once, filling the line permanently
- Colour wave reading (one statement): `Kit.scrub`; coloured edge three to five letters wide passes, text settles
- Hand-drawn circle (one word that matters): `rough-notation` (MIT) or drawn SVG path with uneven ends, once
- Block passes over text (short bold lines): solid bar grows over line, text appears underneath, bar leaves other side
- Type leans with speed (sport, cars): variable font weight and slant from smoothed scroll speed, normal at rest
- Typed line that rewrites (one changing headline ending): type, pause, delete, type next; reserve height, give screen readers one static sentence
- Letters pop in (short playful headlines): each letter springs from scale .6, 0 opacity, 30 ms apart, once
- Folding lines (short headline, product names): `Kit.scrub` or once; each line rotateX from 90 degrees at top edge with perspective, soft shade while folded
- Emphasis takes turns (short slogan): dark tone moves between word groups, rest grey; two or three turns, then rest
- Focus-pull reading (one short paragraph): `Kit.scrub`, words sharpen one by one; cross-fade from blurred copy, do not animate blur
- Word roller (list of things beside one fixed phrase): `Kit.scrub` or slow timer; words move in masked column, centre solid, neighbours faded
- Name stream settles on one (cities, clients, members): paragraph of names rolls up, blur and fade at edges, then all but one dim away and its detail and photo appear

## 6. Scroll stories

Never slow, block or take over the user's scrolling. Works the same with a finger.

- Queued reveal (lists, sections): `Kit.reveal`, not on everything
- Stacking cards (case studies, steps): `Kit.stack`
- Velocity marquee (one line per page): `Kit.marquee`
- Velocity clip reveal (sport, speed, cars): picture through skewed clip-path; skew follows scroll speed, flat at rest
- Phrase and photo strip (journals, lookbooks): alternating text/photo tiles scroll sideways, slower than a marquee, one idea per tile
- Mask reveal (large photos): `Kit.scrub`, clip-path inset 12% to 0
- Window to full screen (hero video or photo): `Kit.scrub`, clip-path opens to edges
- Gentle parallax (photo sections): `Kit.scrub`, 6 to 10% inside clipped frame
- Sticky product story (three to five features): CSS sticky, product changes with progress
- Horizontal chapter (one gallery): GSAP ScrollTrigger; plain swipe row on phones
- Image sequence (product turning): canvas, decode ahead, under 60 frames on phones
- Line drawn along a path (process, journey): `Kit.scrub`, stroke-dashoffset
- Step timeline (history, how it works): `Kit.scrub`, fill line plus active step
- Column drift (photo walls): `Kit.scrub`, columns in opposite directions, 5%
- Curtain footer (page ending): CSS sticky footer under the page
- Colour room change (collections): background cross-fade when a section owns the centre
- 3D card tunnel (event, gallery): perspective, translateZ by progress
- Dome or globe gallery (large archives): GL or CSS 3D, drag with momentum
- Page bends with speed (photo grids): GL, or CSS skew under 3 degrees; rows curve while scrolling, flat at rest
- Curved section edge (between two scenes): `Kit.scrub`, clip-path ellipse flattens as section arrives
- Pictures come toward you (gallery opening): translateZ by progress, blur only when very near, middle clear for words
- Focus travels in depth (selected work): next comes sharp from behind as last leaves blurred; animate opacity of a ready blurred copy, not blur
- Picture stays, words pass (features, steps): CSS sticky picture; cross-fade when a text owns centre
- Floating name bubbles (team, credits, testimonials): round portraits drift and loop slowly; name label cross-fades to the one nearest centre
- Orbiting stat ring (a count with its parts): small icons ring a number; turning brings one to top and updates number
- Year or season line (changelog, history): line of years or seasons, dot on current one glides on change
- Cards dropped on a pile (services, steps): `Kit.stack`, small different turn each, one soft bounce
- Scroll on to the next (case studies): ring fills while scrolling continues at the end, then `Kit.morph` to next page; always add a normal link
- Screen lifts to face you (app or dashboard picture): `Kit.scrub`, rotateX 25 degrees to 0 while growing to full width
- Curtain or doors (openings, invitations): `Kit.scrub` or one tap; halves part, scene behind settles from 1.08 to 1
- Noise edge reveal (mist, torn paper, ink, water): GL, noise mask with moving threshold; soft edge is mist, hard is paper
- Huge name at the end (footer): brand name fills full width, rises slowly as footer arrives
- Words open around a picture (brand statement): `Kit.scrub`, halves of a centred paragraph move apart to both sides of a fixed picture
- Things cross the headline (product names, big numbers): `Kit.scrub`, a few small cut-outs pass huge words at different speeds, some in front, some behind
- Project wheel (portfolio index): names on a curve turn with scroll or drag, centre one swaps large picture; keep plain links
- Loose pictures drifting past (gallery intro, lookbook): `Kit.scrub`, scattered mixed sizes rise at different speeds, smaller slower
- Scroll film (a product or place with real film or a good render): `Kit.scrub` moves a film forwards and back, it stands still when the scroll stops. Up to about 150 pictures: WebP frames on a canvas, decoded ahead. Longer: a short muted video per chapter with every frame a key frame (`ffmpeg -g 1`), `currentTime` set once per animation frame, only when the last jump has finished. Words are real text above it. Phones and reduced motion: separate sections, each a still or a short loop
- X-ray (machines, vehicles, devices): `Kit.scrub`, outer picture fades to a see-through render of the same view while going nearer; a list of parts stands beside it, the part being read lights up in the brand colour
- Same object, new conditions (materials, protective or technical products): object stays put, light and background change with each property (heat orange, current blue), the property's words change with them
- One line through everything (drawn or handmade brands): one thick SVG path runs down the page, `stroke-dashoffset` from `Kit.scrub`; it touches each picture, and at the end grows until it fills the next section
- Trade object turns (music, craft, tools, clocks): one real object of the trade turns or moves with the scroll distance, passes behind the section edge, and comes back in the footer or in the name
- One world with one camera (3D studios, games, launches): GL, sections are places in one scene, scroll moves the camera down through them, light colour changes from place to place; real links and text in HTML above. Heaviest thing in this file: a still first, and a plain page for phones
- Two ways through (long story pages): a small switch in the header, *story* and *overview*; overview is one screen of tiles with the same content and links. The choice is kept, and the address can be shared

## 7. Pictures, galleries and pointer

- Fly to bag (add to cart): `Kit.fly`
- Momentum slider (products, reviews): `smooothy` (MIT), or `drag` plus `project`
- Parallax slider (editorial photos): smooothy, image moves 12% inside frame
- Arc or fan slider (covers, posters): rotate about far centre by slide position
- Depth carousel (five to nine items): translateZ and rotateY by distance from centre
- Endless canvas (big photo collections): drag both ways, wrap tiles, load near ones
- Hover image preview (text lists): image follows on a spring; on touch show it in the row
- Image handoff (list to project): `Kit.morph` or View Transitions
- Image trail (one playful hero): reuse 6 images, spawn by distance, not time
- Zoom in place (products, art): `Kit.morph`, pinch and pan with `drag`
- Glass magnifier (fabric, detail, maps): `Kit.glass` on draggable lens
- Pixel or dither reveal (games, tech, retro): canvas at low size scaled up, once
- Ripple picture (one hero photo): GL, displacement from pointer speed
- Custom pointer (creative portfolio only): label near the real cursor; keep the real cursor
- Hotspot tour (products, rooms): pins queue in, card grows from its pin
- Bending strip (four to seven covers): chosen panel widens on a spring; edges curve by spring speed, straight at rest
- Ring of pictures (small collections): pictures build a circle one by one, drag turns with momentum
- Overlapping carousel (three to six covers): neighbours behind, slightly turned, swap order at halfway
- Curved ends slider (travel, film): GL, slides stretch only near screen edges
- Broken blocks under pointer (music, tech): GL, blocks near pointer shift by its speed, then return
- Light follows pointer (product launch): dark and lit renders of one picture, soft mask at pointer; moves by itself on phones
- Stamp stickers (playful brand): each click places next sticker, small turn and squash, at most eight
- Pointer draws a line (creative portfolio): canvas, smoothed line thins and fades in one second, only while moving
- Logos on a wave (clients, partners): `Kit.marquee`, y from slow sine of x; drag to push
- Icon inline with text (sentence naming several things): small icon on text baseline swaps as sentence subject changes
- Rolling credits highlight (team pages, thank-yous): columns of small names, one highlighted in a travelling pattern, never random
- Voice message bubble (chat, voice notes): waveform animates while "playing", timestamp beside, bars still at rest
- Photo sphere (testimonials, quotes, team): many small square photos on a slowly turning sphere, pauses on hover
- Drawn figure wakes up (team, children, games): Rive or Lottie, one short reaction on hover or tap, else still
- List drives the backdrop (projects, places): chosen name brightens, full-screen picture cross-fades; load neighbours first
- Story bars (three to six full-screen pictures): thin bars fill with time, hold to pause, tap sides to move; stop for reduced motion
- Photos in shapes (playful or organic brands): CSS `mask` or clip-path, one family of shapes; corners change slightly with scroll
- Own video player (brand film): big play button shrinks into bar, controls hide after 2 s, film shrinks to a corner when scrolled past; keep keyboard control and captions
- Globe with places (offices, shipping, travel): `cobe` (MIT, small) dots, markers, drag to turn; also list places as text
- Opposite slide change (fashion, sport slideshows): full-screen and small framed picture wipe vertically in opposite directions, title and number roll along
- Paint to reveal (one hero picture, art, travel): canvas, pointer or finger lays soft blobs into a mask that joins like liquid and slowly closes; offer a show-all button
- Pictures breathe around a headline (quiet editorial hero): two or three small pictures visible, fading and blurring in and out at fixed spots around still text, never over it
- Marquee bumps under the pointer (product strips): `Kit.marquee` plus a spring per tile; lift by closeness to pointer, settle after it passes
- Next picture rises over (small showcase slider): new slides up over old, which shrinks slightly; counter and dashes show place
- Staircase strip (lookbook, series): neighbours share a baseline with rising heights; arrows or drag shift one step, heights spring to place
- Picture made of dots (art, culture, tech hero): canvas, sample image on a grid, draw dots sized by brightness; dots near pointer grow or take colour
- Picture helix (large showcase): CSS 3D, tiles placed by angle and height on a spiral turning with drag or scroll; far tiles dimmed
- Colour-split glitch screen (music, games, night events): GL, offset red and blue channels, shift thin slices briefly near pointer, slight screen curve. No flashing
- Bubble cluster filter (categories, clubs, team): mixed-size circles packed by simple collision loop; category change shrinks old out, springs new in
- Circles stretch with drag (product or category row): round pictures elongate along drag by speed, round at rest
- Tracking boxes on footage (sport, tech, data brands): canvas over video, thin labelled boxes follow points, joined by lines; follow pointer or set keyframes
- Stream of cards along an arc (journal, season recap): scroll moves cards along a curve from tiny and far to large and near; headline stays still in middle
- Score dots on rails (survey results by year): numbered circles on vertical tracks spring to new heights on year change, numbers count along
- Focus follows pointer (one still life or product photo): blurred copy on top, soft radial mask hole at pointer so only that spot is sharp; scroll-driven on touch
- World swap (three to seven heroes: drinks, dishes, shades, models): choosing one changes everything at once. Background floods in its colour first, the old object leaves the way you swiped, the new one lands within 400 ms with its big word, small things follow 40 ms apart, price and button last but in the same place every time. Row of thumbnails, swipe and arrow keys; next pictures loaded ahead; text colour chosen per world for contrast; changes by itself only until the first touch
- Ring opens to a wheel (selected work, six to nine pieces): pieces stand in a ring round a title; on scroll the ring folds together and becomes a vertical wheel, one piece facing you with its name, neighbours tipped away. CSS 3D, plain list for phones

## 8. Loading, waiting and change

- Skeleton handoff (loading content): `Kit.skeleton`
- Logo draw loader (first visit only): real progress, skip if ready within 400 ms
- Designed long wait (AI work, uploads): show true stages, let user keep browsing
- Shared page change (page to page): View Transitions API, normal load as fallback
- Curtain wipe (fashion, film): clip-path panel, under 600 ms total
- Column or shutter wipe (editorial): five columns scaleY in a queue
- Depth page change (app screens): old page to .96 and dimmer, new slides over
- Success moment (order placed, submitted): tick draws, then one brand detail moves
- Empty state idle (empty cart or inbox): small drawing, one slow movement, stops after three loops
- Chart morph (changing date range): move points between values, axis still
- Undo collapse (deleted item): `Kit.flip` for neighbours plus toast with Undo
- Scratch card (vouchers, prizes, launches, invitations): `Kit.scratch` in `assets/scratch-card.js` (load after the kit). Foil takes any three colours, prize is any HTML, sound made live. Keep the "Reveal" button; decide real prizes on the server
- Logo fills as it loads (first visit only): clip-path follows real progress, then page rises over it
- Logo with echoes (film, music openings): 6 to 8 fading copies trail, then close into one
- Pile opens to hero (first visit only): photos land in a pile, last grows to full screen
- Window page change (editorial): new page opens from smaller frame as old steps back
- Slats page change (fashion, architecture): 6 to 10 strips turn in a queue, under 700 ms total
- Pixel wave page change (games, tech): canvas blocks cross in brand colour, slightly random edge
- Reading a chart (dashboards): line and dots snap to nearest date, label glides, stays inside chart
- Dots merge loader (first visit only): SVG goo filter; scattered dots merge into one as real progress counts, circle grows to reveal page
- Circle page change (playful or brand sites): View Transitions or clip-path; circle grows from tapped control, covers, opens on new page
- Picture preview page change (portfolios, catalogues): old page leaves, next page's picture appears small in centre, grows into its hero
- Staircase wipe (architecture, fashion): stepped-edge panel (clip-path polygon) sweeps diagonally across, then off
- Bellied curtain (events, luxury, film): `Kit.scrub` or once; brand-coloured panel leaves upwards, its lower edge hangs in the middle and flattens as it goes (SVG path), about 600 ms; headline and pictures rise out of masks while it is still leaving
- Ring of steps (process of four to six steps): circle outline fills to next label on a ring around a changing picture; number and text swap with it

## 9. Backgrounds and materials

Backgrounds sit still behind reading text. One moving background per site.

- Liquid glass control (buttons over photo or video): `Kit.glass`
- Liquid glass world (one full concept): `assets/liquid-glass-webgl.js`
- Dappled light (home, skincare, food): GL or blurred leaf shapes moving slowly
- Silk or fabric (fashion, perfume): GL, layered sine folds, soft highlight
- Liquid metal logo (music, cars, events): GL, logo as mask, moving reflection
- Soft mesh colour (quiet brand hero): GL, brand colours, no default purple
- Ink bloom (art, writing): GL, noise edge growing from a point
- Topographic lines (travel, maps, outdoors): canvas contour lines, very slow
- Lines pushed by the pointer (sound, sea, wind): canvas, 40 lines at most, moved by pointer speed, each springs back
- Line that rings (between two sections): SVG curve pulled by pointer speed, damped spring like a guitar string
- Dot field (tools, data): canvas, dots move near pointer or touch
- Film grain (editorial, film): tiny repeating tile, opacity below 6%
- Progressive blur edge (content under a floating bar): three or four masked blur layers, small area
- Particles with meaning (snow, petals, embers): canvas, under 60, stop after the opening
- Wipe the misted glass (weather, outdoor, bath and beauty): canvas fogged droplet layer cleared by pointer or finger, slowly misting back

## Phone versions of mouse effects

| With a mouse | With a finger |
|---|---|
| Magnetic | Press squash and light vibration where supported |
| Tilt follows pointer | Tilt while dragging or by scroll position |
| Hover image preview | Picture opens in the row as it reaches the centre |
| Spotlight border | Light sweeps once when card enters |
| Dock magnify | Slide a finger along the dock |
| Custom pointer | Leave it out |

## Free sources

React project, or a page needing a newer showpiece: `react-motion.md` has picks and the fetch command for each.

| Source | Licence | Good for |
|---|---|---|
| Kit in this skill | Free to use | First choice |
| GSAP with all plugins | Free on websites, own licence | Long timelines, scroll stories, split text, shape changes |
| Motion | MIT | React layout and gestures |
| Motion Primitives, Magic UI | MIT | React starting points, restyle fully |
| smooothy | MIT | Sliders |
| Lenis | MIT | Smooth scrolling, only if the design needs it. Off on touch |
| React Bits, Animate UI | MIT with Commons Clause | Newest ideas. Fine inside a finished site. Never re-share their components as a kit or template |
| three.js, OGL | MIT, Unlicense | GL work |

### Find an effect online, without asking the user to search

Do this yourself when neither this list nor `react-motion.md` has what the design needs, at most twice per project:

1. Name the need in one line, such as "a menu that opens like a folding map".
2. Look at two or three public previews or articles on that kind of effect (browser or web search). Prefer open MIT code.
3. Note only the mechanics: what moves, what starts it, how it slows, how it is interrupted.
4. Write your own version with the kit, in this project's shapes, colours and timing. If someone could name the original, change it further or drop it.
5. Keep it in this project. Never add it to this skill or a shared kit.

If the user gives a link, video or screen recording, start at step 3.

**Rules for the libraries**
- **Never** go through a whole library, save its videos or rebuild its set.
- **Osmo:** some items are free with an account. Offer it once, only if one really fits. The user makes the account and signs in themselves. Then open that one item's page in their browser, take its code and restyle it for this project. If the site blocks this, ask them to paste the code.
- **Annnimate:** do not use its previews as a source; its terms forbid scraping and using AI to reproduce the library. Allowed: the user's own free starter pack put in the project folder, or their paid plan through the official connection: `claude mcp add --transport http annnimate https://annnimate.com/api/mcp`, then `/mcp` to sign in.
- **Details:** public previews for ideas only.
- Code from these sites goes only inside finished work, never into a kit, template, public repository or this skill, not even changed. Terms: osmo.supply/legal/licensing-agreement and annnimate.com/terms.

Check a licence again before using a new source; terms change.

## Finish checks
- Interrupt it, reverse it, double tap it, resize during it.
- Try it with reduced motion, with a keyboard, and on a 4x slowed processor.
- Watch it ten times. If it becomes annoying, shorten it or remove it.
