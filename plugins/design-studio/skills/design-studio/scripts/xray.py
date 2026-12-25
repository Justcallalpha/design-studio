"""Takes an admired film completely apart BEFORE anything is built, and later says what still differs in our own.

  python xray.py film.mp4 [more.mp4 ...]                  folder NAME-xray: report.md, sheets, joins and arrivals frame by frame, spec.md to fill in
  python xray.py film.mp4 --against ours.mp4 [--from 3.2]  what differs, scene by scene, worst first. --from: ours is a short test that begins there
  --out FOLDER puts the results there instead of beside the film (several films: three at a time)
  python xray.py --check NAME-xray                        is the spec complete? Build nothing before it says yes

It measures what a quick look misses: glow, soft edges, how long a join is blurred, the camera, shaking, colours, where
things stand, the pace of the words, and how loud the effects are. What only the eye can tell is asked for in spec.md.
"""
import plain
import argparse, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
FPS, W = 30, 360
HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = [("Idea", "the one idea that holds the film together, in one sentence"),
 ("Letters", "font family and free match, weights, case, letter spacing, sizes in % of the width: big, helper, smallest"),
 ("Glow", "what glows, in which colour, how wide and how strong; what does NOT glow"),
 ("Arrival of words", "look at arrivals_*.jpg: from where, size, blur, turn; letter by letter or whole; frames between two letters; overshoot"),
 ("Joins", "look at joins_*.jpg: for EACH join, which thing goes across, what blurs, for how many frames"),
 ("Figure", "who or what carries it, its spot on the ground and width in % of the picture, what moves on it and what never does"),
 ("Light and ground", "colours per scene, where the light comes from, grain, vignette, what is in front and far away"),
 ("Camera", "moves per scene, start and end, eased or steady, where it rests"),
 ("Pictures", "for each named thing in the text: which picture is shown, where, how long; no face twice"),
 ("Small things", "rings, stars, marks, lines: what each one points at and how it returns"),
 ("Sounds", "for each movement: which kind of sound, how loud beside the voice; which movements stay silent"),
 ("Hook and end", "what happens in the first half second; how the last second answers the first"),
 ("Hardest three seconds", "from - to, and why: this is the test that is built first"),
 ("Ours is different", "what is changed on purpose: words, figure, pictures, music")]

class Pack:
    """The frames, packed in memory: a long film would fill it otherwise."""
    def __init__(self): self.v = []
    def __len__(self): return len(self.v)
    def add(self, x): self.v.append(cv2.imencode(".jpg", x, [1, 95])[1])
    def __getitem__(self, i): return cv2.imdecode(self.v[i], 1)
def film(path):
    """Every frame once, and all that is measured on it."""
    import flow
    c = cv2.VideoCapture(path); w, h, rate = c.get(3), c.get(4), c.get(5) or FPS
    if not w: sys.exit("Cannot read " + path)
    H = round(h * W / w / 2) * 2; k = max(1, W // 180); S = {q: [] for q in ("sharp", "fine", "glow", "light", "grid", "detail")}; T = Pack()
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST); old = None; diff, res, mv = [0.], [0.], [(0., 0., 0.)]
    for x in _frames(c, rate):
        x = cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); f = g.astype("f4")
        e = cv2.magnitude(cv2.Sobel(f, cv2.CV_32F, 1, 0), cv2.Sobel(f, cv2.CV_32F, 0, 1)); lo, hi = np.percentile(f, (1, 99.8)); S["sharp"].append(float(np.percentile(e, 99.7) / (4 * max(12, hi - lo)))); fine = np.abs(f - cv2.GaussianBlur(f, (0, 0), 1)); S["fine"].append(float(np.percentile(fine, 99) / (np.percentile(np.abs(f - cv2.GaussianBlur(f, (0, 0), 4)), 99) + 2)))
        # glow: light that falls off slowly round what is bright; a hard edge drops to the ground at once
        core = (g > max(150, hi * .82)).astype("u1"); part = core.mean(); ring = lambda n: cv2.dilate(core, np.ones((n, n), "u1"))
        if .002 < part < .22:
            near, mid, far = ring(5), ring(17), ring(41); a, b = (mid - near) > 0, (far - mid) > 0; S["glow"].append(float((f[a].mean() - np.percentile(f[b], 25)) / 2.55) if a.any() and b.any() else np.nan)
        else: S["glow"].append(np.nan)
        lab = cv2.cvtColor(cv2.resize(x, (6, 10), interpolation=cv2.INTER_AREA).astype("f4") / 255, cv2.COLOR_BGR2LAB); S["grid"].append(lab); S["light"].append(float(lab[..., 0].mean())); S["detail"].append(cv2.resize(cv2.GaussianBlur(np.minimum(e, 160), (0, 0), 9), (9, 16), interpolation=cv2.INTER_AREA))
        s = cv2.resize(x, (144, round(144 * H / W)), interpolation=cv2.INTER_AREA); sg = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
        if old is not None:
            fl = dis.calc(old[1], sg, None); yy, xx = np.mgrid[0:sg.shape[0], 0:144].astype("f4"); back = cv2.remap(s, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            diff.append(float(np.abs(s.astype("i2") - old[0]).mean())); res.append(float(np.abs(back.astype("i2") - old[0]).mean())); m = np.hypot(fl[..., 0], fl[..., 1]) / 1.44; mv.append((float(m.mean()), float(np.median(fl[..., 0]) / 1.44), float(np.median(fl[..., 1]) / 1.44)))
        old = s, sg; T.add(x)
    S = {q: np.array(v) for q, v in S.items()}; S.update(diff=np.array(diff), res=np.array(res), mv=np.array(mv), T=T, size=(int(w), int(h)), rate=rate); S["joins"] = flow.joins(S["diff"], S["res"], S["mv"]); return S
def _frames(c, rate):
    i = out = 0; x = None
    while c.grab():
        while out * rate / FPS <= i + 1e-6:
            if x is None or x[0] != i: x = i, c.retrieve()[1]
            yield x[1]; out += 1
        i += 1
def scenes(S):
    n = len(S["diff"]); cut = [0] + [j[0] + j[1] // 2 for j in S["joins"]] + [n]; out = []
    for a, b in zip(cut, cut[1:]):
        if b - a < 12 and out: out[-1][1] = b; continue
        k = max(1, round((b - a) / 90)); out += [[a + (b - a) * i // k, a + (b - a) * (i + 1) // k] for i in range(k)]
    return out
def blur(S, at):
    """Frames round a join in which the picture is clearly softer than on both sides."""
    s = S["sharp"]; a, b = max(0, at - 14), min(len(s), at + 15); rest = np.median(s[max(0, at - 30):at + 30]); return int((s[a:b] < .72 * rest).sum())
def tone(x):
    import sound
    n = 1024; R = sound.R; m = x.mean(1); k = max(1, (len(m) - n) // 441); P = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, n)[::441][:k] * np.hanning(n), axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / R)
    return {q: 10 * np.log10(P[:, (f >= a) & (f < b)].sum(1) + 1e-9) for q, a, b in (("bass", 30, 160), ("middle", 160, 3000), ("treble", 5000, 16000))}, R / 441
def ear(path):
    """Loudness, the three bands beside each other, and the sudden sounds: where, and how far under the loud parts."""
    import sound
    try: x = sound.read(path); loud, _ = sound.loudness(path)
    except BaseException: return None
    if len(x) < 8000 or np.abs(x).max() < 1e-3: return None
    B, r = tone(x.astype("f8")); hits = []; top = {q: np.percentile(v, 95) for q, v in B.items()}
    for q, v in B.items():
        for i in range(8, len(v) - 4):
            up = v[i:i + 3].max() - np.median(v[i - 8:i - 1])
            if up > (12 if q != "middle" else 15) and v[i:i + 3].max() > top[q] - 22 and all(abs(i / r - t) > .12 for t, _ in hits): hits.append((i / r, float(v[i:i + 6].max() - top[q])))
    return dict(loud=float(loud), bass=float(top["bass"] - top["middle"]), treble=float(top["treble"] - top["middle"]), hits=sorted(hits))
def spoken(path, out):
    j = os.path.join(out, "words.json")
    if not os.path.isfile(j): subprocess.run([sys.executable, os.path.join(HERE, "words.py"), path, "-o", j, "--threads", "3"], capture_output=True)
    try: return json.load(open(j, encoding="utf-8"))
    except Exception: return []
def trembles(path):
    r = subprocess.run([sys.executable, os.path.join(HERE, "shake.py"), path], capture_output=True, text=True, encoding="utf-8", errors="replace"); return [l for l in r.stdout.splitlines() if l.startswith("SHAKES")]
def rates(path):
    import shake
    v, fps = shake.moves(path); return shake.trembling(v, fps)
def put(im, s): im = im.copy(); cv2.rectangle(im, (0, 0), (9 * len(s) + 8, 20), (0, 0, 0), -1); cv2.putText(im, s, (4, 15), 0, .48, (255, 255, 255), 1, cv2.LINE_AA); return im
def save(p, rows):
    w = max(r.shape[1] for r in rows); cv2.imencode(".jpg", np.vstack([cv2.copyMakeBorder(r, 0, 4, 0, w - r.shape[1], cv2.BORDER_CONSTANT) for r in rows]), [1, 86])[1].tofile(p)
def small(im, w): return cv2.resize(im, (w, round(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)
def pages(out, name, rows, each): [save(os.path.join(out, f"{name}_{k // each + 1}.jpg"), rows[k:k + each]) for k in range(0, len(rows), each)]
def arrivals(S):
    """Where something new appears in one place while the rest stays: words and things. Ranked by strength, spread over the film."""
    T = S["T"]; g = [cv2.cvtColor(small(x, 90), cv2.COLOR_BGR2GRAY).astype("i2") for x in T]; C = []; n = len(g); most = min(24, max(9, n // 45)); near = {j[0] + d for j in S["joins"] for d in range(-12, 5)}
    for i in range(2, n - 10):
        if i in near: continue
        d = np.abs(g[i + 6] - g[i]) > 45; p = d.mean(); q = (np.abs(g[i] - g[i - 2]) > 45).mean()
        if .006 < p < .30 and q < .25 * p: ys, xs = np.where(d); C.append((p, i, (np.percentile(xs, 4) / 90, np.percentile(ys, 4) / g[0].shape[0], np.percentile(xs, 96) / 90, np.percentile(ys, 96) / g[0].shape[0])))
    pick = []
    for c in sorted(C, reverse=True):
        if all(abs(c[1] - p[1]) > 12 for p in pick): pick.append(c)
    return sorted(pick[:most], key=lambda c: c[1])
def xray(path, home=None):
    name = os.path.splitext(os.path.basename(path))[0]; out = os.path.join(home or os.path.dirname(os.path.abspath(path)), name + "-xray"); os.makedirs(out, exist_ok=True)
    side = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--part", k, path, out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for k in ("words", "shake")]
    S = film(path); T = S["T"]; n = len(T); Q = scenes(S); E = ear(path); tall = S["size"][1] > S["size"][0]; w = 150 if tall else 260; cols = 12 if tall else 7
    step = 4 if n < 1100 else 6 if n < 2200 else 10; cells = [put(small(T[i], w), f"{i / FPS:.2f}") for i in range(0, n, step)]; rows = [np.hstack(cells[k:k + cols]) for k in range(0, len(cells), cols)]; pages(out, "film", rows, 5 if tall else 8)
    J = S["joins"]; hard = sorted(sorted(J, key=lambda j: -j[3])[:12]); pages(out, "joins", [np.hstack([put(small(T[min(n - 1, max(0, j[0] + d))], w), f"{(j[0] + d) / FPS:.2f}") for d in range(-6, max(cols - 6, 6))]) for j in hard] or [cells[0]], 5)
    A = arrivals(S); R = []
    for _, i, (x0, y0, x1, y1) in A:       # the place where it happens, enlarged, every frame
        H = T[0].shape[0]; x0, x1 = max(0, x0 - .06), min(1, x1 + .06); y0, y1 = max(0, y0 - .04), min(1, y1 + .04); a, b, c, d = int(x0 * W), int(x1 * W), int(y0 * H), int(y1 * H); k = min(300 / (b - a), 240 / (d - c))
        r = [put(cv2.resize(T[min(n - 1, i + q)][c:d, a:b], (int((b - a) * k), int((d - c) * k)), interpolation=cv2.INTER_CUBIC), f"{(i + q) / FPS:.2f}") for q in range(12)]; R.append(np.vstack([np.hstack(r[:6]), np.hstack(r[6:])]))
    if R: pages(out, "arrivals", R, 3)
    [p.wait() for p in side]; V = spoken(path, out); sh = json.load(open(os.path.join(out, "shake.json"), encoding="utf-8")) if os.path.isfile(os.path.join(out, "shake.json")) else []
    L = [f"# {name}", "", f"{n / FPS:.1f} s, {S['size'][0]} x {S['size'][1]}, {len(Q)} scenes, {len(J)} joins: " + ", ".join(f"{sum(j[2] == k for j in J)} {k.lower()}" for k in ("JOINED", "CARRIED", "BARE")), "", "| scene | from - to | light | ground / strongest colour | sharp | glow | movement | camera drift |", "|---|---|---|---|---|---|---|---|"]
    for k, (a, b) in enumerate(Q):
        x = np.vstack([small(T[i], 40).reshape(-1, 3) for i in range(a, b, 6)]); hsv = cv2.cvtColor(x[None], cv2.COLOR_BGR2HSV)[0].astype("f4"); s = hsv[:, 1] * hsv[:, 2]; h = lambda c: "#%02x%02x%02x" % tuple(int(v) for v in c[::-1])
        gl = S["glow"][a:b]; gl = gl[~np.isnan(gl)]; m = S["mv"][a:b]; L.append(f"| {k + 1} | {a / FPS:.2f} - {b / FPS:.2f} | {S['light'][a:b].mean():.0f} | {h(np.median(x, 0))} / {h(np.median(x[s >= np.percentile(s, 97)], 0))} | {np.median(S['sharp'][a:b]):.2f} | {np.median(gl) if len(gl) else 0:.0f} | {m[:, 0].mean():.2f} | {m[:, 1].sum():+.0f} sideways, {m[:, 2].sum():+.0f} down (% of width) |")
    L += ["", "Sharp: near 1 is a hard edge, below .5 soft. Glow: above about 12 there is light round bright things, below 5 none.", "", "## Joins", ""] + [f"- {j[0] / FPS:.2f} {j[2]}, {j[1]} frame(s), soft for {blur(S, j[0] + j[1] // 2)} frames" for j in J] + ["", "## Something new arrives (arrivals_*.jpg)", "", " ".join(f"{i / FPS:.2f}" for _, i, _ in A), "", "## Shaking", ""] + (sh or ["None: ours must not shake either."])
    if V: gaps = [(p["end"], q["start"] - p["end"]) for p, q in zip(V, V[1:]) if q["start"] - p["end"] > .25]; t = V[-1]["end"] - V[0]["start"]; L += ["", "## Voice", "", f"{len(V)} words, {len(V) / max(.5, t):.1f} a second over all. Pauses: " + (" ".join(f"{a:.2f} ({g:.2f} s)" for a, g in gaps) or "none"), "", " ".join(f"[{q['start']:.2f}] {q['text']}" for q in V)]
    if E: L += ["", "## Sound", "", f"{E['loud']:.1f} LUFS, bass {E['bass']:+.0f} dB and treble {E['treble']:+.0f} dB beside the middle. {len(E['hits'])} sudden sounds, {len(E['hits']) / (n / FPS):.1f} a second (syllables count too):", " ".join(f"{t:.2f}" for t, _ in E["hits"])]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); p = os.path.join(out, "spec.md")
    if not os.path.isfile(p): open(p, "w", encoding="utf-8").write("# Spec: seen, not guessed. Numbers and times, never \"smooth\" or \"dynamic\".\n\n" + "".join(f"## {a}\n<!-- {b} -->\n\n\n" for a, b in SPEC))
    return f"{name}: {n / FPS:.1f} s, {len(Q)} scenes, {len(J)} joins, {len(A)} arrivals -> {out}"
def check(d):
    p = os.path.join(d, "spec.md"); t = open(p, encoding="utf-8-sig").read(); J = open(os.path.join(d, "report.md"), encoding="utf-8").read(); n = int(re.search(r"(\d+) joins", J)[1]); bad = []
    for a, b in SPEC:
        m = re.search(rf"^## {re.escape(a)}\n(.*?)(?=^## |\Z)", t, re.S | re.M); s = re.sub(r"<!--.*?-->", "", m[1], flags=re.S).strip() if m else ""
        if len(s) < 25: bad.append(f"{a}: {b}")
        elif a in ("Letters", "Glow", "Arrival of words", "Joins", "Figure", "Camera", "Hardest three seconds") and not re.search(r"\d", s): bad.append(f"{a}: no number in it")
        elif a == "Joins" and len(re.findall(r"\d+\.\d+", s)) < min(n, 12): bad.append(f"Joins: the report has {n}, name each one with its time")
    if bad: sys.exit("NOT COMPLETE, do not build yet:\n  " + "\n  ".join(bad))
    print("The spec is complete. Now the hardest three seconds, nothing else, then --against.")
def against(ref, our, start):
    out = os.path.join(os.path.dirname(os.path.abspath(our)), os.path.splitext(os.path.basename(our))[0] + "-against"); os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(4) as X: a, b, sa, sb = X.submit(film, ref), X.submit(film, our), X.submit(rates, ref), X.submit(rates, our); A, B, sa, sb = a.result(), b.result(), sa.result(), sb.result()
    o = round(start * FPS); n = min(len(A["T"]) - o, len(B["T"])); F = []; say = lambda size, t, what, fix: F.append((size, t, what, fix))
    if n < 15: sys.exit("The two do not overlap: check --from.")
    if not start and abs(len(A["T"]) - len(B["T"])) > 6: print(f"Note: lengths differ, {len(A['T']) / FPS:.2f} and {len(B['T']) / FPS:.2f} s. A short test needs --from.")
    for a, b in scenes(A):
        a, b = max(a, o), min(b, o + n)
        if b - a < 10: continue
        p, q = slice(a, b), slice(a - o, b - o); t = f"{a / FPS:.2f}-{b / FPS:.2f}"; med = lambda v: float(np.nanmedian(v)) if np.isfinite(v).any() else np.nan
        de = float(np.sqrt(((A["grid"][p] - B["grid"][q]) ** 2).sum(-1)).mean())
        if de > 9: say(de / 9, t, f"colours or light are off by {de:.0f} (under 9 is near)", "ground, light, vignette")
        x, y = A["detail"][p].mean(0).ravel(), B["detail"][q].mean(0).ravel(); r = float(np.corrcoef(x, y)[0, 1]) if x.std() > .1 and y.std() > .1 else 1
        if r < .8: say(1 + 2 * (.8 - r), t, f"things stand elsewhere or have another size (likeness {max(0, r):.2f}, wanted .80)", "size and place of words and figure")
        x, y = med(A["sharp"][p]), med(B["sharp"][q])
        if y > 1.3 * x or y < .72 * x: say(abs(np.log2(y / x)) * 2, t, f"edges are {'harder' if y > x else 'softer'} than theirs ({y:.2f}, theirs {x:.2f})", "blur, bloom, weight of the letters")
        elif (k := med(B["fine"][q]) / max(.02, med(A["fine"][p]))) > 1.2: say(k, t, f"letters and edges are crisper than theirs ({k:.2f} times)", "a trace of blur, bloom, less sharpening")
        x, y = med(A["glow"][p]), med(B["glow"][q])
        if np.isfinite(x) and np.isfinite(y) and abs(x - y) > max(4, .3 * x): say(abs(x - y) / 5, t, f"{'less' if y < x else 'more'} glow than theirs ({y:.0f}, theirs {x:.0f})", "glow round bright letters and lights")
        x, y = A["diff"][p], B["diff"][q]; k = np.ones(3) / 3; u, v = np.convolve(x, k, "same"), np.convolve(y, k, "same")
        if x.mean() > .4 and not .6 < y.mean() / x.mean() < 1.65: say(abs(np.log2(max(.05, y.mean()) / x.mean())) * 1.5, t, f"moves {y.mean() / x.mean():.1f} times as much as theirs", "distances, how many things move, dead moments")
    x, y = A["diff"][o:o + n], B["diff"][:n]; L = range(-9, 10); near = lambda s: np.convolve(s, np.ones(3) / 3, "same")
    for a in range(0, max(1, n - 44), 45):                                     # timing: the same changes, a few frames early or late?
        u = near(x)[a:a + 60]; c = [np.corrcoef(u, near(np.pad(y, 9, mode="edge"))[a + 9 + d:a + 9 + d + len(u)])[0, 1] if u.std() > .2 and a + 9 + d + len(u) <= n + 18 else -1 for d in L]; k = int(np.argmax(c)); d = L[k]
        if abs(d) >= 3 and c[k] > .5 and c[k] > c[9] + .1: say(abs(d) / 2, f"{(a + o) / FPS:.2f}-{(a + o + len(u)) / FPS:.2f}", f"everything comes {abs(d)} frames too {'late' if d > 0 else 'early'}", "start times")
        elif u.std() > .8 and max(c) < .45: say(1.6, f"{(a + o) / FPS:.2f}-{(a + o + len(u)) / FPS:.2f}", "another rhythm: things do not arrive when theirs do", "start times of words and things, arrivals_*.jpg")
    for j in A["joins"]:
        i = j[0] + j[1] // 2 - o
        if not 6 < i < n - 6: continue
        m = [q for q in B["joins"] if abs(q[0] + q[1] // 2 - i) < 9]; t = f"{(i + o) / FPS:.2f}"; s, r = blur(A, i + o), blur(B, i)
        if j[2] != "BARE" and any(q[2] == "BARE" for q in m): say(3, t, "a hard cut where theirs melts or is carried", "join: something goes across, blur as glue")
        elif not m and B["diff"][max(0, i - 6):i + 7].max() < .4 * A["diff"][max(0, i + o - 6):i + o + 7].max(): say(1.5, t, "their change of scene is hardly there in ours", "join")
        if s >= 4 and r < .4 * s: say(1.8, t, f"their join is soft for {s} frames, ours for {r}", "blur of the old and the new scene")
    a, b = sa[o:o + len(sb)], sb[:len(sa) - o]; m = min(len(a), len(b)); near = np.array([a[max(0, i - 9):i + 10].max(0) for i in range(m)]); hot = ((b[:m] >= .22) & (b[:m] - near >= .12)).sum((1, 2)); last = -99    # only where ours turns to and fro and theirs does not
    for i in np.where((hot >= 2) & (np.convolve(hot >= 2, np.ones(5), "same") >= 3))[0]:
        if i - last > 20: say(3, f"{(i + o) / FPS:.1f}", "ours shakes, theirs does not" + (" (the whole picture)" if hot[i:i + 12].max() >= 10 else " (one part of the picture)"), "camera and figure on eased paths; python shake.py says where")
        last = i
    P, Q = ear(ref), ear(our)
    if P and Q:
        if abs(P["loud"] - Q["loud"]) > 3: say(1.2, "all", f"loudness {Q['loud']:.0f} LUFS, theirs {P['loud']:.0f}", "mix")
        inn = [h for h in P["hits"] if start <= h[0] < start + n / FPS]; got = [h for h in inn if any(abs(h[0] - start - q[0]) < .1 for q in Q["hits"])]; x, y = len(inn), len([q for q in Q["hits"] if q[0] < n / FPS])
        if x >= 6 and y < .65 * x: say(2, "all", f"{y} sudden sounds, theirs {x}: too few or too faint. Missing at " + " ".join(f"{h[0]:.2f}" for h in inn if h not in got)[:120], "effects, sound.py heard")
        for q in ("bass", "treble"):
            if abs(P[q] - Q[q]) > 6: say(1, "all", f"{q} is {abs(P[q] - Q[q]):.0f} dB {'weaker' if Q[q] < P[q] else 'stronger'}", "effects, voice")
    elif P: print("Ours has no sound yet: sound was not compared.")
    F.sort(key=lambda f: -f[0]); w = 170; tall = A["size"][1] > A["size"][0]; w = w if tall else 300; cols = 10 if tall else 6; m = max(cols, min(40 if tall else 24, n // 8)); ix = [round((k + .5) * n / m) for k in range(m)]; rows = []
    for k in range(0, len(ix), cols):
        for S, d, who in ((A, o, "theirs"), (B, 0, "ours")): r = [put(cv2.resize(small(S["T"][i + d], w), (w, round(w * A["T"][0].shape[0] / W))), f"{who} {(i + o) / FPS:.2f}") for i in ix[k:k + cols]]; rows.append(np.hstack(r))
    pages(out, "side", rows, 4); print("\n".join([f"{len(F)} differences, worst first:"] + [f"  {t:>12}  {what}.  -> {fix}" for _, t, what, fix in F]) if F else "Nothing measurable differs."); print(f"Now look at side_*.jpg in {out}: letters, faces and pictures no number can judge. What is different on purpose may stay.")
    json.dump([dict(size=round(float(s), 1), at=t, what=q, fix=f) for s, t, q, f in F], open(os.path.join(out, "differences.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); return len(F)
if __name__ == "__main__":
    if sys.argv[1:2] == ["--part"]:
        k, f, out = sys.argv[2:5]; spoken(f, out) if k == "words" else json.dump(trembles(f), open(os.path.join(out, "shake.json"), "w", encoding="utf-8")); sys.exit()
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument("films", nargs="*"); P.add_argument("--against"); P.add_argument("--from", dest="start", type=float, default=0); P.add_argument("--check"); P.add_argument("--out"); a = P.parse_args()
    if a.check: check(a.check); sys.exit()
    if not a.films: P.error("a film is needed")
    if miss := [f for f in a.films + ([a.against] if a.against else []) if not os.path.isfile(f)]: sys.exit("Not found: " + ", ".join(miss))
    if a.against: against(a.films[0], a.against, a.start); sys.exit()
    with ProcessPoolExecutor(min(3, len(a.films))) as X: [print(r, flush=True) for r in X.map(xray, a.films, [a.out] * len(a.films))]
    print("Look at EVERY picture there, fill in spec.md, then --check.")
