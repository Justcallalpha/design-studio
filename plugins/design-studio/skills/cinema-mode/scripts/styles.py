"""Find a look among 630 film styles made purely by code. Every style has a picture, a recipe and its source (MIT).

  python styles.py find "sad rainy night, paper"  [--simple] [--mood Tender] [--family Paper] [-n 6]
  python styles.py show 503                        the recipe: form, surface, light, movement, what to check
  python styles.py sheet 503 541 32 --out looks.jpg   their pictures side by side, to let someone choose
  python styles.py code 503 folder                 the library's own source of that style, to change into your scene
  python styles.py make folder out.mp4 [--size 1920x1080] [--frames 0-143] [--still 76]   builds that source and films it
  python styles.py make folder beats.jpg --beats 60,160,250   one picture for each beat, a sheet with a row in phone size, and where the eye goes first
  python styles.py make folder - --check --frames 0-575       the scene measures itself (things inside each other, floating): references/scenes.md
  python styles.py person folder                   a painted person of our own, close, who feels something: references/people.md
  python styles.py night folder [--lines "a|b|c"] [--time 12:03]   our own night desk, parts to take from: references/scenes.md, "Things that are ready"
  python styles.py families                        the kinds and moods there are

Pictures come from github.com/petergpt/cpp-3d-styles and are kept for the next time.
"""
import os as _o, sys as _s; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "..", "design-studio", "scripts"))   # plain.py: errors in plain words
import plain
import argparse, collections, concurrent.futures, io, itertools, json, math, os, re, shutil, subprocess, sys, time, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "styles", "styles.json")
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "design-studio-looks")
SMALL = set("a an and the of in on with for to at by from is it that this very style look film video scene like some make about".split())
SAME = {"sad": "tender quiet melancholy", "scary": "eerie tense dark", "horror": "eerie tense dark", "funny": "playful mischievous comic", "happy": "playful bright", "luxury": "elegant gold product jewellery", "comic": "comic halftone ink", "anime": "anime cel", "clay": "clay plasticine claymation", "drawn": "ink line drawing pencil", "paper": "paper cut origami pop-up", "handmade": "felt paper wood craft", "old": "vintage archive engraving", "calm": "quiet tender", "lonely": "quiet dreamlike night", "product": "product studio packaging", "logo": "logo identity mark", "app": "interface icon button", "modern": "minimal gradient interface", "flat": "flat vector graphic", "realistic": "photoreal realism photography", "night": "night dark", "love": "tender", "child": "toy playful storybook", "kids": "toy playful storybook"}


def words(s): return [re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in SMALL]


def find(S, text, a):
    ask = [(w, 3) for w in words(text)] + [(w, 1.2) for k in re.findall(r"[a-z]+", text.lower()) for w in words(SAME.get(k, ""))]; bag = []
    for s in S: bag.append([(4, set(words(s["name"]))), (3, set(words(" ".join(s["tags"])))), (2, set(words(f"{s['family']} {s['mood']} {s['light']}"))), (1, set(words(" ".join(str(s[k]) for k in ("idea", "surface", "optics", "shows")))))])
    rare = {w: math.log(len(S) / (1 + sum(any(w in b for _, b in q) for q in bag))) for w, _ in ask}; got = []
    for s, q in zip(S, bag):
        if a.simple and not s["simple"] or a.mood and (s["mood"] or "").lower() != a.mood.lower() or a.family and s["family"].lower() != a.family.lower(): continue
        p = sum(g * rare[w] * max([v for v, b in q if w in b] or [0]) for w, g in ask); hit = len({w for w, g in ask if g == 3 and any(w in b for _, b in q)})
        if p > 0: got.append((p * (1 + .5 * hit), s))
    got.sort(key=lambda x: -x[0]); out, kinds = [], collections.Counter()
    for _, s in got:   # different kinds first: six cousins are no choice
        if kinds[s["family"]] < 2 or a.family: out.append(s); kinds[s["family"]] += 1
        if len(out) == a.n: break
    return out


def picture(D, s):
    from PIL import Image
    p = os.path.join(CACHE, f"{s['n']}.webp")
    if not os.path.isfile(p):
        os.makedirs(CACHE, exist_ok=True); data = fetch(D, f"stills/{s['n']}.webp"); Image.open(io.BytesIO(data)).verify(); open(p, "wb").write(data)
    return Image.open(p).convert("RGB")


def sheet(D, pick, out):
    from PIL import Image, ImageDraw, ImageFont
    w, h, bar = 640, 360, 44; per = 2 if len(pick) <= 4 else 3; im = Image.new("RGB", (per * w, -(-len(pick) // per) * (h + bar)), "#111"); d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype("arial.ttf", 24)
    except OSError: f = ImageFont.load_default()
    for i, s in enumerate(pick):
        x, y = i % per * w, i // per * (h + bar); im.paste(picture(D, s).resize((w, h)), (x, y)); d.text((x + 12, y + h + 8), f"{s['n']}  {s['name']}"[:46], fill="#eee", font=f)
    im.save(out, quality=90); print("Saved", out)


def fetch(D, path):
    url = f"{D['source'].replace('github.com', 'raw.githubusercontent.com')}/{D['commit']}/skills/code-to-video-cpp/library/{path}"
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "design-studio"}), timeout=30).read()


def code(D, s, to):
    if os.path.exists(to): sys.exit(f"{to} is there already. Choose a new folder.")
    names = D["files"][s["source"]]
    with concurrent.futures.ThreadPoolExecutor(6) as pool: got = list(pool.map(lambda f: fetch(D, f"source/{s['source']}/{f}"), names))   # all or nothing
    for f, b in zip(names, got): os.makedirs(os.path.dirname(os.path.join(to, f)), exist_ok=True); open(os.path.join(to, f), "wb").write(b)
    shutil.copy(os.path.join(os.path.dirname(HERE), "LICENSE.txt"), os.path.join(to, "LICENSE.txt")); json.dump(dict(number=s["n"], name=s["name"], letter=s["id"][-1], check=s["check"]), open(os.path.join(to, "look.json"), "w"), indent=1)
    print(f"The source of {s['n']} is in {to}. It begins at {s['start']}. Keep LICENSE.txt with it.")


def recipe(src):
    """The compiler words out of the style's own build.sh: its flags, then its files (all of them when it loops)."""
    said = [q for l in open(os.path.join(src, "build.sh"), encoding="utf-8") if "clang++" in l and "-std=" in l for q in l.split("clang++", 1)[1].replace('"', "").split()]
    files = [q for q in said if q.endswith((".cpp", ".cc")) and "$" not in q] or sorted(f for f in os.listdir(src) if f.endswith((".cpp", ".cc")))
    return [q for q in dict.fromkeys(said) if q.startswith(("-std", "-O", "-f", "-I", "-D"))] + files


def make(a):
    w, h = (int(v) for v in a.size.lower().split("x")); src = os.path.abspath(a.folder); letter = json.load(open(os.path.join(src, "look.json")))["letter"]; exe = os.path.join(src, "render.exe" if os.name == "nt" else "render"); t = time.time()
    if w % 2 or h % 2: sys.exit("Width and height must be even.")
    files = [os.path.join(q, f) for q, _, n in os.walk(src) for f in n if f.endswith((".cpp", ".hpp", ".h", ".inc", ".sh"))]
    if not os.path.isfile(exe) or max(map(os.path.getmtime, files)) > os.path.getmtime(exe):
        args = recipe(src)
        cc = [shutil.which("clang++")] if shutil.which("clang++") else [sys.executable, "-m", "ziglang", "c++"]
        r = subprocess.run(cc + args + ["-w", "-s", "-include", os.path.join(os.path.dirname(os.path.abspath(HERE)), "windows.h"), "-o", exe] + (["-Wl,--stack,67108864"] if os.name == "nt" else []), cwd=src, capture_output=True, text=True, errors="replace")
        if r.returncode: sys.exit("The source could not be built" + (". Run once: python -m pip install ziglang" if "No module named ziglang" in r.stderr else ":\n" + r.stderr[:1500]))
        print(f"Built in {time.time() - t:.0f} s", flush=True)
    from PIL import Image
    faults, last, was = [], [None, None], []
    meant = json.load(open(os.path.join(src, "look.json"))); black, white = meant.get("black"), meant.get("white")
    def look(n, raw):   # what a harsh eye would see at once, seen here before anybody waits for the rest
        v = np.asarray(Image.frombytes("RGB", (w, h), raw).resize((max(2, w // 8), max(2, h // 8)), Image.BOX), np.float32); say = lambda s: faults.append(f"frame {n}: {s}")
        if (v.min(2) > 252).mean() > .06 and not white: say(f"{(v.min(2) > 252).mean() * 100:.0f}% of the picture is burnt out to plain white. Less light, or tell look.json \"white\": true when it is meant")
        dead = (v.max(2) < .5); rows = dead.reshape(dead.shape[0], -1)[:, : dead.shape[1] // 8 * 8].reshape(dead.shape[0], -1, 8).all(2); solid = sum(rows[y:y + 8].all(0).sum() for y in range(0, rows.shape[0] - 7, 8))
        if 0 < solid * 64 < dead.size * .5 and not black: say(f"{solid} blocks of dead black: usually broken numbers (NaN). \"black\": true in look.json when it is meant")
        if last[0] is not None and n == last[1] + 1: was.append((n, float(np.abs(v - last[0]).mean())))
        last[:] = [v, n]
    draw = lambda first, count: subprocess.run([exe, letter, str(w), str(h), str(first), str(count)], cwd=src, capture_output=True)
    if a.check:   # the scene prints "FAULT ..." for whatever is wrong, see scenes.md
        a0, a1 = (int(v) for v in a.frames.split("-")); every = sorted({*range(a0, a1 + 1, 8), a1}); env = {**os.environ, "CHECK": "1"}
        with concurrent.futures.ThreadPoolExecutor(max(1, (os.cpu_count() or 4) // 2)) as pool: said = list(pool.map(lambda f: subprocess.run([exe, letter, "96", "170", str(f), "1"], cwd=src, capture_output=True, env=env), every))
        broke = [f for f, r in zip(every, said) if r.returncode]; told = [l for r in said for l in r.stderr.decode(errors="replace").splitlines()]; wrong = [l for l in told if l.startswith("FAULT")]
        if broke: sys.exit(f"Frames {broke[:6]} stopped with an error.")
        if not any(l.startswith(("FAULT", "OK")) for l in told): sys.exit("This scene has no check of its own yet. How to write one: references/scenes.md, \"The scene measures itself\".")
        print("\n".join(wrong[:12])); sys.exit(f"{len(wrong)} faults in {len(every)} frames") if wrong else print(f"{len(every)} frames measured, no fault"); return
    if a.beats:   # every beat at once: do they look like one film, and does each still read on a phone?
        at = [int(v) for v in a.beats.split(",")]; stem = os.path.splitext(a.out)[0]; t = time.time()
        with concurrent.futures.ThreadPoolExecutor(max(1, min(5, (os.cpu_count() or 4) // 2))) as pool: got = list(pool.map(lambda f: draw(f, 1), at))
        tall = 900; wide = round(w * tall / h); small = round(200 * h / w) if h > w else round(120); sw = round(w * small / h); page = Image.new("RGB", ((wide + 8) * len(at), tall + small + 24), (60, 60, 60))
        for i, (f, b) in enumerate(zip(at, got)):
            if b.returncode or len(b.stdout) != w * h * 3: sys.exit(f"Frame {f} failed: code {b.returncode}. {b.stderr.decode(errors='replace')[:300]}")
            im = Image.frombytes("RGB", (w, h), b.stdout); im.save(f"{stem}_{f}.png"); look(f, b.stdout); page.paste(im.resize((wide, tall), Image.LANCZOS), ((wide + 8) * i, 0)); page.paste(im.resize((sw, small), Image.LANCZOS), ((wide + 8) * i, tall + 16))
            v = np.asarray(im.convert("L").resize((36, max(8, round(36 * h / w))), Image.BOX), np.float32); y, x = np.unravel_index(v.argmax(), v.shape)
            print(f"frame {f}: the brightest place is {x / v.shape[1] * 100:.0f}% across, {y / v.shape[0] * 100:.0f}% down ({v.max():.0f} of 255, the picture {v.mean():.0f}). Is that what the beat is about?")
        page.save(a.out); print(f"Saved {a.out} and {len(at)} pictures, {time.time() - t:.0f} s" + "".join("\n  LOOK: " + q for q in faults)); return
    if a.still is not None:
        t = time.time(); b = draw(a.still, 1)
        if b.returncode or len(b.stdout) != w * h * 3: sys.exit(f"Frame {a.still} failed: code {b.returncode}, {len(b.stdout)} bytes instead of {w * h * 3}. {b.stderr.decode(errors='replace')[:300]}")
        Image.frombytes("RGB", (w, h), b.stdout).save(a.out); look(a.still, b.stdout); print(f"Saved {a.out}, {time.time() - t:.1f} s" + "".join("\n  LOOK: " + q for q in faults)); return
    a0, a1 = (int(v) for v in a.frames.split("-")); step = 4; t = time.time(); parts = [(f, min(step, a1 + 1 - f)) for f in range(a0, a1 + 1, step)]; import imageio_ffmpeg
    ff = subprocess.Popen([shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "15", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with concurrent.futures.ThreadPoolExecutor(max(1, (os.cpu_count() or 4) // 2)) as pool:   # half the processor: the computer stays usable
        for (f, n), b in zip(parts, pool.map(lambda q: draw(*q), parts)):
            if b.returncode or len(b.stdout) != w * h * 3 * n: ff.kill(); sys.exit(f"Frames {f}-{f + n - 1} failed (code {b.returncode}).")
            ff.stdin.write(b.stdout)
            for q in range(n): look(f + q, b.stdout[q * w * h * 3:(q + 1) * w * h * 3])
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg could not write the film.")
    mid = float(np.median([d for _, d in was])) if was else 0
    faults += [f"frame {n}: the picture jumps ({d:.1f}, normally {mid:.1f}). A cut is fine, a flicker is not" for n, d in was if d > max(6, 6 * mid)]; still = max((len(list(g)) for k, g in itertools.groupby(was, lambda q: q[1] < .02) if k), default=0)
    if still > 12: faults.append(f"{still / 24:.1f} s stand completely still")
    for q in faults[:8]: print("  LOOK: " + q)
    print(f"Saved {a.out}: {a1 - a0 + 1} frames, {time.time() - t:.0f} s")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); c = a.add_subparsers(dest="do", required=True)
    p = c.add_parser("find"); p.add_argument("text"); p.add_argument("-n", type=int, default=6); p.add_argument("--simple", action="store_true"); p.add_argument("--mood"); p.add_argument("--family")
    p = c.add_parser("show"); p.add_argument("number", type=int); p = c.add_parser("sheet"); p.add_argument("number", type=int, nargs="+"); p.add_argument("--out", default="looks.jpg"); c.add_parser("families")
    p = c.add_parser("code"); p.add_argument("number", type=int); p.add_argument("folder"); p = c.add_parser("person"); p.add_argument("folder"); p = c.add_parser("night"); p.add_argument("folder"); p.add_argument("--lines"); p.add_argument("--time"); p = c.add_parser("make"); p.add_argument("folder"); p.add_argument("out"); p.add_argument("--size", default="1920x1080"); p.add_argument("--frames", default="0-143"); p.add_argument("--still", type=int); p.add_argument("--beats"); p.add_argument("--check", action="store_true"); a = a.parse_args()
    if a.do == "make": return make(a)
    if a.do == "person":
        if os.path.exists(a.folder): sys.exit(f"{a.folder} exists already. Choose a new folder.")
        shutil.copytree(os.path.join(os.path.dirname(HERE), "person"), a.folder); print(f"{a.folder} is ready. Change the face and the acting for this story: references/people.md"); return
    if a.do == "night":
        if os.path.exists(a.folder): sys.exit(f"{a.folder} exists already. Choose a new folder.")
        shutil.copytree(os.path.join(os.path.dirname(HERE), "night"), a.folder)
        if subprocess.run([sys.executable, os.path.join(a.folder, "write.py")] + (["--lines", a.lines] if a.lines else []) + (["--time", a.time] if a.time else [])).returncode: shutil.rmtree(a.folder); sys.exit(1)
        print(f"{a.folder} is ready. Three stills: make {a.folder} beats.jpg --size 540x960 --beats 10,60,110. Parts, not a room for every topic: references/scenes.md"); return
    D = json.load(open(HERE, encoding="utf-8")); S = D["styles"]; by = {s["n"]: s for s in S}
    if a.do == "families":
        for k in ("family", "mood"): print(k + ": " + ", ".join(f"{x} {n}" for x, n in collections.Counter(s[k] for s in S).most_common()))
        return
    if a.do == "find":
        got = find(S, a.text, a)
        if not got: sys.exit("Nothing fits. Use words for material, light or feeling, not the story.")
        for s in got: print(f"{s['n']:4}  {s['name']}  ({s['family']}, {s['mood']})\n      {s['idea']}")
        print("Pictures: python styles.py sheet " + " ".join(str(s["n"]) for s in got)); return
    want = [a.number] if a.do in ("show", "code") else a.number; gone = [n for n in want if n not in by]
    if gone: sys.exit(f"There is no style {gone[0]}. Numbers go from 1 to {max(by)}.")
    if a.do == "sheet": return sheet(D, [by[n] for n in want], a.out)
    s = by[a.number]
    if a.do == "code": return code(D, s, a.folder)
    print(f"{s['n']}  {s['name']}  ({s['family']}, {s['mood']}, light: {s['light']})\nShows     {s['shows']}\nIdea      {s['idea']}")
    for k, t in (("form", "Form"), ("surface", "Surface"), ("optics", "Light"), ("motion", "Movement"), ("check", "Check")): print(f"{t:9} {s[k]}")
    print(f"Colours   {' '.join(s['palette'] or [])}\nCode      python styles.py code {s['n']} folder")


main()
