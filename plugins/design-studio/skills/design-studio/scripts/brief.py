"""The questions before the work: what this person wants, asked once, before anything is made. `used.py start` calls it.

  python brief.py questions JOB       only shows them
  python brief.py start JOB FOLDER    writes FOLDER/brief.txt
  python brief.py check FOLDER        must pass before the first still, page or sketch is built

In brief.txt every [ ] becomes   [x] question | answer | where from
  said = in their words, files or link    me = from ~/.design-studio/me.md    go = they agreed to your guess    free = they told you to decide
and "Their words:" quotes what they answered (or "just do it"). Never write it yourself to get past the check."""
import os, re, sys
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass
FEEL = "What should it feel like (calm, bold, playful, warm, premium ...), or which one do you love or hate?"
SOUND = "Sound: whose voice, is there music of yours, and few or many sound effects?"
KIND = "What should be on the screen besides that: only words and pictures, 3D Objects, Flying Screens, a Talking Object, or Cinema Mode? (names: references/kinds-of-3d.md)"
MUST = "What must be in it, word for word (names, prices, dates, logo), and what must not?"
PICS = "Pictures (people, places, food, small ones on cards and screens too): your own, from Pinterest, or copyright-free ones? None needed: say so."
PICTURED = ("site", "poster", "social", "slides", "talk", "clips", "shop", "voice", "words", "product", "copy")   # asked beside the five
# at most five each; every one changes the design. Nothing here asks for fonts, effects or techniques: that is our work, and stills show it better.
ASK = {
"site": ["Whose is it, and who will visit it?", "What is the one thing a visitor should do (buy, book, call, read, sign up, use it every day)?", FEEL, "What do you have already: logo, colours, photos, texts, an old site?", "Which pages or functions does it need, and should it stay quiet or be a show (movement, 3D)?"],
"poster": ["What is it for, with the exact title, date, place and price?", "Where will it be seen, in which size, printed or posted?", "What is the one thing people should do or remember?", FEEL, "What carries it: your photo, a drawing, a 3D thing, or type alone?"],
"logo": ["The exact name, and what the business does?", "What is special about it: the story, the place, the first customer?", "Three words for how it should feel, and one it must never be?", "A mark from the letters, a picture sign, or both? Where is it used most?", "Is there an old logo, or something people already know that must stay?"],
"social": ["Which app, and a post, story, carousel or thumbnail?", "What is the one thing it says, and who should stop for it?", FEEL, MUST, "One post, or a series with one system?"],
"slides": ["What is it for, who reads or hears it, and what should they think at the end?", "How long (minutes, pages), which program opens it, and by when?", "Are there rules: a brief, marking points, a template, brand colours?", "What do you have already: texts, numbers with their source, pictures?", FEEL],
"plan": ["Plot size, storeys, and which way is north?", "Every room with its size, and which rooms must lie side by side?", "Wall, door and window sizes, or shall I use the usual ones?", "What do you need at the end: a picture, DXF, DWG, a 3D view?", "Which rules must it follow (your teacher's, the town's), and should sizes and names show?"],
"talk": ["What is the film for, where will it be posted, and what should people do after it?", FEEL, "How much may be added: Clean (words and small zooms), Rich (big words, panels, 3D Objects), or more: a Talking Object or Cinema Mode? (names: references/kinds-of-3d.md)", "How long at most, which language for the words on screen, and is there a sentence that must stay or go?", "Sound: is there music of yours, and few or many sound effects?"],
"clips": ["Which app, how many clips, and how long each?", "Who should watch them, and what are they to do or learn?", "Is there a part that must be in, or must not be shown?", "Only cut and framed, or fully edited with words, pictures and sound?", FEEL],
"shop": ["What is it for (sell, invite, show), and where will it be posted?", "What is the one thing people should do, with the exact offer, price and address?", FEEL, KIND, SOUND],
"voice": ["What is the film for, where will it be posted, how long, and what should people do after it?", "Is there a script or voice already, or shall I write it, and what is true in it (facts, numbers, names)?", FEEL, KIND, SOUND],
"words": ["Which text or song, and may you use it?", "Where will it be posted, how long, and which language?", FEEL, KIND, "Which word or line must hit hardest?"],
"product": ["Which product, who watches, where does it play, and how long?", "What should the viewer do at the end, and what is the last picture (site, store, logo)?", "What is there already: real screens, logo, brand font, colours?", FEEL, "Flying Screens (the normal way), 3D Objects, or a Talking Object? And the sound: voice, music of yours, few or many effects? (names: references/kinds-of-3d.md)"],
"copy": ["Is it for you to learn from, or will it be posted? Then only the way it is made is taken, not its words, people or marks.", "What must be the same, and what becomes yours (words, person, colours, product)?", "Whose voice and music?"],
"script": ["What is it about, for whom, and where does it run?", "What really happened, and which facts are true?", "How long, and what should people do or feel at the end?", "How do you speak: a text or film of yours I may listen to?"],
}
FROM = ("said", "me", "go", "free")
EMPTY = re.compile(r"^(\?+|-+|n/?a|none given|unknown|tbd|todo|later|not asked|not said|open)?\W*$", re.I)
def questions(job, had=""):
    print(f"\nASK FIRST ({job}). One message, before any still, sketch or page:")
    for i, q in enumerate([q for q in ASK[job] if q not in had], 1): print(f"  {i}. {q}")
    if job in PICTURED and PICS not in had: print(f"  + {PICS}")
    print("""  How: read their files, links and me.md first and leave out what those answer. Put each question in their words and for their subject, with your guess behind it,
  so that "go" is enough. Never more than five and the one about pictures, never twice.
  Two kinds of work at once: still five in all, the ones that change most; put your guesses for the rest under them in two lines, so their "go" covers those too.
  They said "3D" without a kind: show assets/kinds-of-3d.jpg and ask which. Then stop and wait.
  "Just do it", or one small change to finished work: ask nothing, write "free" and decide.""")
def start(job, folder):
    os.makedirs(folder, exist_ok=True); p = os.path.join(folder, "brief.txt")
    had = open(p, encoding="utf-8-sig").read() if os.path.isfile(p) else "Asked before the work.   [x] question | answer | said, me, go or free\nTheir words: \n"
    new = [q for q in ASK[job] + [PICS] * (job in PICTURED) if q not in had]
    if new: open(p, "w", encoding="utf-8").write(had.rstrip("\n") + f"\n# {job}\n" + "".join(f"[ ] {q} | | \n" for q in new))
    questions(job, had)
def faults(folder):
    """What is still open; None when there is no brief here."""
    p = os.path.join(folder, "brief.txt")
    if not os.path.isfile(p): return None
    text = open(p, encoding="utf-8-sig").read(); bad = []; words = re.search(r"^Their words:[ \t]*(.*)$", text, re.M)
    if not words or len(re.sub(r"\W", "", words[1])) < 2: bad.append('"Their words:" is empty: what did they answer?')
    jobs = [l[2:].strip() for l in text.splitlines() if l.startswith("# ") and l[2:].strip() in ASK]; bad += [] if jobs else ["no kind of job is named"]
    for q in dict.fromkeys([q for j in jobs for q in ASK[j]] + [PICS] * (PICS in text)):
        l = next((l for l in text.splitlines() if q in l), None)
        if l is None: bad.append(f"its line is gone: {q}"); continue
        parts = [x.strip() for x in l.split(q, 1)[1].strip().strip("|").rsplit("|", 1)]; a, src = parts if len(parts) == 2 else (parts[0], "")
        if not l.lower().startswith("[x]") or EMPTY.match(a): bad.append(f"not answered: {q}")
        elif src.lower() not in FROM: bad.append(f"where is this from (said, me, go, free)? {q}")
    return bad
def gate(*folders):
    """Called by the tools that build: stops when questions are still open."""
    for f in dict.fromkeys(os.path.abspath(f or ".") for f in folders):
        bad = faults(f)
        if bad: sys.exit(f"NOT YET: ask first, then build. {os.path.join(f, 'brief.txt')}\n  " + "\n  ".join(bad))
        if bad == []: return
    print("  LOOK: no brief.txt here. Did anybody ask what they want?  used.py start JOB FOLDER")
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "questions" and a[1] in ASK: questions(a[1])
    elif len(a) == 3 and a[0] == "start" and a[1] in ASK: start(a[1], a[2])
    elif len(a) == 2 and a[0] == "check":
        bad = faults(a[1])
        if bad is None: sys.exit("No brief.txt: nobody asked. First:  python used.py start JOB " + a[1])
        if bad: sys.exit("ASK FIRST:\n  " + "\n  ".join(bad))
        print("Answered. Next: small options (SKILL.md, section 4), one choice, then build it.")
    else: sys.exit(__doc__)
