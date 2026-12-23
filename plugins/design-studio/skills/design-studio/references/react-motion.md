# New React animations

For React, Next.js or shadcn projects only. On a plain HTML page use the kit or write the effect. These libraries are newer and richer than the usual fade-and-slide. Claude downloads the piece from its own source at build time, so the user never has to open the sites.

## Get one

No `components.json` in the project yet? In a plain Vite project first run `npm i tailwindcss @tailwindcss/vite`, add the plugin to `vite.config.ts`, put `@import "tailwindcss";` in `src/index.css`, and set the `@/*` to `./src/*` alias in `tsconfig.json`, `tsconfig.app.json` and `vite.config.ts`. Then run `npx shadcn@latest init -y -d` (without `-d` it waits for an answer).

If the build says "Missing export" (morphing-dialog does), set `"verbatimModuleSyntax": false` in `tsconfig.app.json`. In HoldButton change `blur-0` to `blur-none`, or its done label stays blurred on Tailwind 4; size it with important classes such as `!h-[104px]`. Keep your own button reset inside `@layer base`, or it removes a component's background. Small type errors inside a downloaded file are yours to fix before handing over.

```
npx shadcn@latest add https://reactbits.dev/r/HoldButton-TS-TW.json
npx shadcn@latest add https://magicui.design/r/lens.json
npx shadcn@latest add https://motion-primitives.com/c/morphing-dialog.json
npx shadcn@latest add https://animate-ui.com/r/components-buttons-liquid.json
```

React Bits names end in `-TS-TW`, `-JS-TW`, `-TS-CSS` or `-JS-CSS` to suit the project. Read the downloaded file and its dependency list before using it. A wrong name returns 404: look in `https://reactbits.dev/r/registry.json`.

**Licences.** Magic UI and Motion Primitives: MIT. React Bits and Animate UI: free inside any finished site, paid work included, but never re-shared as components. So do not copy their code into this skill, a template or a public kit.

**Then make it ours.** Out of the box they are recognisable. Change the colour, type, shape, timing and content until the source is not obvious. Keep the mechanics.

## Picks

All 241 React Bits pieces, sorted by job and with their weak points: `react-bits.md`. Short list:

**Buttons and small controls (React Bits "Micro")**: HoldButton, FuseButton (burns down before a risky action), SlingButton, SlideCommit, FoldSend, SquishSwitch, JellyRadio, RubberSegment, SwipeRow, SwipeToast, WarmTooltip, BranchedMenu, TimeWheel, CometDial, TrimRange, ScrubField, VoicePill, SloshGauge.

**Delight, used once**: PaperCrumple (discard), Shredder (delete), TearTicket (redeem, book), FlipCard, StickerPeel, Folder, Lanyard (event or staff card).

**Glass and liquid**: FluidGlass, GlassSurface, LiquidDrag, MetallicPaint (logo), Ferrofluid, MoltenMetal, LiquidEther; Animate UI liquid button.

**Galleries**: DomeGallery, InfiniteMenu, FlyingPosters, DepthCarousel, MorphSlider, CircularGallery, DriftWall, AccordionGallery, HoloCard, CardSwap; Magic UI lens; Motion Primitives image-comparison.

**Panels and navigation**: StaggeredMenu, ScrollStack, ScrollExpand; Motion Primitives morphing-dialog, morphing-popover, toolbar-expandable, toolbar-dynamic, transition-panel; Magic UI animated-theme-toggler.

**Text**: SplitFlapText, FoldText, DepthText, MaskedHeading, ParticleText, TextPressure, VariableProximity, CurvedLoop, WarpText; Magic UI morphing-text, video-text, text-3d-flip, highlighter, kinetic-text; Motion Primitives text-morph, sliding-number.

**Pictures**: HalftoneReveal, RippleDistortion, ElasticMesh, PixelTransition, ImageTrail; Magic UI pixel-image, dither.

**Backgrounds**: Silk, Grainient, Topography, LightRays, Heatwave, GradientASCII; Magic UI glyph-matrix.

## Limits

- One showpiece a page, two or three small controls, and the rest from the kit. The kit remains the first choice for plain HTML.
- One WebGL canvas on screen at a time. Pause it off screen, give phones a still or a lighter version.
- Many of these assume a mouse. Test with touch and keyboard, and add reduced motion if the component lacks it.
- Lanyard and PaperCrumple load three.js, a heavy download. Load them only when they are about to appear.
- morphing-dialog, toolbar-dynamic and toolbar-expandable also need `lucide-react` (`npm i lucide-react` if it is missing). DomeGallery and LiquidDrag come with demo pictures from other sites: always pass your own.
- Skip the ones everybody uses: aurora, particles, spotlight and border-beam cards, shiny or gradient text, meteors, marquee logos, typing headlines.
