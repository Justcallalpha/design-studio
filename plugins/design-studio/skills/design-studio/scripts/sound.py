"""The sound of a film: find the moments, make the sounds, land them on the frame, mix, measure.

  python sound.py moments film.mp4                 cuts and movements in the picture, with a picture sheet
  python sound.py mix film.mp4 cues.txt out.mp4    adds the effects; also writes the effects alone as a wav
        [--voice v.wav] [--music m.mp3] [--mute]   a voice or music to add; --mute drops the film's own sound
  python sound.py heard voice.wav effects.wav      how loud is every effect beside the voice, and where is nothing; for a mix made elsewhere (Real SFX)
  python sound.py search "glass shatter" [--get 2] public domain recordings on Openverse (needs internet, 10 searches a day)

cues.txt, one sound per line:   seconds  role  what you want  | options
  0.62  whoosh
  0.80  hit     a heavy bag dropped
  2.10  click   click/cursor              | +2dB pan=-0.3
  3.00  riser                             | dur=1.4
  4.20  object  file:found/glass.mp3      | seed=3
The time is the moment it is HEARD to land. Roles: hit logo sub riser whoosh slide pop click tick type object bed.
--world NAME (print, swiss, candy, cloth ...) is the normal way: every sound comes from one family, none is heard twice. It chooses the sounds itself: a line you chose yourself needs "| keep" at its end (file: and kit: lines are always kept).
"What you want" is plain English words, an Earshot design id (door/shut), file:PATH, or kit:NAME (sfx.py --list).
Leave it empty for the role's usual sound. Earshot makes the sounds; without it the simple built-in kit is used.
"""
import plain
import argparse, hashlib, importlib.util, json, os, re, shutil, subprocess, sys, urllib.parse, urllib.request, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = 48000
# role: (dB against the voice or music, usual Earshot sound, built-in stand-in)
ROLES = dict(hit=(-8, "title/bag", "hit"), logo=(-8, "logo/bag", "hit"), sub=(-7, "boom/deep", "sub"), riser=(-13, "rise/air", "riser"),
    whoosh=(-9, "whoosh/sweep", "whoosh"), slide=(-14, "slide/paper", "paper"), pop=(-13, "thump/appear", "pop"), click=(-14, "click/cursor", "click_002"),
    tick=(-16, "tick/key", "tick"), type=(-17, "type/mechanical", "tick"), object=(-10, None, None), bed=(-26, None, None))
# A world is the family of real things one film is allowed to sound like: big moments / movement / small touches.
# A cue without words takes the next unused sound of its world. No sound is heard twice in a film; when a list is used up the moment stays silent.
WORLDS = dict(
    studio=("book/place lock/latch cupboard/shut stapler/desk", "whoosh/airy page/turn swish/fast", "pen/cap click/trackpad tick/wood"),
    editorial=("camera/shutter book/shut key/table", "cloth/rustle whoosh/airy page/turn", "glass/tap pen/ballpoint tick/glass"),
    print=("stapler/desk book/shut typewriter/key knock/table", "paper/rip swipe/hand page/turn", "pen/ballpoint scissors/cut book/open"),
    candy=("cork/bottle ball/bounce party_popper/pop water/plop", "blow/puff swipe/hand straw/bubbles", "bubblewrap/pop pop/mouth like/twinkle"),
    swiss=("switch/panel lock/latch dial/click keyboard/space", "swipe/hand drawer/wood whoosh/airy", "toggle/up tick/wood switch/small"),
    sport=("ball/kick land/concrete dumbbell/place racket/hit", "whoosh/stick golf/swing swish/fast", "stopwatch/tick belt/buckle"),
    film=("boom/heavy door/shut camera/shutter match/light", "whoosh/low page/turn swell/air", "clock/mechanical step/pebbles key/table"),
    calm=("book/place knock/hollow drawer/wood", "cloth/rustle swipe/hand", "tap/tone open/lift tick/wood"),
    pixel=("switch/electronic keyboard/space toaster/pop", "swish/fast send/lift", "toggle/up next/step keyboard/mechanical receive/drop"),
    duo=("key/table cupboard/shut glass/cheers", "cloth/flag whoosh/airy curtain/draw", "tap/fingertip plate/ceramic pen/cap"),
    spotlight=("switch/lamp boom/heavy lighter/flick bass_drum/orchestral", "whoosh/low swell/air", "tick/metal glass/tap click/mouse"),
    mono=("typewriter/key gavel/strike camera/shutter", "page/turn book/open", "clock/mechanical pen/ballpoint lock/latch"),
    comic=("ball/kick record/scratch party_popper/pop door/knock", "whip/swish paper/ball golf/swing", "pop/mouth toy/squeak bubblewrap/pop"),
    cloth=("zipper/jacket belt/buckle camera/shutter book/place", "cloth/rustle whoosh/airy cloth/flag curtain/draw", "scissors/cut leather/grab clip/snap key/table"))
BUCKET = dict(hit=0, logo=0, sub=0, object=0, whoosh=1, slide=1, riser=1, pop=2, click=2, tick=2, type=2)
LONGEST = (.9, .6, .3)   # seconds: big, movement, small; the rest fades away
MORE = (   # when the world has used its own sounds, these follow: real things first, never an animal, a voice or a joke
    "camera/shutter book/shut knock/hollow lock/latch key/table cork/bottle door/shut cupboard/shut title/bag stapler/desk plate/set land/wood gavel/strike dumbbell/place glass/set "
    "thump/book ball/kick pro_impact/short boom/short knock/wood cup/set land/grass frame_drum/deep stamp/press car_door/slam thump/soft cajon/bass pot_lid/set toaster/pop hammer/nail "
    "tom/floor book/close land/concrete slam/title pro_impact/air kick/soft chips/stack conga/muted clapperboard/clap drop/sack chest/open title/door bongo/low knock/table shutter/film cut_hit/air bag/drop",
    "whoosh/airy cloth/rustle page/turn drawer/wood swish/soft paper/page blow/puff zipper/jacket swipe/velvet cloth/flag open/drawer whoosh/sweep paper/rip curtain/draw back/leaf slide/panel swoosh/in broom/sweep "
    "flick/paper swipe/hand tape/peel whoosh/soft wings/flap cards/shuffle swish/fast sweep/noise slide/paper dash/air door/slide jump/soft swipe/glide whoosh_big/cape next/page swoosh/out golf/swing paper/crumple "
    "pass/air whoosh/cloth reverse_swell/breath swish/cane zipper/pull whoosh_fast/sleeve flick/thin close/drawer whoosh/low swipe/cloth whoosh/pass drawer/slide whoosh_big/gust rise/breath swish/bright",
    # small touches: soft and nameless, because they sit on words. Never a thing nobody sees (heels, ice, dice)
    "tap/fingertip pen/cap switch/small tick/wood pop/soft click/trackpad glass/tap toggle/up dial/click bubblewrap/pop tick/glass pen/ballpoint ui_pop/soft clip/snap tap/soft lock/key snap/finger drip/tiny switch/panel tick/metal pop/mouth click/mouse "
    "toggle/latch pro_pop/thup hover/tone tap/glass stopwatch/tick switch/lamp glass/clink select/chip tock/wood pop/bubble rim/click tap/knuckle switch/push tick/soft coin/soft pop/pluck hover_tick/air tap/table shaker/tick clave/click tock/glass tap/finger "
    "pro_tap/soft switch/wall click/soft spoon/stir ui_pop/step menu/move tick/switch switch/electronic pro_click/soft pro_tap/double pro_tap/glass pro_tap/finger hover_tick/mid hover_tick/high hover_tick/detent pro_hover_tick/soft pro_hover_tick/air pro_pop/tink click/thock click/tink click/double tap/tone "
    "switch/light toggle/key_up toggle/key_down toggle/micro ui_pop/boop knock/soft pro_hover_tick/detent")
KEYS = "typing_key/light keyboard/laptop typing_key/crisp typing_key/laptop typing_key/clicky typing_key/thock keyboard/mechanical typing_key/deep pro_typing_key/soft pro_typing_key/tick".split()   # typing sounds like typing
def library():
    """The names Earshot really has, so a missing one is never asked for."""
    try: return set(re.findall(r"^(\w+/\w+)\s", subprocess.run([ear() or sys.executable, "-m", "earshot", "sounds"], capture_output=True, env={**os.environ, "PYTHONUTF8": "1"}).stdout.decode("utf-8", "replace"), re.M))
    except OSError: return set()
def choose(cs, world, dur, seed="", every=.62):
    """A full bed of effects, about one for every `every` seconds or so, and no sound twice. "keep" leaves a cue as written."""
    have = library(); pools = []
    for c in cs: c["keep"] = c["keep"] or c["want"].startswith(("file:", "kit:"))
    for own, more in zip(WORLDS[world], MORE):   # the world's own first, then the rest from another starting point for every film
        more = more.split(); k = int(hashlib.md5((world + seed).encode()).hexdigest(), 16) % len(more); own = own.split(); pools.append([x for x in dict.fromkeys(own + more[k:] + more[:k]) if not have or x in have])
    mine = [c for c in cs if c["keep"]]; free = [c for c in cs if not c["keep"]]; kept = list(mine); near = lambda c, gap, only=lambda k: True: any(abs(c["t"] - k["t"]) < gap and only(k) for k in kept); part = lambda c: BUCKET.get(c["role"], 2)
    for c in sorted(free, key=lambda c: (c["role"] != "logo", part(c), -c["gain"], c["t"])):   # the strong moments take their place first, details fill the space between
        if len(kept) - len(mine) >= max(4, dur / every): break
        if near(c, .24) or part(c) < 2 and near(c, .7, lambda k: part(k) == part(c)): continue
        kept.append(c)
    taken = {c["want"]: c["t"] for c in mine}; recent = [c["want"].split("/")[0] for c in mine][-3:]; again = 0
    for c in sorted((c for c in kept if not c["keep"]), key=lambda c: c["t"]):
        pool = [x for x in KEYS if not have or x in have] if c["role"] == "type" else pools[part(c)]; c["pool"] = pool; fresh = [x for x in pool if x not in taken]
        if not fresh: fresh = sorted(pool, key=lambda x: taken[x])[:12]; again += 1   # a very long film: the one heard longest ago
        pick = next((x for x in fresh if x.split("/")[0] not in recent), fresh[0]); c["want"] = pick; c["gain"] = min(c["gain"], 0); taken[pick] = c["t"]; recent = (recent + [pick.split("/")[0]])[-4:]
    print(f"World: {world}. {len(kept)} of {len(cs)} moments sound, {'all different' if not again else f'{again} used a second time, far apart'}."); return sorted(kept, key=lambda c: c["t"])
BIG = ("hit", "logo", "sub")

def ffmpeg():
    f = os.environ.get("HYPERFRAMES_FFMPEG_PATH") or shutil.which("ffmpeg")
    if f: return f
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: sys.exit("FFmpeg is missing. Run:  python -m pip install imageio-ffmpeg")
def run(*a, **k): return subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *map(str, a)], capture_output=True, **k)
def info(path):
    if not os.path.isfile(path): sys.exit(f"File not found: {path}")
    t = run("-i", path).stderr.decode(errors="replace")
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t); f = re.search(r"([\d.]+) fps", t)
    return (int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else 0), float(f[1]) if f else 30.0, " Audio: " in t
def read(path):
    p = run("-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", R, "-af", "aresample=async=1:first_pts=0", "-f", "f32le", "-")
    if p.returncode or not p.stdout: sys.exit(f"No sound could be read from {path}: {p.stderr.decode(errors='replace')[:200]}")
    return np.frombuffer(p.stdout, "<f4").reshape(-1, 2).astype(float)
def write(path, x):
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
db = lambda v: 20 * np.log10(np.maximum(v, 1e-6))
def spectrum_gain(x, g):  # a gain per frequency; padded, so the end does not wrap to the start
    n = len(x) + R // 4; q = np.fft.rfftfreq(n, 1 / R); return np.fft.irfft(np.fft.rfft(x, n, axis=0) * g(q)[:, None], n, axis=0)[:len(x)]
def heard(x):  # roughly how loud the ear finds it: less bass, a little more treble
    return spectrum_gain(x, lambda q: 1 / np.sqrt(1 + (38 / np.maximum(q, 1)) ** 4) * (1 + .58 / (1 + (1500 / np.maximum(q, 1)) ** 4)))
def env(x, sec):  # level in steps of `sec`, in dB
    n = int(sec * R); m = -(-len(x) // n) * n; y = np.zeros((m, 2)); y[:len(x)] = x; return db(np.sqrt((y.reshape(-1, n * 2) ** 2).mean(1)))

# ---------- the picture
def moments(film):
    dur, fps, _ = info(film); w, h = 96, 96
    raw = run("-v", "error", "-i", film, "-vf", f"scale={w}:{h}:flags=area,format=rgb24", "-r", fps, "-f", "rawvideo", "-").stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.int16); d = np.zeros(len(f))
    for i in range(1, len(f)): d[i] = np.abs(f[i] - f[i - 1]).mean()
    found, cuts = [], []
    for i in range(1, len(d)):
        near = np.concatenate([d[max(1, i - 6):i], d[i + 1:i + 7]])
        if d[i] > 9 and len(near) and d[i] > 3.5 * (np.median(near) + .4) and d[i] >= near.max(): cuts.append(i); found.append((i / fps, "cut"))
    m = d.copy(); m[cuts] = 0; m = np.convolve(m, [.25, .5, .25], "same"); lo = max(.35, np.median(m) * 1.8); i = 1
    while i < len(m):
        if m[i] < lo: i += 1; continue
        j = i
        while j < len(m) and m[j] >= lo: j += 1
        p = i + int(m[i:j].argmax())
        if j - i >= 3 and m[p] > lo * 1.6 and all(abs(p - c) > .1 * fps for c in cuts):
            found.append((p / fps, f"movement: starts {i / fps:.2f}, fastest {p / fps:.2f}, lands {min(j, len(m) - 1) / fps:.2f}, strength {m[p]:.1f}"))
        i = j
    found.sort(); print(f"{film}: {dur:.2f} s, {fps:g} fps, {len(cuts)} cuts, {len(found) - len(cuts)} movements")
    for t, what in found: print(f"  {t:6.2f}  {what}")
    if found:
        pick = found if len(found) <= 40 else sorted(sorted(found, key=lambda x: x[1] != "cut")[:40])
        sel = "+".join(f"eq(n\\,{min(len(f) - 1, round(t * fps) + 1)})" for t, _ in pick); out = os.path.splitext(film)[0] + "_moments.jpg"
        run("-v", "error", "-y", "-i", film, "-vf", f"select='{sel}',scale=-2:260,tile=8x{-(-len(pick) // 8)}", "-frames:v", 1, "-fps_mode", "vfr", out)
        print(f"Pictures of {'these' if pick is found else 'the first 40 of these, cuts before movements,'} moments, in order: {out}")
    print("Candidates only: soft fades and small things are missed, and most moments need no sound. Your own timeline times are better when you have them.")

# ---------- the sounds
def cues(path):
    if not os.path.isfile(path): sys.exit(f"The list of sounds is missing: {path}")
    out = []
    for n, line in enumerate(open(path, encoding="utf-8-sig"), 1):
        line = line.split("#")[0].strip()
        if not line: continue
        left, _, opt = line.partition("|"); p = left.split(None, 2)
        try:
            c = dict(t=float(p[0]), role=p[1].lower(), want=p[2].strip() if len(p) > 2 else "", gain=0.0, pan=0.0, dur=None, seed=None, keep=False, line=n)
            if c["role"] not in ROLES: raise ValueError(f"unknown role '{p[1]}', use one of: {' '.join(ROLES)}")
            for o in opt.split():
                if o.lower() == "keep": c["keep"] = True
                elif o.lower().endswith("db"): c["gain"] = float(o[:-2])
                else:
                    k, _, v = o.partition("=")
                    if k not in ("pan", "dur", "seed"): raise ValueError(f"unknown option '{o}'")
                    c[k] = int(v) if k == "seed" else float(v)
            if not c["want"] and not ROLES[c["role"]][1]: raise ValueError(f"'{c['role']}' needs words for what it is")
            if abs(c["pan"]) > 1: raise ValueError("pan goes from -1 to 1")
        except (ValueError, IndexError) as e: sys.exit(f"{path} line {n}: {e if str(e) else 'write: seconds role what-you-want'}")
        out.append(c)
    return sorted(out, key=lambda c: c["t"]) or sys.exit(f"{path} has no cues.")
def ear():
    """The Python that has Earshot: this one, the one named in DESIGN_STUDIO_EARSHOT, its own folder, or another Python on this computer."""
    global EAR
    if EAR is None:
        exe = os.path.join("Scripts", "python.exe") if os.name == "nt" else os.path.join("bin", "python"); own = os.path.join(os.path.expanduser("~"), ".cache", "design-studio-earshot", exe); more = []
        if os.name == "nt":
            try: more = re.findall(r"(\S:.*?python\.exe)", subprocess.run(["py", "-0p"], capture_output=True, timeout=10).stdout.decode(errors="replace"), re.I)
            except Exception: pass
        EAR = sys.executable if (own_ := importlib.util.find_spec("earshot")) and own_.origin else next((q for q in [os.environ.get("DESIGN_STUDIO_EARSHOT", ""), own, *more] if q and os.path.isfile(q) and not subprocess.run([q, "-c", "import earshot"], capture_output=True).returncode), "")
    return EAR
EAR = None
def make(cs, folder):
    os.makedirs(folder, exist_ok=True); have = ear(); jobs, used = {}, {}
    if not have: print("Earshot is not installed: using the simple built-in sounds. Better ones: see \"Sound\" in references/video.md")
    for c in cs:
        w = c["want"]
        if w.startswith("file:"): c["file"] = os.path.join(os.path.dirname(os.path.abspath(c["from"])), w[5:].strip()); continue
        if w.startswith("kit:"): c["kit"] = w[4:].strip(); continue
        if not have:
            if w: print(f"  line {c['line']}: '{w}' needs Earshot; the usual {c['role']} is used instead" if ROLES[c["role"]][2] else f"  line {c['line']}: '{w}' needs Earshot; left silent")
            c["kit"] = ROLES[c["role"]][2]; continue
        w = w or ROLES[c["role"]][1]; k = used[w] = used.get(w, 0) + 1  # every repeat is a new take, so it never sounds pasted
        job = {"want" if " " in w or "/" not in w else "sound": w, "seed": c["seed"] if c["seed"] is not None else k}
        if c["dur"]: job["dur"] = c["dur"]
        if c["role"] == "bed": job["loop"] = False
        job["name"] = "s" + hashlib.md5(json.dumps(job, sort_keys=True).encode()).hexdigest()[:10]
        c["file"] = os.path.join(folder, job["name"] + ".wav")
        if not os.path.isfile(c["file"]): jobs[job["name"]] = job
    if jobs:
        spec = os.path.join(folder, "spec.json"); json.dump({"sounds": list(jobs.values())}, open(spec, "w", encoding="utf-8"))
        p = subprocess.run([ear() or sys.executable, "-m", "earshot", "make", "--spec", spec, "-o", folder], capture_output=True, env={**os.environ, "PYTHONUTF8": "1"})
        said = (p.stdout + p.stderr).decode("utf-8", errors="replace")
        for n in jobs:  # its doubts belong next to the cue they are about; kept in a file, so a second mix still shows them
            block = re.search(re.escape(n) + r"\.wav:.*(?:\n(?:  |no |also).*)*", said)
            if block and re.search(r"pick is a guess|is the nearest|only the nearest", block[0]): open(os.path.join(folder, n + ".guess"), "w").write(re.search(r"wav: (\S+)", block[0])[1])
        for n, j in jobs.items(): said = said.replace(n + ".wav", f"[{j.get('want') or j.get('sound')}]")
        print("Earshot's answer (a \"guess\" or \"nearest\" means it does not have that sound):\n" + said.strip())
        missing = [j.get("want") or j.get("sound") for n, j in jobs.items() if not os.path.isfile(os.path.join(folder, n + ".wav"))]
        if missing: sys.exit(f"Not made: {', '.join(missing)}. Look for a design with:  python -m earshot sounds --search WORD")
def shape(c):
    """What the ear keeps of a short sound: how its pitches rise and fade, without how loud it is."""
    y, land = load(c)
    if y is None: return None
    x = y.mean(1)[max(0, land - R // 50):][:int(.32 * R)]; x = np.pad(x, (0, int(.32 * R) - len(x))); f = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 2048)[::1024] * np.hanning(2048), axis=1)) ** 2
    edge = np.geomspace(90, 14000, 25); q = np.fft.rfftfreq(2048, 1 / R); m = 10 * np.log10(np.stack([f[:, (q >= a) & (q < max(b, a + 24))].sum(1) for a, b in zip(edge, edge[1:])]) + 1e-12); m = np.maximum(m, m.max() - 45); m = (m - m.mean()).ravel(); return m / (np.linalg.norm(m) + 1e-9)
def alike(cs, near=9.0, limit=.93):
    """Pairs that carry different names but sound the same to the ear, close together."""
    v = [(c, shape(c)) for c in cs if c["role"] not in ("type", "bed")]; return [(a, b, float(x @ y)) for i, (a, x) in enumerate(v) for b, y in v[i + 1:] if x is not None and y is not None and b["t"] - a["t"] < near and x @ y > limit]
def load(c):
    if c.get("kit"):
        try: y = np.repeat(np.asarray(sfx.sound(c["kit"])[0])[:, None], 2, 1)
        except KeyError: sys.exit(f"line {c['line']}: no built-in sound '{c['kit']}'. See:  python sfx.py --list")
    elif c.get("file"): y = read(c["file"])
    else: return None, 0
    if c["dur"] and len(y) > c["dur"] * R and not (c["role"] == "riser"): y = y[:int(c["dur"] * R)]
    y = y.copy(); n = min(len(y), int(.008 * R)); most = LONGEST[BUCKET.get(c["role"], 2)] if c["role"] in BUCKET and not c["dur"] else 0
    if most:
        e0 = env(y, .01); a0 = max(0, int(e0.argmax()) - (25 if c["role"] in ("whoosh", "slide", "riser") else 3)) * int(.01 * R); y = y[a0:a0 + int(most * R)]; n = min(len(y), int(.18 * R) if len(y) >= int(most * R) - 1 else n)
        y = spectrum_gain(y, lambda q: 1 / np.sqrt(1 + (q / 7500) ** 4)); y[:48] *= np.linspace(0, 1, min(48, len(y)))[:, None]   # the sharp top end is what tires the ear
    y[-n:] *= (np.linspace(1, 0, n) ** 1.5)[:, None]
    e = env(y, .002); e = np.convolve(e, np.ones(5) / 5, "same"); top = int(e.argmax())
    land = 0 if c["role"] == "bed" else top if c["role"] in ("whoosh", "riser") else int(np.argmax(e >= e.max() - 4))
    return y, int(land * .002 * R)

# ---------- the mix
def loudness(path):
    t = run("-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode(errors="replace").rsplit("Summary:", 1)[-1]
    g = lambda k: float(m[1]) if (m := re.search(k + r":\s+(-?[\d.]+)", t)) else -70.0
    return g("I"), g("Peak")
def mix(a):
    dur, fps, has = info(a.film); n = int(dur * R); cs = cues(a.cues); base = np.zeros((n, 2)); speech = np.zeros((n, 2))
    def fit(x): y = np.zeros((n, 2)); m = min(n, len(x)); y[:m] = x[:m]; return y
    if has and not a.mute: base += fit(read(a.film))
    if a.voice: speech = fit(read(a.voice)); base += speech
    level = lambda x: float(np.percentile(e[e > e.max() - 30], 85)) if (e := env(heard(x), .1)).max() > -60 else None
    lead = level(base)
    beats = []
    if a.music:
        import music
        if a.music.lower().endswith(".json"): q = json.load(open(a.music, encoding="utf-8")); song = music.read(q["file"])
        else: song = music.read(a.music); q = dict(file=a.music, level=song["level"], start=music.place(song, dur, [(c["t"], 2 if BUCKET.get(c["role"], 2) < 2 else 1) for c in cs])); q["beats"] = music.under(song, q["start"], dur)
        beats = [b[0] for b in q["beats"] if b[1] > .5]; m = fit(music.lay(read(q["file"]), song, q["start"], dur, R)); k = min(n, int(1.0 * R)); m[-k:] *= (np.linspace(1, 0, k) ** 1.4)[:, None]; own = level(m)
        if q["start"] > .05: k = min(n, int(.04 * R)); m[:k] *= np.linspace(0, 1, k)[:, None]
        if own is None: sys.exit(f"{q['file']} is silent there.")
        if lead is not None:   # the voice is 100. The song has its own volume while nobody speaks and goes well under every word; a breath is not a pause
            talk = np.convolve(env(heard(base), .1) > lead - 14, np.ones(7), "same") > 0; g = np.full(len(talk), 20 * np.log10(q["level"] / 100)); duck = 8.0; tone = lambda x: spectrum_gain(x, lambda f: ((f > 300) & (f < 4000)).astype(float)); say, sing = env(tone(base), .1), env(tone(m), .1); on = env(heard(base), .1) > lead - 8
            if on.any(): duck = float(np.clip(9 - (np.median(say[on] - sing[on]) - (lead - own) - g[0]), 8, 18))   # the words must stay 9 dB above it where speech lives
            g = np.where(talk, g - duck, g)
            for t0, t1 in q.get("strong", []): g[int(t0 * 10):int(t1 * 10) + 1] -= 2   # the strongest lines stand more alone
            for c in cs:   # a big sound gets a little room
                if c["role"] in BIG: i = int(c["t"] * 10); g[i:i + 3] -= 3
            g = np.convolve(np.pad(g, 3, "edge"), np.ones(7) / 7, "valid"); g = np.interp(np.arange(n), (np.arange(len(g)) + .5) * .1 * R, g); m *= 10 ** ((lead - own + g) / 20)[:, None]
            print(f"Music: {q['level']} % while nobody speaks, {duck:.0f} dB lower under the voice, from {q['start']:.1f} s of the song.")
        base += m
    if lead is None: lead = level(base)
    alone = lead is None; ref = -20.0 if alone else lead
    for c in cs:
        c["from"] = a.cues
        if c["t"] > dur or c["t"] < 0: sys.exit(f"{a.cues} line {c['line']}: {c['t']} s is outside the film ({dur:.2f} s).")
    if a.world: cs = choose(cs, a.world, dur, os.path.basename(a.out), 1.3 if a.music else .62)
    make(cs, folder := os.path.splitext(a.out)[0] + "_sounds")
    if a.world:
        for _ in range(4):   # two names, one sound: the freer one is exchanged
            taken = {c["want"] for c in cs}; new = set()
            for x, y, _s in alike(cs):
                c = next((c for c in (y, x) if c.get("pool") and id(c) not in new), None); w = c and next((w for w in c["pool"] if w not in taken and w.split("/")[0] not in (x["want"].split("/")[0], y["want"].split("/")[0])), None)
                if w and not {id(x), id(y)} & new: c["want"] = w; taken.add(w); new.add(id(c))
            if not new: break
            make(cs, folder)
    same = alike(cs); fx = np.zeros((n, 2)); under = env(heard(base), .1); rows = []
    for c in cs:
        y, land = load(c)
        if y is None: continue
        e = env(heard(y), .05); want = ref + ROLES[c["role"]][0] + c["gain"]; y = y * 10 ** ((want - e.max()) / 20)
        if c["pan"]: y = y.mean(1, keepdims=True) * [min(1, 1 - c["pan"]), min(1, 1 + c["pan"])]
        s = round(c["t"] * R) - land
        if s < 0: print(f"  note: line {c['line']} ({c['role']}) starts {-s / R:.2f} s before the film; its beginning is cut"); y = y[-s:]; s = 0
        y = y[:n - s]; note = ""; gap = 0
        if not alone and c["role"] != "bed":  # is it heard? compare with what plays under it, in four bands, and lift a small one if not
            i0 = max(s, round(c["t"] * R) - R // 20); seg = y[i0 - s:i0 - s + R // 8]; b = base[i0:i0 + len(seg)]
            if len(seg) > 1000 and len(b) == len(seg):
                q = np.fft.rfftfreq(len(seg), 1 / R); S = np.abs(np.fft.rfft(seg.mean(1))) ** 2; B = np.abs(np.fft.rfft(b.mean(1))) ** 2; tot = S.sum() + 1e-12
                gap = max([10 * np.log10((S[k].sum() + 1e-12) / (B[k].sum() + 1e-12)) for lo, hi in ((40, 200), (200, 1000), (1000, 4000), (4000, 16000)) if S[k := (q >= lo) & (q < hi)].sum() > tot * .02] or [0])
                if beats and c["role"] not in BIG and min(abs(c["t"] - b) for b in beats) < .045: y = y * 10 ** (-2 / 20); gap = max(gap, 0)   # the beat itself already sounds there
                if gap < -3 and c["role"] not in BIG: lift = min(10, -3 - gap); y = y * 10 ** (lift / 20); gap += lift; want += lift
                near = under[min(len(under) - 1, int(c["t"] * 10))]
                if gap < -6: note = f"  HIDDEN under the voice or music ({gap:.0f} dB): raise it, move it, or drop it"
                elif c["role"] not in BIG and want > near + 3 and near > ref - 14: note = "  LOUD over speech: lower it"
        if a.world and not c["keep"] and gap < -6: print(f"  {c['t']:.2f} {c['want']}: left out, the voice covers it"); continue
        fx[s:s + len(y)] += y
        doubt = (c.get("file") or "")[:-4] + ".guess"
        if c.get("file") and os.path.isfile(doubt): note += f"  GUESS: Earshot has no such sound and used {open(doubt).read()}. Other words, or drop it"
        rows.append((c, note))
    fx[-int(.02 * R):] *= np.linspace(1, 0, int(.02 * R))[:, None]; stem = os.path.splitext(a.out)[0]; tmp = stem + "_mix.wav"
    out = base + fx; pk = np.abs(out).max(); out = out / pk * .9 if pk else out; write(tmp, out); f = np.abs(fx).max(); write(stem + "_effects.wav", fx / max(1, f / .9))
    I, _ = loudness(tmp); goal = a.lufs if a.lufs is not None else (-20 if alone else -14); gain = goal - I if I > -69 else 0
    p = run("-v", "error", "-y", "-i", a.film, "-i", tmp, "-filter_complex", f"[1]volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=0,aresample={R}[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{dur:.3f}", "-movflags", "+faststart", a.out)
    if p.returncode: sys.exit(p.stderr.decode(errors="replace")[:400])
    os.remove(tmp); print(f"\n{'time':>6}  {'role':7} sound")
    for c, note in rows: print(f"{c['t']:6.2f}  {c['role']:7} {c['want'] or 'usual'}{note}")
    big = [c["t"] for c, _ in rows if c["role"] in BIG]; close = [f"{x:.2f}/{y:.2f}" for x, y in zip(big, big[1:]) if y - x < .35]
    if close: print(f"Big hits too close together: {', '.join(close)}. Keep one, or it turns to mush.")
    if dur > 6 and len(rows) / dur < .7: print(f"Only {len(rows)} effects in {dur:.0f} s: it will feel empty. Give small moments a soft sound too: a word landing, a line drawn, a card settling, every join.")
    if len(rows) / dur > 1.9: print(f"{len(rows)} effects in {dur:.0f} s is a rattle. Leave out the smallest.")
    again = {}; [again.setdefault(c["want"] or ROLES[c["role"]][1], []).append(c["t"]) for c, _ in rows if c["role"] not in ("type", "bed")]; again = {k: v for k, v in again.items() if len(v) > 1}
    if again: print("REPEATS, the listener will notice: " + "; ".join(f"{k} x{len(v)}" for k, v in again.items()) + ". Use --world, or name other sounds.")
    if same: print("SOUND ALIKE, close together: " + "; ".join(f"{x['t']:.1f} {x['want']} and {y['t']:.1f} {y['want']}" for x, y, _ in same) + ". Name another sound for one of them.")
    I, P = loudness(a.out); print(f"\n{a.out}: {info(a.out)[0]:.2f} s, {I:.1f} LUFS (goal {goal:g}), true peak {P:.1f} dB{'  TOO HOT' if P > -.5 else ''}\nEffects alone: {stem}_effects.wav")
    if abs(I - goal) > 2: print("The loudness goal was not reached: the sound is mostly short peaks. That is normal for effects without music or voice.")

# ---------- is it heard?
def audible(a):
    """Effects alone against the voice (or everything else) alone, both at the level they have in the finished film."""
    v, x = heard(read(a.voice)), heard(read(a.effects)); n = max(len(v), len(x)); v, x = (np.concatenate([q, np.zeros((n - len(q),) + q.shape[1:])]) for q in (v, x)); step = .05
    E, V = env(x, step), env(v, step); m = min(len(E), len(V)); E, V = E[:m], V[:m]; talk = float(np.percentile(V[V > V.max() - 30], 60)); near = lambda i: max(float(V[max(0, i - 2):i + 4].max()), talk - 18)
    hits = [i for i in range(2, m - 1) if E[i] > talk - 34 and E[i] > E[max(0, i - 3):i].min() + 6 and E[i] >= E[i - 1] and E[i] >= E[i + 1]]; one = []
    for i in hits:
        if one and i - one[-1] < 3: one[-1] = max(one[-1], i, key=lambda j: E[j])
        else: one.append(i)
    low = 0
    for i in one:
        d = E[i] - near(i); low += d < -12; print(f"{i * step:6.2f} s  {d:+5.0f} dB beside the voice" + ("   TOO FAINT: nobody hears it" if d < -12 else "   LOUD over a word" if d > 1 and V[i] > talk - 6 else ""))
    t = [0] + [i * step for i in one] + [m * step]; hole = max(zip(t, t[1:]), key=lambda q: q[1] - q[0])
    print(f"\n{len(one)} effects in {m * step:.1f} s, one every {m * step / max(1, len(one)):.1f} s; {low} too faint. Longest stretch without one: {hole[0]:.1f}-{hole[1]:.1f} s." + ("\nNot finished: raise the faint ones, all of them, before adding new ones." if low > len(one) * .2 else ""))

# ---------- recordings from the internet
def search(a):
    u = "https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(dict(q=a.words, license="cc0,pdm", page_size=12)); H = {"User-Agent": "sound-search/1.0"}
    try: r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=25))["results"]
    except urllib.error.HTTPError as e: sys.exit("Openverse says this internet connection has used up today's free searches. Use Earshot words instead, or try tomorrow." if e.code == 429 else f"Openverse answered {e.code}. Use Earshot words instead.")
    except OSError as e: sys.exit(f"Openverse cannot be reached ({e}). Use Earshot words instead.")
    if not r: sys.exit("Nothing found. Use fewer, plainer words.")
    for i, x in enumerate(r, 1): print(f"{i:2}  {(x.get('duration') or 0) / 1000:5.1f} s  {x['title'][:60]}  ({x['license']}, {x['source']})  {x['foreign_landing_url']}")
    os.makedirs(a.to, exist_ok=True) if a.get else None
    for x in r[:a.get]:
        name = re.sub(r"[^a-z0-9]+", "-", x["title"].lower()).strip("-")[:40] or "sound"; p = os.path.join(a.to, f"{name}-{x['id'][:6]}.{x.get('filetype') or 'mp3'}")
        try: data = urllib.request.urlopen(urllib.request.Request(x["url"], headers=H), timeout=40).read(30_000_000)
        except OSError as e: print(f"  not saved: {x['title']} ({e})"); continue
        open(p, "wb").write(data); open(os.path.join(a.to, "credits.txt"), "a", encoding="utf-8").write(f"{os.path.basename(p)}: {x['title']}, {x.get('creator')}, {x['license']}, {x['foreign_landing_url']}\n"); print(f"  saved {p}")

if __name__ == "__main__":
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = P.add_subparsers(dest="do", required=True)
    q = s.add_parser("moments"); q.add_argument("film")
    q = s.add_parser("mix"); [q.add_argument(x) for x in ("film", "cues", "out")]; q.add_argument("--voice"); q.add_argument("--music"); q.add_argument("--mute", action="store_true"); q.add_argument("--lufs", type=float); q.add_argument("--world", choices=sorted(WORLDS), help="the family of sounds; thins the cues and never repeats one")
    q = s.add_parser("heard"); q.add_argument("voice"); q.add_argument("effects")
    q = s.add_parser("search"); q.add_argument("words"); q.add_argument("--get", type=int, default=0); q.add_argument("--to", default="found_sounds")
    a = P.parse_args()
    if a.do == "mix" and os.path.abspath(a.film) == os.path.abspath(a.out): sys.exit("Give the finished film a new name; the original is kept.")
    moments(a.film) if a.do == "moments" else mix(a) if a.do == "mix" else audible(a) if a.do == "heard" else search(a)
