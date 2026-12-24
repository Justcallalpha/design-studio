"""Find and cut clips from a long video, or clean up one raw clip. Everything stays on this computer.

  python clips.py read talk.mp4 [--from 20:00 --to 30:00] [--lang ur] [--model medium]
        writes talk_clips/transcript.txt (numbered sentences) and words.json. Stop it any time;
        the same command carries on where it stopped.
  python clips.py cut talk.mp4 --picks picks.json [--out DIR] [--shape vertical|original|square]
        picks.json: [{"name": "Why he quit", "why": "strong first line", "parts": ["s41-s43", "s30-s38"]}]
        A part is sentences from transcript.txt ("s30-s38", "s41") or times ([812.4, 840], ["13:32", "14:00"]).
        Parts play in the order written. "focus": 0.3 fixes the frame at 30% from the left instead of following the person.
  python clips.py tidy raw.mp4 --out clip.mp4 [--drop s3,s7]
        one raw clip: long silences and "um" out, repeated takes reported, ready for the editor

Beside every clip: NAME.words.json, the words with their times in the new clip.
More: --max-pause 0.45  --keep-fillers  --fillers "matlab,you know" (also remove these)  --shape original
Needs once:  python -m pip install faster-whisper opencv-python numpy imageio-ffmpeg onnxruntime
"""
import plain
import argparse, difflib, glob, hashlib, json, os, re, shutil, subprocess, sys, time, wave
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; R = 48000; HOP = .01
FILLERS = set("um umm ummm uh uhh uhm erm hmm hmmm mmm امم اممم ہمم हम्म उम्म उम".split())
SIZES = dict(vertical=(1080, 1920), square=(1080, 1080))

def ffmpeg():
    f = os.environ.get("HYPERFRAMES_FFMPEG_PATH") or shutil.which("ffmpeg")
    if f: return f
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: sys.exit("FFmpeg is missing. Run:  python -m pip install imageio-ffmpeg")
def cmd(*a): return [ffmpeg(), "-hide_banner", "-nostdin", *map(str, a)]
def run(*a): return subprocess.run(cmd(*a), capture_output=True)
def info(path):
    if not os.path.isfile(path): sys.exit(f"File not found: {path}")
    t = run("-i", path).stderr.decode(errors="replace"); d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    if not d: sys.exit(f"This is not a video that can be read: {path}")
    v = re.search(r"Stream .*Video: .*", t); v = v[0] if v else ""
    return dict(dur=int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), video=bool(v), audio=" Audio: " in t, hdr="hlg" if "arib-std-b67" in v else "pq" if "smpte2084" in v else "", tagged=bool(re.search(r"bt709|bt2020|smpte170m|bt470bg", v)))
def secs(x):
    if isinstance(x, (int, float)): return float(x)
    try: return sum(float(p) * 60 ** i for i, p in enumerate(reversed(str(x).strip().split(":"))))
    except ValueError: sys.exit(f"'{x}' is not a time. Write 95, 1:35 or 1:02:35.")
def clock(t): return f"{int(t // 3600)}:{int(t // 60 % 60):02}:{t % 60:04.1f}"
def save(path, data):  # whole file or nothing, so a stop in the middle never leaves a broken one
    with open(path + ".tmp", "w", encoding="utf-8") as f: f.write(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1))
    os.replace(path + ".tmp", path)
def home(video): return os.path.splitext(os.path.abspath(video))[0] + "_clips"

# ---------- read
def levels(x, rate, hop=HOP):  # dB for every hop, a minute at a time
    n = int(rate * hop); out = []
    for i in range(0, len(x) - n + 1, n * 6000):
        b = np.asarray(x[i:i + n * 6000]).astype("float32"); b = b[:len(b) // n * n].reshape(-1, n); out.append(20 * np.log10(np.sqrt((b ** 2).mean(1)) / 32768 + 1e-6))
    return np.concatenate(out) if out else np.zeros(1) - 120
def pcm(video, a, b, path):
    if not os.path.isfile(path):
        p = run("-v", "error", "-y", "-ss", a, "-t", b - a, "-i", video, "-vn", "-ac", 1, "-ar", 16000, "-af", "aresample=async=1:first_pts=0", "-f", "s16le", path + ".tmp")
        if p.returncode or not os.path.getsize(path + ".tmp"): sys.exit("No sound could be read: " + p.stderr.decode(errors="replace")[:300])
        os.replace(path + ".tmp", path)
    return np.memmap(path, "<i2", "r")
def key(video, *more): s = os.stat(video); return hashlib.md5(repr((s.st_size, int(s.st_mtime), *more)).encode()).hexdigest()[:10]
def shots(video, a, b):  # picture changes, from key frames only: quick even for hours, so a few are missed
    p = subprocess.run(cmd("-skip_frame", "nokey", "-copyts", "-ss", a, "-t", b - a, "-i", video, "-an", "-vf", "scale=32:32:flags=area,format=gray,showinfo", "-fps_mode", "passthrough", "-f", "rawvideo", "-"), capture_output=True)
    t = [float(x) for x in re.findall(r"pts_time:\s*(-?[\d.]+)", p.stderr.decode(errors="replace"))]; f = np.frombuffer(p.stdout, np.uint8); f = f[:len(f) // 1024 * 1024].reshape(-1, 1024).astype(float); n = min(len(t), len(f))
    return [t[i] for i in range(1, n) if np.abs(f[i] - f[i - 1]).mean() > 22]
def sentences(words):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w); gap = words[i + 1]["start"] - w["end"] if i + 1 < len(words) else 9
        if re.search(r"[.?!۔؟।]$", w["text"]) and not re.fullmatch(r"\d+\.|\w\.", w["text"]) or gap > .8 or len(cur) >= 40 or len(cur) >= 24 and gap > .25: out.append(cur); cur = []
    return out + ([cur] if cur else [])
def read(video, a=0, b=None, lang=None, model="small", threads=6, quiet=False):
    v = info(video)
    if not v["audio"]: sys.exit("This video has no sound, so there are no words to find.")
    b = min(b or v["dur"], v["dur"])
    if a >= b: sys.exit(f"--from must be before --to, and inside the video ({clock(v['dur'])}).")
    folder = home(video); k = key(video, round(a, 1), round(b, 1), lang, model); part = os.path.join(folder, "parts_" + k); os.makedirs(part, exist_ok=True)
    x = pcm(video, a, b, os.path.join(part, "sound.pcm")); lv = levels(x, 16000); plan = [0]; n = len(x) / 16000
    smooth = np.convolve(lv, np.ones(40) / 40, "same")
    while n - plan[-1] > 150: i = int((plan[-1] + 80) / HOP); plan.append((i + int(smooth[i:int((plan[-1] + 130) / HOP)].argmin())) * HOP)
    plan.append(n); files = [os.path.join(part, f"{i:04}.json") for i in range(len(plan) - 1)]; todo = [i for i, f in enumerate(files) if not os.path.isfile(f)]
    lf = os.path.join(part, "language.txt"); lang = lang or (open(lf).read() if os.path.isfile(lf) else None)
    if todo:
        if len(todo) < len(files): print(f"Carrying on: {len(files) - len(todo)} of {len(files)} pieces were already done.")
        try: from faster_whisper import WhisperModel
        except ImportError: sys.exit("Run this once first:  python -m pip install faster-whisper")
        m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=threads); t0 = time.time(); did = 0
        for i in todo:
            y = np.asarray(x[int(plan[i] * 16000):int(plan[i + 1] * 16000)]).astype("float32") / 32768
            seg, inf = m.transcribe(y, language=lang, word_timestamps=True, vad_filter=True, beam_size=5, condition_on_previous_text=False)
            w = []
            for q in (q for s in seg for q in s.words):
                if w and q.word.startswith("-"): w[-1]["text"] += q.word.strip(); w[-1]["end"] = round(a + plan[i] + q.end, 3)  # "90" "-day" is one word
                else: w.append({"text": q.word.strip(), "start": round(a + plan[i] + q.start, 3), "end": round(a + plan[i] + q.end, 3)})
            if not lang and w: lang = inf.language; save(lf, lang)
            save(files[i], w); did += plan[i + 1] - plan[i]; sp = did / (time.time() - t0); left = sum(plan[j + 1] - plan[j] for j in todo if j > i)
            print(f"  {clock(a + plan[i + 1])} of {clock(b)} read, {sp:.1f}x real time" + (f", about {left / sp / 60:.0f} min left" if left else ""))
    words = [w for f in files for w in json.load(open(f, encoding="utf-8")) if w["text"]]
    if not words: sys.exit("No words were heard. If someone does speak, name the language with --lang (en, ur, hi) or use --model medium.")
    sf = os.path.join(part, "shots.json")
    if not os.path.isfile(sf): save(sf, shots(video, a, b) if v["video"] else [])
    cut = json.load(open(sf)); ss = sentences(words); lo, hi = np.percentile(lv, 10), np.percentile(lv, 90); lines = []
    at = lambda s, e: lv[int((s - a) / HOP):max(int((s - a) / HOP) + 1, int((e - a) / HOP))]
    loud = [float(np.percentile(at(s[0]["start"], s[-1]["end"]), 80)) if len(at(s[0]["start"], s[-1]["end"])) else lo for s in ss]
    for i, s in enumerate(ss):
        t0, t1 = s[0]["start"], s[-1]["end"]; end = ss[i + 1][0]["start"] if i + 1 < len(ss) else b; gap = end - t1; note = []
        if gap > .7: note.append(f"pause {gap:.1f}"); g = at(t1 + .2, end - .1); note += ["sound without words: laugh, music or an unheard word"] if len(g) > 50 and np.median(g) > lo + .55 * (hi - lo) else []
        if loud[i] - np.median(loud[max(0, i - 8):i + 9]) > 4: note.append("louder")
        if any(t0 - .3 <= c < end - .3 for c in cut): note.append("picture changes")
        lines.append(f"s{i + 1} {clock(t0)}-{clock(t1)} {' '.join(w['text'] for w in s)}" + (f"  [{'; '.join(note)}]" if note else ""))
    save(os.path.join(folder, "words.json"), words)
    save(os.path.join(folder, "read.json"), dict(video=os.path.abspath(video), key=key(video), start=a, end=b, lang=lang, model=model, part=part, sentences=[[s[0]["start"], s[-1]["end"]] for s in ss], shots=cut))
    save(os.path.join(folder, "transcript.txt"), f"{os.path.basename(video)}, {clock(a)} to {clock(b)}, language {lang}, {len(ss)} sentences\n" + "\n".join(lines) + "\n")
    if not quiet: print(f"{len(words)} words, {len(ss)} sentences, language {lang}.\nRead this: {os.path.join(folder, 'transcript.txt')}")
    return folder

# ---------- what stays
class Sound:  # loudness of the part that was read, and where it is quiet
    def __init__(s, r):
        s.a = r["start"]; s.lv = levels(np.memmap(os.path.join(r["part"], "sound.pcm"), "<i2", "r"), 16000); lo, hi = np.percentile(s.lv, 8), np.percentile(s.lv, 90)
        s.hi = hi; s.thr = min(lo + .35 * (hi - lo), hi - 14) if hi - lo > 14 else lo - 1; s.steady = hi - lo <= 14
    def i(s, t): return min(len(s.lv) - 1, max(0, int((t - s.a) / HOP)))
    def low(s, t0, t1):  # quietest moment between two times
        i, j = s.i(t0), s.i(t1)
        if j <= i: return (t0 + t1) / 2, 0.0
        q = np.convolve(np.pad(s.lv[i:j + 1], 1, "edge"), np.ones(3) / 3, "valid"); n = int(q.argmin()); return s.a + (i + n + .5) * HOP, float(q[n])
    def quiet(s, t0, t1):  # quiet stretches between two times
        i, j = s.i(t0), s.i(t1); q = np.concatenate([[0], (s.lv[i:j] < s.thr).astype(int), [0]]); d = np.diff(q)
        return [(s.a + (i + p) * HOP, s.a + (i + e) * HOP) for p, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))]
bare = lambda t: re.sub(r"[^\w]+", "", t.lower())
def keep(part, words, snd, a, log):
    """[start, end] -> the stretches that stay, never cutting into a word"""
    t0, t1 = part; w = [i for i, x in enumerate(words) if (x["start"] + x["end"]) / 2 >= t0 - .02 and (x["start"] + x["end"]) / 2 <= t1 + .02]
    if not w: return []
    mid = lambda p, q: (words[p]["end"] + words[q]["start"]) / 2
    def edge(i, j, first):  # the cut between word i and its neighbour j outside the clip
        W = words[i]; room = .5 if first else .6; slip = min(.06, (W["end"] - W["start"]) * .3); near = W["start"] if first else W["end"]; past = min(.08, (words[j]["end"] - words[j]["start"]) * .3) if j is not None else 0
        lim = (max(near - room, mid(j, i) - past) if j is not None else near - room) if first else (min(near + room, mid(i, j) + past) if j is not None else near + room)
        span = (lim, near + slip) if first else (near - slip, lim); q = [z for z in snd.quiet(*span) if z[1] - z[0] >= .03]
        if q: z = q[-1] if first else q[0]; return max(z[0], z[1] - .1) if first else min(z[1], z[0] + .14)
        return snd.low(*span)[0]
    s = max(snd.a, edge(w[0], w[0] - 1 if w[0] else None, True)); e = edge(w[-1], w[-1] + 1 if w[-1] + 1 < len(words) else None, False); out = []
    drop = []; fill = FILLERS | {bare(x) for x in (a.fillers or "").split(",") if bare(x) and " " not in x.strip()}; pairs = [[bare(y) for y in x.split()] for x in (a.fillers or "").split(",") if " " in x.strip()]
    if not a.keep_fillers:
        n = 0
        while n < len(w):
            m = 1 if bare(words[w[n]]["text"]) in fill else next((len(p) for p in pairs if [bare(words[i]["text"]) for i in w[n:n + len(p)]] == p), 0)
            if m:
                i, j = w[n], w[n + m - 1]; l = snd.low(words[i - 1]["end"] - .05, words[i]["start"] + .05) if n else (s, -99); r = snd.low(words[j]["end"] - .05, words[j + 1]["start"] + .05) if n + m < len(w) else (e, -99); said = " ".join(words[q]["text"] for q in w[n:n + m])
                if max(l[1], r[1]) < snd.hi - 9: drop.append((l[0], r[0])); log["fillers"].append(f"{said} {clock(words[i]['start'])}")
                else: log["stuck"].append(f"{said} {clock(words[i]['start'])}")  # joined to the next word: a cut would be heard
            n += max(1, m)
    for i, j in zip(w, w[1:]):
        for q0, q1 in snd.quiet(words[i]["end"] - .15, words[j]["start"] + .15):
            if q1 - q0 > a.max_pause: drop.append((q0 + .14, q1 - .1)); log["silence"] += q1 - q0 - .24
    at = s
    for q0, q1 in sorted(drop):
        if q0 - at >= .1: out.append([at, q0])
        at = max(at, q1)
    if e - at >= .1: out.append([at, e])
    return out
def takes(words):  # the same line said twice, close together
    ss = [[bare(w["text"]) for w in s] for s in sentences(words)]; out = []
    for i, s in enumerate(ss):
        for j in range(i + 1, min(i + 6, len(ss))):
            n = min(len(s), len(ss[j]))
            if n >= 4 and (difflib.SequenceMatcher(None, s, ss[j]).ratio() > .72 or s[:4] == ss[j][:4]): out.append((i, j)); break
    return out

# ---------- the frame
def size(video, vf):
    p = run("-v", "error", "-i", video, "-frames:v", 1, "-vf", vf, "-c:v", "ppm", "-f", "image2pipe", "-").stdout; m = re.match(rb"P6\s+(\d+)\s+(\d+)", p)
    return (int(m[1]), int(m[2])) if m else sys.exit("The picture could not be read.")
def person():
    try: import onnxruntime as ort
    except ImportError: print("  onnxruntime is missing, so the frame stays in the middle. Install it: python -m pip install onnxruntime"); return None
    p = os.path.join(os.path.expanduser("~"), ".u2net", "u2net_human_seg.onnx")
    if not os.path.isfile(p):  # cutout.py knows where the model comes from and checks it
        import cv2, tempfile
        with tempfile.TemporaryDirectory() as d:
            cv2.imencode(".png", np.full((320, 320, 3), 128, np.uint8))[1].tofile(d + "/a.png"); print("  Getting the person finder once (168 MB) ..."); subprocess.run([sys.executable, os.path.join(HERE, "cutout.py"), d + "/a.png", d + "/b.png"], capture_output=True)
        if not os.path.isfile(p): print("  The person finder could not be downloaded; the frame stays in the middle."); return None
    o = ort.SessionOptions(); o.intra_op_num_threads = 6; return ort.InferenceSession(p, o, providers=["CPUExecutionProvider"])
def head(net, rgb, last):  # middle of the head (0-1, 0-1) and its height, from the person's outline; works from the side and from behind too
    import cv2
    x = cv2.resize(rgb, (320, 320), interpolation=cv2.INTER_AREA).astype("float32"); x = (x / max(x.max(), 1) - [.485, .456, .406]) / [.229, .224, .225]
    m = net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype("float32")})[0][0, 0]
    if m.max() < .3: return None, 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > .5).astype("uint8")); big = [i for i in range(1, n) if st[i][4] > 900 and st[i][4] > .2 * st[1:, 4].max()]
    if not big: return None, 0
    def top(i):
        ys, xs = np.nonzero(lab == i); y0 = np.percentile(ys, .5); h = ys.max() - y0; k = ys < y0 + max(8, min(.16 * h, 60)); return (float(np.median(xs[k])) + .5) / 320, (float(y0 + max(8, min(.1 * h, 40)))) / 320
    c = [(top(i), st[i][4]) for i in big]; best = min(c, key=lambda q: abs(q[0][0] - last[0]) - .15 * q[1] / st[1:, 4].max()) if last else max(c, key=lambda q: q[1]); return best[0], len(big)
def camera(ts, ps, half, jumps):
    """a tripod, not a drone: stay still until the head has really left the middle, then one soft move"""
    n = len(ts); path = np.zeros(n); runs = np.split(np.arange(n), [i for i in range(1, n) if any(ts[i - 1] < j <= ts[i] for j in jumps)])
    for r in runs:
        if not len(r): continue
        p = ps[r]; p = np.array([np.median(p[max(0, i - 1):i + 2]) for i in range(len(p))]); cam = np.zeros(len(r)); i = 0; hold = float(np.median(p[:4]))
        while i < len(r):
            if abs(p[i] - hold) > half * .3 and all(abs(q - hold) > half * .22 for q in p[i:i + 2]):
                new = float(np.median(p[i + 1:i + 5])) if i + 1 < len(p) else float(p[i]); j0 = max(0, i - 1); m = min(len(r), j0 + 4); u = np.arange(m - j0) / 3; cam[j0:m] = hold + (new - hold) * (u * u * (3 - 2 * u)); hold = new; i = max(m, i + 1); cam[m:] = hold; continue
            cam[i] = hold; i += 1
        path[r] = cam
    return path
def export(video, v, parts, out, shape, focus, cuts, net):
    """parts: frame-exact stretches [(first frame, last frame)] counted in 1/30 s of the source"""
    import cv2
    vf = "scale=iw*sar:ih,setsar=1"
    # Phone HDR (HLG) is made so that its curve can be read as a normal one: skin stays bright and natural. Tone mapping it turned skin dark and pink neon. PQ has no such curve and is tone mapped after its colours fit.
    if v["hdr"]: vf = ("zscale=pin=bt2020:tin=bt2020-10:min=bt2020nc:p=bt709:t=bt709:m=bt709:r=tv" if v["hdr"] == "hlg" else "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=2,zscale=t=bt709:m=bt709:r=tv") + ",format=yuv420p," + vf
    W, H = size(video, vf); tag = "" if v["tagged"] or H < 720 else ":in_color_matrix=bt709"
    if shape == "original": ow, oh = W // 2 * 2, H // 2 * 2
    else: ow, oh = SIZES[shape]
    s = max(ow / W, oh / H); cw, ch = ow / s, oh / s; same = W - cw < W * .02 and H - ch < H * .02; note = ""
    total = sum(e - b for b, e in parts); tmp = out + ".tmp.mp4"; wav = out + ".tmp.wav"
    with wave.open(wav, "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); n = int(.008 * R); ramp = np.linspace(0, 1, n)[:, None]
        for b, e in parts:
            need = (e - b) * R // FPS; y = np.zeros((need, 2))
            if v["audio"]: d = np.frombuffer(run("-v", "error", "-ss", f"{b / FPS:.6f}", "-t", f"{(e - b) / FPS + .1:.6f}", "-i", video, "-vn", "-ac", 2, "-ar", R, "-af", "aresample=async=1:first_pts=0", "-f", "s16le", "-").stdout, "<i2").reshape(-1, 2)[:need]; y[:len(d)] = d
            y[:n] *= ramp; y[-n:] *= ramp[::-1]; f.writeframes(y.astype("<i2").tobytes())
    enc = subprocess.Popen(cmd("-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{ow}x{oh}", "-r", FPS, "-i", "pipe:0", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", 16, "-g", FPS, "-threads", 6,
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total / FPS:.6f}", tmp), stdin=subprocess.PIPE)
    groups = []  # neighbours are read in one go
    for b, e in parts:
        if groups and 0 <= b - groups[-1][-1][1] < 8 * FPS: groups[-1].append((b, e))
        else: groups.append([(b, e)])
    done = 0; many = 0; seen = 0; asked = 0; out_of = 0
    for g in groups:
        b0, e0 = g[0][0], g[-1][1]; ts = np.arange(b0, e0 + FPS // 2, FPS // 2) / FPS; cx = np.full(len(ts), (focus if focus is not None else .5) * W); cy = np.full(len(ts), H / 2)
        if not same and focus is None and net:
            d = subprocess.run(cmd("-v", "error", "-ss", f"{b0 / FPS:.6f}", "-t", f"{(e0 - b0) / FPS + .6:.6f}", "-i", video, "-an", "-vf", vf + ",fps=2,scale=320:320:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"), capture_output=True).stdout
            fr = np.frombuffer(d, np.uint8); fr = fr[:len(fr) // 307200 * 307200].reshape(-1, 320, 320, 3); last = None; px = np.full(len(ts), np.nan); py = px.copy(); live = [any(b - 8 <= t * FPS < e + 8 for b, e in g) for t in ts]
            for i in range(min(len(ts), len(fr))):
                if not live[i]: continue
                if any(ts[i - 1] < c <= ts[i] for c in cuts) and i: last = None
                h, k = head(net, fr[i], last); asked += 1; many += k > 1
                if h: seen += 1; last = h; px[i], py[i] = h[0] * W, h[1] * H
            ok = ~np.isnan(px)
            if ok.any():
                idx = np.arange(len(ts)); near = np.abs(idx[:, None] - idx[ok][None]).argmin(1); px, py = px[ok][near], py[ok][near]; jumps = cuts + [b / FPS for (_, p), (b, _) in zip(g, g[1:]) if b - p > FPS]
                cx = camera(ts, px, cw / 2, jumps); cy = camera(ts, py, ch / 2, jumps) + ch * .12; out_of += int((np.abs(px - np.clip(cx, cw / 2, W - cw / 2)) > cw * .42)[np.array(live)].sum())
        cx = np.clip(cx, cw / 2, W - cw / 2); cy = np.clip(cy, ch / 2, H - ch / 2)
        dec = subprocess.Popen(cmd("-v", "error", "-ss", f"{b0 / FPS:.6f}", "-t", f"{(e0 - b0) / FPS + .5:.6f}", "-i", video, "-an", "-vf", f"fps={FPS}:start_time=0,{vf},scale={W}:{H}{tag}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"), stdout=subprocess.PIPE, bufsize=W * H * 3); img = None
        for i in range(b0, e0):
            d = dec.stdout.read(W * H * 3)
            if len(d) == W * H * 3: img = np.frombuffer(d, np.uint8).reshape(H, W, 3)
            elif img is None: enc.kill(); sys.exit(f"No picture at {clock(i / FPS)}.")
            if not any(b <= i < e for b, e in g): continue
            if (ow, oh) == (W, H): enc.stdin.write(img.tobytes())
            else:
                t = i / FPS; j = np.searchsorted(ts, t, "right") - 1; step = any(ts[j] < c <= ts[min(j + 1, len(ts) - 1)] for c in cuts); X, Y = ((cx[j if t < next((c for c in cuts if ts[j] < c), 9e9) else min(j + 1, len(ts) - 1)], cy[j]) if step else (np.interp(t, ts, cx), np.interp(t, ts, cy)))
                M = np.float32([[1 / s, 0, X - cw / 2 + .5 / s - .5], [0, 1 / s, Y - ch / 2 + .5 / s - .5]]); enc.stdin.write(cv2.warpAffine(img, M, (ow, oh), flags=(cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC) | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).tobytes())
            done += 1
        dec.kill(); dec.wait()
    enc.stdin.close(); enc.wait(); os.remove(wav)
    if enc.returncode or done != total: sys.exit(f"The clip could not be written ({done} of {total} frames).")
    os.replace(tmp, out)
    if not same and focus is None:
        if not net or not seen: note = "no person found, so the frame is in the middle"
        elif many > asked * .3: note = "more than one person: look at who is in the frame; \"focus\": 0-1 in picks.json fixes it by hand"
        elif out_of > max(1, asked * .05): note = f"the head is near the edge in {out_of} of {asked} checks: look at it"
    return note

# ---------- cut and tidy
def cut(a, picks, out, one=None):
    folder = home(a.video); rj = os.path.join(folder, "read.json")
    if not os.path.isfile(rj) or json.load(open(rj, encoding="utf-8"))["key"] != key(a.video): sys.exit(f"Read the video first:  python clips.py read \"{a.video}\"")
    r = json.load(open(rj, encoding="utf-8")); words = json.load(open(os.path.join(folder, "words.json"), encoding="utf-8")); snd = Sound(r); v = info(a.video); ss = r["sentences"]; done = []
    if not v["video"]: sys.exit("This file has no picture.")
    def times(p, who):
        if isinstance(p, str):
            m = re.fullmatch(r"\s*s(\d+)(?:\s*-\s*s?(\d+))?\s*", p)
            if not m: sys.exit(f"{who}: '{p}' is not a part. Write \"s12-s18\" or [812.4, 840].")
            i, j = int(m[1]), int(m[2] or m[1])
            if not 1 <= i <= j <= len(ss): sys.exit(f"{who}: {p} is not in the transcript (s1 to s{len(ss)}).")
            return [ss[i - 1][0], ss[j - 1][1]]
        try: t = [secs(p[0]), secs(p[1])]
        except (TypeError, IndexError, KeyError): sys.exit(f"{who}: '{p}' is not a part. Write \"s12-s18\" or [812.4, 840].")
        if not t[0] < t[1] or t[0] < r["start"] - 1 or t[1] > r["end"] + 1: sys.exit(f"{who}: {p[0]} to {p[1]} is outside what was read ({clock(r['start'])} to {clock(r['end'])}).")
        return t
    plan = []
    for i, p in enumerate(picks, 1):
        if not isinstance(p, dict) or not p.get("parts"): sys.exit(f"Pick {i} needs \"parts\".")
        f = p.get("focus")
        if f is not None and not (isinstance(f, (int, float)) and 0 <= f <= 1): sys.exit(f"Pick {i}: focus goes from 0 (left) to 1 (right).")
        plan.append((p, [times(q, f"Pick {i}") for q in p["parts"]]))
    os.makedirs(out, exist_ok=True); net = person() if a.shape != "original" and any(p.get("focus") is None for p, _ in plan) else None; used = set()
    for i, (p, parts) in enumerate(plan, 1):
        name = one or re.sub(r"[^\w]+", "-", str(p.get("name") or f"clip {i}")).strip("-")[:50] or f"clip-{i}"
        while name in used: name += "-2"
        used.add(name); path = os.path.join(out, name + ".mp4")
        if os.path.abspath(path) == os.path.abspath(a.video): sys.exit("Give the clip another name; the source is never replaced.")
        if os.path.isfile(path) and not os.path.isfile(path[:-4] + ".words.json"): sys.exit(f"{path} already exists and was not made here. Choose another name.")
        log = dict(fillers=[], stuck=[], silence=0.0); fr = []
        for q in parts:
            for s, e in keep(q, words, snd, a, log):
                b, z = round(max(0, s) * FPS), min(round(e * FPS), int(v["dur"] * FPS))
                if z - b >= 3: fr.append((b, z))
        if not fr: sys.exit(f"Pick {i} ('{name}') has no words in it.")
        print(f"{name}: {len(fr)} stretches, {sum(e - b for b, e in fr) / FPS:.1f} s ..."); note = export(a.video, v, fr, path, a.shape, p.get("focus"), r["shots"], net); new = []; at = 0
        for b, e in fr:
            for w in words:
                m = (w["start"] + w["end"]) / 2
                if b / FPS <= m < e / FPS: new.append({"text": w["text"], "start": round(max(0, w["start"] - b / FPS) + at / FPS, 3), "end": round(min(e / FPS, w["end"]) - b / FPS + at / FPS, 3)})
            at += e - b
        save(path[:-4] + ".words.json", new); save(path[:-4] + ".jumps.json", [round(sum(e - b for b, e in fr[:k]) / FPS, 3) for k in range(1, len(fr))]); done.append(dict(name=str(p.get("name") or name), file=path, seconds=round(at / FPS, 2), why=p.get("why", ""), text=" ".join(w["text"] for w in new)))
        print(f"  {path}\n  {at / FPS:.1f} s, {log['silence']:.1f} s of silence out" + (f", removed: {', '.join(log['fillers'])}" if log["fillers"] else "") + (f", left in because it is joined to the next word: {', '.join(log['stuck'])}" if log["stuck"] else "") + (f"\n  CHECK: {note}" if note else ""))
    if snd.steady: print("The background is almost as loud as the voice (music or noise), so pauses could not be shortened.")
    if not one: save(os.path.join(out, "clips.json"), done)
    return done

if __name__ == "__main__":
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest="do", required=True)
    for n in ("read", "cut", "tidy"):
        q = S.add_parser(n); q.add_argument("video")
        if n != "cut": q.add_argument("--lang"); q.add_argument("--model", default="small"); q.add_argument("--threads", type=int, default=6)
        if n == "read": q.add_argument("--from", dest="a", default=0); q.add_argument("--to", dest="b")
        else: q.add_argument("--shape", choices=["vertical", "original", "square"], default="vertical"); q.add_argument("--max-pause", type=float, default=.45); q.add_argument("--keep-fillers", action="store_true"); q.add_argument("--fillers")
        if n == "cut": q.add_argument("--picks", required=True); q.add_argument("--out")
        if n == "tidy": q.add_argument("--out", required=True); q.add_argument("--drop", default="")
    a = P.parse_args()
    if a.do == "read": read(a.video, secs(a.a), secs(a.b) if a.b else None, a.lang, a.model, a.threads)
    elif a.do == "cut":
        try: picks = json.load(open(a.picks, encoding="utf-8-sig"))
        except (OSError, ValueError) as e: sys.exit(f"{a.picks} could not be read: {e}")
        cut(a, picks if isinstance(picks, list) else [picks], a.out or home(a.video))
    else:
        if not a.out.lower().endswith(".mp4"): sys.exit("--out must end in .mp4")
        f = read(a.video, 0, None, a.lang, a.model, a.threads, True); words = json.load(open(f + "/words.json", encoding="utf-8")); n = len(sentences(words)); lines = open(f + "/transcript.txt", encoding="utf-8").read().splitlines()[1:]
        gone = {int(x.strip().lstrip("s")) for x in a.drop.split(",") if x.strip().lstrip("s").isdigit()}; stay = [i for i in range(1, n + 1) if i not in gone]; runs = []
        for i in stay:
            if runs and runs[-1][1] == i - 1: runs[-1][1] = i
            else: runs.append([i, i])
        cut(a, [{"name": "tidy", "parts": [f"s{x}-s{y}" for x, y in runs]}], os.path.dirname(os.path.abspath(a.out)), os.path.basename(a.out)[:-4])
        t = [(i, j) for i, j in takes(words) if not {i + 1, j + 1} & gone]
        if t: print("The same line may be said twice. Read these; usually the last take is the good one. Remove the others with --drop:"); [print(f"  {lines[i]}\n  {lines[j]}\n") for i, j in t]
        print(f"Sentences: {os.path.join(f, 'transcript.txt')}")
