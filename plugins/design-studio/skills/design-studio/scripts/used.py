"""The tools for each kind of job: chosen before the work, checked after it. The only list of tools and skills.

  python used.py start JOB FOLDER     writes FOLDER/tools.txt: every tool that could fit this job, and when it fits; and FOLDER/brief.txt: the questions to ask first
  python used.py add FOLDER JOB       a second kind of job in the same work
  python used.py check FOLDER         before handing over

JOB: site poster logo social slides plan talk clips shop voice words product copy script
  talk = a person talks to the camera    shop = footage of a product, place or work, nobody explains it to the camera
  voice = a voice, script or topic without footage, explained by things, panels and words    words = the words themselves are the picture (song, poem)
  product = an app, website or logo as a film    copy = exactly this reel once more, for themselves    plan = floor plan    poster = also packaging, label, illustration, invitation    slides = also document, CV
In tools.txt turn every [ ] into
  [x] tool | when it fits | what it does in this work and where ("scene 3: the roll of words")
  [-] tool | when it fits | why it does not fit this job ("no list in the script")"""
import glob, json, os, re, sys
import brief
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
# tool | when it fits | its trace in the work: a pattern in a file or file name. "page:" looks only into pages, not at copied tools. Empty: cannot be proved
FILM = """references/keep-it-right.md | always: before the render and after it |
scripts/sound.py | there are sound effects | cues.*\\.(txt|json)|_effects\\.wav|_sfx_ducked
skill:real-sfx | there are sound effects: places real recordings on the frame, tunes them to the music and scores the mix; Earshot and the other sound folders are its library | resolved_cues\\.json
skill:media-use | a sound, a colour grade or a cutout that our own tools do not have |
scripts/speak.py | they asked for a computer voice; never on our own idea, never a copy of a real voice | \\.credits\\.txt
scripts/ears.py | a voice was cut, joined, shortened or made, or sounds were laid by hand: before the film is shown |
scripts/vocals.py | the voice of a finished film stays, its music and effects go | rest\\.wav
scripts/flow.py | always, on the finished film |
scripts/shake.py | always, on the finished film: nothing may tremble; its --path before the render when a figure or camera moves |
references/glow.md | always for how scenes flow into each other and letters hold the eye; the glow itself only when the chosen style has it |
references/character.md | there is no clip of a person, or a thing or figure acts in the film |
scripts/xray.py | they sent or named a film they admire: measures it completely, spec before building, then compares ours with it | film_1\\.jpg
scripts/study.py | many admired films at once: a quick look, to choose from |
skill:reverse-engineer-reel | after study.py, when the exact time of each caption is needed |
skill:reanimate | one movement from a site, film or gif must be rebuilt exactly |
skill:hyperframes-registry | a named effect, transition, chart, map or device that our own files do not have: search its 450 ready blocks before drawing it by hand |"""
TEXT = """content-skills/storytelling | a new script or text is ours to write |
content-skills/viral-hooks | the first line or title is ours to write or choose |
content-skills/dumbify | something is taught or explained |
content-skills/anti-ai-writing | we wrote text that people will read: last pass |"""
HAND = """skill:gsap-timeline | a page made by hand moves with GSAP | \\.timeline\\(
scripts/moves.js | something stays on screen while the rest changes: a dot that leads, a line that becomes a field, a card that turns, a flight through a letter. When and when not: `references/moves.md` | page:moves|M\\.(seed|lead|shelf|wire|turn|through|open)
assets/flight.html | a film without footage that must hold attention: one unbroken flight through real pictures, led by one light. `references/moves.md` | gl3d.*glow|DOT=
scripts/joins.js | scenes change into each other, page made by hand | page:joins|J\\.(swap|travel|dive|morph|land|follow|stage|drift)
scripts/glow.js | a film drawn on a canvas by hand: glowing letters, line of light, soft joins | page:glow|GLOW
scripts/parts.py | a film or picture drawn by code: words that stand in space, a leading point, pale living ground, one thing becoming the next, letter walls, short joins. `list`, `show`, then `code NAME` before drawing it by hand | page:parts|PARTS\\.|PARTS3D
scripts/glass.js | a glass button, pill, tile or word in a film, poster or hero picture: a real block that bends what is behind it | page:glass|GLASS\\(
scripts/lettering.py | something is matched or copied, or words look stuck on the picture: nearest font, edge softness, glow, grain |
scripts/kinetic.js | a sentence, a list or the last word carries a scene, page made by hand | page:kinetic
skill:cinetic-studio | many scenes: where the eye goes from one to the next |"""
JOBS = {
"site": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/choose.md | always: theme, thread, signature (small repair: its movement table only) |
scripts/choose.py | a new page or app, or a full redesign | direction\\.txt
references/unslop.md | an existing page is improved |
skill:unslop | an existing page is improved: the main tool, and then no other direction skill beside it |
skill:frontend-design | a new screen: its direction |
assets/motion-kit.js | anything moves or is touched | motion-kit|Kit\\.
skill:animate | a movement is built that the kit does not have |
skill:gsap-scrolltrigger | a story told by scrolling | ScrollTrigger
skill:gsap-timeline | GSAP: several movements follow each other | \\.timeline\\(
skill:gsap-plugins | GSAP: split text, drag, one element becoming another, a line that draws itself | SplitText|Draggable|Flip|DrawSVG|MorphSVG|Observer|MotionPath
skill:gsap-react | GSAP in a React or Next project | useGSAP
skill:gsap-frameworks | GSAP in Vue, Nuxt or Svelte |
skill:gsap-performance | GSAP on a long or heavy page, or it stutters |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
skill:emil-design-eng | touch, springs, small details; and as the last look at everything that moves |
skill:apple-design | sheets, drags, glass, a calm premium feel |
references/react-motion.md | a React project |
references/studio-work.md | a portfolio |
content-skills/anti-ai-writing | we write headlines or page text |
skill:reanimate | "move like this one" |
skill:impeccable | final check of a new page: only its `audit`, without its setup and without saving reports in the project |
skill:web-perf | a public site, before it goes online |""",
"poster": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/poster.md | always |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
content-skills/viral-hooks | the title is ours to write |
content-skills/anti-ai-writing | there is a sentence of ours on it |
skill:adobe-illustrator-scripting | print colours (CMYK) or an Illustrator file is wanted |""",
"logo": """references/logo.md | always |
skill:adobe-illustrator-scripting | an Illustrator file is wanted |""",
"social": """references/studio-work.md | always |
references/poster.md | an offer or an event |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
content-skills/storytelling | a carousel with a story |
content-skills/viral-hooks | slide 1, the cover line |
content-skills/dumbify | a carousel that teaches |
content-skills/anti-ai-writing | we write slides or caption |""",
"slides": """references/studio-work.md | always |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
content-skills/storytelling | a talk that must convince |
content-skills/dumbify | a hard subject |
content-skills/anti-ai-writing | we write the text |""",
"plan": """references/autocad.md | always |
skill:blender | the plan is also shown in 3D |""",
"talk": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/video.md | always |
references/craft.md | always |
scripts/edit.py | always | plan\\.json
references/video-looks.md | the look is not fixed by the user, or they sent a film they like |
references/story.md | several raw clips, or a weak order |
scripts/story.py | several raw clips, or a weak order | story\\.json
scripts/clips.py | one raw clip: takes out silences and "um" |
references/edit-style.md | a quick, loud film; for a calm one only its "Calm variant" |
references/objects.md | a thing is named that can be shown |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
scripts/panels.py | a site, chat, map, list or number is named | "panel|panel"
scripts/music.py | the user gave music |
content-skills/viral-hooks | the opening sentence can be chosen |
skill:youtube-editing | a screen recording plus a camera file, wide |
skill:short-editing | they want the split screen with paper boards |
skill:broll | they have a library of clips of their own |
""" + FILM,
"clips": """references/clips.md | always |
scripts/clips.py | always |
references/video.md | the chosen clips are edited |
scripts/edit.py | the chosen clips are edited | plan\\.json
content-skills/viral-hooks | which clips open strongly |
""" + FILM,
"shop": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/video-by-hand.md | always |
references/designs.md | the look is not fixed by the user: always, before any still or storyboard |
scripts/designs.py | options are shown: draws the designs of the book with their own lines |
references/video.md | always: "No felt cuts", "Sound", "Rejected" |
references/craft.md | always |
references/video-looks.md | the look is not fixed by the user, or they sent a film they like |
scripts/cutout.py | type or a world behind the person or product | cut.*\\.webm
references/objects.md | a thing is named that can be shown |
scripts/clips.py | phone clips: evens out the colour (HDR) and takes out silences |
scripts/music.py | the user gave music |
skill:media-use | the footage is dark, flat or dull |
""" + HAND + "\n" + TEXT + "\n" + FILM,
"voice": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/video.md | always: "No footage at all" |
references/designs.md | the look is not fixed by the user: always, before any still or storyboard |
scripts/designs.py | options are shown: draws the designs of the book with their own lines |
scripts/edit.py | always: `blank`, unless the film is drawn by its own page (`glow.js`, motion engine) | plan\\.json
references/story.md | always, unless the script is given and stays word for word |
motion-design/references/engine-3d.md | always, unless they chose only words and pictures: pages, cards and the camera in space (Flying Screens) | page:gl3d|GL3D
references/objects.md | always |
references/craft.md | always |
references/video-looks.md | the look is not fixed by the user, or they sent a film they like |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
scripts/panels.py | a site, chat, map, list or number is named | "panel|panel"
scripts/music.py | the user gave music |
""" + TEXT + "\n" + FILM,
"words": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/video-by-hand.md | always: "Words and music" |
references/designs.md | the look is not fixed by the user: always, before any still or storyboard |
scripts/designs.py | options are shown: draws the designs of the book with their own lines |
scripts/parts.py | a film or picture drawn by code: words that stand in space, a leading point, pale living ground, one thing becoming the next, letter walls, short joins. `list`, `show`, then `code NAME` before drawing it by hand | page:parts|PARTS\\.|PARTS3D
scripts/glass.js | a glass button, pill, tile or word in a film, poster or hero picture: a real block that bends what is behind it | page:glass|GLASS\\(
scripts/lettering.py | something is matched or copied, or words look stuck on the picture: nearest font, edge softness, glow, grain |
scripts/kinetic.js | always | page:kinetic
scripts/music.py | there is a song |
scripts/words.py | words are spoken or sung: when does each one come | words\\.json
references/objects.md | a word is shown as a thing |
motion-design/scripts/gl3d.js | cards or panels in space | page:gl3d|GL3D
scripts/moves.js | something stays on screen while the rest changes: a dot that leads, a line that becomes a field, a card that turns, a flight through a letter. When and when not: `references/moves.md` | page:moves|M\\.(seed|lead|shelf|wire|turn|through|open)
assets/flight.html | a film without footage that must hold attention: one unbroken flight through real pictures, led by one light. `references/moves.md` | gl3d.*glow|DOT=
scripts/joins.js | scenes change into each other | page:joins|J\\.(swap|travel|dive|morph|land|follow|stage|drift)
skill:cinetic-studio | many scenes: where the eye goes from one to the next |
""" + TEXT + "\n" + FILM,
"product": """references/kinds-of-3d.md | "3D" in any form is wished, offered or possible: the five names, one question |
references/product-motion.md | always |
references/designs.md | the look is not fixed by the user: always, before any still or storyboard |
scripts/designs.py | options are shown: draws the designs of the book with their own lines |
motion-design/references/style-rules.md | always, before the storyboard |
motion-design/references/engine-3d.md | always, before you build |
motion-design/scripts/render.mjs | always, unless HyperFrames builds it | render\\.mjs
motion-design/scripts/gl3d.js | flat panels, cards or screens in space | page:gl3d|GL3D
references/video-looks.md | always: "Seen too often", before the storyboard |
references/video-by-hand.md | the film has a voice or a song: "Words and music" |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
""" + HAND + "\n" + TEXT + "\n" + FILM,
"copy": """references/video-looks.md | always: "They sent an edit they like", with "Exactly like this one" |
references/craft.md | always |
references/video.md | always: "Sound" |
references/objects.md | always: "Extra pictures and clips" |
references/video-by-hand.md | the film is built as a page by hand |
scripts/pictures.py | an animal, person, food, place or event must be seen and the user has no picture of it | credits\\.txt
scripts/cutout.py | a person or thing must stand free of its background |
scripts/words.py | words are spoken: when does each one come | words\\.json
scripts/music.py | the user gave music |
""" + HAND + "\n" + FILM,
"script": """references/story.md | always |
""" + TEXT + """
content-skills/voice-dna | they write for themselves and have about ten posts |""",
}
# shown, but needs no answer: only when exactly this is asked
RARE = {"site": "hallmark: only when the user names it. animation-vocabulary: they describe an effect and nobody knows its name. find-animation-opportunities, improve-animations: a site feels dead and they do not say where. ask-sonner: small messages in a React project. gsap-core, gsap-utils: a doubt about a GSAP option or its small number helpers. Only the user can start these, so name them in one line when they fit: /review-animations (a strict second opinion on movement), /prototype (variants of one part), /pick-ui-library (components for React). animate-expo: a React Native app. write-swift: a Swift app.",
"talk": "studio-script: only when they plan a whole series before filming; one script is references/story.md. studio-setup and steal belong to short-editing.",
"product": "remotion-to-hyperframes: they bring a Remotion project.", "slides": "slideshow (HyperFrames): slides that move, shown live from the browser."}
LAZY = re.compile(r"^(no time|not needed|not necessary|no need|skip(ped)?|n/?a|none|no|later|i know.*|too long|not used|unused|fine|ok|yes|used|done|read|everywhere|all|(somewhere|everywhere|throughout|used|all over|visible)?\s*(in|through|over)?\s*(the )?(whole )?(film|page|work|site|design|project|video|text|poster))\W*$", re.I)

def rows(job): return [[x.strip() for x in r.split(" | " if r.count(" | ") > 1 else "|", 2)] for r in JOBS[job].strip().splitlines()]
SKILLS = None
def skills():   # the names of all skills on this computer: each SKILL.md says its own name, so the folder layout does not matter
    global SKILLS
    if SKILLS is None:
        SKILLS, d = set(), os.getcwd(); roots = [os.environ.get("CLAUDE_CONFIG_DIR", ""), os.path.join(HOME, ".claude"), os.path.join(HOME, ".agents")]; roots = [os.path.join(r, s) for r in roots if r for s in ("skills", "plugins")]
        for start in (d, HERE):
            while os.path.dirname(start) != start: roots.append(os.path.join(start, ".claude", "skills")); start = os.path.dirname(start)
        for r in dict.fromkeys(roots):
            for p, ds, fs in os.walk(r, followlinks=True):
                ds[:] = [x for x in ds if x not in ("node_modules", ".git", "references", "assets", "scripts")] if p.count(os.sep) - r.count(os.sep) < 9 else []
                if "SKILL.md" in fs:
                    m = re.search(r"^name:\s*[\"']?([\w-]+)", open(os.path.join(p, "SKILL.md"), encoding="utf-8", errors="ignore").read(3000), re.M); SKILLS |= {os.path.basename(p)} | ({m[1]} if m else set())
    return SKILLS
def there(t): return t[6:] in skills() if t.startswith("skill:") else os.path.exists(os.path.join(HERE, t))
def add(job, path):
    had = open(path, encoding="utf-8").read() if os.path.isfile(path) else f"Tools for this job. Paths start at {HERE}/   A skill is opened with the Skill tool.\n[x] what it does in this work and where   [-] why it does not fit this job\n"
    new = [f"[ ] {t} | {when} | " for t, when, _ in rows(job) if f"] {t} |" not in had]
    open(path, "w", encoding="utf-8").write(had.rstrip("\n") + f"\n# {job}\n" + "\n".join(new) + "\n"); print(open(path, encoding="utf-8").read())
    lost = [t[6:] for t, _, _ in rows(job) if not there(t)]
    if lost: print("Not found on disk: " + ", ".join(lost) + ". Look in your own list of skills; not there either: [-] not installed.")
    if job in RARE: print("Only when exactly this is asked: " + RARE[job])
    if any(f.endswith((".mp4", ".html", ".psd", ".svg")) for _, _, fs in os.walk(os.path.dirname(path) or ".") for f in fs): print("There is work in this folder already. If you made it before this list, go back: open each tool that fits and use it now. Explaining afterwards why it was left out is not using it.")
    print("Now: open what says \"always\", answer every line while planning, open each [x] before building with it. Then `check`.")
    brief.start(job, os.path.dirname(path) or ".")
def traces(folder):
    names, page = [], []; tools = {os.path.basename(t) for j in JOBS for t, _, _ in rows(j)}
    for d, ds, fs in os.walk(folder):
        ds[:] = [x for x in ds if x not in ("node_modules", "_versions", ".git", "references", "content-skills")]
        for f in fs:
            p = os.path.join(d, f)
            if f in ("tools.txt", "brief.txt"): continue
            names.append(f)
            if f not in tools and f.endswith((".html", ".js", ".mjs", ".jsx", ".tsx", ".css", ".json", ".py", ".sh")) and os.path.getsize(p) < 4_000_000: page.append(re.sub(r"<!--.*?-->|/\*.*?\*/|(?<!:)//[^\n]*", "", open(p, encoding="utf-8", errors="ignore").read(), flags=re.S) if f.endswith((".html", ".js", ".jsx", ".tsx")) else open(p, encoding="utf-8", errors="ignore").read())
    return "\n".join(names), "\n".join(page)
def opened(path, tools):
    """Which of these tools were really opened, read from Claude Code's own record of the work on this computer. None: no record, so nothing can be said."""
    s = os.stat(path); since = min(getattr(s, "st_birthtime", s.st_mtime), s.st_ctime if os.name == "nt" else s.st_mtime) - (3600 if os.name == "nt" or hasattr(s, "st_birthtime") else 3 * 86400)
    logs = [f for f in glob.glob(os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude"), "projects", "**", "*.jsonl"), recursive=True) if os.path.getmtime(f) >= since]
    left, any_call = {t: t[6:] if t.startswith("skill:") else os.path.basename(t) for t in tools}, False
    for f in logs:
        for line in open(f, encoding="utf-8", errors="ignore"):
            if '"tool_use"' not in line: continue
            try: calls = [json.dumps(b.get("input"), ensure_ascii=False) for b in json.loads(line)["message"]["content"] if b.get("type") == "tool_use"]
            except (ValueError, KeyError, TypeError, AttributeError): continue
            for c in calls:
                any_call = True
                if "tools.txt" in c or "used.py" in c:   # writing down the answers names every tool; only a real reading or running in the same call counts
                    c = "\n".join(re.findall(r"(?:\b(?:cat|head|tail|sed|awk|grep|less|type|python3?|node|Get-Content)\b)[^\\\n;|&]*", c))
                for t in [t for t, n in left.items() if n in c]: del left[t]
            if not left: return set(tools)
    return set(tools) - set(left) if any_call else None
def check(folder):
    path = os.path.join(folder, "tools.txt")
    if not os.path.isfile(path): sys.exit("No tools.txt: nobody looked which tools fit. First: python used.py start JOB " + folder)
    text = open(path, encoding="utf-8-sig").read(); bad, used, work, said = [], [], None, {}
    jobs = [l[2:].strip() for l in text.splitlines() if l.startswith("# ") and l[2:].strip() in JOBS]; proof = {t: p for j in jobs for t, _, p in rows(j) if p}
    for l in text.splitlines():
        m = re.match(r"\[(.)\]\s*([^|]+?)\s*\|(.*)\|([^|]*)$", l)
        if not m: continue
        mark, t, when, why = m[1].lower(), m[2], m[3].strip(), m[4].strip()
        if mark not in "x-": bad.append(f"{t}: not answered. It fits when: {when}"); continue
        gone = mark == "-" and re.search(r"not installed", why, re.I)
        if gone: bad += [f"{t}: it IS on this computer"] if there(t) else []; continue
        if len(why) < 12 or LAZY.match(why): bad.append(f"{t}: say " + ("what it does in this work, and where" if mark == "x" else "why it does not fit THIS job")); continue
        bare = why.lower(); [bare := bare.replace(w.lower(), "") for w in (t, t[6:] if t.startswith("skill:") else os.path.basename(t), os.path.splitext(os.path.basename(t))[0])]   # one sentence with the name of the tool pasted in is still one sentence
        said.setdefault(re.sub(r"[\\W\\d_]+", " ", bare).strip(), []).append(t)
        if mark == "-" and when.startswith("always") and "unless" not in when: bad.append(f"{t}: belongs to every job of this kind")
        elif mark == "x":
            used.append(t)
            if t in proof:
                work = work or traces(folder); p = proof[t]; hay = work[1] if p.startswith("page:") else "\n".join(work)
                if not re.search(p.removeprefix("page:"), hay): bad.append(f"{t}: marked as used, but there is no trace of it in the work")
    seen = opened(path, used) if used else None
    if seen is not None: bad += [f"{t}: marked as used, but it was never opened in this work. Open it now and act on it, or write [-] and say honestly that it was not opened" for t in used if t not in seen]
    bad += [f"the same words for {len(v)} tools ({', '.join(v[:3])} ...): look at each one" for v in said.values() if len(v) > 2]
    b = brief.faults(folder); bad += ["brief.txt is missing: what this person wants was never asked"] if b is None else ["brief.txt: " + x for x in b]
    bad += [f"{t}: its line is gone" for j in jobs for t, _, _ in rows(j) if f"] {t} |" not in text]
    if not jobs: bad.append("no kind of job named: start again")
    print("Used: " + (", ".join(used) or "nothing"))
    if bad: sys.exit("NOT FINISHED:\n  " + "\n  ".join(bad))
    print("Every tool that could fit has an answer. Traces were found for " + (", ".join(t for t in used if t in proof) or "none") + ("; for the rest it is your word." if seen is None else "; all marked ones were opened."))
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "start" and a[1] in JOBS: os.makedirs(a[2], exist_ok=True); add(a[1], os.path.join(a[2], "tools.txt"))
    elif len(a) == 3 and a[0] == "add" and a[2] in JOBS: add(a[2], os.path.join(a[1], "tools.txt"))
    elif len(a) == 2 and a[0] == "check": check(a[1])
    else: sys.exit(__doc__)
