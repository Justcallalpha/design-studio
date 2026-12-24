"""Several raw clips in, one told story out. You choose the order by reading; this listens, checks and joins.

  python story.py read FOLDER            (or: a.mp4 b.mp4 c.mov)   [--lang ur] [--order name|time]
        hears every clip and writes FOLDER/story/lines.txt (A1, A2 ... B1, B2 ...: every sentence of every clip),
        FOLDER/story/pictures.jpg (what each clip looks like) and says which lines were spoken twice
  python story.py check FOLDER/story     reads story.json and prints the script as the viewer will hear it, with time and warnings. Costs nothing: do it until it is right
  python story.py join FOLDER/story --out clip.mp4 [--shape vertical|square|wide]
        cuts and joins it: one size, one loudness, close colour. Writes clip.words.json and clip.joins.json for edit.py

story.json, next to lines.txt:
  {"about": "one sentence: who wants what, and what is in the way",
   "beats": [{"beat": "hook", "parts": ["C4"]}, {"beat": "stakes", "parts": ["A1-A3"]}, {"beat": "question", "parts": ["A6:1-9"]},
             {"beat": "turn", "parts": ["B2-B4"]}, {"beat": "answer", "parts": ["C1", "C3"]}, {"beat": "rehook", "parts": ["B9"]}, {"beat": "end", "parts": ["C7"]}]}
A part: "A4" one sentence, "A4-A7" several, "A4:3-9" words 3 to 9 of it, {"clip": "B", "from": 12.5, "to": 15} a piece by time (also without speech; "focus": 0 left to 1 right when a wide picture is cut to upright).
Beats: hook stakes question turn answer rehook end, or your own word. Clips without speech (pictures of the place, the product) are listed too: use them as "media" in edit.py.
"""
import plain
import argparse, difflib, glob, json, os, re, subprocess, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import clips; from clips import ffmpeg, run, info, clock, save, bare
import numpy as np, functools
clips.person = functools.lru_cache(None)(clips.person)   # load the person finder once, not for every piece
FILM = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".3gp"); SIZE = dict(vertical=(1080, 1920), square=(1080, 1080), wide=(1920, 1080)); clips.SIZES.update(SIZE)
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def find(what, order):
    fs = []
    for w in what: fs += [f for f in glob.glob(os.path.join(glob.escape(w), "*")) if f.lower().endswith(FILM)] if os.path.isdir(w) else [w]
    num = lambda f: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", os.path.basename(f))]   # part 2 before part 10
    fs = sorted(dict.fromkeys(map(os.path.abspath, fs)), key=num if order == "name" else os.path.getmtime)
    if not fs: sys.exit("No video files there.")
    if len(fs) > 26: sys.exit("More than 26 clips: put the ones that belong together in one folder.")
    return fs
def read(a):
    fs = find(a.what, a.order); home = os.path.join(a.what[0] if os.path.isdir(a.what[0]) else os.path.dirname(fs[0]), "story"); os.makedirs(home, exist_ok=True); every, book, lang = [], [], a.lang; lines = []
    for n, f in zip(AZ, fs):
        v = info(f); sen = []; print(f"{n}: {os.path.basename(f)}, {v['dur']:.1f} s", flush=True)
        if v["audio"]:
            try:
                d = clips.read(f, 0, None, lang, a.model, 6, True); w = json.load(open(d + "/words.json", encoding="utf-8")); sen = clips.sentences(w); r = json.load(open(d + "/read.json", encoding="utf-8")); lang = lang or r["lang"]
            except SystemExit as e: print(f"   no words: {str(e)[:90]}")
        book.append(dict(name=n, file=f, dur=v["dur"], lines=[[[w["text"], w["start"], w["end"]] for w in s] for s in sen])); lines.append(f"\n== {n}  {os.path.basename(f)}  {v['dur']:.1f} s" + ("" if sen else "  (no speech: picture only)"))
        for i, s in enumerate(sen, 1):
            gap = sen[i][0]["start"] - s[-1]["end"] if i < len(sen) else 0; lines.append(f"{n}{i}  {s[-1]['end'] - s[0]['start']:.1f}s  {' '.join(w['text'] for w in s)}" + (f"  [pause {gap:.1f}]" if gap > .7 else "")); every.append((f"{n}{i}", [bare(w["text"]) for w in s]))
    twice = [(x, y) for i, (x, p) in enumerate(every) for y, q in every[i + 1:] if min(len(p), len(q)) >= 4 and (difflib.SequenceMatcher(None, p, q).ratio() > .7 or p[:5] == q[:5])]
    save(os.path.join(home, "book.json"), dict(clips=book, lang=lang)); save(os.path.join(home, "lines.txt"), "\n".join(lines).strip() + "\n" + ("\nSpoken twice (keep one, usually the later): " + ", ".join(f"{x}={y}" for x, y in twice) + "\n" if twice else ""))
    tall = []
    for c in book:
        p = subprocess.run([ffmpeg(), "-v", "error", "-i", c["file"], "-an", "-vf", f"fps={8 / max(c['dur'], .5):.5f},scale=-2:260,tile=8x1", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
        import cv2; im = cv2.imdecode(np.frombuffer(p, np.uint8), 1)
        if im is not None: cv2.putText(im, c["name"], (8, 34), 0, 1.2, (0, 0, 0), 6); cv2.putText(im, c["name"], (8, 34), 0, 1.2, (0, 255, 255), 2); tall.append(im)
    if tall: W = max(t.shape[1] for t in tall); cv2.imencode(".jpg", np.vstack([np.pad(t, ((0, 4), (0, W - t.shape[1]), (0, 0))) for t in tall]))[1].tofile(os.path.join(home, "pictures.jpg"))
    print(f"\nRead all of it: {os.path.join(home, 'lines.txt')}\nLook at: {os.path.join(home, 'pictures.jpg')}\nThen write {os.path.join(home, 'story.json')} (see references/story.md) and run: python story.py check \"{home}\"")

def plan(home):
    try: book = json.load(open(os.path.join(home, "book.json"), encoding="utf-8")); st = json.load(open(os.path.join(home, "story.json"), encoding="utf-8-sig"))
    except (OSError, ValueError) as e: sys.exit(f"{e}\nRun  story.py read  first, then write story.json.")
    C = {c["name"]: c for c in book["clips"]}; out = []
    for b in st.get("beats") or sys.exit("story.json needs \"beats\"."):
        for p in b["parts"]:
            if isinstance(p, dict):
                if p.get("clip") not in C: sys.exit(f"{p}: no such clip."); 
                c = C[p["clip"]]; t = [float(p.get("from", 0)), float(p.get("to", c["dur"]))]; w = [x for s in c["lines"] for x in s if t[0] <= (x[1] + x[2]) / 2 <= t[1]]; ids = []
            else:
                m = re.fullmatch(r"\s*([A-Z])(\d+)(?:\s*-\s*\1?(\d+)|:(\d+)-(\d+))?\s*", p); c = C.get(m[1]) if m else None
                if not c or not 1 <= int(m[2]) <= int(m[3] or m[2]) <= len(c["lines"]): sys.exit(f"'{p}' is not in lines.txt.")
                ids = list(range(int(m[2]), int(m[3] or m[2]) + 1)); w = [x for i in ids for x in c["lines"][i - 1]]
                if m[4]: w = w[int(m[4]) - 1:int(m[5])] or sys.exit(f"'{p}': that sentence has {len(w)} words.")
                t = [w[0][1], w[-1][2]]
            out.append(dict(beat=b["beat"], part=p, clip=c["name"], file=c["file"], t=t, text=" ".join(x[0] for x in w), words=len(w), ids=[f"{c['name']}{i}" for i in ids], half=not isinstance(p, dict) and ":" in p))
    return book, st, out
def check(home):
    book, st, P = plan(home); at, seen, notes, last = 0, {}, [], None; hooks = [0]; print(st.get("about", ""))
    for p in P:
        d = p["t"][1] - p["t"][0]
        if p["beat"] != last: print(f"\n{at:5.1f}s  {p['beat'].upper()}"); last = p["beat"]
        print(f"        {p['part'] if isinstance(p['part'], str) else p['clip']}: {p['text'] or '(no words)'}"); p["at"] = at; at += d
        for i in p["ids"]:
            if i in seen: notes.append(f"{i} is used twice (fine only for a hook that comes back)")
            seen[i] = 1
        if p["half"]: notes.append(f"{p['part']}: only part of a sentence. Read it alone: does it still mean what they meant, and does it end like an end?")
    first = [p for p in P if p["beat"] == P[0]["beat"]]; h = sum(p["t"][1] - p["t"][0] for p in first); n = sum(p["words"] for p in first)
    if h > 5 or n > 16: notes.append(f"the opening takes {h:.1f} s and {n} words. Aim for one line under 3 s, at most 12 words")
    if re.match(r"(hi|hello|hey|so|okay|ok|um|assalam|salam|welcome|today|aaj|toh|yeah)\b", (P[0]["text"] or "").lower()): notes.append(f"it opens on \"{' '.join(P[0]['text'].split()[:3])}\": start on the claim, the number, the question or the trouble")
    names = [p["beat"] for p in P]
    for need, why in (("stakes", "who is it about, what can go wrong, why now"), ("question", "what does the viewer want to know"), ("turn", "where it goes another way than expected")):
        if need not in names: notes.append(f"no \"{need}\": {why}? Fine for a how-to or an ad if something else does its job")
    marks = [p["at"] for i, p in enumerate(P) if p["beat"] in ("hook", "question", "turn", "rehook") and (i == 0 or P[i - 1]["beat"] != p["beat"])] + [at]
    for x, y in zip(marks, marks[1:]):
        if y - x > 20: notes.append(f"{x:.0f}-{y:.0f} s: {y - x:.0f} seconds without a new question or a turn. Cut, or bring a rehook in")
    for p, q in zip(P, P[1:]):
        if p["clip"] != q["clip"] and re.match(r"(he|she|it|they|that|this|those|these|because|but|and|then|uska|uski|wo|woh|usne|iska)\b", q["text"].lower()): notes.append(f"{q['part']} begins with \"{q['text'].split()[0]}\" after a jump to another clip: is it clear who or what that is?")
    used = {i for p in P for i in p["ids"]}; allw = sum(len(c["lines"]) for c in book["clips"]); print(f"\n{at:.0f} s before pauses are tightened, {len(used)} of {allw} sentences used.")
    if notes: print("\nLook at:"); [print("- " + x) for x in dict.fromkeys(notes)]

def skin(f, n):
    """The usual colour of the face in one piece, or None. Two clips are compared by the face: whole pictures differ because other things are in them."""
    import cv2; net = clips.person(); cap = cv2.VideoCapture(f); got = []
    for k in np.linspace(.06, .94, 7) if net else []:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * k)); ok, im = cap.read()
        if not ok: continue
        rgb = im[:, :, ::-1]; x = cv2.resize(rgb, (320, 320), interpolation=cv2.INTER_AREA); q = x.astype("float32"); q = (q / max(q.max(), 1) - [.485, .456, .406]) / [.229, .224, .225]
        m = net.run(None, {net.get_inputs()[0].name: q.transpose(2, 0, 1)[None].astype("float32")})[0][0, 0] > .5; w = m.sum(1); at = np.flatnonzero(w > 16)
        if not len(at): continue
        t = at[0]; b = next((b for b in range(t + 6, 320) if b - t >= 1.3 * np.median(w[t:b]) * im.shape[1] / im.shape[0]), 0)   # the head: from the hair down, 1.3 times as high as wide
        if not b: continue
        wide = np.median(w[t:b]); mid = np.median([np.flatnonzero(r).mean() for r in m[t:b] if r.any()]); got.append(np.median(x[int(t + (b - t) * .4):int(t + (b - t) * .8), int(mid - wide * .2):int(mid + wide * .2) + 1].reshape(-1, 3), axis=0))
    return np.median(got, axis=0) if len(got) >= 2 else None
def join(a):
    book, st, P = plan(a.story); out = os.path.abspath(a.out)
    if any(os.path.normcase(out) == os.path.normcase(os.path.abspath(c["file"])) for c in book["clips"]) or os.path.isfile(out) and not os.path.isfile(out[:-4] + ".joins.json"): sys.exit(f"{out} exists already. Choose another name; originals are never replaced.")
    tmp = os.path.join(a.story, "pieces"); os.makedirs(tmp, exist_ok=True); W, H = SIZE[a.shape]; words, joins, segs, at, jumps = [], [], [], 0.0, []
    opt = types.SimpleNamespace(max_pause=a.max_pause, keep_fillers=False, fillers=a.fillers, shape=a.shape, video=None); clips.a = opt; runs = []
    for p in P:   # neighbours from one clip are one piece, so nothing is cut that need not be
        if runs and runs[-1]["clip"] == p["clip"] and 0 <= p["t"][0] - runs[-1]["parts"][-1][1] < 1.2: runs[-1]["parts"][-1][1] = p["t"][1]; runs[-1]["beats"].append(p["beat"]); continue
        runs.append(dict(clip=p["clip"], file=p["file"], parts=[list(p["t"])], beats=[p["beat"]], talk=p["words"] > 0, focus=p["part"].get("focus", .5) if isinstance(p["part"], dict) else .5))
    for i, r in enumerate(runs):
        opt.video = r["file"]; f = os.path.join(tmp, f"{i:02}.mp4")
        for x in (f, f[:-4] + ".words.json"):
            if os.path.isfile(x): os.remove(x)
        if r["talk"]: clips.cut(opt, [{"name": f"{i:02}", "parts": r["parts"]}], tmp, f"{i:02}"); w = json.load(open(f[:-4] + ".words.json", encoding="utf-8"))
        else: v = info(r["file"]); clips.export(r["file"], v, [(round(r["parts"][0][0] * 30), round(min(r["parts"][0][1], v["dur"]) * 30))], f, a.shape, r["focus"], [], None); w = []
        n = round(info(f)["dur"] * 30); x = np.frombuffer(run("-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-").stdout, "<i2"); lv = clips.levels(x, 16000) if len(x) > 400 else np.zeros(1) - 90
        segs.append(dict(f=f, n=n, loud=float(np.percentile(lv, 85)), rgb=skin(f, n), talk=r["talk"], clip=r["clip"])); words += [dict(text=q["text"], start=round(q["start"] + at, 3), end=round(q["end"] + at, 3)) for q in w]
        if i: joins.append(dict(t=round(at, 3), into=r["beats"][0], clip=r["clip"], same_camera=r["clip"] == runs[i - 1]["clip"]))
        jp = f[:-4] + ".jumps.json"; jumps += [round(at + t, 3) for t in json.load(open(jp, encoding="utf-8"))] if r["talk"] and os.path.isfile(jp) else []; at += n / 30
    ref = np.median([s["loud"] for s in segs if s["talk"]] or [-20]); most = max({s["clip"] for s in segs}, key=lambda c: sum(s["n"] for s in segs if s["clip"] == c)); base = [s["rgb"] for s in segs if s["clip"] == most and s["rgb"] is not None]; base = np.mean(base, axis=0) if base else None; g = []; fc = ""
    for i, s in enumerate(segs):
        db = float(np.clip(ref - s["loud"], -10, 12)) if s["talk"] else -8.0; k = np.clip(base / np.maximum(s["rgb"], 8), .9, 1.12) if s["clip"] != most and base is not None and s["rgb"] is not None and not a.keep_colour else np.ones(3)
        fc += f"[{i}:v]fps=30,scale={W}:{H},setsar=1,colorchannelmixer=rr={k[0]:.3f}:gg={k[1]:.3f}:bb={k[2]:.3f},trim=end_frame={s['n']},setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,volume={db:.1f}dB,apad,atrim=end={s['n'] / 30:.5f},asetpts=PTS-STARTPTS[a{i}];"; g.append(f"[v{i}][a{i}]")
        if abs(k - 1).max() > .02: print(f"  piece {i + 1} ({s['clip']}): colour matched by the face, red {k[0]:.2f} green {k[1]:.2f} blue {k[2]:.2f}")
        if abs(db) > 3 and s["talk"]: print(f"  piece {i + 1} ({s['clip']}): voice {db:+.0f} dB to match the others")
    fc += "".join(g) + f"concat=n={len(segs)}:v=1:a=1[v][a0];[a0]alimiter=limit=0.9:level=0[a]"; ins = [x for s in segs for x in ("-i", s["f"])]
    q = run("-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-g", "30", "-threads", "6", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    if q.returncode: sys.exit(q.stderr.decode(errors="replace")[-600:])
    save(out[:-4] + ".words.json", words); save(out[:-4] + ".joins.json", joins); save(out[:-4] + ".jumps.json", jumps)
    if a.shape == "vertical" and at <= 150:
        import edit; edit.cut_ahead(out); print("The person is being cut out in the background; write the plan meanwhile (edit.py draft).")
    print(f"\n{out}: {at:.1f} s from {len({r['clip'] for r in runs})} clips in {len(runs)} pieces\nPieces meet at: {', '.join(f'''{j['t']:.2f}''' for j in joins) or 'nowhere'}. Start a new shot in plan.json at each of these, or the jump is seen.\nThe text: {' '.join(w['text'] for w in words)}")

if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = A.add_subparsers(dest="do", required=True)
    q = S.add_parser("read"); q.add_argument("what", nargs="+"); q.add_argument("--lang"); q.add_argument("--model", default="small"); q.add_argument("--order", choices=["name", "time"], default="name")
    q = S.add_parser("check"); q.add_argument("story")
    q = S.add_parser("join"); q.add_argument("story"); q.add_argument("--out", required=True); q.add_argument("--shape", choices=list(SIZE), default="vertical"); q.add_argument("--max-pause", type=float, default=.4); q.add_argument("--fillers"); q.add_argument("--keep-colour", action="store_true")
    a = A.parse_args(); read(a) if a.do == "read" else check(a.story) if a.do == "check" else join(a)
