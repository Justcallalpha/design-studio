# React Bits catalogue

241 free React components, checked 23 December 2026. This page helps you choose. The code stays at its source and is fetched into the user's project when it is needed:

```
npx shadcn@latest add https://reactbits.dev/r/<Name>-TS-TW.json
```

Setup, name endings and fixes: `react-motion.md`. New ones appear often: names and one-line descriptions are in `https://reactbits.dev/r/registry.json`.

**Licence:** free inside any finished site, app or product, paid work included. Never re-share the components alone, in a bundle or rewritten for another framework. So: no copies in this skill, a template or a public kit, and no plain JavaScript port of their code. Plain HTML page? Use the kit in this skill.

## Pick by job

**Confirm, send, undo**
| Name | What it does |
|---|---|
| HoldButton | Liquid fills the button while held, drops back on release |
| SlideCommit | Slide to confirm, spins while working, opens to a done pill |
| SlingButton | Pull back like a slingshot, let go to send |
| FoldSend | Send button folds a paper plane, offers retry on failure |
| FuseButton | Done state carries an undo that burns down |
| FlyingButton | Lifts off on a smoke plume. A one-time joke, heavy |
| SwipeRow, SwipeToast | List row or message that is swiped away |
| Shredder, PaperCrumple, TearTicket | Delete, discard, redeem by hand |

**Choose and set**
| Name | What it does |
|---|---|
| SquishSwitch, BellToggle | Switch that squashes; pill that rings a bell |
| RubberSegment, JellyRadio | Stretching segment thumb; chips that push their neighbours |
| SpringCheck | One spring fills the box, draws the tick, strikes the label |
| GlideSelect, OptionWheel, TimeWheel | Select with a gliding highlight; curved wheel; time picker |
| WakeSlider, ElasticSlider, ScrubField | Bars that raise a wake; rubber ends; drag a number |
| CometDial, SloshGauge | Dial you flick; level meter with liquid |
| PeekRating, PulseHeart | Stars rising to the pointer; like button with a count |
| CodeSlots, KeyReveal, CurvedInput | One-time code; hidden value; bent input bar |
| TrimRange, ChapterRail, VoicePill | Audio trim; chapters with previews; record button |

**Navigate**
| Name | What it does |
|---|---|
| CardNav, StaggeredMenu, BubbleMenu | Bar opening to cards; full menu in a queue; floating circle menu |
| PillNav, GooeyNav, LineSidebar | Fill rises in the link; pill turns to goo; text list reacting to the pointer |
| FlowingMenu, BranchedMenu | Full-height rows with a liquid band; tree menu that draws its line |
| Dock, Stepper, WarmTooltip | Dock with badges; steps with a moving marker; tooltips that open at once after the first |

**Show pictures or work**
| Name | What it does |
|---|---|
| FlexCarousel, LiquidDrag | Row bending like glass at the edges, or under the finger |
| CircularCarousel, CircularGallery, DepthCarousel | 3D ring; curved row; cards into depth |
| DomeGallery, InfiniteMenu, InfiniteSpiral | Dome; ball of tiles; endless spiral |
| FlyingPosters, DriftWall, GridMotion | Twisting posters on scroll; drifting walls |
| AccordionGallery, MorphSlider, Masonry | Opening panels; melting slides; wall with full-size view |
| Stack, CardSwap, BounceCards, FlipCard | Card pile; swapping deck; fan of photos; two sides |
| HalftoneReveal, DitherVeil, RippleDistortion, GridDistortion | Print dots, one-colour pixels, water or blocks over a photo |
| FocusLens, DecayCard, PixelTransition, ImageTrail | Magnifier; melting photo; pixel change; pictures behind the pointer |
| StickerPeel, Folder, FolderFloat, Lanyard, HoloCard | Sticker; two folders; swinging badge; foil card |
| ModelViewer | A real 3D product model |

**Type**
| Name | What it does |
|---|---|
| SplitFlapText, FoldText, StrokeText | Departure board; paper folds; outline draws, then fills |
| MaskedHeading, DepthText, EchoText | Picture inside letters; deep letters; ghost copies closing |
| ElasticMesh | Word or logo as a soft shape you can poke |
| TechText, ParticleText, WarpText | Letters to vector paths; particles; glass bend |
| TextPressure, VariableProximity | Letters react to the pointer |
| CurvedLoop, TextLoop, Counter | Text on a curve; digits that roll |

**Logo**: MetallicPaint (chrome), ElectricLogo, NeonLogo, ShapeBlur, LogoLoop.

**Glass**: GlassSurface, GlassIcons, FluidGlass, SpecularButton, GradualBlur.

**Scroll**: ScrollExpand (picture grows to full width), ScrollStack, AnimatedContent, ScrollReveal.

**Background, one at most**: Silk, Grainient, Topography, LightRays, SideRays, Heatwave, PatternWaves, MicroSlats, ShapeWaves, GradientASCII, Ferrofluid, MoltenMetal, BlobCursor. Change colour, speed and scale to the brand, and keep text contrast.

**AI chat products**: PromptBar, MentionDeck, GhostComplete, RewriteDiff, SourceStack, ThoughtLine, AgentGate, CallChip, ContextMeter, StatusMark, SignalOrb.

**Strongest looks in our test** (all opened with simple content): HalftoneReveal, DitherVeil, FlowingMenu, FlexCarousel, CircularCarousel, StickerPeel, TechText, ElasticMesh, TextLoop, MetallicPaint, Topography, Silk, Lanyard, TearTicket, SlideCommit, TrimRange.

## Look out for

- **Made for dark pages.** On a light page several are almost invisible until you set their colours: SpringCheck, CometDial, OptionWheel, StaggeredMenu, BranchedMenu, SpecularButton, Ferrofluid, MaskedHeading, WakeSlider. Always look at it on the real background.
- **Blank or an error without content:** pass items, pictures or text to LogoLoop, RubberSegment, BounceCards, FlowingMenu, FlyingPosters, GlassIcons, InfiniteSpiral, Masonry, StickerPeel, FocusLens, PaperCrumple, Dock, SwipeRow, Stepper. Full-area pieces need a parent with a height.
- **Not confirmed by us:** GradualBlur, ImageTrail, ModelViewer. Test them first.
- **No reduced motion of its own**, add it: BranchedMenu, BubbleMenu, StaggeredMenu, GlideSelect, FuseButton, OptionWheel, LineSidebar, CurvedInput, DomeGallery, VoicePill, BorderGlow, GradualBlur.
- **Demo pictures loaded from other sites** until you pass your own: AccordionGallery, CardSwap, ChromaGrid, CircularCarousel, DecayCard, DepthCarousel, DitherVeil, DomeGallery, DriftWall, FlexCarousel, HalftoneReveal, MorphSlider, RippleDistortion, Stack.
- **Camera or microphone:** ReflectiveCard and GridScan can use the camera, VoicePill the microphone. Use them only when the user wants that, and say so to the visitor.
- **Heavy:** three.js pieces (Lanyard, PaperCrumple, ModelViewer, BlobCursor, Hyperspeed, ColorBends). Load only when about to appear.
- **Overused, so they look generated:** Aurora, Particles, Galaxy, Threads, Orb, Beams, Hyperspeed, SplashCursor, SpotlightCard, StarBorder, ShinyText, GradientText, GlitchText, BlurText, DecryptedText, TextType, MagicBento, ClickSpark, TiltedCard. Skip them unless the user asks by name.
