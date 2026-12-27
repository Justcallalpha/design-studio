"""Theme and movement of a site or app: found in the subject, written down, checked. Goes with references/choose.md.

  python choose.py find WORDS ...     the effects that match (what it is for, what moves), not the whole library
  python choose.py start FOLDER       writes FOLDER/direction.txt: ten answers
  python choose.py check FOLDER       fails on empty answers, unknown effects, and too much at once"""
import os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIB = os.path.join(HERE, "references", "animations.md")
ASK = [("Mode", "persuade, order, use or read"), ("Action", "the one thing a visitor should do"), ("Material", "what really exists: photos, film, work, data, a face, a place"),
       ("Feeling", "one word, and what it must not become"), ("Thread", "one thing of their trade that runs through the page, and what it does there"), ("Colour", "taken from what"),
       ("Type", "whose voice, which faces"), ("Signature", "NAME of the effect | why this one. Mode use or read may say: none | why"),
       ("Supporting", "NAME; NAME; NAME (three to five; use and read: up to five)"), ("Phone", "what the signature becomes at 390 px"), ("Swap", "why a rival could not use this page")]
# only one of each on a page: (what it is, which entries)
ONE = [("GL effect", lambda e: re.search(r"\bGL\b", e["how"])), ("effect held to the scroll", lambda e: e["part"].startswith("6") and re.search(r"sticky|Kit\.stack|ScrollTrigger|camera|moves a film|see-through|object stays|translateZ", e["how"])),
       ("big text effect", lambda e: e["part"].startswith("5") and e["name"] not in ("Underline draw", "Rolling number", "Masked headline")),
       ("gallery with its own physics", lambda e: re.search(r"carousel|slider|gallery|\bring\b|wheel|helix|sphere|canvas$|strip", e["name"], re.I) and e["part"][0] in "67"),
       ("opening before the page", lambda e: re.search(r"first visit|opening", e["for"] + e["name"], re.I) and e["part"][0] in "568"), ("moving background", lambda e: e["part"].startswith("9") and not re.search(r"control|grain|blur edge", e["name"], re.I))]
def library():
    out, part = [], ""
    for l in open(LIB, encoding="utf-8"):
        if l.startswith("## "): part = l[3:].strip()
        m = re.match(r"- ([^(:]+?) \((.*?)\): (.+)", l)
        if m and part[:1].isdigit(): out.append(dict(name=m[1], how=m[3].strip(), part=part, line=l.strip(), **{"for": m[2]}))
    return out
ALSO = dict(wedding="event invitation luxury", bride="event invitation", food="dish order cart", restaurant="food dish order cart", cafe="food dish order drink", drink="food dish", coffee="food drink dish", jewellery="luxury perfume product", jewelry="luxury perfume product", skincare="beauty perfume product",
    clothes="fashion", hotel="travel room", property="place room plan photo", architect="architecture plan photo", clinic="venue class question form", doctor="venue question form", lawyer="question article form", school="class venue team", industrial="machine technical product", factory="machine technical product", car="speed vehicle", music="sound event", dj="music event",
    portfolio="work project", agency="brand project team", software="dashboard screen feature", saas="dashboard screen feature pricing", bank="dashboard number chart", game="playful tech", charity="team statement stat", bakery="food dish handmade", craft="handmade drawn", gym="sport class", travel="place map")
key = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def find(words):
    own = [w for w in key(" ".join(words)).split() if len(w) > 1]; cut = lambda w: re.sub(r"(?<=\w{3})(ies|s|ing)$", "", w)
    W = {cut(w): 1 for q in own for w in ALSO.get(q, ALSO.get(cut(q), "")).split()} | {cut(w): 2 for w in own}; R = []
    for e in library():
        n = sum(g * (3 * bool(re.search(r"\b" + w, key(e["for"]))) + 2 * bool(re.search(r"\b" + w, key(e["name"]))) + bool(re.search(r"\b" + w, key(e["how"])))) for w, g in W.items())
        if n: R.append((n, e))
    R.sort(key=lambda r: -r[0])
    if not R: sys.exit("Nothing. Try the subject (food, travel), the thing (list, photo, price) or the act (choose, compare, open).")
    for n, e in R[:14]: print(f"[{e['part'].split('.')[0]}] {e['line'][2:]}")
    if len(R) > 14: print(f"... and {len(R) - 14} weaker ones. More exact words give a better list.")
def start(folder):
    os.makedirs(folder, exist_ok=True); p = os.path.join(folder, "direction.txt")
    if os.path.exists(p): sys.exit(p + " exists already: change it there.")
    open(p, "w", encoding="utf-8").write("# Theme and movement. Explained in references/choose.md. Write after the colon.\n" + "".join(f"\n# {h}\n{k}: \n" for k, h in ASK)); print(p)
def check(folder):
    p = os.path.join(folder, "direction.txt")
    if not os.path.isfile(p): sys.exit("No direction.txt. First: python choose.py start " + folder)
    A, now, bad = {}, None, []
    for l in open(p, encoding="utf-8-sig"):
        m = re.match(r"(\w+):(.*)", l)
        if m and m[1] in dict(ASK): now = m[1]; A[now] = m[2].strip()
        elif now and l.strip() and l[0] != "#": A[now] += " " + l.strip()
    lib = {key(e["name"]): e for e in library()}; mode = (re.findall(r"\w+", A.get("Mode", "").lower()) or [""])[0]
    for k, h in ASK:
        if len(A.get(k, "")) < (3 if k in ("Mode", "Supporting") else 12): bad.append(f"{k}: too little. Wanted: {h}")
    if mode not in ("persuade", "order", "use", "read"): bad.append("Mode: begin with persuade, order, use or read")
    def get(t, where):
        e = lib.get(key(t))
        if e: return [e]
        near = [x["name"] for x in lib.values() if set(key(t).split()) & set(key(x["name"]).split()) - {"to", "the", "a", "and", "of", "in"}][:4]
        bad.append(f"{where}: \"{t}\" is not in the library" + (f". Meant: {', '.join(near)}?" if near else "") + " Own idea: write own: NAME"); return []
    sig, _, why = A.get("Signature", "").partition("|"); sig = sig.strip(); own = lambda t: t.lower().startswith("own:"); used = []
    if sig.lower() == "none":
        if mode in ("persuade", "order"): bad.append("Signature: a page that persuades or sells needs one")
    elif sig and not own(sig): used += get(sig, "Signature")
    if len(why.strip()) < 15: bad.append("Signature: say after the | why this one, for this subject")
    sup = [x.strip() for x in A.get("Supporting", "").split(";") if x.strip()]; sup = [] if [x.lower() for x in sup] == ["none"] else sup
    for t in sup: used += [] if own(t) else get(t, "Supporting")
    if len(sup) > 5: bad.append(f"Supporting: {len(sup)} effects, five at most. Take out the weakest")
    if len(sup) < 3 and mode in ("persuade", "order"): bad.append("Supporting: three to five")
    if len({key(x) for x in sup + [sig]}) < len(sup) + 1: bad.append("The same effect stands there twice")
    for what, test in ONE:
        hit = [e["name"] for e in used if test(e)]
        if len(hit) > 1: bad.append(f"More than one {what}: {', '.join(hit)}. Keep one")
    if mode in ("use", "read"):
        for e in used:
            if e["part"][0] in "9" or re.search(r"\bGL\b|camera|moves a film", e["how"]): bad.append(f"{e['name']}: too much show for a page people {mode}")
    me = os.path.join(os.path.expanduser("~"), ".design-studio", "me.md")
    if sig and sig.lower() != "none" and os.path.isfile(me):
        late = " ".join(re.findall(r"(?im)^.*used lately.*(?:\n(?![#*-]).+)*", open(me, encoding="utf-8", errors="ignore").read()))
        if key(sig) in key(late): print(f"Look out: \"{sig}\" is in Used lately. Only again if they asked for it.")
    if bad: sys.exit("NOT READY:\n  " + "\n  ".join(bad))
    print(f"Ready: {sig}, with {', '.join(sup) or 'nothing else'}. What no check can see: is the thread really theirs?")
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) > 1 and a[0] == "find": find(a[1:])
    elif len(a) == 2 and a[0] in ("start", "check"): __import__("brief").gate(a[1]); dict(start=start, check=check)[a[0]](a[1])
    else: sys.exit(__doc__)
