"""Raw talking clip in, designed edit out: big type behind the person, words round the head, changes of world, sound.

Quick way, three commands:
  python edit.py draft clip.mp4 plan.json [--look swiss]     writes a first plan from the speech, and starts cutting the person out meanwhile
  python edit.py check clip.mp4 plan.json          a second: repairs short shots and late words, says what is left. After every change of the plan
  python edit.py film clip.mp4 plan.json proj out.mp4 [--music m.mp3]     builds, renders, adds sound, checks itself: PASSED or a list of what to change

  python edit.py words clip.mp4                    the spoken words with times
  python edit.py stills clip.mp4 plan.json proj    one picture of every shot, for the harsh review before the render
  python edit.py looks [clip.mp4]                  the looks, what was used last, the colours in the clip
  python edit.py try clip.mp4 plan.json proj --looks print,film:2,swiss     the same plan in several looks, on one sheet

clip.mp4 is upright video, already tidied (clips.py tidy), with clip.words.json beside it (words.py or clips.py).
plan.json:
  {"look": {"style": "print", "palette": 2},
   "shots": [
     {"say": "_most of the_ *businesses*", "shot": "behind"},
     {"say": "quit marketing after [2|two] *weeks*", "shot": "arc", "in": "whip"},
     {"say": "...", "shot": "card", "media": "photo.jpg"}],
   "end": null}
"end" is {"title": "...", "line": "..."} only when the user gave that name or line; copy it exactly, never make one up.
say = the words as spoken, in order. *big word*, _script word_, [shown|spoken]. Words you leave out become small captions.
Look: a style from looks.py and one of its colour sets. "accent" "alt" "light" "dark" (brand colours) and "fonts" change it.
Shots: behind arc orbit (over the head and round the chest, 4-8 words) stack chips caption outline floor count band ring pair glow speech note strike ask (on the person) - eyes (the room goes dark, the camera jumps close to the face, one short line: for the one or two sentences said straight to the viewer, never more) - silhouette studio window ticker poster (person cut out on a new world)
- panel (full screen: a piece of interface made of code; "panel" names it, its texts and numbers come from what was said or given: list and options: python panels.py)
- object (full screen: a solid 3D thing arrives on its word: list: edit.py thing; "object": "words" makes the *big* word itself solid; "object" names it if the word does not; "text" on the coin or calendar, "days" ringed) card panels torn menu news (full screen; card needs media: a picture or a clip, news can have it).
- scene: a whole animated place. Locked: only with the cinema-mode skill, when the user switched Cinema Mode on by its name. {"cinema": "their words, with the name"} in the plan, then "media": a finished clip ("from": the second it starts at) or "scene": a tested one with "view"; "place": where the words stand: top middle low, "ink" for dark words, "none"
- "tone": strong or soft on a shot: how its line is spoken (louder and closer, or quieter); "voice": false in the plan leaves the voice as recorded
- "with" on any shot with the person: solid things standing beside them, one for one idea, more only for a list: [{"object": "camera", "at": left right topleft topright top lowleft lowright, "on": word it arrives with, "off": word it falls on, "size": 1, "wait": 0}]
Options per shot: "in": glide (default: the camera swings over, old words leave as new ones come) slide dive whip push zoom flash wipe blink dip bubble pixels bloom (the accent colour rises from below and becomes the next scene: at most twice) cut (hard, felt) | "cam": in out punch hold up down open (starts close, pulls back fast: the first shot does it by itself) | "media" | "at"/"to" seconds | "sound": "none" or words
"""
import plain
import argparse, hashlib, html, itertools, json, math, os, re, shutil, subprocess, sys, time, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CINEMA = os.path.join(HERE, "..", "..", "cinema-mode", "scripts")   # another skill: nothing of it enters a film whose plan has no "cinema"
from sound import ffmpeg, info
from looks import LOOKS
import panels
W, H, FPS = 1080, 1920, 30
ON_PERSON = {"line", "orbit", "ring", "pair", "glow", "speech", "note", "strike", "ask", "behind", "arc", "stack", "chips", "caption", "outline", "floor", "count", "band", "eyes"}
WORLD = {"silhouette", "studio", "window", "ticker", "poster"}   # a new world, the person cut out on it
CUT = {"behind", "orbit", "arc", "count", "ring", "pair", "glow", "eyes"} | WORLD          # shots where the person has to be cut out
FULL = {"scene", "card", "panels", "torn", "menu", "news", "object", "panel"}
# the solid objects in things.js, and the spoken words (English, Roman Urdu/Hindi) that call them
THINGS = {   # name: (its own sound, spoken words that call it). A name that is not here or in the user's own objects is never drawn
    "clock": ("clock/mechanical", "clock alarm deadline late minutes hours ghari waqt"), "watch": ("clock/mechanical", "watch watches luxury ghadi"), "hourglass": ("shaker/roll", "waiting patience wait intezar"),
    "pillow": ("cloth/rustle", "pillow pillows cushion sleep takiya neend"), "phone": ("phone/vibrate", "phone phones mobile notification notifications whatsapp instagram"), "calendar": ("pencil/write", "calendar weeks month months days schedule haftay mahina"),
    "coins": ("coins/handful", "coin coins money cash dollar dollars rupees salary paisa paise paisay"), "gift": ("gem/sparkle", "gift gifts surprise giveaway tohfa"), "heart": ("heart/beat", "heart love loved dil pyaar pyar"),
    "house": ("door/shut", "house home houses property ghar makaan"), "laptop": ("keyboard/laptop", "laptop computer website"), "medal": ("coin/bright", "medal winner win won champion award"), "chart": ("notify/lift", "growth grow grew sales revenue profit"),
    "envelope": ("envelope/tear", "email emails letter invitation inbox"), "book": ("book/close", "books kitaab"), "bulb": ("switch/lamp", "idea ideas bulb"), "person": ("step/floorboard", "customer client person employee"), "eiffel": ("land/concrete", "paris eiffel"), "words": ("slam/title", ""),
    "car": ("car_engine/start", "car cars vehicle gaadi gari"), "trophy": ("note/metal_ping", "trophy trophies championship victory jeet inaam"), "camera": ("camera/shutter", "camera cameras photo photos photography tasveer"), "key": ("lock/key", "keys chabi chaabi unlock"),
    "magnifier": ("glass/set", "magnifier investigate research talash dhoondo"), "globe": ("whoosh/spin", "globe global worldwide international duniya"), "cart": ("office_chair/roll", "shopping checkout ecommerce groceries kharidari"), "bell": ("note/hand_bell", "bell bells reminder subscribe ghanti"),
    "lock": ("lock/latch", "lock locked password security privacy taala"), "rocket": ("rocket/launch", "rocket launch launched launching skyrocket raket"), "plane": ("pass/jet", "plane airplane flight flights airport travel jahaz safar"), "cup": ("cup/set", "coffee tea chai cafe cappuccino"),
    "mic": ("toggle/micro", "mic microphone podcast podcasts interview"), "pie": ("knife/slice", "percentage portion fraction hissa"), "signpost": ("land/wood", "directions crossroads raasta rasta"), "puzzle": ("clip/snap", "puzzle puzzles jigsaw paheli"),
    "brain": ("heartbeat/pulse", "brain brains psychology memory dimaag dimagh"), "flipboard": ("cards/shuffle", "departure departures scoreboard timetable countdown"), "hand": ("whoosh/airy", "hello goodbye salaam"),
    "quote": ("pop/bubble", "quote quotes quotation quotations saying kahawat"), "palette": ("marker/whiteboard", "art artist design designer creative painting"), "tools": ("ratchet/wrench", "tool tools repair skill skills hunar"), "target": ("dart/hit", "target goal goals focus maqsad"),
    "dumbbell": ("dumbbell/place", "practice training gym exercise workout mehnat mashq"), "diamond": ("gem/sparkle", "diamond valuable premium precious qeemti"), "loop": ("bicycle/freewheel", "cycle loop repeat routine"), "question": ("note/wood_block", "question questions why sawal sawaal kyun"),
    "door": ("door/open", "door doors opportunity opportunities mauqa chance darwaza"), "gradcap": ("cloth/flag", "degree graduate graduation university expertise expert education taleem")}
AGAIN = {"eyes": "boom/deep heart/beat pro_sub_drop/soft",   # the same thing a second time, or its sound is already taken: another real sound of the same thing, never the same one twice
    "camera": "shutter/dslr shutter/mirror shutter/film", "book": "page/turn book/open paper/page", "question": "tock/glass clave/click tock/wood note/muted_pluck", "person": "step/tile step/wood step/stone", "quote": "bubblewrap/pop pop/pluck pop/soft",
    "laptop": "typing_key/deep keyboard/space", "palette": "spoon/stir pencil/write", "mic": "tap/soft tap/table", "tools": "metal/drop screwdriver/screw", "gradcap": "cloth/rustle swish/soft", "phone": "receive/drop notify/single", "clock": "stopwatch/tick tick/metal",
    "watch": "tick/metal stopwatch/tick", "calendar": "pen/ballpoint marker/whiteboard", "coins": "coin/drop coins/floor coin/cup", "medal": "coin/flip coin/soft", "diamond": "glass/clink shine/glint", "gift": "paper/crumple", "key": "keys/bunch key/table", "lock": "click/snap", "door": "door/creak door/shut",
    "house": "door/close", "globe": "whoosh/stick swish/soft", "loop": "whoosh/spin whoosh/rope", "signpost": "hit/wood knock/wood", "puzzle": "snap/finger zip_tie/pull", "target": "bow/shot", "bulb": "switch/small lamp/on", "cart": "chain/rattle", "cup": "cutlery/plate spoon/stir", "words": "title/bag slam/door title/door"}
SMALL_PANELS = ("toggle", "slider", "search", "comments", "counter", "progress")
SPOTS = ("left", "right", "topleft", "topright", "top", "lowleft", "lowright")
def own_things(folder):
    """Objects made for this user with things.js's kit: NAME.js beside the plan or in ~/.design-studio/things. Only one that has passed `edit.py thing` counts."""
    out = {}
    for d in (os.path.join(os.path.expanduser("~"), ".design-studio", "things"), os.path.join(folder or ".", "things")):
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            js = os.path.join(d, f); ok = js[:-3] + ".ok"
            if f.endswith(".js") and f[:-3] not in THINGS and re.fullmatch(r"[a-z][a-z0-9_]*\.js", f) and os.path.isfile(ok) and open(ok).read() == hashlib.md5(open(js, "rb").read()).hexdigest(): out[f[:-3]] = js
    return out
def thing_of(text): return next((k for k, v in THINGS.items() if text in v[1].split()), None)
INS = ("glide", "slide", "dive", "pixels", "dip", "bubble", "cut", "whip", "push", "zoom", "flash", "wipe", "blink", "bloom"); CAMS = ("open", "in", "out", "punch", "hold", "up", "down")
FONTS = dict(big="anton/Anton-Regular.ttf", sans="montserrat/Montserrat%5Bwght%5D.ttf", script="sacramento/Sacramento-Regular.ttf",
             serif="playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf", news="newsreader/Newsreader%5Bopsz,wght%5D.ttf@700", urdu="notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf")

# ---------- type: every letter is a drawn shape, so nothing depends on fonts loading in time
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
class Type:
    def __init__(s, folder, custom):
        s.f, s.folder, s.files = {}, folder, {}; os.makedirs(folder, exist_ok=True)
        for k, p in FONTS.items(): s.files[k] = (custom or {}).get(k) or p
    def font(s, k):
        if k not in s.f:
            src, _, wt = s.files[k].partition("@"); wt = int(wt or 760); path = src if os.path.isfile(src) else os.path.join(s.folder, os.path.basename(src).replace("%5B", "[").replace("%5D", "]"))
            if not os.path.isfile(path): urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/ofl/" + src, path)
            fixed = f"{path[:-4]}-{wt}.fixed.ttf"; f = TTFont(fixed if os.path.isfile(fixed) else path)
            if "fvar" in f:
                from fontTools.varLib.instancer import instantiateVariableFont
                f = instantiateVariableFont(f, {a.axisTag: (max(a.minValue, min(a.maxValue, wt)) if a.axisTag == "wght" else a.defaultValue) for a in f["fvar"].axes})
                if k == "urdu": path = path[:-4] + "-bold.ttf"; f.save(path)
                elif not os.path.isfile(src): f.save(fixed)   # a letter weight is worked out once
            s.f[k] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, path)
        return s.f[k]
    def glyphs(s, txt, k):
        f, gs, cm, em, _ = s.font(k); x = 0; out = []
        for c in txt:
            n = cm.get(ord(c)) or cm.get(ord("?")); g = gs[n]; p = SVGPathPen(gs, ntos=lambda v: str(int(round(v)))); b = BoundsPen(gs); T = (1000 / em, 0, 0, -1000 / em, 0, 0)
            g.draw(TransformPen(p, T)); g.draw(TransformPen(b, T)); out.append((p.getCommands(), x / em * 1000, g.width / em * 1000, b.bounds)); x += g.width
        return out, x / em * 1000
    def letters(s, txt):   # outlines for solid letters
        f, gs, cm, em, _ = s.font("big"); out = []
        for c in txt:
            g = gs[cm.get(ord(c)) or cm.get(ord("?"))]; p = SVGPathPen(gs, ntos=lambda v: str(int(round(v)))); g.draw(TransformPen(p, (1000 / em, 0, 0, 1000 / em, 0, 0))); out.append([p.getCommands(), g.width / em * 1000])
        return out
    def width(s, txt, k, size): return len(txt) * size * .46 if joined(txt) else s.glyphs(txt, k)[1] * size / 1000
joined = lambda t: bool(re.search(r"[\u0600-\u06ff]", t))   # Urdu and Arabic letters join: never split a word
clean = lambda t: re.sub(r"[^\w\u0600-\u06ff%$]+", "", t.lower())

MOVES = dict(slide=("opacity:0,y:26,x:-14", "opacity:1,y:0,x:0", .2, "power3.out"), blur=("opacity:0,y:10,filter:'blur(14px)'", "opacity:1,y:0,filter:'blur(0px)'", .3, "power2.out"),
             stamp=("opacity:0,scale:1.7", "opacity:1,scale:1", .1, "power2.in"), bounce=("opacity:0,scale:.2,y:30", "opacity:1,scale:1,y:0", .32, "back.out(2.4)"),
             type=("opacity:0", "opacity:1", .01, "none"), slash=("opacity:0,x:-70,skewX:-30", "opacity:1,x:0,skewX:0", .16, "expo.out"),
             scramble=("opacity:0", "opacity:1", .01, "none"), smear=("opacity:0,x:46,scaleX:1.7,filter:'blur(12px)'", "opacity:1,x:0,scaleX:1,filter:'blur(0px)'", .24, "expo.out"))
class Page:
    """Collects the drawing and the movement of one film."""
    def __init__(s, look, typ): s.look, s.t, s.js, s.back, s.front, s.cues, s.n, s.things, s.dark, s.met, s.lib = look, typ, [], [], [], [], 0, [], False, set(), None
    def id(s): s.n += 1; return f"e{s.n}"
    def move(s, line): s.js.append(line)
    def voice(s, name, given=""):
        """The sound of an object: its own, and a different one each time it comes back. None when all are used."""
        have = s.lib if s.lib is not None else None
        if have is None: import sound; have = s.lib = sound.library()
        got = next((x for x in [given, THINGS.get(name, ("",))[0], *AGAIN.get(name, "").split()] if x and x not in s.met and (not have or x in have or "/" not in x)), None); s.met.add(got); return got
    def cue(s, t, role, want="", opt=""): s.cues.append((max(0, t), role, want, opt))
    def text(s, txt, k, size, x, y, fill, at, dur=.2, anchor="start", rot=0, how="letters", skew=0):
        """One word. (x, y) is its baseline. Letters arrive one after another within `dur`."""
        w = s.t.width(txt, k, size); x -= dict(start=0, middle=w / 2, end=w)[anchor]; i = s.id(); shade = "" if how == "flat" else ' filter="url(#soft)"'
        if joined(txt): body = f'<g class="g"><text font-family="Urdu" direction="rtl" font-size="{size}" textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs" text-anchor="end" fill="{fill}">{html.escape(txt)}</text></g>'
        else: body = "".join(f'<g transform="translate({gx * size / 1000:.1f} 0)"><g class="g"><path transform="scale({size / 1000:.4f})" d="{d}"/></g></g>' for d, gx, gw, b in s.t.glyphs(txt, k)[0])
        s.reveal(i, at, dur, max(1, len(txt)))
        return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) skewX({skew})"{shade}><g id="{i}" fill="{fill}">{body}</g></g>', w
    def reveal(s, i, at, dur, n):
        a, b, d, e = MOVES[s.look["move"]]; s.move(f"tl.fromTo('#{i} .g',{{{a},transformOrigin:'50% 50%'}},{{{b},duration:{d},stagger:{max(.012, min(.05, dur / n)):.3f},ease:'{e}'}},{at:.3f});")
    def hero(s, txt, x, y, w, h, fill, at, dur=.3, depth=True, outline=False, k="big"):
        """A huge word pulled to fill the box."""
        i = s.id()
        if joined(txt): return f'<g id="{i}"><g class="g"><text x="{x + w / 2:.0f}" y="{y + h * .72:.0f}" font-family="Urdu" direction="rtl" font-size="{h * .8:.0f}" textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs" text-anchor="middle" fill="{fill}">{html.escape(txt)}</text></g></g>' + (s.reveal(i, at, .1, 1) or "")
        S = s.look; mode = S["hero"]; txt = s.case(txt, k); gl, _ = s.t.glyphs(txt, k); real = [g for g in gl if g[3]]; col = s.look["accent"] if fill is None else fill
        x0, x1 = min(g[1] + g[3][0] for g in real), max(g[1] + g[3][2] for g in real); y0, y1 = min(g[3][1] for g in real), max(g[3][3] for g in real); sx, sy = w / (x1 - x0), h / (y1 - y0); parts = []
        if S["fit"] == "keep": z = min(sx, sy); x += (w - (x1 - x0) * z) / 2; y += h - (y1 - y0) * z; sx = sy = z   # true letter shapes, standing on the same line
        for d, gx, gw, b in real:
            p = lambda dx, dy, f, more="": f'<path transform="translate({x + (gx - x0) * sx + dx:.1f} {y - y0 * sy + dy:.1f}) scale({sx:.4f} {sy:.4f})" d="{d}" fill="{f}"{more}/>'
            if outline: g = f'<path class="o" transform="translate({x + (gx - x0) * sx:.1f} {y - y0 * sy:.1f}) scale({sx:.4f} {sy:.4f})" d="{d}" pathLength="1000" fill="none" stroke="{col}" stroke-width="5" vector-effect="non-scaling-stroke"/>' + p(0, 0, col, ' class="fill" opacity="0"')
            elif mode == "extrude": g = "".join(p(q * 2.4, q * 2.4, mix(col, "#000000", .62)) for q in (5, 4, 3, 2, 1) if depth) + p(0, 0, "url(#hero)" if col == S["accent"] else col)
            elif mode == "offset" and depth: g = p(15, 13, S["alt"], ' style="mix-blend-mode:multiply"') + p(0, 0, col)
            elif mode == "slant" and depth: g = p(-26, 0, col, ' opacity=".22"') + p(-13, 0, col, ' opacity=".4"') + p(0, 0, col)
            elif mode == "glow" and depth: g = p(0, 0, col, ' filter="url(#glow)"') + p(0, 0, col)
            else: g = p(0, 0, col)
            parts.append(f'<g class="g">{g}</g>')
        st = max(.012, min(.045, dur / len(parts)))
        if outline:
            s.move(f"tl.fromTo('#{i} .o',{{strokeDasharray:1000,strokeDashoffset:1000}},{{strokeDashoffset:0,duration:.3,stagger:.015,ease:'power2.inOut'}},{at:.3f});"); s.move(f"tl.to('#{i} .fill',{{opacity:1,duration:.12,stagger:.012}},{at + .24:.3f});")
        elif S["move"] == "slide": s.move(f"tl.fromTo('#{i} .g',{{opacity:0,y:{h * .35:.0f},scaleY:1.35,transformOrigin:'50% 100%'}},{{opacity:1,y:0,scaleY:1,duration:.3,stagger:{st:.3f},ease:'expo.out'}},{at:.3f});")
        elif S["move"] == "stamp": s.move(f"tl.fromTo('#{i}',{{opacity:0,scale:1.5,rotation:-4,transformOrigin:'50% 50%'}},{{opacity:1,scale:1,rotation:-1.5,duration:.13,ease:'power3.in'}},{at:.3f});")
        elif S["move"] == "scramble":   # wrong letters first, each settles into the right one
            s.reveal(i, at + .1, dur + .1, len(parts)); rng = np.random.default_rng(len(txt)); wrong = ""; f = s.t.glyphs("abdeghknopqrsuvwxz", k)[0]
            for n, (d, gx, gw, b) in enumerate(real):
                for q in range(3):
                    r = f[rng.integers(len(f))]; j = s.id(); wrong += f'<path id="{j}" transform="translate({x + (gx - x0) * sx:.1f} {y - y0 * sy:.1f}) scale({sx:.4f} {sy:.4f})" d="{r[0]}" fill="{col}" opacity="0"/>'; a = at + q * .04; z = at + .13 + n * max(.012, min(.05, (dur + .1) / len(parts))); s.move(f"tl.set('#{j}',{{opacity:{(.35, .6, .8)[q]}}},{a:.3f});tl.set('#{j}',{{opacity:0}},{z if q == 2 else a + .04:.3f});")
            return f'<g id="{i}">{"".join(parts)}</g>{wrong}'
        else: s.reveal(i, at, dur, len(parts))
        return f'<g id="{i}"{' filter="url(#soft)"' if mode in ("sticker",) and depth else ""}>{"".join(parts)}</g>'
    def case(s, txt, k): return txt.upper() if k == "big" and s.look["caps"] else txt
    def tall(s, txt, w, h, k="big"):
        """The height a hero word really takes in a box of w by h."""
        if s.look["fit"] != "keep" or joined(txt): return h
        real = [g for g in s.t.glyphs(s.case(txt, k), k)[0] if g[3]]; ww = max(g[1] + g[3][2] for g in real) - min(g[1] + g[3][0] for g in real); hh = max(g[3][3] for g in real) - min(g[3][1] for g in real); return min(h, w * hh / ww)
    def arc(s, words, cx, cy, r, size, mid=-90, k="sans", accent=None, light="#fff", under=False):
        """Words round a circle, clockwise, centred on angle `mid`, each landing as it is spoken."""
        gap = size * .3; ws = [s.t.width(w["show"], kind(w, k), size) for w in words]; total = sum(ws) + gap * (len(ws) - 1); most = 2 * math.pi * r * .78
        if total > most: z = most / total; size *= z; gap *= z; ws = [q * z for q in ws]; total = most
        a = math.radians(mid) - total / 2 / r; out = []; turn = -90 if under else 90
        at = (lambda m: 2 * math.radians(mid) - m) if under else (lambda m: m)   # under: along the lower side, left to right
        for w, ww in zip(words, ws):
            i = s.id(); f = accent if w["big"] else light; k2 = kind(w, k); body = ""
            if joined(w["show"]):
                m = at(a + ww / 2 / r); body = f'<g transform="translate({cx + r * math.cos(m):.1f} {cy + r * math.sin(m):.1f}) rotate({math.degrees(m) + turn:.1f})"><g class="g"><text font-family="Urdu" direction="rtl" font-size="{size:.0f}" text-anchor="middle">{html.escape(w["show"])}</text></g></g>'
            else:
                for d, gx, gw, b in s.t.glyphs(w["show"], k2)[0]:
                    m = at(a + (gx + gw / 2) * size / 1000 / r); body += f'<g transform="translate({cx + r * math.cos(m):.1f} {cy + r * math.sin(m):.1f}) rotate({math.degrees(m) + turn:.1f})"><g class="g"><path transform="scale({size / 1000:.4f}) translate({-gw / 2:.0f} 0)" d="{d}"/></g></g>'
            s.reveal(i, w["t"], w["d"], max(1, len(w["show"]))); out.append(f'<g id="{i}" fill="{f}" filter="url(#soft)">{body}</g>'); a += (ww + gap) / r
        return "".join(out)
kind = lambda w, k: "script" if w["script"] else k
def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def sat(h): c = rgb(h); return (max(c) - min(c)) / 255
def mix(a, b, k): return "#%02x%02x%02x" % tuple(round(p * (1 - k) + q * k) for p, q in zip(rgb(a), rgb(b)))
def tone(c, back, far=.3):
    """The colour, moved lighter or darker until it can be read on a background of brightness `back`."""
    to = "#ffffff" if back < .5 else "#000000"
    for k in range(0, 10):
        q = mix(c, to, k / 10)
        if abs(bright(q) - back) >= far: return q
    return to
bright = lambda c: sum(v * k for v, k in zip(rgb(c), (.3, .59, .11))) / 255

# ---------- the plan
def parse(say):
    out = []
    for m in re.finditer(r"\*(.+?)\*|_(.+?)_|\[(.+?)\|(.+?)\]|(\S+)", say):
        big, scr = bool(m[1]), bool(m[2]) or bool(m[1] and re.fullmatch(r"_.+_", m[1]))
        for part in re.findall(r"\[.+?\|.+?\]|\S+", (m[1] or "").strip("_") or m[2] or (f"[{m[3]}|{m[4]}]" if m[3] else m[5])):
            if out and not re.search(r"\w", part): out[-1]["stop"] = part.strip("?"); continue   # a full stop left behind a starred word is not a word
            q = re.match(r"\[(.+?)\|(.+?)\]", part); show, spoken = (q[1], q[2].split()) if q else (part, [part])
            out.append(dict(show=show.strip(".,;:!") or show, stop=(re.findall(r"[.,;:!?…]+$", show) or [""])[0].replace("?", ""), spoken=[clean(x) for x in spoken], big=big, script=scr))
    return out
SMALL = set("the and that this with from your you they them then than have has had was were will would could should into onto over what when which where who how for are not but its it's i'm i'll we're there their our his her she him very really just also because about been being does did done some any all can get got let see say says said one ones thing things like make makes made".split())
def times(shots, dur, joins):
    for i, s in enumerate(shots): s["t0"] = 0 if i == 0 else round(max(shots[i - 1]["t0"] + .3, s["words"][0]["t"] - .02) * FPS) / FPS
    for t in joins:   # where two clips meet, a shot begins exactly there
        near = min(shots, key=lambda x: abs(x["t0"] - t))
        if near is not shots[0] and abs(near["t0"] - t) <= .3: near["t0"] = t
    for i, s in enumerate(shots): s["t1"] = shots[i + 1]["t0"] if i + 1 < len(shots) else dur
def mend(shots, dur, joins):
    """Repairs what would look wrong, before anything slow starts: shots too short to read, a big word that arrives just before the cut, a shot without its big word."""
    name = lambda s: "'" + " ".join(w["show"] for w in s["words"]) + "'"; wall = lambda i: i <= 0 or i >= len(shots) or any(abs(shots[i]["t0"] - t) < .05 for t in joins); told = []
    def melt(i):   # shot i+1 goes into shot i
        a, b = shots[i], shots[i + 1]; keep = b if a.get("auto") and not b.get("auto") else a; ws = a["words"] + b["words"]; first = next((w for w in ws if w["big"]), None)
        for w in ws: w["big"] = w is first or w["big"] and keep["shot"] in ("behind", "arc", "studio", "stack", "chips", "caption", "orbit")
        new = dict(keep, words=ws); new.pop("at", None); told.append(f"{name(a)} and {name(b)} are one shot now"); shots[i:i + 2] = [new]
    for _ in range(60):
        times(shots, dur, joins); done = True
        for i, s in enumerate(shots):
            n = len(s["words"]); room = lambda k: 0 <= k < len(shots) and shots[k]["shot"] not in FULL and len(shots[k]["words"]) + n <= 10
            if s["t1"] - s["t0"] < .55 and len(shots) > 1:
                if not wall(i) and room(i - 1): melt(i - 1); done = False; break
                if not wall(i + 1) and room(i + 1): melt(i); done = False; break
            late = next((w for w in s["words"] if w["big"] and s["t1"] - w["t"] < .5), None) if i + 1 < len(shots) else None
            if late:
                if sum(w["big"] for w in s["words"]) > 1: late["big"] = False; told.append(f"'{late['show']}' came too late to be big"); done = False; break
                early = [w for w in s["words"] if w is not late and s["t1"] - w["t"] >= .5 and len(clean(w["show"])) > 3 and clean(w["show"]) not in SMALL and not w["script"]]
                if early: w = max(early, key=lambda w: len(w["show"])); w["big"], late["big"] = True, False; told.append(f"big word '{w['show']}' instead of '{late['show']}', which came just before the cut"); done = False; break
                if not wall(i + 1) and room(i + 1): melt(i); done = False; break
                if not s.get("_said"): s["_said"] = 1; told.append(f"LOOK: '{late['show']}' in {name(s)} is seen for only {s['t1'] - late['t']:.2f} s")
            if not s.get("auto") and s["shot"] != "caption" and not any(w["big"] for w in s["words"]):
                w = max(s["words"], key=lambda w: (s["t1"] - w["t"] > .5) * 20 + (clean(w["show"]) not in SMALL) * 10 + min(9, len(w["show"]))); w["big"] = True; told.append(f"'{w['show']}' is the big word in {name(s)}"); done = False; break
        if done: break
    times(shots, dur, joins); [print("  mended: " + t if not t.startswith("LOOK") else "  " + t) for t in told]
    for q in shots:
        if q.get("auto") and q["t1"] - q["t0"] > 2.5: print(f"  LOOK: no shot is planned for {q['t0']:.1f}-{q['t1']:.1f} s, only small captions: {name(q)[:90]}")
    for a, b in zip(shots, shots[1:]):
        if a["shot"] == b["shot"] not in ("line", "scene") and not a.get("auto"): print(f"  LOOK: two '{a['shot']}' shots in a row: {name(b)}")
def draft(words, joins, dur):
    """A first plan from the speech alone: where a thought turns, which word is big, a different shot each time. A starting point: improve it by meaning."""
    parts, cur = [], []
    for i, w in enumerate(words):
        cur.append(i); nxt = words[i + 1] if i + 1 < len(words) else None; long = w["end"] - words[cur[0]]["start"]
        if not nxt or any(w["start"] < t <= nxt["start"] + .12 for t in joins) or long > .8 and (re.search(r"[.!?,;:]$", w["text"]) or nxt["start"] - w["end"] > .25) or long > 1.35 and clean(w["text"]) not in SMALL or long > 2.1: parts.append(cur); cur = []
    go = ["behind", "window", "arc", "studio", "glow", "ticker", "orbit", "poster", "ring", "stack"]; k = 0; out, have = [], []
    for n, p in enumerate(parts):
        end = words[p[-1]]["end"]; good = [i for i in p if end - words[i]["start"] > .45] or p; num = [i for i in good if re.search(r"\d", words[i]["text"])]; big = num[0] if num else max(good, key=lambda i: (clean(words[i]["text"]) not in SMALL) * 20 + len(clean(words[i]["text"])))
        shot = "count" if num else "behind" if n in (0, len(parts) - 1) else go[1 + k % (len(go) - 1)]; k += shot not in ("count", "behind") or 0 < n < len(parts) - 1
        it = next((i for i in p if thing_of(clean(words[i]["text"])) and end - words[i]["start"] > .55), None); kind = it is not None and thing_of(clean(words[it]["text"]))
        if kind and n and len(have) < n / 2.2 and kind not in have and out[-1]["shot"] != "object": have.append(kind); shot, big = "object", it
        out.append(dict(say=" ".join(f"*{words[i]['text'].strip('.,;:!?')}*" if i == big else words[i]["text"] for i in p), shot=shot))
    return dict(look={}, shots=out)
def timeline(plan, words, dur):
    if not isinstance(plan, dict) or not plan.get("shots"): sys.exit("The plan has no \"shots\". See the example in edit.py -h, or write a first one with edit.py draft.")
    want = [n for n, q in enumerate(plan["shots"], 1) if q.get("shot") == "scene" or q.get("scene") or q.get("view") or q.get("scene_options")]; asked = bool(re.search(r"cinema|सिनेमा|سینما|سنیما", str(plan.get("cinema") or ""), re.I))
    if want and not asked: sys.exit(f"Shot {want[0]} is an animated scene. A normal edit has none: use the person, big words, a panel or a solid object. Scenes are Cinema Mode (the cinema-mode skill) which is slow and off until the user switches it on by its name. Their own words, with that name in them, then go into the plan: \"cinema\": \"...\"")
    if asked and not os.path.isfile(os.path.join(CINEMA, "scenes.js")): sys.exit("The cinema-mode skill is not here. Update Design Studio.")
    old = sorted({q.get("scene") for q in plan["shots"]} & ({*own_ready()} - {"plain"}))
    if old and len(str(plan.get("last_resort", ""))) < 25: sys.exit(f"The ready room ({', '.join(old)}) is the last resort: one soft 3D room for every story looks generated. Choose a look for THIS story first (cinema-mode, references/look.md). Only when nothing else can work, write the reason into the plan: \"last_resort\": \"...\"")
    said = [clean(w["text"]) for w in words]; cur = 0; shots = []
    for n, s in enumerate(plan["shots"], 1):
        if plan.get("_bare") and s.get("shot") in ON_PERSON | WORLD and (s["shot"] not in OVER or s.get("with")):
            if s["shot"] not in OVER: print(f"  mended: shot {n} ({s['shot']}) needs a person in front of the camera, so it is 'behind' now")
            s = {k: v for k, v in s.items() if k != "with"} | dict(shot=s["shot"] if s["shot"] in OVER else "behind")
        if s.get("shot") == "line" and not plan.get("_bare"): s = dict(s, shot="caption")
        if s.get("tone") not in (None, "strong", "normal", "soft"): sys.exit(f"Shot {n}: \"tone\" is strong, normal or soft")
        if s.get("shot") not in ON_PERSON | FULL | WORLD: sys.exit(f"Shot {n}: '{s.get('shot')}' is not a shot. Use: {' '.join(sorted(ON_PERSON | FULL | WORLD))}")
        if s.get("shot") == "scene":
            if plan.get("_bare") and not s.get("media"): s = dict(s, shot="line")
            else:
                have = {*own_ready(), *own_scenes(plan.get("_dir"))}; m = s.get("media"); src = m and (m if os.path.isfile(m) else os.path.join(plan.get("_dir") or ".", m))
                if m and not os.path.isfile(src): sys.exit(f"Shot {n}: the clip {m} is not there")
                if not m and s.get("scene") not in have: sys.exit(f"Shot {n}: a 'scene' shot needs \"media\" (a finished clip) or \"scene\": one of {' '.join(sorted(have))}. A new one is tested first: python edit.py scene NAME.js")
                s["_src"] = src
        for key, ok in (("in", INS), ("cam", CAMS)):
            if s.get(key) and s[key] not in ok: sys.exit(f"Shot {n}: \"{key}\" is one of: {' '.join(ok)}")
        ws = parse(s.get("say", "")); first = [x for w in ws for x in w["spoken"] if x]
        if not first: sys.exit(f"Shot {n}: \"say\" is empty.")
        if s["shot"] == "count" and not any(w["big"] and re.search(r"\d", w["show"]) for w in ws): s = dict(s, shot="window"); print(f"  mended: shot {n} had no number to count, so it is 'window' now")
        if s["shot"] == "card" and not s.get("media"): s = dict(s, shot="ticker"); print(f"  mended: shot {n} had no picture for a card, so it is 'ticker' now")
        if s["shot"] == "panel":
            wrong = panels.validate(s)
            if wrong: sys.exit(f"Shot {n}: {wrong}")
        if s["shot"] == "object":
            hit = next(((w, thing_of(x)) for w in ws for x in w["spoken"] if thing_of(x) and (not s.get("object") or thing_of(x) == s["object"])), None)
            mine = own_things(plan.get("_dir"))
            if s.get("object") and s["object"] not in THINGS and s["object"] not in mine: print(f"  mended: there is no tested object '{s['object']}' (there are: {' '.join([*THINGS, *mine])}), so shot {n} is 'ticker' now. To make one: references/objects.md"); s = dict(s, shot="ticker")
            elif not hit and not s.get("object"): print(f"  mended: shot {n} names no object, so it is 'ticker' now"); s = dict(s, shot="ticker")
            else:
                s = dict(s, object=s.get("object") or hit[1])
                if hit: [w.update(big=w is hit[0]) for w in ws]   # it arrives on its own word
                if s["object"] == "words" and any(joined(w["show"]) for w in ws if w["big"]): s = dict(s, shot="ticker"); print(f"  mended: joined letters cannot be made solid, so shot {n} is 'ticker' now")
        if s.get("with"):
            mine = own_things(plan.get("_dir")); keep_ = []
            for q in s["with"] if isinstance(s["with"], list) else [s["with"]]:
                q = {"object": q} if isinstance(q, str) else dict(q); k = q.get("object")
                if k not in THINGS and k not in mine: print(f"  mended: shot {n}: there is no tested object '{k}', left out (there are: {' '.join([*THINGS, *mine])})"); continue
                if q.get("at") not in (None, *SPOTS): sys.exit(f"Shot {n}: \"at\" is one of: {' '.join(SPOTS)}")
                for key in ("on", "off"):
                    if q.get(key) and not any(clean(q[key]) in w["spoken"] for w in ws): sys.exit(f"Shot {n}: '{q[key]}' (\"{key}\" of {k}) is not a word of this shot")
                keep_.append(q)
            s = dict(s, **{"with": keep_})
            if s["shot"] == "eyes": print(f"  mended: shot {n} is eye to eye, nothing may stand beside the face"); s.pop("with")
            elif s["shot"] == "panel" and s.get("panel") in SMALL_PANELS: s["with"] = [dict(q, at="lowleft" if n_ % 2 == 0 else "lowright") if q.get("at") not in ("lowleft", "lowright") else q for n_, q in enumerate(s["with"])]   # below a small panel there is room
            elif s["shot"] not in ON_PERSON: print(f"  mended: shot {n} ({s['shot']}) fills the screen by itself, so nothing stands beside it"); s.pop("with")
        if s.get("media") and not any(os.path.isfile(os.path.join(d, s["media"])) for d in ("", plan.get("_dir", ""))): sys.exit(f"Shot {n}: media not found: {s['media']}")
        at = next((i for i in range(cur, len(said) - len(first) + 1) if said[i:i + len(first)] == first and words[i]["start"] >= s.get("at", 0) - .01), None)
        if at is None: sys.exit(f"Shot {n}: \"{' '.join(first)}\" is not spoken after {words[min(cur, len(words) - 1)]['start']:.2f} s. Next words are: {' '.join(w['text'] for w in words[cur:cur + 14])}")
        if at > cur: shots.append(dict(shot="caption", auto=True, words=[dict(show=w["text"].strip(".,;:!"), big=False, script=False, t=max(0, w["start"] - .1), d=.12) for w in words[cur:at]]))
        i = at
        for w in ws:
            k = max(1, len([x for x in w["spoken"] if x])); w["t"], w["d"] = max(0, words[i]["start"] - .1), min(.18, max(.08, words[i + k - 1]["end"] - words[i]["start"])); i += k
        shots.append(dict(s, words=ws)); cur = i
    if cur < len(words): shots.append(dict(shot="caption", auto=True, words=[dict(show=w["text"].strip(".,;:!"), big=False, script=False, t=max(0, w["start"] - .1), d=.12) for w in words[cur:]]))
    mend(shots, dur, plan.get("_joins", []))
    for q in shots:
        if q["shot"] == "panel" and q["t1"] - q["t0"] < panels.LEAST[q["panel"]]: print(f"  LOOK: the {q['panel']} panel needs {panels.LEAST[q['panel']]} s and has {q['t1'] - q['t0']:.1f} s: put more of the sentence in it")
    for q in shots:
        if q["shot"] == "object" and q.get("object") == "words" and (w := next((w for w in q["words"] if w["big"]), q["words"][0]))["t"] - q["t0"] > .5: print(f"  LOOK: the black screen at {q['t0']:.1f} s stands empty for {w['t'] - q['t0']:.1f} s before '{w['show']}'. Give the words before it to the shot before")
    near_ = [q["t0"] for q in shots if q["shot"] == "eyes"]
    if len(near_) > max(2, dur / 30): print(f"  LOOK: {len(near_)} times eye to eye: it only shocks when it is rare. Keep the one or two strongest lines")
    crowd = [q for q in shots if len(q.get("with") or []) > 2]; round_ = [len(q["with"]) for q in shots if q.get("with")]
    if len(crowd) > max(1, dur / 40): print(f"  LOOK: {len(crowd)} shots have three or more things round the person (" + "; ".join("'" + " ".join(w["show"] for w in q["words"])[:44] + "'" for q in crowd) + "): too much to look at while reading. Only a list needs that; elsewhere keep the one thing the line is about")
    elif round_ and sum(round_) / len(round_) > 1.6: print(f"  LOOK: {sum(round_)} things in {len(round_)} shots: crowded. One thing for one idea, two when the line names two")
    pairs = [i for i, q in enumerate(shots) if q.get("with") and {x.get("at") for x in q["with"]} == {"left", "right"}]
    if len(pairs) > 3 and len(pairs) > .25 * len([q for q in shots if q.get("with")]): print(f"  LOOK: one thing left and one right in {len(pairs)} shots ({', '.join(str(i + 1) for i in pairs)}): a template. Keep three; elsewhere one large thing, two at different heights, or top and low")
    if plan.get("_bare"): return shots   # the scenes themselves carry a film without footage
    if dur > 12:   # the first seconds decide whether anyone stays: the biggest things belong there, not after them
        big_ = [q["t0"] for q in shots if q["shot"] in FULL | WORLD | {"eyes"}]; first = min(big_, default=dur); edge = min(15, dur * .5); marks = [first, *[t for t in big_ if first < t < edge], edge]; hole = max(zip(marks, marks[1:]), key=lambda m: m[1] - m[0]) if first < edge else (first, first)
        if first > 3: print(f"  LOOK: the first full change of world comes at {first:.1f} s; most have left by then. Turn the first strong word (before 3 s) into a full \"object\" shot")
        elif hole[1] - hole[0] > 6.5: print(f"  LOOK: the opening goes flat from {hole[0]:.1f} to {hole[1]:.1f} s. One more full change of world there (object, panel, card)")
    solid_ = sorted([(0, 0)] + [(q["t0"], q["t1"]) for q in shots if q["shot"] in FULL] + [(q["t0"], q["t1"]) for q in shots if q.get("with") or q["shot"] == "eyes"] + [(dur, dur)]); far = 0   # words alone, for too long
    for a, b in solid_:
        if a - far > (1.2 if not far else 3.5): print(f"  LOOK: from {far:.1f} to {a:.1f} s there are only words. Put things beside the person there (\"with\", see objects.md)")
        far = max(far, b)
    return shots

# ---------- the person
def finder():
    """Finds a face: middle, top, width, height, all from 0 to 1. None when this OpenCV cannot do it; then the outline of the person is used."""
    import cv2; p = os.path.join(HERE, "..", "assets", "face", "yunet.onnx")
    try: cv2.setLogLevel(2)
    except AttributeError: pass
    try: data = np.fromfile(p, np.uint8); d = cv2.FaceDetectorYN.create("onnx", data, np.zeros(0, np.uint8), (360, 640), .6)   # from memory: folders with foreign letters are fine
    except Exception: return None
    def see(im):
        h, w = im.shape[:2]; z = 640 / max(h, w); q = cv2.resize(im, (round(w * z), round(h * z))); d.setInputSize((q.shape[1], q.shape[0])); r = d.detect(q)[1]
        if r is None: return None
        x, y, a, b = max(r, key=lambda v: v[2] * v[3])[:4]; H1, W1 = q.shape[:2]; return float((x + a / 2) / W1), float(y / H1), float(a / W1), float(b / H1)
    return see
def heads(clip, shots):
    """Head position and how bright the wall is, for every shot, in film pixels."""
    import cv2
    from clips import person
    ses = []; eye = finder(); stamp = f"3-{bool(eye)}-{os.path.getsize(clip)}-{int(os.path.getmtime(clip))}"; mem = os.path.splitext(clip)[0] + ".faces.json"   # what was seen in a frame is kept: a changed plan does not look again
    try: seen = json.load(open(mem, encoding="utf-8")); seen = seen if seen.get("clip") == stamp else {"clip": stamp}
    except (OSError, ValueError): seen = {"clip": stamp}
    size = len(seen)
    def net(im):
        x = cv2.resize(im, (320, 320), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype("float32"); x = (x / max(x.max(), 1) - [.485, .456, .406]) / [.229, .224, .225]
        return ses[0].run(None, {ses[0].get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype("float32")})[0][0, 0]
    cap = cv2.VideoCapture(clip); cw, ch, f = cap.get(3), cap.get(4), cap.get(5) or 30; z = max(W / cw, H / ch); ox, oy = (W - cw * z) / 2, (H - ch * z) / 2; last = None
    def head(im):
        """Head box from the outline of the person: from the hair down until the height is 1.3 times the usual width."""
        m = net(im); f = eye and eye(im)
        if f:   # a face was seen: exact, and long hair, hats or a chair behind cannot fool it. The outline only tells where the hair begins
            x, y, fw, fh = f; k = m.shape[1]; col = m[:, max(0, int((x - fw * .3) * k)):int((x + fw * .3) * k) + 1].max(1) > .5; at = np.flatnonzero(col[:int((y + fh * .5) * len(m)) + 1]); t = at[-1] if len(at) else 0
            while len(at) and t > 0 and col[t - 1]: t -= 1
            return x, float(np.clip(t / len(m) if len(at) else y - fh * .3, y - fh * .5, y - fh * .08)), fw * 1.3, y + fh
        rows = np.array([np.ptp(np.flatnonzero(r > .5)) + 1 if (r > .5).any() else 0 for r in m]); k = m.shape[1]; at = np.flatnonzero(rows > k * .05)
        if not len(at): return None
        t = at[0]
        for b in range(t + 6, len(rows)):
            w = np.median(rows[t:b]); 
            if b - t >= 1.3 * w * cw / ch: break
        mid = np.median([np.flatnonzero(r > .5).mean() for r in m[t:b] if (r > .5).any()]); return mid / k, t / len(rows), w / k, b / len(rows)
    for s in shots:
        got, lum = [], []
        for q in ((.1, .3, .5, .7, .9) if s["t1"] - s["t0"] > .5 else (.5,)):
            fr = int((s["t0"] + (s["t1"] - s["t0"]) * q) * f)
            if str(fr) not in seen:
                cap.set(cv2.CAP_PROP_POS_FRAMES, fr); ok, im = cap.read()
                if not ok: continue
                ses = ses or [person()]; h = head(im) if ses[0] else None; k = [float(im[: int(ch * .45)].mean() / 255), [float(v) for v in h] if h else None]
                if ses[0]: seen[str(fr)] = k
            else: k = seen[str(fr)]
            lum.append(k[0]); h = k[1]
            if h: got.append(h)
        if got: last = np.median(got, axis=0); last[1] = min(g[1] for g in got) if eye else last[1]; last[3] = max(g[3] for g in got) if eye else last[3]   # she moves, the camera moves: words stay clear of the face all the time
        x, t, w, b = last if last is not None else (.5, .25, .3, .48)
        s["head"] = dict(x=x * cw * z + ox, top=t * ch * z + oy, w=w * cw * z, chin=b * ch * z + oy); s["wall"] = float(np.mean(lum)) if lum else .3; s["found"] = bool(got)
    if len(seen) > size: json.dump(seen, open(mem, "w", encoding="utf-8"))
    if last is None: print("No person was found: type is placed as if the head were in the upper middle. Check the stills.")
def cut_all(clip):
    """The person of the whole clip, cut out once and kept beside it, so changing the plan never cuts again. Started early (edit.py cut) it is ready by the time the plan is."""
    out = os.path.splitext(clip)[0] + ".cut.webm"; part = out[:-5] + ".part.webm"
    ready = lambda: os.path.isfile(out) and os.path.getmtime(out) > os.path.getmtime(clip)
    busy = lambda: os.path.isfile(part) and time.time() - os.path.getmtime(part) < 45
    if not ready() and busy(): print("The person is already being cut out; waiting for it", flush=True)
    while not ready() and busy(): time.sleep(1)
    if not ready():
        print("Cutting the person out of the whole clip (the slow step, done once)", flush=True); tmp = out[:-5] + ".tmp.mp4"
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", clip, "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], check=True); open(part, "wb").close()
        bad = subprocess.run([sys.executable, os.path.join(HERE, "cutout.py"), tmp, part]).returncode; os.remove(tmp)
        if bad: sys.exit("The cutout failed. See the message above.")
        os.replace(part, out)
    return out
def cut_ahead(clip):   # in the background, while the plan is being written
    f = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name == "nt" else 0
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "cut", os.path.abspath(clip)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=f, close_fds=True)
def cutouts(clip, shots, proj, given):
    need = [s for s in shots if s["shot"] in CUT or s.get("cut")]
    if given and given.lower().endswith(".webm"): subprocess.run([sys.executable, os.path.join(HERE, "cutout.py"), clip, given, "--test"])   # says so when skin would look wrong
    if not given and need and info(clip)[0] <= 150: given = cut_all(clip)
    if given: rel = "assets/cut" + os.path.splitext(given)[1]; there = os.path.join(proj, rel); os.path.isfile(there) and os.path.getsize(there) == os.path.getsize(given) and os.path.getmtime(there) >= os.path.getmtime(given) or shutil.copy(given, there); return [(0, info(clip)[0], rel)]
    runs = []
    for s in shots:
        if s["shot"] in CUT or s.get("cut"):
            if runs and abs(runs[-1][1] - s["t0"]) < .02: runs[-1][1] = s["t1"]
            else: runs.append([s["t0"], s["t1"]])
    last = max(s["t1"] for s in shots)
    for q, r in enumerate(runs): r[1] = min(r[1] + .25, runs[q + 1][0] if q + 1 < len(runs) else last)   # the person stays in front while the old words leave
    out = []; os.makedirs(os.path.join(proj, "assets/cut"), exist_ok=True); stamp = f"{os.path.getsize(clip)}-{int(os.path.getmtime(clip))}"
    for a, b in runs:
        n = "assets/cut/" + hashlib.md5(f"{stamp}{a:.3f}{b:.3f}".encode()).hexdigest()[:10]; p = os.path.join(proj, n)
        if not os.path.isfile(p + ".webm"):
            print(f"Cutting the person out, {a:.2f}-{b:.2f} s (the slow step, done once)", flush=True)
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", clip, "-t", f"{b - a:.3f}", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", p + ".mp4"], check=True)
            if subprocess.run([sys.executable, os.path.join(HERE, "cutout.py"), p + ".mp4", p + ".part.webm"]).returncode: sys.exit("The cutout failed. See the message above.")
            os.replace(p + ".part.webm", p + ".webm"); os.remove(p + ".mp4")
        out.append((a, b, n + ".webm"))
    return out

# ---------- the shots. Each returns nothing: it adds drawings behind (P.back) and in front (P.front) of the person
def world(L, t0, t1, P, cx, cy, r):
    """What is drawn on the paper of a 'studio' shot."""
    a, k = L["accent"], L["world"]; j = P.id(); g = ""
    if k == "arch": g = f'<path d="M{W * .13:.0f} {H + 20}V{H * .52:.0f}A{W * .37:.0f} {W * .37:.0f} 0 0 1 {W * .87:.0f} {H * .52:.0f}V{H + 20}Z" fill="{mix(L["light"], a, .22)}"/>'
    if k == "dots": g = f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 1.02:.0f}" fill="{a}"/><rect width="{W}" height="{H * .5:.0f}" fill="url(#dots)" opacity=".35"/>'
    if k == "blobs": g = "".join(f'<circle cx="{W * x:.0f}" cy="{H * y:.0f}" r="{W * z:.0f}" fill="{c}"/>' for x, y, z, c in ((.05, .12, .3, L["alt"]), (.98, .3, .24, a), (.1, .82, .34, a), (.95, .9, .3, L["alt"])))
    if k == "grid": g = "".join(f'<path d="M{W * x / 6:.0f} 0V{H}" stroke="{L["dark"]}" stroke-opacity=".13" stroke-width="2"/>' for x in range(1, 6)) + "".join(f'<path d="M0 {H * y / 10:.0f}H{W}" stroke="{L["dark"]}" stroke-opacity=".13" stroke-width="2"/>' for y in range(1, 10)) + f'<rect y="{H * .7:.0f}" width="{W}" height="{H * .3:.0f}" fill="{a}"/>'
    if k == "stripes": g = "".join(f'<path d="M{W * x:.0f} {H + 20}L{W * (x + .62):.0f} -20H{W * (x + .62 + z):.0f}L{W * (x + z):.0f} {H + 20}Z" fill="{a}"/>' for x, z in ((-.25, .16), (.02, .05), (.42, .3)))
    if k == "stripes": g = f'<g opacity=".3">{g}</g>'
    if k == "glow": g = f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{W * .8:.0f}" fill="url(#lamp)"/>'
    if k == "rays": g = "".join(f'<path d="M{cx:.0f} {cy:.0f}L{cx + 2600 * math.cos(q * math.pi / 9):.0f} {cy + 2600 * math.sin(q * math.pi / 9):.0f}L{cx + 2600 * math.cos((q + .5) * math.pi / 9):.0f} {cy + 2600 * math.sin((q + .5) * math.pi / 9):.0f}Z" fill="{a}"/>' for q in range(18)) + f'<rect width="{W}" height="{H}" fill="url(#dots)" opacity=".16"/>'
    if k == "lamp": g = beam(L, cx)
    if g: P.move(f"tl.fromTo('#{j}',{{y:{H * .06:.0f},opacity:0}},{{y:0,opacity:1,duration:.45,ease:'expo.out'}},{t0:.3f});")
    return f'<g id="{j}">{g}</g>'
def beam(L, cx): return f'<path d="M{cx - W * .1:.0f} -40H{cx + W * .1:.0f}L{cx + W * .5:.0f} {H * .9:.0f}H{cx - W * .5:.0f}Z" fill="url(#beam)" filter="url(#fog)"/>'
def marks(P, x, y, w, h, t, on, small=False):
    """Little things round the big word. Each look has its own kind, or none."""
    L = P.look; k = L.get("marks"); a = tone(L["accent"], on, .18) if k != "brackets" else L["accent"]; out = ""
    if k == "brackets":
        z = 44; q = 26
        for ax, ay, dx, dy in ((x - q, y - q, 1, 1), (x + w + q, y + h + q, -1, -1)):
            j = P.id(); out += f'<path id="{j}" d="M{ax:.0f} {ay + dy * z:.0f}V{ay:.0f}H{ax + dx * z:.0f}" fill="none" stroke="{a}" stroke-width="15"/>'; P.move(f"tl.fromTo('#{j}',{{x:{-dx * 60},y:{-dy * 60},opacity:0}},{{x:0,y:0,opacity:1,duration:.32,ease:'expo.out'}},{t:.3f});")
    if k == "crosses":
        for q, (ax, ay, z) in enumerate(((x + w - 40, y - 74, 34), (x + 14, y + h + 76, 22), (x + w + 4, y + h + 44, 13))):
            ax = min(W * .95, max(W * .05, ax)); j = P.id(); out += f'<g transform="translate({ax:.0f} {ay:.0f})"><path id="{j}" d="M{-z} 0H{z}M0 {-z}V{z}" stroke="{a}" stroke-width="{z * .5:.0f}" stroke-linecap="round"/></g>'; P.move(f"tl.fromTo('#{j}',{{scale:0,rotation:-120,transformOrigin:'50% 50%'}},{{scale:1,rotation:18,duration:1.1,ease:'expo.out'}},{t + q * .05:.3f});")
    if k == "doodles":
        j = P.id(); out += f'<g id="{j}">' + "".join(f'<path class="d" pathLength="1000" d="M{x + w * .5 + math.cos(v) * (w * .5 + 10):.0f} {y + h * .5 + math.sin(v) * (h * .5 + 26):.0f}l{math.cos(v) * 54:.0f} {math.sin(v) * 54:.0f}" stroke="{L["light"]}" stroke-width="12" stroke-linecap="round"/>' for v in (-.35, -.6, -.85, 2.5, 2.8)) + "</g>"; P.move(f"tl.fromTo('#{j} .d',{{strokeDasharray:1000,strokeDashoffset:1000,opacity:0}},{{strokeDashoffset:0,opacity:1,duration:.22,stagger:.03,ease:'power2.out'}},{t + .08:.3f});")
    if k == "squares":   # a short trail of squares that carries the word in
        z = 46; path = [(x + w + 230 - q * 58, y - 190 + q * 46 + (q % 2) * 24) for q in range(6)]
        for q, (ax, ay) in enumerate(path): j = P.id(); out += f'<rect id="{j}" x="{ax:.0f}" y="{ay:.0f}" width="{z}" height="{z}" fill="{L["dark"]}" opacity="0"/>'; P.move(f"tl.set('#{j}',{{opacity:{.25 + .13 * q:.2f}}},{max(0, t - .24 + q * .035):.3f});tl.to('#{j}',{{opacity:0,duration:.1}},{max(0, t - .24 + q * .035) + .1:.3f});")
    return out
def drawn(P, d, col, w, t, dur=.45):
    j = P.id(); P.move(f"tl.fromTo('#{j}',{{strokeDasharray:1000,strokeDashoffset:1000,opacity:0}},{{strokeDashoffset:0,opacity:1,duration:{dur},ease:'power2.inOut'}},{t:.3f});"); return f'<path id="{j}" pathLength="1000" d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
def ellipse(cx, cy, rx, ry): return f"M{cx - rx * .55:.0f} {cy - ry * .92:.0f}C{cx + rx * .4:.0f} {cy - ry * 1.35:.0f} {cx + rx * 1.12:.0f} {cy - ry * .8:.0f} {cx + rx:.0f} {cy:.0f}C{cx + rx * .9:.0f} {cy + ry * 1.15:.0f} {cx - rx * .7:.0f} {cy + ry * 1.3:.0f} {cx - rx:.0f} {cy + ry * .1:.0f}C{cx - rx * 1.12:.0f} {cy - ry * .8:.0f} {cx - rx * .1:.0f} {cy - ry * 1.2:.0f} {cx + rx * .5:.0f} {cy - ry * 1.02:.0f}"
def props(P, s, n, q, back, front, low):
    """A solid thing beside, above or before the person, in the room itself. It arrives on its word, floats, and leaves with the shot or drops on the word "off"."""
    L, hd, ws, t0, t1 = P.look, s["head"], s["words"], s["t0"], s["t1"]; hear = lambda k: next((w["t"] for w in ws if clean(q[k]) in w["spoken"]), None) if q.get(k) else None
    at = hear("on"); at = next((w["t"] for w in ws if w["big"]), t0) if at is None else at; at = max(t0 + .04, at - .05 + float(q.get("wait", 0))); off = next((w["t"] for w in ws[::-1] if q.get("off") and clean(q["off"]) in w["spoken"]), None); cx, top, hw, chin = hd["x"], hd["top"], hd["w"], hd["chin"]; mid = (top + chin) / 2; name = q["object"]
    side = "left" if cx > W / 2 else "right"; spot = q.get("at") or (side, {"left": "right", "right": "left"}[side], "topleft", "topright", "lowleft", "lowright")[n % 6]; wide = W * .34 * float(q.get("size", 1)); half = wide * .5
    gap = max(hw * .95, W * .19); x = {"left": cx - gap - half, "right": cx + gap + half, "topleft": W * .2, "topright": W * .8, "top": cx, "lowleft": W * .2, "lowright": W * .8}[spot]; x = min(W * .97 - half, max(W * .03 + half, x))
    y = mid + H * .015 if spot in ("left", "right") else max(H * .07 + half, top - half * .55) if spot != "top" else max(H * .06 + half, top - half * 1.05) if spot == "top" else 0
    if spot in ("left", "right") and s["shot"] in ("behind", "pair", "glow", "ring", "count"): y = max(y, top + half * 1.2 + H * .022)   # below the big word
    if spot in ("topleft", "topright") and s["shot"] in ("arc", "orbit"): y = max(H * .07 + half, top - half * .1 if s["shot"] == "orbit" else y); x += W * (.03 if x > W / 2 else -.03)   # beside the ring of words
    if spot in ("lowleft", "lowright"): y = min(H * .86 - half * .5, max(chin + H * .27, mid + H * .3))
    if s["shot"] == "panel": x = W * (.27 if spot == "lowleft" else .73); y = H * .795; wide *= 1.1   # under the panel
    x += W * float(q.get("dx", 0)); y += H * float(q.get("dy", 0)); css = wide * 1.36; S = 760 if css > 420 else 560; c, d = P.id(), P.id(); acc, light, dark = L["accent"], L["light"] if bright(L["light"]) > .6 else "#f3efe6", L["dark"] if bright(L["dark"]) < .3 else "#16161a"
    tag = f'</svg><div id="{d}" style="position:absolute;left:{x - css / 2:.0f}px;top:{y - css / 2:.0f}px;width:{css:.0f}px;height:{css:.0f}px"><canvas id="{c}" width="{S}" height="{S}" style="width:100%;height:100%;visibility:hidden;filter:drop-shadow(0 {css * .03:.0f}px {css * .035:.0f}px rgba(0,0,0,.5))" data-layout-allow-overflow></canvas></div><svg class="v" viewBox="0 0 {W} {H}">'
    (front if spot.startswith("low") or q.get("front") else back).append(tag); turn = 1 if x < W / 2 else -1; end = min(t1 + .4, off + .6) if off else t1 + .4
    P.move(f"tl.fromTo('#{d}',{{y:{26 if n % 2 else -20},rotation:{turn * 3}}},{{y:{-20 if n % 2 else 26},rotation:{-turn * 3},duration:{max(.3, (off or t1 + .3) - at):.2f},ease:'sine.inOut'}},{at:.3f});")
    if not off: P.move(f"tl.fromTo('#{c}',{{scale:1,opacity:1}},{{scale:.86,opacity:0,duration:.34,ease:'power1.in',immediateRender:false}},{max(at + .5, t1 - .14):.3f});")   # it goes quietly, a little before the picture does
    if off: P.move(f"tl.fromTo('#{d}',{{y:{-20 if n % 2 else 26},rotation:{-turn * 3}}},{{y:{H:.0f},rotation:{turn * 70},duration:.55,ease:'power2.in',immediateRender:false}},{off + .03 * n:.3f});"); P.cue(off + .3, "whoosh", "", "-6dB") if n == 0 else None
    extra = {"path": P.t.letters(str(q.get("text", "?"))[:8])} if name == "words" else {"text": q.get("text") or "\u2605"} if name == "coins" else {k: q[k] for k in ("text", "days") if q.get(k)}
    P.things.append((c, name, at, at - .1, end, dict(accent=acc if bright(acc) > .12 else mix(acc, "#ffffff", .3), light=light, dark=mix(dark, "#ffffff", .1) if bright(dark) < .02 else dark, side=turn, soft=True, mono=max(sat(acc), sat(L["light"])) < .14 or "grayscale(1)" in L["video"], **extra)))
    own = P.voice(name, q.get("sound") or ""); P.cue(at + .05, *(("object", own, "keep" + (" -3dB" if n else "")) if own else ("pop", "", "-4dB")))
def draw(P, s, i, proj):
    L = P.look; hd = s["head"]; t0, t1 = s["t0"], s["t1"]; ws = s["words"]; big = [w for w in ws if w["big"]]; small = [w for w in ws if not w["big"]]; back, front = [], []
    FX = ("ring", "pair", "glow", "speech", "note", "strike", "ask"); dim = {"dark": .5, "soft": .25, "black": .56}.get(L["grade"], 0) if s["shot"] in FX or s["shot"] in ("behind", "outline", "count", "arc", "orbit", "stack", "chips", "floor", "caption") and L["style"] != "studio" or s["shot"] in ("behind", "outline", "count", "arc", "orbit", "stack", "chips", "floor") else {"dark": .3, "soft": .12, "black": .5}.get(L["grade"], 0)
    white = L["grade"] == "white" and bool(s.get("cut")); wall = .97 if white else .06 if s.get("cut") else s["wall"] * (1 - dim); lite = L["light"] if wall < .55 else L["dark"]; flat = L["grade"] == "flat" and s["shot"] in CUT - WORLD; acc = L["accent"]
    if flat: wall = bright(acc) * .85; lite = L["light"] if wall < .5 else L["dark"]
    if L["shade"] == "sticker": lite = L["light"]
    word = lite if flat else L["accent"] if L["shade"] == "sticker" else tone(acc, wall); on = lambda c: L["light"] if bright(c) < .6 else L["dark"]; cx, top, hw, chin = hd["x"], hd["top"], hd["w"], hd["chin"]; up = top - H * .1; low = chin + H * .11 > H * .85 or white and up > H * .14; fat = L["shade"] == "sticker"; T2 = lambda b: acc if fat else tone(acc, b)   # room above the head; low: the chest is out of reach, so small words go above
    soft = L.get("soft", 1.35); hitc = lambda w, base: base if L.get("hit") != "ink" or w["script"] else lite; font = lambda w: "script" if w["script"] else "big"
    say = " ".join(w["show"] for w in ws); sil = "stack" if s["shot"] == "floor" and low else s["shot"]
    def fit(words, size, most, least=54):
        """The largest size at which these words need no more than `most` lines."""
        while size > least:
            ww = [P.t.width(w["show"], "sans", size) for w in words]; gap = size * .28; full = sum(ww) + gap * (len(ww) - 1); wide = W * .84; n, cur = 1, 0
            if full >= wide * 1.35:
                for v in ww:
                    if cur and cur + v > wide: n, cur = n + 1, 0
                    cur += v + gap
            if n <= most: return size
            size *= .95
        return least
    def row(words, y, size, fill=lite, k="sans", x=W * .08, wide=W * .84, center=False, hot=None):
        hot = hot or (word if fill == lite else tone(acc, 1 - bright(fill)))
        """Words on one or more lines, each arriving when spoken. Returns the last baseline."""
        lines, cur, cw = [], [], 0; gap = size * .28; full = sum(P.t.width(w["show"], kind(w, k), size * (soft if w["script"] else 1)) + gap for w in words) - gap; wrap = wide * 1.35 if full < wide * 1.35 else wide   # a little too long: shrink it, do not break it
        for w in words:
            z = size * (soft if w["script"] else 1); ww = P.t.width(w["show"], kind(w, k), z)
            if cur and cw + ww > wrap: lines.append((cur, cw - gap)); cur, cw = [], 0
            cur.append((w, ww, z)); cw += ww + gap
        lines.append((cur, cw - gap)); out = ""
        yy = y - size * 1.08; rise = 1   # a script line hangs low, so the next one moves down
        for li, (ln, lw) in enumerate(lines):
            yy += size * 1.08 * rise; rise = 1.32 if soft > 1.3 and any(w["script"] for w, _, _ in ln) else 1.2 if L.get("tag") and any(w["script"] for w, _, _ in ln) else 1
            q = min(1, wide / max(lw, 1)); xx = x + (wide - lw * q) / 2 if center else x
            for n, (w, ww, z) in enumerate(ln):
                if L.get("tag") and w["script"]:   # a strip of colour under the soft words, one strip for a run of them
                    if not (n and ln[n - 1][0]["script"]):
                        run = [v for v in ln[n:]]; run = run[: next((e for e, v in enumerate(run) if not v[0]["script"]), len(run))]; tw = (sum(v[1] for v in run) + gap * (len(run) - 1)) * q; j = P.id(); out += f'<rect id="{j}" x="{xx - 18:.0f}" y="{yy - z * q * .92:.0f}" width="{tw + 36:.0f}" height="{z * q * 1.26:.0f}" fill="{acc}"/>'; P.move(f"tl.fromTo('#{j}',{{scaleX:0,transformOrigin:'0% 50%'}},{{scaleX:1,duration:.24,ease:'expo.out'}},{max(0, w['t'] - .05):.3f});")
                    out += P.text(w["show"], "script", z * q, xx, yy, on(acc), w["t"], w["d"], how="flat")[0]; xx += (ww + gap) * q; continue
                out += P.text(w["show"], kind(w, k), z * q, xx, yy, hot if w["big"] else fill, w["t"], w["d"])[0]; xx += (ww + gap) * q
        return out, yy
    def lift(w, x, y, wide, h, fill, at=None):
        """A big word with the little marks of the look round it. Returns drawing and real box."""
        k = font(w); hh = P.tall(w["show"], wide, h, k); g = P.hero(w["show"], x, y, wide, hh, fill, w["t"] if at is None else at, w["d"], k=k); gl = [e for e in P.t.glyphs(P.case(w["show"], k), k)[0] if e[3]] if not joined(w["show"]) else []
        real = wide if not gl or L["fit"] != "keep" else min(wide, (max(e[1] + e[3][2] for e in gl) - min(e[1] + e[3][0] for e in gl)) * hh / max(1, max(e[3][3] for e in gl) - min(e[3][1] for e in gl)))
        return g, (x + (wide - real) / 2, y, real, hh)
    if not big and sil in ("behind", "outline", "count", "panels", "window", "ticker", "poster", "ring", "pair", "glow", "speech", "strike", "ask", "news"): big = [max(ws, key=lambda w: len(w["show"]))]; small = [w for w in ws if w is not big[0]]
    pre = [w for w in small if big and w["t"] < big[0]["t"]]; post = [w for w in small if w not in pre]
    if sil == "behind":
        h = min(H * .3, max(H * .15, up * .62)); bottom = max(H * .13 + h, top + (chin - top) * (.45 if up < H * .3 else .22)) - (H * .1 + (chin - top) * .22 if low and post else 0); n = len(big); hh = h / n - (n - 1) * 8; hs = [P.tall(w["show"], W * .8, hh, font(w)) for w in big]; full = sum(hs) + 16 * (n - 1)
        if not low: bottom = min(bottom, max(top + hs[-1] * .3, H * (.115 if pre else .09) + full))   # the head covers only the feet of the letters: a word without its middle cannot be read
        y = bottom - full; yy = y
        for w, q in zip(big, hs): g, box = lift(w, W * .1, yy, W * .8, q, lite if flat else hitc(w, acc if L["hero"] in ("extrude", "sticker") else word)); back.append(g + (marks(P, *box, w["t"], wall) if w is big[0] else "")); yy += q + 16
        if pre: back.append(row(pre, y - H * (.04 if L.get("marks") == "brackets" else .018), 62)[0])
        if post: front.append(row(post, bottom + H * .045 if low else chin + H * .085, 66, lite if low else L["light"], center=True)[0])
        P.cue(big[0]["t"] + .1, "hit")
    elif sil in ("ring", "speech", "glow", "pair"):   # a word behind the head, with something round it
        w = big[0]; h = min(H * .17, max(H * .1, up * .55)); more = big[1:]; col = lite if flat else hitc(w, acc if L["hero"] in ("extrude", "sticker") else word); late = [q for q in ws if q["t"] > w["t"]]
        if sil == "ring":
            y = max(H * .13, top - H * (.095 if low and late else .03) - P.tall(w["show"], W * .74, h, font(w))); g, (bx, by, bw, bh) = lift(w, W * .13, y, W * .74, h, col); back.append(g + drawn(P, ellipse(bx + bw / 2, by + bh / 2, min(W * .47, bw * .56 + 40), bh * .72 + 36), word, 9, w["t"] + .08, .3))
            if pre: back.append(row(pre, by - bh * .22 - 62, 58)[0])
            if late: front.append(row(late, top - H * .014 if low else min(H * .84, chin + H * .1), 66 if low else 74, lite if low else L["light"], center=True)[0])
        elif sil == "pair":   # one group behind the head, the second on the chest
            two = more[0] if more else None; a = [q for q in small if q["t"] < w["t"]]; b = [q for q in ws if q["t"] > w["t"] and q is not two]; hh = P.tall(w["show"], W * .86, h * 1.15, font(w)); h2 = P.tall(two["show"], W * .72, H * .11, font(two)) if two else 0; y = max(H * .11, top + (chin - top) * .16 - hh - ((h2 + H * .035) if low and two else 0)); y = min(y, top - H * .062 - hh) if low and b and not two else y; g, _ = lift(w, W * .07, y, W * .86, h * 1.15, col); back.append(g)
            if a: back.append(row(a, y - H * .012, 60, center=True)[0])
            if two:
                z = [q for q in b if q["t"] < two["t"]]; c = [q for q in b if q not in z]; y = y + hh + H * (.05 if z else .022) if low else min(H * .86 - h2, chin + H * .09); hh = h2; (back if low else front).append(P.hero(two["show"], W * .14, y, W * .72, hh, T2(wall if low else .15) if two["script"] or fat else lite if low else L["light"], two["t"], two["d"], k=font(two)))
                if z: front.append(row(z, y - H * .008, 58, lite if low else L["light"], center=True)[0])
                if c: front.append(row(c, y + hh + H * .035, 54, lite if low else L["light"], center=True)[0])
                P.cue(two["t"] + .06, "pop")
            elif b: front.append(row(b, top - H * .016 if low else min(H * .86, chin + H * .11), 66, lite if low else L["light"], center=True)[0])
        elif sil == "glow":   # a lit card stands behind the person and carries the words
            x0, ww = max(W * .06, min(W * .94 - W * .72, cx - W * .36)), W * .72; y0 = max(H * .05, top - H * .29); y1 = min(H * .9, chin + H * .16); glass = L.get("card") == "glass" and wall < .5; j = P.id(); ink = L["light"] if glass or fat else L["dark"]; bgc = L["dark"] if glass else L["light"]
            face = f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{ww:.0f}" height="{y1 - y0:.0f}" rx="{max(L["rx"], 60)}" fill="{"url(#glass)" if glass else "url(#lit)"}" stroke="#ffffff" stroke-opacity="{.22 if glass else .8}" stroke-width="{3 if glass else 7}"/>'
            back.append(f'<g id="{j}">' + ("" if glass else f'<rect x="{x0 - 26:.0f}" y="{y0 - 26:.0f}" width="{ww + 52:.0f}" height="{y1 - y0 + 52:.0f}" rx="86" fill="{L["light"]}" opacity=".55" filter="url(#fog)"/>') + face + f'<rect x="{x0 + ww / 2 - 46:.0f}" y="{y0 + 34:.0f}" width="92" height="17" rx="9" fill="{ink}" opacity=".85"/></g>'); P.move(f"tl.fromTo('#{j}',{{y:420,scale:.8,opacity:0,transformOrigin:'50% 100%'}},{{y:0,scale:1,opacity:1,duration:.55,ease:'expo.out'}},{t0:.3f});")
            room = top - y0; hh = P.tall(w["show"], ww * .84, min(H * .12, room * .5), font(w)); y = top + (chin - top) * .1 - hh; y = min(y, top - H * .062 - hh) if low and late else y; g, box = lift(w, x0 + ww * .08, y, ww * .84, min(H * .12, room * .5), ink if not w["script"] else T2(bright(bgc))); back.append(g + (marks(P, x0, y0 + 120, ww, room * .4, w["t"], bright(bgc)) if L.get("marks") in ("crosses",) else ""))
            if pre: back.append(row(pre, max(y0 + 118, y - H * .02 - (60 if sum(P.t.width(q["show"], "sans", 56) for q in pre) > ww * 1.1 else 0)), 56, ink, x=x0 + ww * .09, wide=ww * .82, center=True, hot=ink)[0])
            if late: (back if low else front).append(row(late, top - H * .016 if low else min(H * .87, chin + H * .1), 56 if low else 66, ink if low else L["light"], x=x0 + ww * .09 if low else W * .08, wide=ww * .82 if low else W * .84, center=True, hot=ink if low else None)[0])
        else:   # speech: a comic balloon that comes from the mouth
            t = P.id(); y0, h1 = max(H * .06, top - H * .24), min(H * (.23 if low and late else .2), max(H * .13, up)); x0, x1 = W * .07, W * .93; yb = y0 + h1; mx = cx + hw * .62; ink = on(acc)
            hh = P.tall(w["show"], (x1 - x0) * .84, h1 * (.7 - (.17 if pre else 0) - (.17 if low and late else 0)), font(w)); front.append(f'<g id="{t}"><path d="M{x0 + 14:.0f} {y0 + 18:.0f}L{x1 - 26:.0f} {y0:.0f}L{x1:.0f} {yb - 12:.0f}L{mx + 104:.0f} {yb - 6:.0f}L{mx + 14:.0f} {min(chin - (chin - top) * .3, yb + H * .09):.0f}L{mx + 20:.0f} {yb:.0f}L{x0:.0f} {yb + 8:.0f}Z" fill="{acc}" stroke="{L["dark"]}" stroke-width="13" stroke-linejoin="round"/>')
            if pre: front.append(row([dict(q, big=False) for q in pre], y0 + h1 * .3, 58, ink, x=x0 + 60, wide=(x1 - x0) * .8)[0].replace('filter="url(#soft)"', ""))
            old = L["hero"]; L["hero"] = "flat"; front.append(P.hero(w["show"], x0 + (x1 - x0) * .08, yb - hh - h1 * (.36 if low and late else .13), (x1 - x0) * .84, hh, ink, w["t"], w["d"], k=font(w)) + (row([dict(q, big=False) for q in late], yb - h1 * .12, 58, ink, x=x0 + 60, wide=(x1 - x0) * .86, center=True)[0].replace('filter="url(#soft)"', "") if low and late else "") + "</g>"); L["hero"] = old; P.move(f"tl.fromTo('#{t}',{{scale:0,rotation:-9,transformOrigin:'{mx:.0f}px {chin:.0f}px'}},{{scale:1,rotation:0,duration:.34,ease:'back.out(1.6)'}},{t0:.3f});")
            if late and not low: front.append(row(late, min(H * .84, chin + H * .1), 72, L["light"], center=True)[0])
        P.cue(w["t"] + .08, "hit" if sil != "speech" else "pop", "", "-1dB")
    elif sil == "strike":   # the wrong word is crossed out, the right one takes its place
        a, b = big[0], big[-1]; z = [q for q in small if q["t"] < a["t"]]; m = [q for q in small if a["t"] < q["t"] < b["t"]]; e = [q for q in small if q["t"] > b["t"]] if b is not a else []; wide = W * .78; ha, hb = P.tall(a["show"], wide, H * .07), P.tall(b["show"], wide, H * .1, font(b)); full = ha + (H * .055 if m else H * .022) + (hb if b is not a else 0); y = max(H * .13, top - H * .04 - full) if up > H * .13 else min(H * .84 - full, chin + H * .09); ink = lite if y < top else L["light"]; far = wall if y < top else .2
        j = P.id(); front.append(f'<g id="{j}">{P.hero(a["show"], W * .11, y, wide, ha, ink, a["t"], a["d"], depth=False)}</g>'); at = max(a["t"] + a["d"] + .12, (b["t"] if b is not a else t1) - .3); front.append(drawn(P, f"M{W * .1:.0f} {y + ha * .56:.0f}L{W * .9:.0f} {y + ha * .46:.0f}", T2(far), 13, at, .18)); P.move(f"tl.to('#{j}',{{opacity:.42,duration:.2}},{at:.3f});"); P.cue(at, "slide", "slide/paper")
        if z: front.append(row(z, y - H * .02, 56, ink, center=True)[0])
        if m: front.append(row(m, y + ha + H * .042, 54, ink, center=True)[0])
        if b is not a: front.append(P.hero(b["show"], W * .11, y + full - hb, wide, hb, T2(far) if L.get("hit") != "ink" or b["script"] else ink, b["t"], b["d"], k=font(b))); P.cue(b["t"] + .06, "hit", "", "-3dB")
        if e: front.append(row(e, min(H * .9, y + full + H * .045) if y > top else min(H * .84, chin + H * .1), 60, L["light"], center=True)[0])
    elif sil in ("note", "ask"):   # a piece of interface, as if a phone were in the room
        dark = L.get("card") == "glass" or L["grade"] in ("dark", "black"); face, ink = (mix(L["dark"], "#ffffff", .13), L["light"]) if dark else (mix(L["light"], "#ffffff", .5), L["dark"]); hot = tone(acc, bright(face)); j = P.id(); box = lambda x, y, w, h, r: f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{r:.0f}" fill="{face}" fill-opacity="{.9 if dark else .97}"' + (f' stroke="{L["dark"]}" stroke-width="9"/>' if L["shade"] == "sticker" else f' stroke="#ffffff" stroke-opacity="{.16 if dark else .9}" stroke-width="3" filter="url(#lift)"/>')
        plain = lambda g: g.replace(' filter="url(#soft)"', "")
        if sil == "note":
            items, title = [], []
            for w in ws:
                if w["big"]: items.append([w])
                elif items: items[-1].append(w)
                else: title.append(w)
            items = items or [ws]; title = title if items[0] is not ws else []; z = 54; x0, ww = W * .1, W * .8; lh = 98; h = 66 + (84 if title else 0) + lh * len(items); y0 = max(H * .07, top - H * .035 - h) if up > H * .1 and top - H * .035 - h > H * .05 else min(H * .92 - h, chin + H * .06); inner = box(x0, y0, ww, h, 40 if L["rx"] else 0); y = y0 + (100 if title else 14)
            if title: inner += plain(row([dict(q, big=False) for q in title], y0 + 90, 50, ink, x=x0 + 46, wide=ww - 180)[0])
            for q, g in enumerate(items):
                yy = y + 82 + q * lh; c = P.id(); d = P.id(); ty = max(t0 + .1, g[0]["t"]); inner += f'<g transform="translate({x0 + 76:.0f} {yy - 18:.0f})"><g id="{c}"><circle r="28" fill="{hot}"/><path id="{d}" pathLength="1000" d="M-12 1L-3 10L13 -9" fill="none" stroke="{L["light"] if bright(hot) < .6 else L["dark"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g></g>' + plain(row([dict(w, big=False, script=False) for w in g], yy, z, ink, x=x0 + 128, wide=ww - 180)[0]); P.move(f"tl.fromTo('#{c}',{{scale:0}},{{scale:1,duration:.26,ease:'back.out(2)'}},{ty:.3f});tl.fromTo('#{d}',{{strokeDasharray:1000,strokeDashoffset:1000}},{{strokeDashoffset:0,duration:.2}},{ty + .12:.3f});"); P.cue(ty + .12, "click", "", "-2dB")
        else:
            w = big[0]; rest = [q for q in ws if q is not w]; x0, ww, h = W * .08, W * .84, 136; up1 = [q for q in rest if q["t"] < w["t"]]; dn = [q for q in rest if q["t"] > w["t"]]; y0 = top - H * (.1 if dn else .045) - h if low else min(H * .84 - h, chin + H * .13); txt = w["show"]; z = 60; inner = box(x0, y0, ww, h, h / 2 if L["rx"] else 0) + f'<circle cx="{x0 + 70:.0f}" cy="{y0 + h / 2:.0f}" r="36" fill="{mix(face, ink, .16)}"/><circle cx="{x0 + 70:.0f}" cy="{y0 + h / 2 - 9:.0f}" r="12" fill="{ink}"/><path d="M{x0 + 48:.0f} {y0 + h / 2 + 24:.0f}a22 20 0 0 1 44 0z" fill="{ink}"/>'; b = P.id(); ex = x0 + ww - 70; inner += f'<g transform="translate({ex:.0f} {y0 + h / 2:.0f})"><g id="{b}"><circle r="46" fill="{acc}"/><path d="M0 18V-16M-15 -2L0 -17L15 -2" fill="none" stroke="{on(acc)}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
            old = L["move"]; L["move"] = "type"; done = min(t1 - .35, max(w["t"] + .35, w["t"] + .06 * len(txt))); g, tw = P.text(txt, "sans", z, x0 + 132, y0 + h / 2 + z * .35, ink, w["t"], max(.2, done - w["t"]), how="flat"); L["move"] = old; inner += g; P.move(f"tl.to('#{b}',{{scale:.78,duration:.08,yoyo:true,repeat:1}},{done + .1:.3f});"); P.cue(done + .1, "click"); [P.cue(w["t"] + q * .09, "tick", "", "-5dB") for q in range(3)]
            if up1: front.append(row(up1, y0 - H * .025, 76, lite if low else L["light"], center=True)[0])
            if dn: front.append(row(dn, y0 + h + H * .045, 60, lite if low else L["light"], center=True)[0])
        front.append(f'<g id="{j}">{inner}</g>'); P.move(f"tl.fromTo('#{j}',{{y:{-90 if y0 < top else 120},opacity:0,scale:.94,transformOrigin:'50% {y0:.0f}px'}},{{y:0,opacity:1,scale:1,duration:.42,ease:'expo.out'}},{t0:.3f});"); P.cue(t0 + .05, "pop", "", "-2dB")
    elif sil == "menu":   # the words as a list; the one being said is lit
        dark = L["grade"] in ("dark", "black") or L.get("night"); bg, ink = (L["dark"], L["light"]) if dark else (L["light"], L["dark"]); hot = tone(acc, bright(bg)); front.append(f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{bg}"/>' + (beam(L, W / 2) if L.get("beam") else "")); lines = []
        for w in ws:
            if lines and not w["big"] and not any(q["big"] for q in lines[-1]) : lines[-1].append(w)
            else: lines.append([w])
        size = min(170, H * .5 / len(lines) / 1.2); lh = size * 1.22; y0 = H * .5 - lh * (len(lines) - 1) / 2 + size * .34; j = P.id(); x0 = W * .17; T = lambda g: " ".join(q["show"] for q in g); inner = ""
        for q, g in enumerate(lines):
            k = "big" if any(w["big"] for w in g) else "sans"; txt = P.case(T(g), k); z = min(size if k == "big" else size * .62, W * .72 / P.t.width(txt, k, 1)); body = "".join(f'<path transform="translate({x0 + gx * z / 1000:.1f} {y0 + q * lh:.1f}) scale({z / 1000:.4f})" d="{d}"/>' for d, gx, gw, b in P.t.glyphs(txt, k)[0]) if not joined(txt) else f'<text x="{x0 + W * .7:.0f}" y="{y0 + q * lh:.0f}" font-family="Urdu" direction="rtl" font-size="{z:.0f}">{html.escape(txt)}</text>'; c = P.id(); inner += f'<g id="{c}" fill="{ink}" opacity=".2">{body}</g>'; ty = max(t0, g[0]["t"]); nx = lines[q + 1][0]["t"] if q + 1 < len(lines) else None
            P.move(f"tl.to('#{c}',{{opacity:1,x:26,duration:.16,ease:'power2.out'}},{ty:.3f});" + (f"tl.to('#{c}',{{opacity:.28,x:0,duration:.2}},{nx:.3f});" if nx else "")); P.cue(ty + .04, "click", "", "-2dB")
        m = P.id(); mark = f'<path id="{m}" d="M{x0 - 74:.0f} {y0 - size * .62:.0f}l46 {size * .28:.0f}l-46 {size * .28:.0f}z" fill="{hot}"/>'; front.append(f'<g id="{j}">{inner}{mark}</g>'); [P.move(f"tl.to('#{m}',{{y:{q * lh:.0f},duration:.2,ease:'expo.out'}},{max(t0, g[0]['t']) - .02:.3f});") for q, g in enumerate(lines) if q]; P.move(f"tl.fromTo('#{j}',{{y:110}},{{y:-40,duration:{t1 - t0:.2f},ease:'power1.out'}},{t0:.3f});")
    elif sil == "news":   # a printed page, the word that matters is ringed
        w = big[0]; paper, ink = "#f1efe9", "#191817"; j = P.id(); rng = np.random.default_rng(i + 3); m = s.get("media"); x0 = W * .115; hed = [q for q in ws]; z = 128; lines, cur = [], []
        for q in hed:
            if cur and P.t.width(" ".join(v["show"] for v in cur + [q]), "news", z) > W * .74: lines.append(cur); cur = []
            cur.append(q)
        lines.append(cur); z = min(z * 1.3, z * W * .76 / max(P.t.width(" ".join(v["show"] for v in g), "news", z) for g in lines)); y = H * .27; inner = f'<path d="M{x0:.0f} {H * .115:.0f}H{W * .9:.0f}M{x0:.0f} {H * .122:.0f}H{W * .9:.0f}M{x0:.0f} {H * .165:.0f}H{W * .9:.0f}" stroke="{ink}" stroke-width="4"/>' + "".join(f'<rect x="{x0 + a * W * .27:.0f}" y="{H * .138:.0f}" width="{W * .2:.0f}" height="12" fill="{ink}" opacity=".5"/>' for a in range(3)); ring = ""
        for q, g in enumerate(lines):
            xx = x0; yy = y + q * z * 1.08
            for v in g:
                g1, ww = P.text(v["show"], "news", z, xx, yy, ink, v["t"], .06, how="flat"); inner += g1
                if v is w: ring = drawn(P, ellipse(xx + ww / 2, yy - z * .3, ww * .56 + 26, z * .62), L["accent"] if .12 < bright(acc) < .7 else "#d3252b", 13, v["t"] + .16)
                xx += ww + z * .24
        yb = y + (len(lines) - 1) * z * 1.08 + H * .045; cols = 3; cw = W * .245
        if m:
            src = m if os.path.isfile(m) else os.path.join(os.path.dirname(P.plan), m)
            if not os.path.isfile(src) or src.lower().endswith((".mp4", ".webm", ".mov")): sys.exit(f"'news' needs a picture that exists: {m}")
            rel = f"assets/media{i}{os.path.splitext(src)[1].lower()}"; shutil.copy(src, os.path.join(proj, rel)); inner += f'<image href="{rel}" x="{x0 + W * .27:.0f}" y="{yb:.0f}" width="{W * .515:.0f}" height="{H * .27:.0f}" preserveAspectRatio="xMidYMid slice" style="filter:grayscale(1) contrast(1.2)"/>'
        for c in range(cols):
            yy = yb + (H * .29 if m and c else 0) + 12
            while yy < H * 1.12: inner += f'<rect x="{x0 + c * W * .27:.0f}" y="{yy:.0f}" width="{cw * (1 if rng.random() > .14 else rng.uniform(.3, .7)):.0f}" height="11" fill="{ink}" opacity=".34"/>'; yy += 29
        front.append(f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{paper}"/><g id="{j}">{inner}{ring}</g>'); P.move(f"tl.fromTo('#{j}',{{rotation:-7,scale:1.16,y:60,transformOrigin:'50% 40%'}},{{rotation:-3.5,scale:1.06,y:0,duration:{t1 - t0:.2f},ease:'power2.out'}},{t0:.3f});"); P.cue(t0 + .03, "slide", "slide/paper"); P.cue(w["t"] + .3, "slide", "slide/paper", "-3dB")
    elif sil == "orbit" and not low and len(ws) > 2:   # one circle round the person: over the head behind it, then across the chest in front
        cut = max(1, min(len(ws) - 1, next((q for q in range(len(ws) // 2, len(ws)) if ws[q]["big"]), len(ws) // 2))); r = max(hw * 1.02, W * .3); cy = (top + chin) / 2 + hw * .1
        for part, under, size, lay in ((ws[:cut], False, 86, back), (ws[cut:], True, 118, front)):
            j = P.id(); rr = r + (size * .1 if not under else size * .75); a, b = (-7, 5) if not under else (6, -5); g = P.arc(part, cx, cy, rr, size, mid=90 if under else -90, accent=word, light=lite if not under else L["light"], under=under)
            lay.append(f'<g id="{j}"' + (' style="filter:drop-shadow(0 3px 5px rgba(0,0,0,.6)) drop-shadow(0 8px 26px rgba(0,0,0,.5))"' if under else "") + f'>{g}</g>'); P.move(f"tl.fromTo('#{j}',{{rotation:{a},svgOrigin:'{cx:.0f} {cy:.0f}'}},{{rotation:{b},svgOrigin:'{cx:.0f} {cy:.0f}',duration:{t1 - t0:.2f},ease:'none'}},{t0:.3f});")
        [P.cue(w["t"] + .06, "pop", "", "-3dB") for w in (big or ws[-1:])[:2]]
    elif sil in ("arc", "orbit", "silhouette", "studio"):
        r = max(hw * .92, W * .27); cy = (top + chin) / 2 + hw * .05; size = 92 if len(say) < 26 else 74; ink = L["light"]
        if sil == "silhouette":
            back.append(f'<rect width="{W}" height="{H}" fill="{L["dark"]}"/><circle id="sun{i}" cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 1.02:.0f}" fill="{acc}"/>'); P.move(f"tl.fromTo('#sun{i}',{{scale:.2,transformOrigin:'50% 50%'}},{{scale:1,duration:.5,ease:'expo.out'}},{t0:.3f});"); r *= 1.16
        if sil == "studio":
            night = L.get("night"); ink = L["light"] if L["shade"] == "sticker" or night else L["dark"]; back.append(f'<rect width="{W}" height="{H}" fill="{L["dark"] if night else "url(#paper)"}"/>'); p = P.id(); back.append(world(L, t0, t1, P, cx, cy, r)); 
            if L["world"] == "line": back.append(f'<path id="{p}" pathLength="1000" d="M-40 {H * .2:.0f}C{W * .5:.0f} {H * .02:.0f} {W * .1:.0f} {H * .42:.0f} {W * .55:.0f} {H * .4:.0f}S{W * 1.1:.0f} {H * .1:.0f} {W * .95:.0f} {H * .62:.0f}S{W * .3:.0f} {H * .8:.0f} {W * 1.05:.0f} {H * .97:.0f}" fill="none" stroke="{acc}" stroke-opacity=".45" stroke-width="9" stroke-linecap="round"/>'); P.move(f"tl.fromTo('#{p}',{{strokeDasharray:1000,strokeDashoffset:1000}},{{strokeDashoffset:0,duration:{max(.6, t1 - t0):.2f},ease:'power1.inOut'}},{t0:.3f});")
        elif sil in ("arc", "orbit"): ink = lite
        if top - r * .1 - size < H * .05 and sil == "arc": pass
        (front if sil in ("arc", "orbit") else back).append(P.arc(ws, cx, cy, r + size * .12, size, accent=word if sil in ("arc", "orbit") or L["shade"] == "sticker" else tone(acc, bright(L["dark"] if L.get("night") else L["light"])) if sil == "studio" else mix(acc, "#ffffff", .35), light=ink)); [P.cue(w["t"] + .06, "pop", "", "-3dB") for w in big[:2]]
    elif sil == "stack":
        z = 118 if len(ws) < 6 else 92; lines = max(1, round(sum(P.t.width(w["show"], "sans", z) for w in ws) / (W * .7) + .49)); y = max(H * .15, top - H * .03 - (lines - 1) * z * 1.08) if up > H * .16 else min(H * .8 - (lines - 1) * z, chin + H * .1)
        front.append(row(ws, y, z, lite if y < top else L["light"], x=W * .09)[0]); [P.cue(w["t"] + .05, "thump/soft" and "pop", "", "-2dB") for w in big[:2]]
    elif sil == "chips":
        z = 70; y = max(H * .14, top - H * .05 - len(ws) * 0) if up > H * .2 else chin + H * .07; x = W * .09; groups, cur = [], []
        for w in ws:
            if cur and (sum(P.t.width(q["show"], "sans", z) for q in cur + [w]) > W * .5 or w["big"]): groups.append(cur); cur = []
            cur.append(w)
        groups.append(cur); y = max(H * .13, y - (len(groups) - 1) * z * 1.75) if up > H * .2 else y
        for q, g in enumerate(groups):
            txt = " ".join(w["show"] for w in g); hot = any(w["big"] for w in g) or q % 2 == 0; ww = P.t.width(txt, "sans", z); j = P.id(); yy = y + q * z * 1.72; xx = x + (q % 3) * 34
            body, _ = P.text(txt, "sans", z, xx + 34, yy, on(acc) if hot else tone(acc, bright(L["light"])), g[0]["t"], .12, how="flat"); front.append(f'<g id="{j}"><g transform="rotate({(-2.4, 1.6, -1.2)[q % 3]} {xx:.0f} {yy:.0f})" filter="url(#soft)"><rect x="{xx:.0f}" y="{yy - z * .98:.0f}" width="{ww + 68:.0f}" height="{z * 1.4:.0f}" rx="{min(L["rx"], 34) if L["rx"] != 44 else 16}" fill="{acc if hot else L["light"]}"/>{body}</g></g>')
            P.move(f"tl.fromTo('#{j}',{{scale:.4,opacity:0,transformOrigin:'{xx:.0f}px {yy:.0f}px'}},{{scale:1,opacity:1,duration:.26,ease:'back.out(1.7)'}},{g[0]['t']:.3f});"); P.cue(g[0]["t"] + .06, "click", "", "-2dB")
    elif sil in ("line", "scene"):   # a film to be read: the whole sentence stands together, quiet and large enough, in the calm part of the scene
        z = s.get("zone", "top")
        if sil == "scene":   # the voice goes on, the picture leaves the room: a whole place fills the screen
            z = s.get("place") or ZONE.get(s.get("scene"), {}).get(s.get("view"), "low"); front.append(f'<rect width="{W}" height="{H}" fill="{L["dark"]}"/>')
            if s.get("media"):
                src = s["_src"]; rel = f"assets/media{i}{os.path.splitext(src)[1].lower()}"; begin = float(s.get("from", 0)); (subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", f"{begin:.3f}", "-i", src, "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", os.path.join(proj, rel)], check=True) if begin else shutil.copy(src, os.path.join(proj, rel))); gray = ' style="filter:grayscale(1)"' if L.get("bw") else ""; body = f'<video id="mv{i}" class="clip"{gray} src="{rel}" muted playsinline data-start="{t0:.3f}" data-duration="{min(t1 - t0, info(src)[0] - begin):.3f}" data-track-index="{20 + i}"></video>' if rel.endswith((".mp4", ".webm", ".mov")) else f'<img src="{rel}">'
            else: body = f'<canvas id="sc{len(P.inner)}" width="{W}" height="{H}"></canvas>'; P.inner.append(dict(name=s["scene"], a=max(0, t0 - .5), b=t1 + .5, views=[dict(at=0, cam=s["view"])] if s.get("view") else [], say=s.get("scene_options") or {}, rest=[]))
            shade = "" if "ink" in z or z == "none" else f'<div class="shade {"up" if "top" in z else "mid" if "middle" in z else ""}"></div>'
            front.append(f'</svg><div class="whole">{body}{shade}</div><svg class="v" viewBox="0 0 {W} {H}">')
            if z == "none": ws = []
        lite = L["dark"] if "ink" in z else L["light"]; k_ = lambda w: "script" if w["big"] or w["script"] else "sans"; size = 104
        while ws or sil == "line":
            gap = size * .25; rows, cur, full = [[]], 0, sum(P.t.width(w["show"] + w.get("stop", ""), k_(w), size) + gap for w in ws)
            vs = [P.t.width(w["show"] + w.get("stop", ""), k_(w), size) for w in ws]; wide = lambda i, j: sum(vs[i:j]) + gap * (j - i - 1); m = min(3, math.ceil(full / (W * .8)))
            cost = lambda c: max(wide(i, j) for i, j in zip((0,) + c, c + (len(ws),))) + W * .25 * sum(j - i < 2 for i, j in zip((0,) + c, c + (len(ws),))) * (len(ws) > 3) - W * .1 * sum(ws[i - 1].get("stop", "") != "" for i in c)
            cuts = min(itertools.combinations(range(1, len(ws)), min(m, len(ws)) - 1), key=cost)   # lines of equal length, broken after a stop when there is one, never one lost word
            rows = [list(zip(ws[i:j], vs[i:j])) for i, j in zip((0,) + cuts, cuts + (len(ws),))]
            if len(rows) <= 3 and max(sum(v for _, v in r) + gap * (len(r) - 1) for r in rows) <= W * .84 or size < 60: break
            size *= .94
        if not ws: rows = []
        lead = size * 1.12; y = H * .125 + size * .8 if "top" in z else H * .5 - lead * (len(rows) - 1) / 2 + size * .3 if "middle" in z else H * (.76 if "ink" in z else .84) - lead * (len(rows) - 1)
        for r in rows:
            x = (W - sum(v for _, v in r) - gap * (len(r) - 1)) / 2
            for w, v in r: front.append(P.text(w["show"] + w.get("stop", ""), k_(w), size, x, y, lite, w["t"], w["d"], how="flat" if "ink" in z else "letters")[0]); x += v + gap
            y += lead
    elif sil == "caption":
        y = top - H * .04 if low else min(H * .82, chin + H * .1); z = 64; groups, cur = [], []
        for w in ws:
            if cur and (len(cur) == 3 or len(" ".join(q["show"] for q in cur + [w])) > 18): groups.append(cur); cur = []
            cur.append(w)
        groups.append(cur)
        for q, g in enumerate(groups):
            j = P.id(); front.append(f'<g id="{j}">{row(g, y, z, lite if low else L["light"], center=True)[0]}</g>'); end = groups[q + 1][0]["t"] if q + 1 < len(groups) else t1; P.move(f"tl.set('#{j}',{{opacity:0}},{end:.3f});")
    elif sil == "eyes":   # nothing but the face: the room falls away, one line under the chin, the sound goes low
        z_ = min(1.9, max(1.4, W * .42 / max(1, hw / 1.3))); ey = top + (chin - top) * .52; tx, ty = min(0, max(W - W * z_, W / 2 - cx * z_)), min(0, max(H - H * z_, H * .4 - ey * z_)); s["near"] = (tx, ty, z_)
        back.append(f'<rect x="-60" y="-60" width="{W + 120}" height="{H + 120}" fill="{L["dark"]}" opacity=".8"/>'); y = min(H * .84, max(H * .74, (chin * z_ + ty) + H * .1)); groups, cur = [], []
        for w in ws:
            if cur and (len(cur) == 4 or len(" ".join(q["show"] for q in cur + [w])) > 20): groups.append(cur); cur = []
            cur.append(w)
        groups.append(cur); inner = ""
        for q, g in enumerate(groups):
            j = P.id(); inner += f'<g id="{j}">{row(g, y, 92, L["light"], center=True)[0]}</g>'; end = groups[q + 1][0]["t"] if q + 1 < len(groups) else t1 + 1; P.move(f"tl.set('#{j}',{{opacity:0}},{end:.3f});") if q + 1 < len(groups) else None
        front.append(f'<defs><linearGradient id="low{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{L["dark"]}" stop-opacity="0"/><stop offset="1" stop-color="{L["dark"]}" stop-opacity=".85"/></linearGradient></defs><g transform="scale({1 / z_:.5f}) translate({-tx:.1f} {-ty:.1f})"><rect x="-80" y="{H * .6:.0f}" width="{W + 160}" height="{H * .46:.0f}" fill="url(#low{i})"/>{inner}</g>')
        P.cue(t0 + .08, "sub", P.voice("eyes") or "boom/deep", "keep")
    elif sil == "outline":
        w = big[0]; h = H * .15; y = top - h - H * (.095 if post else .05) if low else min(H * .82 - h, max(chin + H * (.1 if pre else .05), H * .5)); front.append(P.hero(w["show"], W * .09, y, W * .82, h, word if chin > y else acc, w["t"], outline=True, k="serif" if w["script"] else "big"))
        if pre: front.append(row(pre, y - H * .02, 66, L["light"], center=True)[0])
        if post: front.append(row(post, y + h + H * .05, 66, L["light"], center=True)[0])
        P.cue(w["t"] + .26, "tick")
    elif sil == "floor":
        j = P.id(); z = 190; y = H * .5; inner = ""
        lines = []
        for w in ws:   # small words share a line, a big word gets its own
            if lines and not w["big"] and not lines[-1][-1]["big"]: lines[-1].append(w)
            else: lines.append([w])
        y = H * 1.0 - (len(lines) - 1) * z * 1.15 - 60
        for q, g in enumerate(lines): zz = z * min(1.7 if g[0]["big"] else .75, W * .84 / P.t.width(" ".join(w["show"] for w in g), "sans", z)); inner += row(g, y + q * z * 1.15, zz, L["light"], center=True)[0]
        front.append(f'</svg><div class="fl"><svg class="v" id="{j}" viewBox="0 0 {W} {H}">{inner}</svg></div><svg class="v" viewBox="0 0 {W} {H}">'); P.move(f"tl.fromTo('#{j}',{{y:160}},{{y:0,duration:{t1 - t0:.2f},ease:'power2.out'}},{t0:.3f});"); P.cue(big[0]["t"] if big else t0, "hit", "thump/door")
    elif sil == "count":
        w = big[0]; m = re.search(r"\d[\d,.]*", w["show"]); val = float(m[0].replace(",", "")) if m else 0
        if not m: sys.exit(f"'count' needs a number between stars, such as *30* or *[30|thirty]*. Got '{w['show']}'.")
        steps = 10; y = max(H * .12, top - H * .02 - H * .2) if up > H * .2 else chin + H * .04; h = H * .19; R = h * .82; c0 = (W / 2, y + h / 2); a0 = max(t0, w["t"] - .3); ring = P.id(); back.append(f'<circle cx="{c0[0]}" cy="{c0[1]:.0f}" r="{R:.0f}" fill="none" stroke="{lite}" stroke-opacity=".28" stroke-width="22"/><circle id="{ring}" cx="{c0[0]}" cy="{c0[1]:.0f}" r="{R:.0f}" fill="none" stroke="{lite if flat else acc}" stroke-width="22" pathLength="1000" stroke-linecap="round" transform="rotate(-90 {c0[0]} {c0[1]:.0f})"/>')
        P.move(f"tl.fromTo('#{ring}',{{strokeDasharray:'0 1000'}},{{strokeDasharray:'750 1000',duration:.75,ease:'power2.out'}},{a0:.3f});")
        for q in range(steps + 1):
            v = val * (1 - (1 - q / steps) ** 2); fmt = w["show"].replace(m[0], f"{v:,.0f}" if val >= 10 or "." not in m[0] else f"{v:.1f}"); j = P.id(); on = a0 + .06 * q; ww = min(W * .56, W * .15 * max(2, len(fmt))); k = P.n; g = P.hero(fmt, W / 2 - ww / 2, y, ww, h, lite, on); P.js.pop(); front.append(f'<g id="{j}">{g}</g>'); P.move(f"tl.set('#{j}',{{opacity:0}},0);tl.set('#{j}',{{opacity:1}},{on:.3f});" + (f"tl.set('#{j}',{{opacity:0}},{on + .06:.3f});" if q < steps else ""))
            if q % 2 == 0 and q < steps: P.cue(on, "tick", "", "-4dB")
        P.cue(a0 + .6, "hit", "thump/door"); rest = [q for q in ws if q is not w]
        if rest: front.append(row(rest, c0[1] - R - H * .03 if low else min(H * .82, chin + H * .1), 74, lite if low else L["light"], center=True)[0])
    elif sil == "band":
        j, k = P.id(), P.id(); lo = max(H * .8, min(H * .97, chin + H * .05)); front.append(f'<rect id="{j}" width="{W}" height="{H * .2:.0f}" fill="{L["dark"]}"/><rect id="{k}" y="{lo:.0f}" width="{W}" height="{H - lo + 2:.0f}" fill="{L["dark"]}"/>'); front.append(row(ws, H * .165, 84, L["light"], center=True)[0]); P.move(f"tl.to('#{j}',{{y:{-H * .2:.0f},duration:.36,ease:'expo.inOut'}},{t1 - .3:.3f});tl.to('#{k}',{{y:{H * .2:.0f},duration:.36,ease:'expo.inOut'}},{t1 - .3:.3f});")
    elif sil == "panels":
        w = big[0]; o = [q for q in ws if q is not w] or [w]; ph = H * .27; front.append(f'<rect width="{W}" height="{H}" fill="{L["dark"]}"/>'); last = big[-1] if len(big) > 1 else None
        for q in range(3):
            y = H * .075 + q * (ph + H * .02); j = P.id(); at = [t0, t0 + .1, t0 + .2][q]; inner = f'<rect x="{W * .05:.0f}" y="{y:.0f}" width="{W * .9:.0f}" height="{ph:.0f}" rx="{L["rx"]}" fill="{L["light"]}"/>'
            if q == 0: inner += P.hero(w["show"], W * .1, y + ph * .17 - (ph * .68 - P.tall(w["show"], W * .8, ph * .68)) / 2, W * .8, ph * .68, L["dark"], w["t"], depth=False)
            if q == 1: inner += f'<rect x="{W * .05:.0f}" y="{y:.0f}" width="{W * .9:.0f}" height="{ph:.0f}" rx="{L["rx"]}" fill="{acc}"/><rect x="{W * .05:.0f}" y="{y:.0f}" width="{W * .9:.0f}" height="{ph:.0f}" rx="{L["rx"]}" fill="url(#dots)" opacity=".5"/>' + (row([dict(z, big=False) for z in o if z not in big[1:]] or [dict(w, big=False)], y + ph * .56, 86, on(acc), center=True)[0].replace('filter="url(#soft)"', "" if fat else 'filter="url(#soft)"'))
            if q == 2: inner += P.hero((last or w)["show"], W * .1, y + ph * .17 - (ph * .68 - P.tall((last or w)["show"], W * .8, ph * .68)) / 2, W * .8, ph * .68, tone(acc, bright(L["light"])), (last or w)["t"] + (0 if last else .25), depth=False)
            front.append(f'<g id="{j}">{inner}</g>'); P.move(f"tl.fromTo('#{j}',{{x:{(-W, W, -W)[q]}}},{{x:0,duration:.42,ease:'expo.out'}},{at:.3f});")
        P.cue(w["t"] + .08, "hit", "", "-2dB")
    elif sil == "window":   # the person stands out of a window in a coloured world
        x0, x1 = W * .1, W * .9; y0 = min(top + (chin - top) * .3, H * .62); y1 = H * .93; rr = min(L["rx"] * 1.4, 110) if L["world"] != "arch" else (x1 - x0) / 2; rr = min(rr, (y1 - y0) / 2); bg = acc if L["style"] != "editorial" else mix(L["light"], acc, .12); ink = L["light"] if L["shade"] == "sticker" else on(bg)
        back.append(f'<path fill-rule="evenodd" fill="{bg}" d="M-300-300H{W + 300}V{H + 300}H-300ZM{x0:.0f} {y1:.0f}H{x1:.0f}V{y0 + rr:.0f}A{rr:.0f} {rr:.0f} 0 0 0 {x1 - rr:.0f} {y0:.0f}H{x0 + rr:.0f}A{rr:.0f} {rr:.0f} 0 0 0 {x0:.0f} {y0 + rr:.0f}Z"/>'); front.append(f'<path fill="{bg}" d="M-300 {y1:.0f}H{W + 300}V{H + 300}H-300Z"/>')
        w = big[0]; h = P.tall(w["show"], W * .8, min(H * .2, max(H * .1, top * .42))); y = max(H * .1, top - H * .05 - h); hc = tone(acc, bright(bg)) if bg != acc else ink; back.append(P.hero(w["show"], W * .1, y, W * .8, h, hc, w["t"], w["d"], depth=L["hero"] == "offset"))
        if pre: back.append(row(pre, y - H * .022, 64, ink, center=True, hot=ink)[0])
        if post: front.append(row(post, y1 + H * .042, 58, ink, center=True, hot=ink)[0])
        P.cue(w["t"] + .08, "hit", "", "-2dB")
    elif sil == "ticker":   # one word, again and again, running behind the person
        w = big[0]; bg = L["dark"] if L["grade"] in ("dark", "soft") else L["light"]; ink = on(bg); back.append(f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{bg}"/>'); hh = H * .125; txt = P.case(w["show"], "big"); size = hh / .72; ww = P.t.width(txt, "big", size) + size * .28; n = math.ceil(W * 1.4 / ww) + 2
        for q in range(7):
            j = P.id(); hot = q % 2 == 0; yy = H * .02 + (q + .86) * hh * 1.12; body = "".join(f'<g transform="translate({e * ww + gx * size / 1000:.1f} {yy:.1f}) scale({size / 1000:.4f})"><path d="{d}"/></g>' for e in range(n) for d, gx, gw, b in P.t.glyphs(txt, "big")[0]); paint = f'fill="{tone(acc, bright(bg))}"' if hot else f'fill="{ink}" opacity=".13"'
            back.append(f'<g id="{j}" {paint}>{body}</g>'); a, b = (W * .24 - ww, W * .05 - ww) if hot else (-ww * .55, -ww * .55 + W * .2); P.move(f"tl.fromTo('#{j}',{{x:{a:.0f}}},{{x:{b:.0f},duration:{t1 - t0:.2f},ease:'none'}},{t0:.3f});")
        rest = [z for z in ws if z is not w]
        if rest: y = min(H * .9, chin + H * .1); front.append(f'<rect x="-300" y="{y - 92:.0f}" width="{W + 600}" height="132" fill="{L["dark"]}"/>' + row(rest, y, 66, L["light"], wide=W * .8, x=W * .1, center=True)[0])
        P.cue(w["t"], "hit", "", "-2dB")
    elif sil == "poster":   # black and white person on one flat colour, the word standing behind
        w = big[0]; bg = acc; ink = on(bg); back.append(f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{bg}"/><circle cx="{cx:.0f}" cy="{(top + chin) / 2:.0f}" r="{hw * 1.35:.0f}" fill="{next((c for c in (L["alt"], L["light"], mix(bg, L["dark"], .3)) if abs(bright(c) - bright(ink)) > .35 and abs(bright(c) - bright(bg)) > .06), mix(bg, L["dark"], .3))}"/>'); h = P.tall(w["show"], W * .88, max(H * .14, top * .5)); y = max(H * .07, top + (chin - top) * .12 - h)
        back.append(P.hero(w["show"], W * .06, y, W * .88, h, ink, w["t"], w["d"], depth=False))
        if pre: back.append(row(pre, y - H * .018, 60, ink, hot=ink)[0])
        if post: front.append(row(post, min(H * .93, chin + H * .1), 70, L["light"], center=True, hot=L["light"])[0])
        P.cue(w["t"] + .06, "hit")
    elif sil == "panel":   # a piece of interface, only with what the plan says
        home = L
        if P.dark and not panels.night(L): home = {**L, "night": True, "accent": acc if bright(acc) > .35 else mix(acc, "#ffffff", .25) if sat(acc) > .14 else L["light"]}   # objects live in the dark, so panels do too: the film does not jump between white and black
        bg, on_ = panels.ground(home); small = s["panel"] in SMALL_PANELS; top_ = H * (.26 if small else .17); z = fit(ws, 104, 2); said = row(ws, top_, z, L["light"] if panels.night(home) else L["dark"], center=True, hot=tone(home["accent"], on_)) if s.get("words_on", True) else ("", H * .13); y0 = max(H * .2, said[1] + H * .055)
        front.append(bg + '<g data-w="words">' + said[0].replace(' filter="url(#soft)"', "") + '</g><g data-w="panel">' + panels.draw(P, s, i, (60, y0, W - 120, (H * .72 if small else H * .83) - y0), home) + "</g>")
    elif sil == "object":   # a solid thing is there from the first moment, so the black is never empty; only a word made solid waits until it is spoken
        w = (big or ws)[0]; j, c, sh = P.id(), P.id(), P.id(); at = max(t0 + .06, w["t"] - .03); at = max(.02, t0 - .12) if at - t0 < .5 or s["object"] != "words" else at; S = 1240; mid = H * .585; dk = L["dark"] if bright(L["dark"]) < .3 else mix(acc, "#000000", .82); q = ws.index(w); a, b = ws[:q], ws[q + 1:]; ink = L["light"] if bright(L["light"]) > .6 else "#ffffff"
        front.append(f'<rect x="-60" y="-60" width="{W + 120}" height="{H + 120}" fill="{dk}"/><g id="{j}"><circle cx="{W / 2}" cy="{mid:.0f}" r="{W * .62:.0f}" fill="url(#lamp)"/></g><g id="{sh}"><ellipse cx="{W / 2}" cy="{mid + 455:.0f}" rx="330" ry="44" fill="#000" opacity=".55" filter="url(#glow)"/></g></svg><canvas id="{c}" width="{S}" height="{S}" style="position:absolute;left:{(W - S) / 2:.0f}px;top:{mid - S / 2:.0f}px;visibility:hidden" data-layout-allow-overflow></canvas><svg class="v" viewBox="0 0 {W} {H}">')
        P.move(f"tl.fromTo('#{j}',{{opacity:.3,scale:.7,transformOrigin:'50% 50%'}},{{opacity:.8,scale:1,duration:.5,ease:'expo.out',immediateRender:false}},{at:.3f});tl.set('#{j}',{{opacity:.3,scale:.7,transformOrigin:'50% 50%'}},0);tl.fromTo('#{j}',{{x:-60}},{{x:60,duration:{max(.3, t1 - at):.2f},ease:'none'}},{at:.3f});tl.fromTo('#{sh}',{{opacity:0,scale:.2,transformOrigin:'50% 50%'}},{{opacity:1,scale:1,duration:.36,ease:'expo.out'}},{at:.3f});")
        said = " ".join(x["show"].lower() for x in ws); sign = {"text": w["show"]} if s["object"] == "flipboard" else {"text": "$" if "dollar" in said or "$" in said else "Rs" if re.search("rupe|rupay|paisa|paise|paisay", said) else "★"} if s["object"] == "coins" else {}   # nothing on an object that was not said
        P.things.append((c, s["object"], at, t0 - .4, t1 + .5, dict(accent=(L["light"] if bright(L["light"]) > .6 else "#f3efe6") if s["object"] == "words" and bright(acc) - bright(dk) < .3 else acc if bright(acc) > .12 else mix(acc, "#ffffff", .3), light=L["light"] if bright(L["light"]) > .6 else "#f3efe6", dark=L["dark"] if bright(L["dark"]) < .3 else "#16161a", side=(-1) ** len(P.things), mono=max(sat(acc), sat(L["light"])) < .14 or "grayscale(1)" in L["video"], **({"path": P.t.letters(w["show"])} if s["object"] == "words" else {}), **sign, **{k: s[k] for k in ("text", "days") if s.get(k)})))
        hh = H * .078; ww = min(W * .84, W * .105 * max(3, len(w["show"])))
        if s["object"] != "words": front.append('<g data-w="big">' + P.hero(w["show"], (W - ww) / 2, H * .215, ww, hh, ink, w["t"], w["d"]) + "</g>")
        if a:   # they stand large in the middle; the object comes through them and throws them up
            g = P.id(); long = at - a[0]["t"] > .35; big_ = 230 if long else 76; z = fit(a, big_, 2); y0 = H * .5 if long else H * .125; got = row(a, y0, z, ink, center=True); front.append(f'<g id="{g}" data-w="before">{got[0]}</g>')
            if long: k = min(1, 76 / z); mid_ = (y0 + got[1]) / 2 - z * .35; P.move(f"tl.fromTo('#{g}',{{y:0,scale:1,svgOrigin:'{W / 2:.0f} {mid_:.0f}'}},{{y:{H * (.088 if got[1] == y0 else .1) - mid_:.0f},scale:{k:.3f},duration:.3,ease:'expo.out',immediateRender:false}},{at - .02:.3f});")
        if b: front.append('<g data-w="after">' + row(b, H * .885, fit(b, 92, 1), ink, center=True)[0] + "</g>")
        own = P.voice(s["object"], s.get("sound") or ""); P.cue(max(at, w["t"]), *(("object", own, "keep") if own else ("hit",)))
    elif sil in ("card", "torn"):
        m = s.get("media")
        if sil == "card" and not m: sys.exit(f"The 'card' shot \"{say}\" needs \"media\": a picture or clip.")
        front.append(f'<rect width="{W}" height="{H}" fill="{L["dark"] if sil == "card" else mix(acc, "#000000", .35)}"/>'); y, h = H * .24, H * .42
        if m:
            src = m if os.path.isfile(m) else os.path.join(os.path.dirname(P.plan), m)
            if not os.path.isfile(src): sys.exit(f"Media not found: {m}")
            rel = f"assets/media{i}{os.path.splitext(src)[1].lower()}"; shutil.copy(src, os.path.join(proj, rel)); j = P.id(); vid = rel.endswith((".mp4", ".webm", ".mov")); tag = f'<video id="mv{i}" class="clip" src="{rel}" muted playsinline data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{20 + i}"></video>' if vid else f'<img src="{rel}">'
            front.append(f'</svg><div class="card" id="{j}" style="top:{y:.0f}px;height:{h:.0f}px">{tag}</div><svg class="v" viewBox="0 0 {W} {H}">'); P.move(f"tl.fromTo('#{j}',{{y:500,rotation:5,scale:.86}},{{y:0,rotation:0,scale:1,duration:.5,ease:'expo.out'}},{t0:.3f});tl.fromTo('#{j}>*',{{scale:1.16}},{{scale:1.02,duration:{t1 - t0:.2f},ease:'none'}},{t0:.3f});")
        if sil == "card":
            if big: hh = H * .095; ww = min(W * .7, W * .1 * max(3, len(big[0]["show"]))); front.append(P.hero(big[0]["show"], W * .1, y - hh * .62, ww, hh, acc, big[0]["t"], big[0]["d"]))
            if pre: front.append(row(pre, y - H * .075, 72, L["light"])[0])
            if post or len(big) > 1: front.append(row([w for w in ws if w in post or w in big[1:]], y + h + H * .06, 80, L["light"])[0])
        else:
            y = H * (.7 if m else .4); z = 104; groups, cur = [], []
            for w in ws:
                if cur and P.t.width(" ".join(q["show"] for q in cur + [w]), "serif", z) > W * .66: groups.append(cur); cur = []
                cur.append(w)
            groups.append(cur); rng = np.random.default_rng(i)
            for q, g in enumerate(groups):
                txt = " ".join(w["show"] for w in g); ww = P.t.width(txt, "serif", z) + 80; x = (W - ww) / 2 + (-1) ** q * 40; yy = y + q * z * 1.5; j = P.id(); edge = lambda a, b, v: " ".join(f"L{a + (b - a) * e / 14:.0f} {v + rng.uniform(-9, 9):.0f}" for e in range(15)); body, _ = P.text(txt, "serif", z, x + 40, yy, L["dark"], g[0]["t"], .1, how="flat")
                front.append(f'<g id="{j}"><g transform="rotate({(-3, 2.2, -1.4)[q % 3]} {W / 2} {yy:.0f})" filter="url(#soft)"><path d="M{x:.0f} {yy - z:.0f} {edge(x, x + ww, yy - z)} {edge(x + ww, x, yy + z * .36)}Z" fill="{L["light"]}"/>{body}</g></g>'); P.move(f"tl.fromTo('#{j}',{{x:{(-1) ** q * -700},rotation:{(-1) ** q * -14}}},{{x:0,rotation:0,duration:.34,ease:'expo.out'}},{g[0]['t'] - .04:.3f});"); P.cue(g[0]["t"] + .08, "slide", "slide/paper")
    if s["shot"] in ON_PERSON - {"arc", "orbit", "band", "speech", "note"} and not low and L["shade"] not in ("none", "sticker") and not flat and front:   # light words on light clothes: a soft shade under them, never over the face
        a, b = min(chin + H * .015, H * .9), min(chin + H * .1, H * .97); front.insert(0, f'<defs><linearGradient id="under{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{a:.0f}" x2="0" y2="{H}"><stop offset="0" stop-color="{L["dark"]}" stop-opacity="0"/><stop offset="{(b - a) / (H - a):.2f}" stop-color="{L["dark"]}" stop-opacity=".44"/><stop offset="1" stop-color="{L["dark"]}" stop-opacity=".3"/></linearGradient></defs><rect x="-300" y="{a:.0f}" width="{W + 600}" height="{H - a + 300:.0f}" fill="url(#under{i})"/>')
    for q, thg in enumerate(s.get("with") or []): props(P, s, q, thg, back, front, low)
    if flat: back.insert(0, f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{acc}" style="mix-blend-mode:multiply"/>')
    if L.get("beam") and s["shot"] in ON_PERSON: back.insert(0, beam(L, cx))
    if s.get("cut"): back.insert(0, f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{L["light"] if white else L["dark"]}" opacity="{.98 if white else .96}"/>')
    elif s["shot"] in ON_PERSON - {"eyes"} and dim: back.insert(0, f'<defs><radialGradient id="room{i}" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{(top + chin) / 2:.0f}" r="{H * .75:.0f}"><stop offset="{hw * (.2 if sil in CUT else .75) / H / .75:.2f}" stop-color="{L["dark"]}" stop-opacity="{.3 if sil in CUT else 0}"/><stop offset=".55" stop-color="{mix(L["dark"], acc, .28 if L["style"] == "studio" else .08)}" stop-opacity=".8"/><stop offset="1" stop-color="{L["dark"]}"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#room{i})" opacity="{dim * 1.7:.2f}"/>')   # the light stays on the face
    P.back.append((i, "".join(back))); P.front.append((i, "".join(front)))

MEMORY = os.path.join(os.path.expanduser("~"), ".cache", "design-studio-looks.json")
def used():
    try: return json.load(open(MEMORY, encoding="utf-8"))
    except (OSError, ValueError): return []
def pick(want):
    """The full look: a named one with its colours, changed by whatever the plan says."""
    name = want.get("style"); past = [u["style"] for u in used()]
    if not name: name = "studio" if want else next((k for k in LOOKS if k not in past[-(len(LOOKS) - 1):]), "studio")
    if name not in LOOKS: sys.exit(f"'{name}' is not a look. Use: {' '.join(LOOKS)}")
    S = LOOKS[name]; ps = S["palettes"]; free = [q for q, p in enumerate(ps, 1) if sat(p["accent"]) < .14] if "grayscale(1)" in S["video"] else []; free = [q for q in free if ps[q - 1].get("night")] or free or [*range(1, len(ps) + 1)]; n = want.get("palette", free[past.count(name) % len(free)])   # a black and white look takes a colour only when asked
    if not (isinstance(n, int) and 1 <= n <= len(ps)): sys.exit(f"'palette' for {name} is a number from 1 to {len(ps)}.")
    L = {**S, **ps[n - 1], **want, "style": name, "palette": n}; L["fonts"] = {**S["fonts"], **(want.get("fonts") or {})}; return L
def bare(clip): return os.path.isfile(os.path.splitext(clip)[0] + ".blank.json")   # a film without footage: 3D scenes stand where the clip would be
OVER = {"line", "behind", "stack", "caption", "count", "strike", "outline"}   # shots that need no person: their words stand in the calm part of a scene
ZONE = {"writer": dict(wide="top", back="low", desk="top", over="low", close="low", window="low"), "letter": dict(floor="top", high="top", near="low ink")}   # where each view is calm; "ink": the ground there is paper, so the words are dark
SCENE_BED = {"writer": "rain/window"}
def own_scenes(folder):
    """3D scenes written for one film with the kit in scenes.js: NAME.js in a folder "scenes" beside the plan, or in ~/.design-studio/scenes. Only one that has passed `edit.py scene` counts."""
    out = {}
    for d in (os.path.join(os.path.expanduser("~"), ".design-studio", "scenes"), os.path.join(folder or ".", "scenes")):
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            q = os.path.join(d, f); ok = q[:-3] + ".ok"
            if f.endswith(".js") and os.path.isfile(ok) and open(ok).read().strip() == hashlib.md5(open(q, "rb").read()).hexdigest(): out[f[:-3]] = q
    return out
def own_ready():
    f = os.path.join(CINEMA, "scenes.js"); return re.findall(r"'(\w+)'", (re.search(r"SCENE_NAMES = \[(.*?)\]", open(f, encoding="utf-8").read()) or [0, "'plain'"])[1]) if os.path.isfile(f) else ["plain"]
def short_media(shots):
    """A clip that ends before its line does would stand still or go black."""
    for s in shots:
        m = s.get("_src")
        if m and m.lower().endswith((".mp4", ".webm", ".mov")) and info(m)[0] - float(s.get("from", 0)) < s["t1"] - s["t0"] - .05: sys.exit(f"The clip {os.path.basename(m)} lasts {info(m)[0]:.1f} s, its shot \"{s.get('say', '')[:30]}\" {s['t1'] - s['t0']:.1f} s. Make the clip longer or give it fewer words")
def staged(shots, plan):
    """Which scene stands behind which shots. The same scene in a row is one take: the camera travels from view to view, nothing is cut."""
    have = {*own_ready(), *own_scenes(plan.get("_dir"))}; spans, now = [], None
    for s in shots:
        name = s.get("scene") or (now and now["name"]) or next((q["scene"] for q in shots if q.get("scene")), "plain")   # without a scene the words, panels and objects stand on a plain lit ground
        if name not in have: sys.exit(f"There is no tested scene '{name}' (there are: {' '.join(sorted(have))}). Write it and test it with: python edit.py scene {name}.js")
        if not now or name != now["name"] or s.get("new"): now = dict(name=name, a=s["t0"], views=[], say=s.get("scene_options") or {}); spans.append(now)
        if s.get("view") and (not now["views"] or now["views"][-1]["cam"] != s["view"]): now["views"].append(dict(at=round(max(0, s["t0"] - now["a"] - (.5 if now["views"] else 0)), 3), cam=s["view"]))
        now["b"] = s["t1"]; cam = s.get("view") or (now["views"][-1]["cam"] if now["views"] else ""); s["zone"] = s.get("place") or ZONE.get(name, {}).get(cam, "middle" if name == "plain" else "top")
    return spans
def blank(script, out, voice=None, song=None):
    """A script (one screen a line) becomes a silent or spoken base for a film without footage: same files as a clip, so everything else works as usual."""
    base = os.path.splitext(out)[0]; L = [q.strip() for q in open(script, encoding="utf-8-sig").read().splitlines() if q.strip() and not q.startswith("#")] if script else []; words = []
    if os.path.isfile(out) and not bare(out): sys.exit(f"{out} exists already and was not made here. Choose another name.")
    if voice:
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=216x384:r={FPS}", "-i", voice, "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out], check=True)
        if subprocess.run([sys.executable, os.path.join(HERE, "words.py"), out]).returncode: sys.exit(1)
        dur = info(out)[0]
    else:
        beat = None
        if song: import music; m = music.read(song); beat = 60 / m["bpm"] if m["clear"] > .12 else None
        t = 0.0
        for n, q in enumerate(L or sys.exit("The script is empty.")):   # read at the pace of a calm reader; with music every line lasts whole pairs of beats
            at = t + .1
            for w in q.split(): d = min(.5, .15 + .03 * len(w)) * (1.0 if n else .85); words.append(dict(text=w, start=round(at, 3), end=round(at + d * .9, 3))); at += d + (.18 if re.search(r"[,;:.!?]$", w) else 0)
            stay = max(at - t + max(.7, .022 * len(q)), 1.5); t += np.ceil(stay / (2 * beat) - .15) * 2 * beat if beat else stay
        dur = round(t, 3); json.dump(words, open(base + ".words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=216x384:r={FPS}", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{dur:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out], check=True)
    json.dump(dict(voice=bool(voice), song=song), open(base + ".blank.json", "w", encoding="utf-8")); print(f"{out}: {dur:.1f} s, {'with the voice' if voice else 'to be read, no voice'}. Now write plan.json: line, big words, panels and objects stand on a plain lit ground (references/video.md)")
def cuts_of(clip):
    """Every place where the picture jumps: where two clips meet, and cuts that were already inside a clip."""
    if bare(clip): return []
    import cuts; base = os.path.splitext(clip)[0]; load = lambda k: json.load(open(base + k, encoding="utf-8")) if os.path.isfile(base + k) else []
    told = [q["t"] for q in load(".joins.json")]; got = cuts.find(clip, told + load(".jumps.json")); return [q for q in got if q["hard"] or any(abs(q["t"] - t) < .04 for t in told)]
def joins_of(clip): return [q["t"] for q in cuts_of(clip)]
COVER = ("zoom", "whip", "push", "wipe", "blink", "bubble", "pixels", "bloom")   # ways in that move or cover the whole picture, so a jump of the footage under them is not seen. A fade of the words hides nothing
def onbeat(shots, joins, beats):
    """Shot changes near a beat fall on it. A cut of the footage never moves, and no word loses its time."""
    n = 0
    for a, s in zip(shots, shots[1:]):
        if any(abs(s["t0"] - t) < .05 for t in joins) or not beats: continue
        b = min((q[0] for q in beats), key=lambda b: abs(b - s["t0"])); b = round(b * FPS) / FPS; big = [w["t"] for w in a["words"] if w["big"]]
        if -.3 <= b - s["t0"] <= .14 and b - max(w["t"] for w in a["words"]) >= .12 and b - a["t0"] >= .6 and s["t1"] - b >= .6 and (not big or b - max(big) >= .5): s["t0"] = a["t1"] = b; n += 1
    return n
def score(plan, song, shots, dur, hard):
    """The user's music: volume, where in the song the film begins, and the beats in film time."""
    import music; q = song if isinstance(song, dict) else {"file": song}; f = next((x for x in (q.get("file", ""), os.path.join(plan.get("_dir", ""), q.get("file", ""))) if os.path.isfile(x)), None) or sys.exit(f"Music not found: {q.get('file')}")
    m = music.read(f); strong = [x["t0"] for x in shots[1:] if x["shot"] in FULL | WORLD | {"eyes"}]; top = next((x["t0"] for x in shots if x.get("drop")), next((t for t in strong if t > 3), None))
    keys = [(t, 3) for t in hard] + [(x["t0"], 2 if x["t0"] in strong else 1) for x in shots[1:] if not any(abs(x["t0"] - t) < .05 for t in hard)]; start = float(q["start"]) if "start" in q else music.place(m, dur, keys, top); beats = music.under(m, start, dur); lv = q.get("level") or m["level"]
    moved = onbeat(shots, plan["_joins"], beats) if m["clear"] > .12 else 0; near = lambda t: any(abs(b[0] - t) <= .07 for b in beats); on = sum(near(x["t0"]) for x in shots[1:])
    print(f"  Music: {m['loud']:.0f} LUFS, so {lv} % while nobody speaks and lower under the voice; {m['bpm']:.0f} beats a minute; begins at {start:.1f} s of the song" + (f", its strongest moment falls on {m['top'] - start:.1f} s" if 0 < m["top"] - start < dur else "") + f"; {on} of {len(shots) - 1} changes are on a beat ({moved} moved)")
    return dict(file=os.path.abspath(f), start=start, level=lv, beats=beats, strong=[(x["t0"], x["t1"]) for x in shots if x.get("tone") == "strong" or x["shot"] == "eyes"])
def three_js():
    lib = os.path.join(os.path.expanduser("~"), ".cache", "design-studio-fonts", "three-0.159.min.js"); os.makedirs(os.path.dirname(lib), exist_ok=True)
    if not os.path.isfile(lib): urllib.request.urlretrieve("https://cdn.jsdelivr.net/npm/three@0.159.0/build/three.min.js", lib)
    return lib
def solid_js(P):   # drawn anew for every frame the renderer asks for
    if P.spans: P.js.append("const SC=[" + ",".join(f"[{q['a']:.3f},{q['b']:.3f},()=>scene(document.getElementById('sc{n}'),'{q['name']}',{json.dumps(q['o'])}),{json.dumps(q['rest'])}]" for n, q in enumerate(P.spans)) + "];const SD=t=>SC.forEach(q=>{if(t>=q[0]-.05&&t<=q[1]+.05&&!q[3].some(r=>t>r[0]&&t<r[1]))(q[4]=q[4]||q[2]())(Math.max(0,t-q[0]))});window.addEventListener('hf-seek',e=>SD(e.detail.time));SD(window.__hfThreeTime||0);"); 
    if not P.things: return ""
    return "const TH=[" + ",".join(f"[()=>thing(document.getElementById('{c}'),'{n}',{json.dumps(o)}),{at:.3f},{a:.3f},{b:.3f}]" for c, n, at, a, b, o in P.things) + "];const TD=t=>TH.forEach(q=>{if(t>=q[2]&&t<=q[3])(q[4]=q[4]||q[0]())(t-q[1])});window.addEventListener('hf-seek',e=>TD(e.detail.time));TD(window.__hfThreeTime||0);"   # built when first needed: thirty objects cost nothing at the start
def build(clip, plan_path, proj, given=None, song=None):
    plan = json.load(open(plan_path, encoding="utf-8-sig")); base = os.path.splitext(clip)[0] + ".words.json"
    if not os.path.isfile(base): sys.exit(f"{base} is missing. Run:  python words.py {clip} -o {base}")
    words = json.load(open(base, encoding="utf-8")); dur = info(clip)[0]; end = plan.get("end"); total = dur + (2.2 if end else 0)
    plan["_dir"] = os.path.dirname(os.path.abspath(plan_path)); look = pick(plan.get("look") or {}); os.makedirs(os.path.join(proj, "assets"), exist_ok=True)
    plan["_bare"] = bare(clip); joins = plan["_joins"] = joins_of(clip); shots = timeline(plan, words, dur); short_media(shots)
    spans = staged(shots, plan) if plan["_bare"] else []; hard = plan["_hard"] = [q["a"] for q in spans[1:]] or [q["t"] for q in cuts_of(clip) if q["hard"]]; song = song or plan.get("music"); song = score(plan, song, shots, dur, hard) if song else None; spans = staged(shots, plan) if spans else []; hard = [q["a"] for q in spans[1:]] or hard; mp = os.path.join(proj, "music.json")
    if song: json.dump(song, open(mp, "w", encoding="utf-8"))
    elif os.path.isfile(mp): os.remove(mp)
    within = [t for t in hard if min(abs(x["t0"] - t) for x in shots) > .05 and not any(x["shot"] in FULL and x["t0"] + .3 < t < x["t1"] - .3 for x in shots)]   # nobody changes the scene there: the cover comes by itself
    if within: print("  The footage jumps inside a shot at " + ", ".join(f"{t:.2f}" for t in within) + " s; it is covered with a move. Better: begin a new shot there, or lay a full-screen scene over it")
    if spans: [s.update(head=dict(x=W / 2, top=H * .33, w=W * .26, chin=H * .56), wall=.1, found=True, cut=False) for s in shots]; cuts = []
    else: heads(clip, shots); [s.update(cut=look["grade"] in ("black", "white") and s["shot"] in ON_PERSON) for s in shots]; cuts = cutouts(clip, shots, proj, given)
    P = Page(look, Type(os.path.join(os.path.expanduser("~"), ".cache", "design-studio-fonts"), look.get("fonts"))); P.plan = os.path.abspath(plan_path); P.inner = []
    if not os.path.isfile(os.path.join(proj, "assets/gsap.min.js")): urllib.request.urlretrieve("https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js", os.path.join(proj, "assets/gsap.min.js"))
    cm = os.path.join(proj, "assets/clip.mp4"); fresh = os.path.isfile(cm) and os.path.getmtime(cm) > os.path.getmtime(clip)
    if not fresh: subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", clip, "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "14", "-g", "15", "-pix_fmt", "yuv420p", os.path.join(proj, "assets/clip.mp4")], check=True)
    urdu = any(joined(w["show"]) for s in shots for w in s["words"]) or any(joined(q) for s in shots if s["shot"] == "panel" for q in panels.texts(s))
    if urdu: shutil.copy(P.t.font("urdu")[4], os.path.join(proj, "assets/urdu.ttf"))
    auto_in = look["ins"]; auto_cam = look["cams"]; k = 0; J = P.move
    used_in = {}; SOFT, seen, prev, solid = ("glide", "slide", "dive"), 0, None, lambda q: q["shot"] in WORLD or q.get("cut") or not spans and look["grade"] in ("flat", "white", "black")
    for i, s in enumerate(shots):   # how each shot is entered; a hard cut only when the plan asks for one
        how = s.get("in"); new = s["shot"] not in ON_PERSON or (i and shots[i - 1]["shot"] not in ON_PERSON)
        if not how: how = "cut" if i == 0 else "glide" if s.get("auto") and not new else auto_in[k % len(auto_in)] if new or k % 2 == 0 else "glide"; k += 0 if s.get("auto") else 1
        if s["shot"] in ("panel", "object") and i and not s.get("in"): how = "glide"   # carried in, never cut to
        if how == "glide" and new and not s.get("in"): how = ("slide", "dive")[seen % 2]; seen += 1
        if not s.get("in") and i and how not in SOFT and used_in.get(how, 0) >= 2 or not s.get("in") and i and how != "glide" and shots[i - 1]["how"] == how: how = min((q for q in (("slide", "dive") if new else ("glide", "slide", "dive")) if q != shots[i - 1]["how"]), key=lambda q: used_in.get(q, 0))   # no effect more than twice, never the same one twice in a row
        s["hard"] = bool(i) and any(abs(s["t0"] - t) < .05 for t in hard)
        if s["hard"]:   # the footage itself jumps here: only what moves or covers the whole picture may hide it
            veil = look["grade"] in ("dark", "black") and (s["shot"] in FULL or shots[i - 1]["shot"] in FULL)
            if veil: how = "glide"
            elif how not in COVER:
                was, pool = how, list(dict.fromkeys([q for q in auto_in if q in COVER] + ["zoom", "push", "whip"])); how = min((q for q in pool if q != shots[i - 1]["how"]), key=lambda q: used_in.get(q, 0))
                if s.get("in"): print(f"  mended: at {s['t0']:.2f} s the footage jumps, and '{was}' would show it: '{how}' now")
        elif how in COVER and any(0 < abs(s["t0"] - t) < .55 for t in within): how = "glide"   # one large move at a time
        used_in[how] = used_in.get(how, 0) + 1; s["how"] = how; size = lambda q: max(60, q["head"]["chin"] - q["head"]["top"])
        s["match"] = size(shots[i - 1]) / size(s) if s["hard"] and how in COVER and not {s["shot"], shots[i - 1]["shot"]} & (FULL | {"eyes"}) else 0
    def cover(how, t0, i, slow, room):   # the whole picture moves or is covered for a moment. slow = over a cut of the footage: a longer way in and out
        IN, OUT = (min(.2, t0), min(.46, room * .7)) if slow else (.13, .32); B = lambda x: f"filter:'blur({x}px)'"
        if how in ("whip", "push"):
            ax, d = ("x", W) if how == "whip" else ("y", H); sg = (-1) ** i; J(f"tl.to('#stage',{{{ax}:{sg * d * .2:.0f},scale:1.45,{B(22)},duration:{IN:.3f},ease:'power2.in'}},{max(0, t0 - IN):.3f});tl.fromTo('#stage',{{{ax}:{-sg * d * .2:.0f},scale:1.45,{B(24)}}},{{{ax}:0,scale:1,{B(0)},duration:{OUT:.3f},ease:'expo.out',immediateRender:false}},{t0:.3f});"); P.cue(t0, "whoosh", "whoosh/fast" if how == "whip" else "whoosh/soft", "-1dB")
        elif how == "zoom": J(f"tl.to('#stage',{{scale:1.5,{B(16)},duration:{IN:.3f},ease:'power2.in'}},{max(0, t0 - IN):.3f});tl.fromTo('#stage',{{scale:1.4,{B(20)}}},{{scale:1,{B(0)},duration:{OUT:.3f},ease:'expo.out',immediateRender:false}},{t0:.3f});"); P.cue(t0, "whoosh", "whoosh/deep", "-1dB")
        elif how == "flash": J(f"tl.fromTo('#flash',{{opacity:0}},{{opacity:.95,duration:.05}},{max(0, t0 - .05):.3f});tl.to('#flash',{{opacity:0,duration:.26,ease:'power2.out'}},{t0:.3f});"); P.cue(t0, "object", "camera/shutter", "-4dB")
        elif how == "wipe": J(f"tl.fromTo('#sheet',{{x:{-W * 1.8:.0f}}},{{x:0,duration:.16,ease:'power2.in',immediateRender:false}},{max(0, t0 - .16):.3f});tl.to('#sheet',{{x:{W * 1.8:.0f},duration:.24,ease:'power2.out'}},{t0 + .02:.3f});"); P.cue(t0, "slide", "slide/paper")
        elif how == "dip": J(f"tl.fromTo('#flash',{{opacity:0}},{{opacity:.85,duration:.16,ease:'power1.in'}},{max(0, t0 - .16):.3f});tl.to('#flash',{{opacity:0,duration:.45,ease:'power2.out'}},{t0:.3f});")
        elif how == "pixels":
            rng = np.random.default_rng(i); order = rng.permutation(60); J("".join(f"tl.set('#px{q}',{{opacity:1}},{max(0, t0 - .16 + n * .16 / 60):.3f});tl.set('#px{q}',{{opacity:0}},{t0 + .02 + n * .2 / 60:.3f});" for n, q in enumerate(order))); P.cue(t0, "whoosh", "whoosh/soft", "-2dB")
        elif how == "bubble": J(f"tl.set('#bub',{{transformOrigin:'50% 50%',x:{(-1) ** i * W * .3:.0f}}},{max(0, t0 - .22):.3f});tl.fromTo('#bub',{{scale:0}},{{scale:1,duration:.2,ease:'power2.in',immediateRender:false}},{max(0, t0 - .2):.3f});tl.to('#bub',{{scale:0,x:{(-1) ** (i + 1) * W * .5:.0f},duration:.34,ease:'power3.out'}},{t0 + .02:.3f});"); P.cue(t0, "whoosh", "whoosh/soft", "-1dB")
        elif how == "bloom": J(f"tl.fromTo('#bloom',{{y:{H}}},{{y:{-H * .6:.0f},duration:.24,ease:'power2.in',immediateRender:false}},{max(0, t0 - .24):.3f});tl.to('#bloom',{{y:{-H * 2.3:.0f},duration:.4,ease:'power2.out'}},{t0 + .03:.3f});"); P.cue(t0, "whoosh", "whoosh/soft", "-1dB")   # the film's own colour rises from below and the next scene comes out of it. Only when the plan asks
        elif how == "blink": J(f"tl.fromTo(['#lidT','#lidB'],{{scaleY:0}},{{scaleY:1,duration:.09,ease:'power2.in'}},{max(0, t0 - .09):.3f});tl.to(['#lidT','#lidB'],{{scaleY:0,duration:.2,ease:'expo.out'}},{t0 + .02:.3f});"); P.cue(t0, "click", "switch/lamp", "-2dB")
        if how in ("flash", "dip", "blink", "wipe", "pixels", "bubble", "bloom"): J(f"tl.fromTo('#stage',{{scale:1,{B(0)}}},{{scale:1.2,{B(9)},duration:.16,ease:'power2.in',immediateRender:false}},{max(0, t0 - .16):.3f});tl.fromTo('#stage',{{scale:1.2,{B(9)}}},{{scale:1,{B(0)},duration:.36,ease:'expo.out',immediateRender:false}},{t0:.3f});")   # the cover alone hides nothing: the picture has to move through it
    for i, s in enumerate(shots):
        P.dark = any(q["shot"] == "object" for q in shots); draw(P, s, i, proj); t0, t1 = s["t0"], s["t1"]; hd = s["head"]; ox, oy = hd["x"], (hd["top"] + hd["chin"]) / 2; how = s["how"]; world = lambda q: q["shot"] in FULL or solid(q); room = min(t1 - t0, t0 - shots[i - 1]["t0"] if i else 9)
        nxt = shots[i + 1]["how"] if i + 1 < len(shots) else "dive"; over = min(.5 if how == "glide" and (world(s) or i and world(shots[i - 1])) else .36, room * .6) if how in SOFT else 0; early = min(.64, room * .9) * .58 if how == "slide" else min(.6, room * .9) * .4 if how == "dive" else over * .55 + .02 if how == "glide" and look["grade"] in ("dark", "black") and i and (world(s) or world(shots[i - 1])) else .05 if how == "glide" else 0
        J(f"tl.set('.s{i}',{{autoAlpha:1}},{max(0, t0 - early):.3f});")
        if i + 1 < len(shots) or end: J(f"tl.set('.s{i}',{{autoAlpha:0}},{t1 + (.36 if nxt in SOFT else 0):.3f});")
        # one camera for the whole film: it swings to the next shot, then keeps drifting. It never jumps and never stops
        cam = s.get("cam") or ("hold" if spans else "in" if s.get("tone") == "strong" and i and s["shot"] in ON_PERSON else "open" if i == 0 and s["shot"] in ON_PERSON else "hold" if s["shot"] not in ON_PERSON else auto_cam[i % len(auto_cam)]); a, b = dict([("in", (1.0, 1.08)), ("out", (1.12, 1.01)), ("punch", (1.03, 1.09)), ("hold", (1.01, 1.05)), ("open", (1.0, 1.07)), ("up", (1.09, 1.09)), ("down", (1.09, 1.09))])[cam]; a, b = 1 + (a - 1) * max(.8, look["amp"]), min(1.09, 1 + (b - 1) * max(.8, look["amp"]))
        if prev and cam not in ("out", "open", "up", "down") and abs(a - prev[2]) < .04: a, b = b, a
        side = (-1) ** i * W * .12; spot = lambda z, p: (min(0, max(W - W * z, ox * (1 - z) + p * (z - 1))), min(0, max(H - H * z, oy * (1 - z))), z)
        A, Z = spot(a, side), spot(b, -side)
        if cam in ("up", "down"): a = b = 1.09; A, Z = [(spot(1.09, 0)[0], -(H * .09) * q, 1.09) for q in ((.1, .8) if cam == "down" else (.8, .1))]
        if s.get("near"):   # eye to eye: a jump, then slowly nearer still
            tx, ty, zz = s["near"]; grow = lambda k: (min(0, max(W - W * zz * k, W / 2 - (W / 2 - tx) * k)), min(0, max(H - H * zz * k, H * .4 - (H * .4 - ty) * k)), zz * k); cam = "hold"; A, Z = grow(.97), grow(1.03)
        pos = lambda v: f"x:{v[0]:.1f},y:{v[1]:.1f},scale:{v[2]:.4f}"
        swing = .02 if how == "cut" else .22 if s.get("near") else min(.56 if how in SOFT else .34, room * .8); begin = 0 if i == 0 else t0 - swing * .45; settle = 0 if i == 0 else begin + swing; following = shots[i + 1] if i + 1 < len(shots) else None
        leave = t1 if not following else t1 - .45 * (.02 if following["how"] == "cut" else min(.56 if following["how"] in SOFT else .34, min(following["t1"] - following["t0"], t1 - t0) * .8))
        if following and following.get("match"): leave = t1 - min(.36, (t1 - t0) * .4)
        if s.get("match"):   # the smaller face is brought to the size and place of the larger one, so the eye stays where it was
            before = shots[i - 1]["head"]; push = min(.36, (t0 - shots[i - 1]["t0"]) * .4); r = s["match"] * prev[2] / A[2]; mid = lambda q, v: (v[0] + v[2] * q["x"], v[1] + v[2] * (q["top"] + q["chin"]) / 2)
            def meet(q, v, z): x, y = mid(*v); return (min(0, max(W - W * z, x - z * q["x"])), min(0, max(H - H * z, y - z * (q["top"] + q["chin"]) / 2)), z)
            out_ = meet(before, (hd, A), min(1.6, prev[2] / r)) if r < .9 else prev; N = meet(hd, (before, out_), min(1.6, A[2] * r)) if r > 1.1 else A; swing = min(.7, room * .8); begin, settle = t0, t0 + swing
            J(f"tl.fromTo('#cam',{{{pos(prev)}}},{{{pos(out_)},duration:{push:.3f},ease:'power2.in',immediateRender:false}},{t0 - push:.3f});tl.fromTo('#cam',{{{pos(N)}}},{{{pos(A)},duration:{swing:.3f},ease:'power3.out',immediateRender:false}},{t0:.3f});")
        elif i: J(f"tl.fromTo('#cam',{{{pos(prev)}}},{{{pos(A)},duration:{swing:.3f},ease:'power3.inOut',immediateRender:false}},{begin:.3f});")
        else: J(f"tl.set('#cam',{{transformOrigin:'0 0'}},0);")
        if cam == "open":   # begins near the face and falls back to the whole picture, then drifts
            fall = min(.55, (leave - settle) * .45); N = spot(1.32, 0); J(f"tl.fromTo('#cam',{{{pos(N)}}},{{{pos(A)},duration:{fall:.3f},ease:'expo.out',immediateRender:{'true' if i == 0 else 'false'}}},{settle:.3f});"); settle += fall
        J(f"tl.fromTo('#cam',{{{pos(A)}}},{{{pos(Z)},duration:{max(.04, leave - settle):.3f},ease:'{'power2.out' if cam == 'out' else 'none'}',immediateRender:{'true' if i == 0 and cam != 'open' else 'false'}}},{settle:.3f});"); prev = Z
        tint = "brightness(0) grayscale(0) contrast(1)" if s["shot"] == "silhouette" else "brightness(1) grayscale(1) contrast(1.2)" if s["shot"] == "poster" else "brightness(1) grayscale(0) contrast(1)"; drop = " drop-shadow(38px 30px 26px rgba(0,0,0,.38))" if s["shot"] == "studio" else " drop-shadow(0px 0px 0px rgba(0,0,0,0))"
        if i == 0: J(f"tl.set('#man',{{filter:'{tint + drop}'}},0);")
        elif tint + drop != tinted: J(f"tl.fromTo('#man',{{filter:'{tinted}'}},{{filter:'{tint + drop}',duration:.3,ease:'power1.inOut',immediateRender:false}},{t0 - .14:.3f});")
        tinted = tint + drop
        B = lambda x: f"filter:'blur({x}px)'"
        dx, dy = ((-1, 0), (0, -1), (1, 0), (0, 1))[i % 4]; old, me = f"'.s{i - 1}'", f"'.s{i}'"; full = lambda q: q["shot"] in FULL; covers = lambda q: full(q) or solid(q)
        if how == "glide":
            still = solid(s) or solid(shots[i - 1]); go = f"scale:1.22" if still else f"x:{dx * W * .2:.0f},y:{dy * H * .1:.0f},scale:1.06"; come = "scale:1.14" if still else f"x:{-dx * W * .16:.0f},y:{-dy * H * .08:.0f}"
            if (world(s) or world(shots[i - 1])) and look["grade"] in ("dark", "black"):   # softly through the dark: a face never shines through an object, nor two scenes through each other
                st, h = t0 - over * .55, over * .5; F = lambda b, x: f"filter:'brightness({b}) blur({x}px)'"
                if world(shots[i - 1]): J(f"tl.set({me},{{opacity:0}},{max(0, st - .02):.3f});tl.fromTo({old},{{scale:1,opacity:1,{F(1, 0)}}},{{scale:1.08,{F(0, 6)},duration:{h:.3f},ease:'sine.in',immediateRender:false}},{st:.3f});tl.fromTo({old},{{opacity:1}},{{opacity:0,duration:{h + .06:.3f},ease:'sine.out',immediateRender:false}},{st + h:.3f});")
                else: J(f"tl.fromTo({old},{{opacity:1}},{{opacity:0,duration:{h:.3f},ease:'sine.in',immediateRender:false}},{st:.3f});")
                if world(s): J(f"tl.set({me},{{opacity:0}},{max(0, t0 - early):.3f});tl.fromTo({me},{{opacity:0,scale:1.08,{F(0, 6)}}},{{opacity:1,duration:{h:.3f},ease:'sine.out',immediateRender:false}},{st:.3f});tl.fromTo({me},{{scale:1.08,{F(0, 6)}}},{{scale:1,{F(1, 0)},duration:{h + .1:.3f},ease:'sine.out',immediateRender:false}},{st + h:.3f});")
                else: J(f"tl.fromTo({me},{{opacity:0}},{{opacity:1,duration:{h + .06:.3f},ease:'sine.out',immediateRender:false}},{st + h:.3f});")
                P.cue(t0, "slide", "", "-5dB")
            else: J(f"tl.fromTo({old},{{x:0,y:0,scale:1,opacity:1,{B(0)}}},{{{go},opacity:0,{B(16)},duration:{over:.3f},ease:'power2.in',immediateRender:false}},{t0 - over * .55:.3f});tl.fromTo({me},{{{come},opacity:0,{B(14)}}},{{x:0,y:0,scale:1,opacity:1,{B(0)},duration:{over + .06:.3f},ease:'expo.out',immediateRender:false}},{t0 - .05:.3f});"); P.cue(t0, "slide", "", "-5dB")
        elif how == "slide":   # like walking along one long board: the new scene pushes in, the old one moves off slower behind it
            dx = -1 if i % 4 < 2 else 1; D = min(.64, room * .9); st = t0 - D * .58; e = "power2.inOut"; blur = f"filter:'url(#mb)'"
            J(f"tl.set({me},{{clipPath:'inset(0% round 0px)'}},{max(0, st - .02):.3f});tl.set({me},{{clipPath:'none'}},{st + D + .01:.3f});")
            if not covers(s) or full(shots[i - 1]) and not full(s): J(f"tl.set({me},{{opacity:0}},{max(0, t0 - early):.3f});tl.set({old},{{{blur}}},{st:.3f});tl.fromTo({old},{{x:0}},{{x:{dx * W * 1.12:.0f},duration:{D:.3f},ease:'{e}',immediateRender:false}},{st:.3f});tl.fromTo({me},{{opacity:0,x:{-dx * W * .25:.0f}}},{{opacity:1,x:0,duration:.34,ease:'expo.out',immediateRender:false}},{t0 - .02:.3f});")
            else: J(f"tl.set({me},{{{blur}}},{st:.3f});tl.fromTo({old},{{x:0}},{{x:{dx * W * .4:.0f},duration:{D:.3f},ease:'{e}',immediateRender:false}},{st:.3f});tl.fromTo({me},{{x:{-dx * W * 1.12:.0f}}},{{x:0,duration:{D:.3f},ease:'{e}',immediateRender:false}},{st:.3f});tl.set({me},{{filter:'none'}},{st + D:.3f});tl.fromTo({old},{{opacity:1}},{{opacity:0,duration:{D * .22:.3f},ease:'none',immediateRender:false}},{st + D * .76:.3f});")   # nothing of the old scene stays over the new one
            J(f"tl.fromTo('#mbx',{{attr:{{stdDeviation:'0 0'}}}},{{attr:{{stdDeviation:'46 0'}},duration:{D / 2:.3f},ease:'power2.in',immediateRender:false}},{st:.3f});tl.to('#mbx',{{attr:{{stdDeviation:'0 0'}},duration:{D / 2:.3f},ease:'power2.out'}},{st + D / 2:.3f});"); P.cue(t0, "whoosh", "", "-1dB")
        elif how == "dive":   # through the old scene into the next one
            D = min(.6, room * .9); st = t0 - D * .4
            gone = f"tl.fromTo({old},{{scale:1,opacity:1,{B(0)}}},{{scale:{2.1 if covers(shots[i - 1]) else 1.5},transformOrigin:'{ox:.0f}px {oy:.0f}px',opacity:0,{B(14)},duration:{D * (.8 if covers(shots[i - 1]) else .55):.3f},ease:'power2.in',immediateRender:false}},{st:.3f});"
            if full(s):   # a whole new world rises over the old one, which steps back a little. Nothing opens over a face and nothing is half visible
                under = old + ("" if full(shots[i - 1]) else ",'#base','#man'")
                J(f"tl.fromTo([{under}],{{scale:1}},{{scale:.93,transformOrigin:'50% 45%',duration:{D:.3f},ease:'power2.inOut',immediateRender:false}},{st:.3f});tl.set([{under}],{{scale:1}},{st + D + .02:.3f});tl.set({old},{{opacity:0}},{st + D:.3f});tl.set({me},{{y:{H}}},{max(0, t0 - early):.3f});tl.fromTo({me},{{y:{H},clipPath:'inset(0% round 110px)'}},{{y:0,clipPath:'inset(0% round 0px)',duration:{D:.3f},ease:'power3.inOut',immediateRender:false}},{st:.3f});tl.set({me},{{clipPath:'none'}},{st + D + .04:.3f});")
            elif covers(shots[i - 1]): J(f"tl.set({me},{{opacity:0}},{max(0, t0 - early):.3f});" + gone + (f"tl.fromTo({me},{{scale:.86,opacity:0}},{{scale:1,opacity:1,duration:{D:.3f},ease:'expo.out',immediateRender:false}},{t0 - .06:.3f});" if full(s) or not solid(s) else f"tl.fromTo({me},{{opacity:0,scale:1.12,transformOrigin:'{ox:.0f}px {oy:.0f}px'}},{{opacity:1,scale:1,duration:{D * .7:.3f},ease:'power2.out',immediateRender:false}},{st + .03:.3f});"))
            else:   # the new world opens out of the middle of the old picture; the person stays where they are
                body = "'#base','#man'" if full(s) else "'#base'"
                J(f"tl.set({me},{{opacity:0}},{max(0, t0 - early):.3f});" + gone + (f"tl.fromTo([{body}],{{scale:1}},{{scale:1.5,transformOrigin:'{ox:.0f}px {oy:.0f}px',duration:{D:.3f},ease:'power2.in',immediateRender:false}},{st:.3f});tl.set([{body}],{{scale:1}},{st + D + .02:.3f});" if full(s) else "") + f"tl.fromTo({me},{{scale:.3,opacity:0,clipPath:'inset(0% round 160px)'}},{{scale:1,opacity:1,clipPath:'inset(0% round 0px)',duration:{D:.3f},ease:'power3.inOut',immediateRender:false}},{st + .02:.3f});tl.set({me},{{clipPath:'none'}},{st + D + .04:.3f});")
            P.cue(t0, "whoosh", "", "-1dB")
        elif how != "cut": cover(how, t0, i, s["hard"], t1 - t0)
        if s.get("sound") == "none": P.cues = [c for c in P.cues if not t0 - .01 <= c[0] < t1]
        elif s.get("sound"): P.cue(s["words"][0]["t"], "object", s["sound"])
    for n, t in enumerate(within): cover(("zoom", "push", "whip")[n % 3], t, n, True, 1)
    for n, q in enumerate(spans):   # one canvas for each take; the picture under a full-screen scene is not drawn
        q["a"] = max(0, q["a"] - .02) if n else 0; q["b"] = q["b"] if n + 1 < len(spans) else total; full_ = [(round(x["t0"] + .5, 3), round(x["t1"] - .6, 3)) for x in shots if x["shot"] in FULL and x["t1"] - x["t0"] > 1.2]
        q["o"] = {**dict(accent=look["accent"], light=look["light"], dark=look["dark"], mono=bool(look.get("bw")) or look["style"] == "mono" or sat(look["accent"]) < .14, dur=round(q["b"] - q["a"], 3), views=q["views"]), **q["say"]}; q["rest"] = full_
        J(f"tl.set('#sc{n}',{{autoAlpha:{1 if not n else 0}}},0);" + (f"tl.set('#sc{n}',{{autoAlpha:1}},{q['a'] + .02:.3f});" if n else "") + (f"tl.set('#sc{n}',{{autoAlpha:0}},{q['b']:.3f});" if n + 1 < len(spans) else ""))
        bed = plan.get("bed", SCENE_BED.get(q["name"]))
        if bed: P.cue(q["a"] + .01, "bed", bed, f"keep dur={q['b'] - q['a']:.1f}")
    ending = ""
    if end:
        eb, ek, deco = look["end"]; ebg = look[eb]; ink = look["light"] if bright(ebg) < .6 else look["dark"]; keep = look["shade"]; tt = P.case(end["title"], ek)
        ti = P.text(tt, ek, min(130 if ek == "big" else 110, W * .8 / max(1, P.t.width(tt, ek, 1))), W / 2, H * .5, ink, dur + .12, .3, "middle", how="flat")[0]; li = P.text(end["line"], "sans", 46, W / 2, H * .5 + 92, mix(ink, ebg, .25), dur + .5, .3, "middle", how="flat")[0] if end.get("line") else ""
        mark = look["accent"] if eb != "accent" else ink; drawn = f'<circle id="dot" cx="{W / 2}" cy="{H * .5 + 170:.0f}" r="13" fill="{mark}"/>' if deco == "dot" else f'<rect id="dot" x="{W * .5 - 70:.0f}" y="{H * .5 + 150:.0f}" width="140" height="8" fill="{mark}"/>' if deco == "line" else '<g id="dot"></g>'
        logo = ""
        if end.get("logo"):
            src = os.path.join(os.path.dirname(P.plan), end["logo"]); rel = "assets/logo" + os.path.splitext(src)[1]; shutil.copy(src, os.path.join(proj, rel)); logo = f'<img src="{rel}" id="lg" style="position:absolute;left:35%;width:30%;top:24%;height:18%;object-fit:contain">'; J(f"tl.fromTo('#lg',{{scale:.7,opacity:0,filter:'blur(16px)'}},{{scale:1,opacity:1,filter:'blur(0px)',duration:.4,ease:'expo.out'}},{dur + .1:.3f});")
        ending = f'<div id="ending"><svg class="v" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{ebg}"/>{drawn}{ti}{li}</svg>{logo}</div>'
        J(f"tl.set('#ending',{{autoAlpha:0}},0);tl.fromTo('#ending',{{autoAlpha:0,scale:1.25,filter:'blur(18px)'}},{{autoAlpha:1,scale:1,filter:'blur(0px)',duration:.44,ease:'power3.out',immediateRender:false}},{dur - .16:.3f});tl.to('#stage',{{scale:1.3,filter:'blur(16px)',duration:.42,ease:'power2.in'}},{dur - .2:.3f});" + (f"tl.fromTo('#dot',{{y:-900}},{{y:0,duration:.5,ease:'bounce.out'}},{dur + .1:.3f});" if deco == "dot" else f"tl.fromTo('#dot',{{scaleX:0,transformOrigin:'50% 50%'}},{{scaleX:1,duration:.5,ease:'expo.out'}},{dur + .35:.3f});") + f"tl.fromTo('#ending .v',{{scale:1}},{{scale:1.09,transformOrigin:'50% 50%',duration:{total - dur + .16:.3f},ease:'none',immediateRender:false}},{dur - .16:.3f});tl.to('#ending',{{opacity:0,duration:.3}},{total - .3:.3f});"); P.cue(dur + .3, "logo"); P.cue(dur + .02, "whoosh", "whoosh/soft")
    layer = lambda L2: "".join(f'<div class="lay s{i}"><svg class="v" viewBox="0 0 {W} {H}">{b}</svg></div>' for i, b in L2 if b); acc, dk = look["accent"], look["dark"]
    men = "".join(f'<video id="cut{q}" class="clip man" src="{r}" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{2 + q}" data-layout-allow-occlusion></video>' for q, (a, b, r) in enumerate(cuts))
    shade = dict(soft='<feDropShadow dx="0" dy="7" stdDeviation="7" flood-color="#000" flood-opacity=".42"/>', whisper='<feDropShadow dx="0" dy="2" stdDeviation="9" flood-color="#000" flood-opacity=".2"/>', none='<feOffset dx="0" dy="0"/>',
        sticker=f'<feMorphology in="SourceAlpha" operator="dilate" radius="9" result="fat"/><feFlood flood-color="{dk}"/><feComposite in2="fat" operator="in" result="ring"/><feOffset in="ring" dy="7" result="low"/><feMerge><feMergeNode in="low"/><feMergeNode in="ring"/><feMergeNode in="SourceGraphic"/></feMerge>')[look["shade"]]
    bloom = "" if not any(s["how"] == "bloom" for s in shots) else f'<div id="bloom" style="position:absolute;left:0;right:0;top:0;height:220%;transform:translateY({H}px);background:linear-gradient(transparent,{acc} 18%,{look["alt"]} 50%,{acc} 82%,transparent)"></div>'
    px = "" if not any(s["how"] == "pixels" for s in shots) else f'<svg class="v" viewBox="0 0 {W} {H}">' + "".join(f'<rect id="px{q}" x="{q % 6 * 180}" y="{q // 6 * 192}" width="181" height="193" fill="{acc if q % 3 else look["light"]}" opacity="0"/>' for q in range(60)) + "</svg>"
    three = ""; look_ = dict(accent=look["accent"], light=look["light"], dark=look["dark"], mono=bool(look.get("bw")) or look["style"] == "mono" or sat(look["accent"]) < .14)
    for q in P.inner: q["o"] = {**look_, "dur": round(q["b"] - q["a"], 3), "views": q["views"], **q["say"]}
    P.spans = spans or P.inner
    plain_ = {q["name"] for q in P.spans} <= {"plain"}
    if P.things or not plain_:   # three.js (MIT) draws the objects inside the film; nothing is stored but this one small file
        lib = three_js()
        shutil.copy(lib, os.path.join(proj, "assets/three.min.js")); shutil.copy(os.path.join(HERE, "things.js"), os.path.join(proj, "assets/things.js")); three = '<script src="assets/three.min.js"></script><script src="assets/things.js"></script>'; mine = own_things(plan["_dir"])
        for n in {q[1] for q in P.things} & set(mine): shutil.copy(mine[n], os.path.join(proj, f"assets/{n}.js")); three += f'<script src="assets/{n}.js"></script>'
        if not plain_:
            shutil.copy(os.path.join(CINEMA, "scenes.js"), os.path.join(proj, "assets/scenes.js")); three += '<script src="assets/scenes.js"></script>'; mine = own_scenes(plan["_dir"])
            for n in {q["name"] for q in P.spans} & set(mine): shutil.copy(mine[n], os.path.join(proj, f"assets/scene_{n}.js")); three += f'<script src="assets/scene_{n}.js"></script>'
    if P.spans and plain_: shutil.copy(os.path.join(HERE, "ground.js"), os.path.join(proj, "assets/ground.js")); three += '<script src="assets/ground.js"></script>'
    base_ = "".join(f'<canvas id="sc{n}" width="{W}" height="{H}"></canvas>' for n in range(len(spans))); base_ = f'<div id="base">{base_}</div>' if spans else f'<video id="base" class="clip" src="assets/clip.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}" data-track-index="1"></video>'
    page = f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width={W},height={H}"><script src="assets/gsap.min.js"></script>{three}<style>
{'@font-face{font-family:"Urdu";src:url("assets/urdu.ttf")}' if urdu else ''}
*{{box-sizing:border-box;margin:0}}body{{background:{dk}}}#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{dk}}}
#stage,#cam,.lay,#man,#ending,.v{{position:absolute;inset:0;width:100%;height:100%}}.v{{display:block;overflow:visible}}.lay{{visibility:hidden;will-change:transform}}
#base,.man{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}#base canvas{{position:absolute;inset:0;width:100%;height:100%}}#base,.man{{filter:{"none" if spans else look["video"]}}}#bub{{position:absolute;left:-60%;top:-10%;width:220%;aspect-ratio:1;border-radius:50%;background:{acc};transform:scale(0)}}.bar{{position:absolute;left:0;right:0;height:7%;background:{dk}}}
.fl{{position:absolute;inset:0;perspective:900px;perspective-origin:50% 30%}}.fl svg{{transform-origin:50% 100%;transform:rotateX(58deg)}}
.whole{{position:absolute;inset:0;overflow:hidden}}.whole>*{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.whole .shade{{background:linear-gradient(0deg,#000b,#0000 42%)}}.whole .up{{background:linear-gradient(180deg,#000b,#0000 42%)}}.whole .mid{{background:#0006}}
.card{{position:absolute;left:6%;width:88%;border-radius:{look["rx"]}px;overflow:hidden;box-shadow:{f"0 0 0 5px {acc}," if look["style"] in ("studio", "candy", "sport") else ""}0 40px 90px #000a}}.card>*{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
#flash{{position:absolute;inset:0;background:{look["light"]};opacity:0}}#sheet{{position:absolute;inset:-10% -30%;background:{acc};}}#lidT,#lidB{{position:absolute;left:0;right:0;height:50.2%;background:{dk};transform:scaleY(0)}}#lidT{{top:0;transform-origin:50% 0}}#lidB{{bottom:0;transform-origin:50% 100%}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="hero" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(acc, '#ffffff', .1)}"/><stop offset=".55" stop-color="{acc}"/><stop offset="1" stop-color="{mix(acc, '#000000', .28)}"/></linearGradient>

<radialGradient id="paper" cx=".5" cy=".4" r=".9"><stop offset="0" stop-color="{mix(look['light'], '#ffffff', .6)}"/><stop offset="1" stop-color="{mix(look['light'], dk, .16)}"/></radialGradient>
<radialGradient id="lamp"><stop offset="0" stop-color="{acc if bright(acc) > .2 else look["light"]}" stop-opacity=".55"/><stop offset="1" stop-color="{acc if bright(acc) > .2 else look["light"]}" stop-opacity="0"/></radialGradient><pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="4" fill="{dk}" fill-opacity=".5"/></pattern><filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="26"/></filter><filter id="fog" x="-40%" y="-20%" width="180%" height="140%"><feGaussianBlur stdDeviation="38"/></filter><filter id="lift" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#000" flood-opacity=".24"/></filter>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".6" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity=".04"/></linearGradient><radialGradient id="lit" cx=".5" cy=".6" r=".75"><stop offset="0" stop-color="{acc if bright(acc) > .5 else mix(acc, '#ffffff', .5)}"/><stop offset=".45" stop-color="{mix(acc, '#ffffff', .55 if bright(acc) > .5 else .72)}"/><stop offset="1" stop-color="#ffffff"/></radialGradient><filter color-interpolation-filters="sRGB" id="mb" x="-15%" y="0" width="130%" height="100%"><feGaussianBlur id="mbx" stdDeviation="0 0"/></filter><filter id="soft" x="-25%" y="-50%" width="150%" height="200%">{shade}</filter></defs></svg>
<div id="stage"><div id="cam">{base_}{layer(P.back)}<div id="man">{men}</div>{layer(P.front)}</div></div>
{"<div class=bar style=top:0></div><div class=bar style=bottom:0></div>" if look.get("bars") else ""}{ending}<div id="bub"></div>{px}{bloom}<div id="sheet"></div><div id="lidT"></div><div id="lidB"></div><div id="flash"></div></div>
<script>const tl=gsap.timeline({{paused:true}});gsap.set('#sheet',{{x:{-W * 1.8:.0f},skewX:-12}});
{(solid := solid_js(P)) and ""}{chr(10).join(P.js)}
{solid}
window.__timelines=window.__timelines||{{}};window.__timelines.main=tl;</script></body></html>'''
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(page)
    for s in shots:   # words that land in silence get a soft detail, so the film never goes empty between the big moments
        if s.get("sound") == "none": continue
        for w in s["words"]:
            if all(abs(w["t"] - c[0]) > .42 for c in P.cues): P.cue(w["t"], "pop" if w["big"] else "tick", "", "-4dB")
    kept, lastt = [], {}
    for t, role, want, opt in sorted(P.cues):   # one sound per moment and kind: two hits together turn to mush
        if role in look["drop"]: continue
        if look["gain"] and role not in ("hit", "logo"): db = re.search(r"([+-]?[\d.]+)dB", opt); opt = ("keep " if "keep" in opt else "") + f"{(float(db[1]) if db else 0) + look['gain']:+g}dB"
        fam = "big" if role in ("hit", "logo", "sub") else role
        if t - lastt.get(fam, -9) < (.45 if fam == "big" else .11) or t >= total: continue
        lastt[fam] = t; kept.append(f"{t:.2f}  {role}  {want}" + (f"  | {opt}" if opt else ""))
    cue = os.path.join(proj, "cues.txt"); open(cue, "w", encoding="utf-8").write("# written by edit.py; edit cues_mine.txt instead (copy this file), it is used when it exists\n" + "\n".join(kept) + "\n")
    print(f"{len(shots)} shots in {total:.2f} s, look: {look['style']} {look['palette']} ({look['accent']})"); [print(f"  {s['t0']:6.2f}-{s['t1']:5.2f}  {s['shot']:10} in: {s['how']:6} {' '.join(w['show'] for w in s['words'])}{'' if s['found'] else '   (no face seen)'}") for s in shots]
    P.look["plan"] = plan_path; return shots, total, dur, look
def frames(*a):
    npx = shutil.which("npx") or sys.exit("Node is missing: install it from nodejs.org."); e = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "HYPERFRAMES_FFMPEG_PATH": ffmpeg()}
    import tempfile; top = os.path.join(tempfile.gettempdir(), "design-studio-frames"); os.makedirs(top, exist_ok=True)   # the renderer unpacks the clip into pictures, several GB for one minute, and never deletes them: they get a place of their own, gone after each run
    for q in os.scandir(top):
        if time.time() - q.stat().st_mtime > 86400: shutil.rmtree(q.path, ignore_errors=True)   # left by a run that was stopped
    if a[0] == "render" and shutil.disk_usage(top).free < 12e9: sys.exit("Less than 12 GB free on the disk: a render needs that for a short time. Tell the user, and ask before deleting anything.")
    e["HYPERFRAMES_EXTRACT_CACHE_DIR"] = d = tempfile.mkdtemp(dir=top)
    try: p = subprocess.run([npx, "hyperframes", *a], capture_output=True, env=e)
    finally: shutil.rmtree(d, ignore_errors=True)
    if p.returncode: sys.exit("HyperFrames stopped:\n" + (p.stdout + p.stderr).decode("utf-8", errors="replace")[-1500:])

still = lambda s: round(min(s["t1"] - (.36 if s["t1"] - s["t0"] > .9 else .17), max(s["t0"] + .3, s["words"][-1]["t"] + s["words"][-1]["d"] + (.45 if s["shot"] in ("ring", "news", "strike", "ask") else .22))), 2)
def picture(p): import cv2; return cv2.imdecode(np.fromfile(p, np.uint8), 1)   # cv2 alone cannot open folders with other letters
def keep(p, im): import cv2; cv2.imencode(os.path.splitext(p)[1], im)[1].tofile(p)
def shoot(proj, at):
    """Pictures of the film at these seconds, small."""
    import cv2; start = time.time() - 1; frames("snapshot", proj, "--at", ",".join(map(str, at)))
    got = sorted((os.path.join(r, f) for r, _, fs in os.walk(proj) for f in fs if re.search(r"-at-[\d.]+s\.png$", f) and os.path.getmtime(os.path.join(r, f)) > start), key=lambda p: float((re.findall(r"(\d+(?:\.\d+)?)s", os.path.basename(p)) or [0])[-1]))
    return [cv2.resize(picture(p), (324, 576), interpolation=cv2.INTER_AREA) for p in got[:len(at)]]   # the snapshot tool adds the last frame by itself
def try_thing(js):
    """Draws one own object at several moments in three colourings and refuses it when it is broken, empty, cut off, frozen or ignores the film's colours."""
    import cv2, tempfile; js = os.path.abspath(js); n = os.path.basename(js)[:-3]; bad = []
    if not re.fullmatch(r"[a-z][a-z0-9_]*", n) or n in THINGS: sys.exit(f"'{n}' cannot be used as a name: small letters only, and not one of {' '.join(THINGS)}.")
    src = open(js, encoding="utf-8").read(); wild = [w for w in ("Math.random", "Date", "performance", "setTimeout", "requestAnimationFrame", "fetch", "http", "import", "eval") if re.search(r"\b" + re.escape(w) + r"\b", src)]
    if wild: sys.exit(f"Not allowed in an object (every frame must be the same each time, and nothing is loaded): {', '.join(wild)}")
    d = tempfile.mkdtemp(prefix="thing"); lib = three_js(); shutil.copy(lib, d + "/three.min.js"); shutil.copy(os.path.join(HERE, "things.js"), d); shutil.copy(js, d + "/own.js"); T3 = (.12, .5, 1.2, 2.4, 3.05); C3 = (("#d8432f", "#f3efe6", "#16161a", False), ("#2f7a63", "#f3efe6", "#16161a", False), ("#8c8c8c", "#f2f2f2", "#141414", True))
    open(d + "/index.html", "w", encoding="utf-8").write(f"""<!doctype html><html><head><meta charset="utf-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js"></script><script src="three.min.js"></script><script src="things.js"></script><script>window.ER='';window.onerror=(m,a,l)=>{{window.ER=m+' (line '+l+')'}}</script><script src="own.js"></script><style>*{{margin:0}}body{{background:#000}}canvas{{position:absolute;width:400px;height:400px}}#e{{position:absolute;color:#f00;font:22px Arial;width:1500px}}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="2000" data-height="1200" data-fps="30"><div id="e"></div></div><script>window.__timelines={{main:gsap.timeline({{paused:true}}).to('#e',{{x:0,duration:1}})}};
try{{{json.dumps(C3)}.forEach(([accent,light,dark,mono],r)=>{json.dumps(T3)}.forEach((t,c)=>{{const k=document.createElement('canvas');k.width=k.height=400;k.style.left=c*400+'px';k.style.top=r*400+'px';document.getElementById('root').append(k);thing(k,'{n}',{{accent,light,dark,mono,fixed:true}})(t)}}))}}catch(e){{window.ER=window.ER||String(e.stack||e)}}if(window.ER)document.getElementById('e').textContent='ERROR '+window.ER;</script></body></html>""")
    if subprocess.run(["node", "--check", js], capture_output=True, shell=False).returncode: sys.exit("It is not valid JavaScript:\n" + subprocess.run(["node", "--check", js], capture_output=True).stderr.decode(errors="replace")[:600])
    frames("snapshot", d, "--at", "0.5"); got = [os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs if re.search(r"-at-[\d.]+s\.png$", f)]; im = picture(got[0]); out = js[:-3] + ".jpg"; cv2.imencode(".jpg", im)[1].tofile(out); cell = lambda r, c: im[r * 400:r * 400 + 400, c * 400:c * 400 + 400].astype(int)
    red = (im[:, :, 2] > 200) & (im[:, :, :2].max(2) < 40)
    if red[:120].sum() > 150 and max(cell(1, 2).max(), cell(2, 2).max()) < 60: bad.append("it stops with an error, written in the picture")
    else:
        for c in (1, 2, 3, 4):
            q = cell(0, c).max(2) > 26; fill = q.mean()
            if fill < .06: bad.append(f"at {T3[c]} s it is nearly invisible ({fill * 100:.0f}% of the picture)")
            if q[:3].any() or q[-3:].any() or q[:, :3].any() or q[:, -3:].any(): bad.append(f"at {T3[c]} s it is cut off: keep it within 2.6 units, centred")
        if max(abs(cell(0, x) - cell(0, y)).mean() for x, y in ((2, 3), (3, 4), (2, 4))) < 1.2: bad.append("after its first second it stands still: let it do what the real thing does, again and again (again(), hump() in tick(t)), large enough for a phone")
        if abs(cell(0, 2) - cell(1, 2)).mean() < .8: bad.append("it ignores the film's colours: use m.accent, m.body, m.dark, m.metal, m.deep, not your own")
        g = cell(2, 2); 
        if np.percentile((g.max(2) - g.min(2))[g.max(2) > 60] if (g.max(2) > 60).any() else [0], 90) > 40: bad.append("it stays colourful in a black and white film: use only the materials in m")
    shutil.rmtree(d, ignore_errors=True); ok = js[:-3] + ".ok"
    if bad: os.path.isfile(ok) and os.remove(ok); print(f"NOT USABLE YET: {n}\n- " + "\n- ".join(dict.fromkeys(bad)) + f"\nPicture: {out}"); return 1
    open(ok, "w").write(hashlib.md5(open(js, "rb").read()).hexdigest()); print(f"USABLE: \"object\": \"{n}\". Look at {out} once: would someone name it at a glance? If not, change it and test again."); return 0
def try_scene(js):
    """Draws one own scene at five moments, in colour and in black and white, twice each, and refuses it when it is broken, dark, frozen, noisy at the top or different the second time."""
    import cv2, tempfile; js = os.path.abspath(js); n = os.path.basename(js)[:-3]; bad = []; W2, H2 = 360, 640; T5 = (.2, 1.5, 3.5, 6.0, 9.0)
    if not os.path.isfile(js): sys.exit(f"File not found: {js}")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", n) or n in own_ready(): sys.exit(f"'{n}' cannot be used as a name: small letters only, and not one of {' '.join(own_ready())}.")
    src = open(js, encoding="utf-8").read(); wild = [w for w in ("Math.random", "Date", "performance", "setTimeout", "requestAnimationFrame", "fetch", "http", "import", "eval") if re.search(r"\b" + re.escape(w) + r"\b", src)]
    if wild: sys.exit(f"Not allowed in a scene (every frame must be the same each time, and nothing is loaded): {', '.join(wild)}")
    if f"SCENES.{n}" not in src: sys.exit(f"The file must define  SCENES.{n} = (k, o) => ...  (cinema-mode, references/scenes.md)")
    r = subprocess.run(["node", "--check", js], capture_output=True)
    if r.returncode: sys.exit("It is not valid JavaScript:\n" + r.stderr.decode(errors="replace")[:600])
    d = tempfile.mkdtemp(prefix="scene"); [shutil.copy(a, os.path.join(d, b)) for a, b in ((three_js(), "three.min.js"), (os.path.join(HERE, "things.js"), "things.js"), (os.path.join(CINEMA, "scenes.js"), "scenes.js"), (js, "own.js"))]; C2 = (("#d8432f", "#f3efe6", "#16161a", False), ("#c0392b", "#f2f2f2", "#141414", True))
    open(d + "/index.html", "w", encoding="utf-8").write(f"""<!doctype html><html><head><meta charset="utf-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js"></script><script src="three.min.js"></script><script src="things.js"></script><script src="scenes.js"></script><script>window.ER='';window.onerror=(m,a,l)=>{{window.ER=m+' (line '+l+')'}}</script><script src="own.js"></script><style>*{{margin:0}}body{{background:#000}}canvas{{position:absolute;width:{W2}px;height:{H2}px}}#e{{position:absolute;color:#f00;font:22px Arial;width:1700px;z-index:9}}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W2 * 5}" data-height="{H2 * 3}" data-fps="30"><div id="e"></div></div><script>window.__timelines={{main:gsap.timeline({{paused:true}}).to('#e',{{x:0,duration:1}})}};
try{{{json.dumps(C2)}.forEach(([accent,light,dark,mono],r)=>{{const k=document.createElement('canvas');k.width={W2 * 2};k.height={H2 * 2};const draw=scene(k,'{n}',{{accent,light,dark,mono,dur:10,views:[]}});const put=(t,c,row)=>{{draw(t);const q=document.createElement('canvas');q.width={W2};q.height={H2};q.style.left=c*{W2}+'px';q.style.top=row*{H2}+'px';q.getContext('2d').drawImage(k,0,0,{W2},{H2});document.getElementById('root').append(q)}};{json.dumps(T5)}.forEach((t,c)=>put(t,c,r));if(r){json.dumps(T5)}.slice().reverse().forEach((t,c)=>put(t,4-c,2))}})}}catch(e){{window.ER=window.ER||String(e.stack||e)}}if(window.ER)document.getElementById('e').textContent='ERROR '+window.ER;</script></body></html>""")
    try: frames("snapshot", d, "--at", "0.5"); got = [os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs if re.search(r"-at-[\d.]+s\.png$", f)]; im = picture(got[0])
    finally: shutil.rmtree(d, ignore_errors=True)
    out = js[:-3] + ".jpg"; keep(out, im[:H2 * 2]); cell = lambda r, c: im[r * H2:(r + 1) * H2, c * W2:(c + 1) * W2].astype(int); red = (im[:, :, 2] > 200) & (im[:, :, :2].max(2) < 40)
    if red[:200].sum() > 150 and cell(1, 2).max() < 60: bad.append("it stops with an error, written in the picture")
    else:
        for r, c in ((r, c) for r in (0, 1) for c in range(1, 5)):
            g = cell(r, c).max(2); 
            if (g > 60).mean() < .12: bad.append(f"at {T5[c]} s it is too dark for a phone: only {(g > 60).mean() * 100:.0f}% of the picture can be seen")
            if (g > 250).mean() > .25: bad.append(f"at {T5[c]} s large parts are burnt out to white")
        if max(abs(cell(0, c) - cell(0, c + 1)).mean() for c in range(1, 4)) < 1.2: bad.append("after its first second it stands still: somebody or something must work in it, and the camera should drift")
        if max(abs(cell(1, c) - cell(2, c)).max() for c in range(5)) > 24: bad.append("the same second looks different when it is drawn again: everything must depend on t alone")
        g = cell(1, 2); g = (g.max(2) - g.min(2))[g.max(2) > 60]
        if np.mean(g > 45) > .12 if len(g) else False: bad.append("it stays colourful in a black and white film: take colours through k.colour and the materials of the kit")
        top = cell(1, 2)[:int(H2 * .3)].mean(2); fine = abs(np.diff(top, axis=1)).mean()
        if fine > 9: bad.append("the upper third is too busy for words: keep it dark or plain, or put the words elsewhere on purpose")
    ok = js[:-3] + ".ok"
    if bad: os.path.isfile(ok) and os.remove(ok); print(f"NOT USABLE YET: {n}\n- " + "\n- ".join(dict.fromkeys(bad)) + f"\nPicture: {out}"); return 1
    open(ok, "w").write(hashlib.md5(open(js, "rb").read()).hexdigest()); print(f"USABLE: \"scene\": \"{n}\". Look at {out} once: is the place clear at a glance, does the person look right, is anything floating or cut? If not, change it and test again."); return 0
def judge(film, shots, total, dur, said, hard=(), calm=False):
    """The last look, done by the computer on every film: is anything wrong that a viewer would feel?"""
    import cv2, flow, cuts; f = flow.stats(film); felt = cuts.seen(film, hard)
    bad = [f"{q[0]:.2f} s: the footage was cut here and the jump is still seen. Lay a full-screen scene over it, or begin a shot exactly there" for q in felt]
    at = lambda t: next((s for s in shots if s["t0"] - .1 <= t < s["t1"]), None); name = lambda t: (lambda s: f"'{' '.join(w['show'] for w in s['words'])}' ({s['shot']})" if s else "the end card")(at(t + .25))
    for i, n, k, *_ in f["J"]:
        own = at(i / 30); own = own and own["shot"] == "object" and own["t0"] + .45 < i / 30 < own["t1"] - .4   # the object's own flash, not a cut
        if k == "BARE" and not own and not any(abs(i / 30 - q[0]) < .15 for q in felt): bad.append(f"{i / 30:.2f} s: the cut into {name(i / 30)} is felt. Give that shot \"in\": \"slide\" or \"dive\"")
    for t, l in f["dead"]:
        if t < dur and l > (3 if calm else 0): bad.append(f"{t:.2f} s: nothing moves for {l:.1f} s in {name(t)}")
    if f["still"] > (45 if calm else 15): bad.append(f"the picture stands still {f['still']:.0f}% of the time (under 12% is good)")
    bad += [f"sound at {x.split()[0]} s is hidden under the voice" for x in said.splitlines() if "HIDDEN" in x][2:]   # one or two are normal
    if abs(f["T"] - total) > .3: bad.append(f"the film is {f['T']:.1f} s, expected {total:.1f} s")
    cap = cv2.VideoCapture(film); ims = []; step = max(.5, total / 120); wide = 12
    for q in range(int(total / step)):   # the whole film in one picture, twice a second, for the harsh review
        cap.set(cv2.CAP_PROP_POS_MSEC, (q + .5) * step * 1000); ok, im = cap.read()
        if ok: im = cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA); cv2.rectangle(im, (0, 0), (50, 18), (0, 0, 0), -1); cv2.putText(im, f"{(q + .5) * step:.1f}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA); ims.append(im)
    ims += [np.zeros((320, 180, 3), np.uint8)] * (-len(ims) % wide); out = os.path.splitext(film)[0] + ".check.jpg"; cv2.imencode(".jpg", np.vstack([np.hstack(ims[i:i + wide]) for i in range(0, len(ims), wide)]))[1].tofile(out)
    print(("NOT READY, look at:\n- " + "\n- ".join(bad) if bad else "PASSED: no felt cuts, nothing stands still, sounds are heard.") + f"\nThe whole film, twice a second: {out}. Now the harsh review (keep-it-right.md): name the five weakest places with their times."); return 0
def colours(clip):
    import cv2; cap = cv2.VideoCapture(clip); n = cap.get(7); px = []
    for q in (.1, .35, .6, .85):
        cap.set(1, int(n * q)); ok, im = cap.read()
        if ok: px.append(cv2.resize(im, (60, 100), interpolation=cv2.INTER_AREA).reshape(-1, 3))
    if not px: return []
    _, lab, c = cv2.kmeans(np.float32(np.vstack(px)), 6, None, (3, 20, 1.0), 2, cv2.KMEANS_PP_CENTERS); return ["#%02x%02x%02x" % tuple(int(v) for v in c[i][::-1]) for i in np.argsort(-np.bincount(lab.ravel()))]

if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = A.add_subparsers(dest="do", required=True)
    q = S.add_parser("words"); q.add_argument("clip")
    q = S.add_parser("blank", help="no footage: script.txt (one screen a line) or a voice recording becomes the base of a film made of 3D scenes"); q.add_argument("clip", help="the file to make, for example base.mp4"); q.add_argument("--script"); q.add_argument("--voice"); q.add_argument("--music")
    q = S.add_parser("scene", help="Cinema Mode only: test a scene of your own (NAME.js) before a film may use it"); q.add_argument("js", nargs="?")
    q = S.add_parser("draft", help="write a first plan.json from the speech"); q.add_argument("clip"); q.add_argument("plan"); q.add_argument("--look")
    q = S.add_parser("cut", help="cut the person out now, once; start it in the background while the plan is written"); q.add_argument("clip")
    q = S.add_parser("thing", help="test an object of your own (NAME.js) before a film may use it; without a name: list all objects"); q.add_argument("js", nargs="?")
    q = S.add_parser("check", help="read and repair a plan in a second, without building anything"); q.add_argument("clip"); q.add_argument("plan"); q.add_argument("--music")
    q = S.add_parser("looks"); q.add_argument("clip", nargs="?")
    q = S.add_parser("try"); q.add_argument("clip"); q.add_argument("plan"); q.add_argument("proj"); q.add_argument("--looks", required=True); q.add_argument("--cutout")
    for n in ("stills", "film"):
        q = S.add_parser(n); q.add_argument("clip"); q.add_argument("plan"); q.add_argument("proj"); q.add_argument("--cutout", help="a finished cutout of the whole clip")
        if n == "film": q.add_argument("out"); q.add_argument("--music"); q.add_argument("--silent", action="store_true", help="no effects")
    a = A.parse_args()
    if a.do == "words":
        wj = os.path.splitext(a.clip)[0] + ".words.json"
        if not os.path.isfile(wj) and subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.py"), a.clip], stdout=subprocess.DEVNULL).returncode: sys.exit("The words could not be read from the clip.")
        w = json.load(open(wj, encoding="utf-8")); line = []; sys.stdout.reconfigure(encoding="utf-8")
        for i, x in enumerate(w):
            line.append(x["text"].strip())
            if re.search(r"[.!?]$", line[-1]) or i == len(w) - 1 or w[i + 1]["start"] - x["end"] > .5 or len(line) > 13: print(f"{x['end']:7.2f}  {' '.join(line)}"); line = []
        sys.exit()
    if a.do == "film" and os.path.normcase(os.path.abspath(a.out)) == os.path.normcase(os.path.abspath(a.clip)): sys.exit("Give the finished film another name; the original is never replaced.")
    if a.do == "thing":
        if a.js: sys.exit(try_thing(a.js))
        print("Ready objects and the words that call them:"); [print(f"  {k:<10} {v[1]}") for k, v in THINGS.items()]; print("Your own, tested: " + (" ".join(own_things(".")) or "none")); sys.exit()
    if a.do == "cut": print(cut_all(a.clip)); sys.exit()
    if a.do == "blank": a.script or a.voice or sys.exit("Give --script script.txt or --voice recording.m4a"); blank(a.script, a.clip, a.voice, a.music); sys.exit()
    if a.do == "scene": sys.exit(try_scene(a.js) if a.js else print("Ready: plain (a lit wall for words). Last resort only, look.md comes first: writer letter" + "\nYour own, tested: " + (" ".join(own_scenes(".")) or "none")))
    if a.do in ("draft", "check"):
        wf = os.path.splitext(a.clip)[0] + ".words.json"; os.path.isfile(wf) or sys.exit(f"The spoken words are missing. Run first:  python edit.py words \"{a.clip}\""); words = json.load(open(wf, encoding="utf-8")); dur = info(a.clip)[0]; js = joins_of(a.clip)
        if a.do == "draft":
            if os.path.isfile(a.plan): sys.exit(f"{a.plan} exists already; it is not replaced.")
            cut_ahead(a.clip); d = draft(words, js, dur); st, _, n = (a.look or "").partition(":"); d["look"] = {**({"style": st} if st else {}), **({"palette": int(n)} if n else {})}
            open(a.plan, "w", encoding="utf-8").write('{"look": ' + json.dumps(d["look"]) + ',\n "shots": [\n  ' + ",\n  ".join(json.dumps(q, ensure_ascii=False) for q in d["shots"]) + "],\n \"end\": null}\n"); print(f"A first plan: {a.plan}. Improve it by meaning (which word is big, which place fits it), then: edit.py film. The person is being cut out meanwhile.")
        plan = json.load(open(a.plan, encoding="utf-8-sig")); plan["_joins"] = js; plan["_bare"] = bare(a.clip); plan["_dir"] = os.path.dirname(os.path.abspath(a.plan)); got = timeline(plan, words, dur); short_media(got); song = getattr(a, "music", None) or plan.get("music"); hard = [q["t"] for q in cuts_of(a.clip) if q["hard"]]
        if hard: print("  The footage jumps at " + ", ".join(f"{t:.2f}" for t in hard) + " s. Best covers: a full-screen scene over the jump, or a shot that begins on it")
        if song: score(plan, song, got, dur, hard)
        for q in got: print(f"  {q['t0']:6.2f}-{q['t1']:5.2f}  {q['shot']:<10} {' '.join('*' + w['show'] + '*' if w['big'] else w['show'] for w in q['words'])}")
        sys.exit()
    if a.do == "looks":
        for k, v in LOOKS.items(): print(f"{k:10} {v['use']}\n{'':10} colours: " + "  ".join(f"{n} {q['accent']}" for n, q in enumerate(v["palettes"], 1)))
        print("Used last, newest first: " + (", ".join(f"{u['style']} {u['palette']}" for u in used()[::-1][:6]) or "nothing yet"))
        if a.clip: print("Main colours of the clip: " + " ".join(colours(a.clip)))
        sys.exit()
    if a.do == "try":
        import brief; brief.gate(os.path.dirname(os.path.abspath(a.plan)), a.proj, os.path.dirname(os.path.abspath(a.proj)))
        import cv2; rows = []; plan = json.load(open(a.plan, encoding="utf-8-sig")); here = os.path.dirname(os.path.abspath(a.plan)); names = a.looks.split(","); cut = a.cutout; done = None; made = []
        for k in names:
            st, _, n = k.partition(":"); proj = os.path.join(a.proj, st + n); os.path.exists(proj) or made.append(proj); os.makedirs(proj, exist_ok=True); logo = {q: v for q, v in (plan.get("look") or {}).items() if q == "logo"}; pp = os.path.join(here, f".try-{st}{n}.json")
            json.dump({**plan, "look": {**logo, "style": st, **({"palette": int(n)} if n else {})}}, open(pp, "w", encoding="utf-8"), ensure_ascii=False)
            if done and not cut and os.path.isdir(os.path.join(done, "assets/cut")): shutil.copytree(os.path.join(done, "assets/cut"), os.path.join(proj, "assets/cut"), dirs_exist_ok=True)   # the person is cut out once
            try: shots, total, dur, look = build(a.clip, pp, proj, cut)
            finally: os.remove(pp)
            done = proj; c = [s for s in shots if not s.get("auto")]; pickd = [c[int(q * (len(c) - 1) / (min(5, len(c)) - 1 or 1))] for q in range(min(5, len(c)))]
            ims = shoot(proj, [still(s) for s in pickd] + ([round(total - .6, 2)] if total > dur else [])); tag = np.full((44, 324 * len(ims), 3), 255, np.uint8); cv2.putText(tag, f"{st} {look['palette']}", (12, 31), cv2.FONT_HERSHEY_SIMPLEX, .9, (20, 20, 20), 2, cv2.LINE_AA); rows += [tag, np.hstack(ims)]
        out = os.path.join(a.proj, "looks.jpg"); keep(out, np.vstack(rows)); [shutil.rmtree(q, ignore_errors=True) for q in made]; print(f"One row for each look: {out}"); sys.exit()
    import brief; brief.gate(os.path.dirname(os.path.abspath(a.plan)), a.proj, os.path.dirname(os.path.abspath(a.proj)))
    shots, total, dur, look = build(a.clip, a.plan, a.proj, a.cutout, getattr(a, "music", None))
    if a.do == "stills":
        import cv2; ims = shoot(a.proj, [still(s) for s in shots] + ([round(total - .6, 2)] if total > dur else []))
        n = 6; ims += [np.zeros((576, 324, 3), np.uint8)] * (-len(ims) % n); out = os.path.join(a.proj, "stills.jpg"); keep(out, np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)])); print(f"Stills, in order: {out}\nNow the harsh review (keep-it-right.md), before any render: the five weakest shots, repaired together.")
    else:
        import sound; sound.cues(os.path.join(a.proj, "cues.txt"))   # a mistake in the sound list is found now, not after the render
        import proof; wrong = proof.proof(a.proj, shots, total, still, FULL)   # played in the browser first: seconds instead of a whole render
        if wrong is None: print("  LOOK: the test before the render could not run (no Chrome or Edge answered)")
        for t, k, i, say in wrong or []: print(f"  LOOK: {t:.2f} s, into shot {i + 1} ({shots[i]['shot']}): {say}")
        sil = os.path.join(a.proj, "silent.mp4"); frames("render", a.proj, "-o", sil, "--fps", str(FPS)); mine = os.path.join(a.proj, "cues_mine.txt"); cue = mine if os.path.isfile(mine) else os.path.join(a.proj, "cues.txt")
        voice = os.path.join(a.proj, "voice.wav"); subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", a.clip, "-vn", "-ac", "2", "-ar", "48000", "-af", "aresample=async=1:first_pts=0", voice], check=True)
        if json.load(open(a.plan, encoding="utf-8-sig")).get("voice") is not False:   # louder and softer by meaning, lost words brought back; never another voice
            import voice as speaker; wf = os.path.splitext(a.clip)[0] + ".words.json"; y, L_, told = speaker.treat(sound.read(voice), json.load(open(wf, encoding="utf-8")), speaker.tones_of(shots)); speaker.report(L_, told); speaker.write(voice, y)
        if a.silent: open(cue := os.path.join(a.proj, "none.txt"), "w").write("0.01 tick | -60dB\n")
        os.makedirs(os.path.dirname(MEMORY), exist_ok=True); json.dump((used() + [dict(style=look["style"], palette=look["palette"], accent=look["accent"])])[-30:], open(MEMORY, "w", encoding="utf-8"))   # so the next video can look different
        m = subprocess.run([sys.executable, os.path.join(HERE, "sound.py"), "mix", sil, cue, a.out, "--mute", "--voice", voice, "--world", look["style"], *(["--music", os.path.join(a.proj, "music.json")] if os.path.isfile(os.path.join(a.proj, "music.json")) else [])], stdout=subprocess.PIPE)
        said = m.stdout.decode("utf-8", errors="replace"); print(said, flush=True)
        if m.returncode: sys.exit(m.returncode)
        sys.exit(judge(a.out, shots, total, dur, said, [q["t"] for q in cuts_of(a.clip) if q["hard"]] or [q["t0"] for q in shots if q.get("hard")], calm=bare(a.clip)))
