"""You cannot hear, so this listens for you: what goes wrong when a voice is cut or sounds are laid by hand.

  python ears.py voice FILE [words.json]     a piece played twice, sounds no word explains, words that stand in silence
  python ears.py sounds FOLDER-or-FILES ...  the same recording under two names, and pairs that sound alike. Also a .json or .txt list of files

FILE: the voice alone, before effects or music. words.json comes from words.py, made from THIS file, not from the uncut one.
Ends with an error when something is certainly wrong. Every "no word explains" is listened to by the user or looked up in the original: never call it a breath because it is short.
"""
import plain
import hashlib, json, os, re, sys
import numpy as np
import sound
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = 16000; KINDS = (".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac")
def read(path):
    if not os.path.isfile(path): sys.exit(f"File not found: {path}")
    p = sound.run("-v", "error", "-i", path, "-vn", "-ac", 1, "-ar", R, "-f", "f32le", "-"); x = np.frombuffer(p.stdout, "<f4").astype(float)
    if not len(x): sys.exit(f"No sound could be read: {path}")
    return x
def level(x, sec=.02):
    n = int(sec * R); return 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-6)
def twice(x, near=1.6, step=.05, w=.1, like=.93):
    """Exactly the same sound again soon after: nobody speaks a word twice in the very same way, so it is a fault of the cut. A long steady vowel is like itself for one piece, but not at one distance for several."""
    n, s = int(w * R), int(step * R); e = level(x); loud = np.percentile(e, 90) - 28; out, last = [], None
    for i in range(0, len(x) - 2 * n, s):
        a = x[i:i + n]; hit = None
        here = 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-6)
        if here > loud - 16:
            b = x[i + n:i + n + int(near * R)]
            if len(b) > n:
                m = 1 << int(np.ceil(np.log2(len(b) + n))); c = np.fft.irfft(np.fft.rfft(b, m) * np.fft.rfft(a, m).conj(), m)[:len(b) - n + 1]
                q = np.concatenate([[0], np.cumsum(b ** 2)]); w2, wa = q[n:] - q[:-n], (a ** 2).sum(); c = np.where(w2 > .05 * wa, c / np.sqrt(np.maximum(w2, 1e-12) * wa), 0); k = int(c.argmax())   # near silence every sound looks alike
                if c[k] > like and (here > loud or not (np.concatenate([c[:max(0, k - 48)], c[k + 49:]]) > .85).any()): hit = k + n   # the soft end of a word counts too; a hum is like itself everywhere
        if hit and last and abs(hit - last[1]) <= 24:
            if out and out[-1][2] == last[0]: out[-1][1:] = [(i + n) / R, i, hit / R]
            else: out.append([last[0] / R, (i + n) / R, i, hit / R])
        if hit: last = (i, hit)
        elif last and i - last[0] > s: last = None   # one piece in between may fail
    return [(a, b, d) for a, b, _, d in out]
def parts(e, floor, gap=6):
    """Stretches of sound, as seconds."""
    on, out, s = e > floor, [], None
    for i in range(len(on) + 1):
        o = i < len(on) and on[i:i + gap].any() if s is not None else i < len(on) and on[i]
        if o and s is None: s = i
        elif not o and s is not None: out.append((s * .02, i * .02)); s = None
    return out
def voice(path, words=None):
    x = read(path); bad, look = [], []; e = level(x)
    for a, b, d in twice(x): bad.append(f"PLAYED TWICE  {a:.2f}-{b:.2f} s is heard again at {a + d:.2f} s. The cut took the same piece two times: add silence for a longer pause, never sound")
    if words:
        W = json.load(open(words, encoding="utf-8")); W = W.get("words", W) if isinstance(W, dict) else W; usual = float(np.median([e[int(w["start"] / .02):max(int(w["start"] / .02) + 1, int(w["end"] / .02))].max() for w in W if w["start"] < len(x) / R]))
        for a, b in parts(e, usual - 26):
            if b - a >= .06 and not any(w["start"] - .15 < b and w["end"] + .15 > a for w in W): look.append(f"NO WORD       {a:.2f}-{b:.2f} s: something is heard ({e[int(a / .02):int(b / .02) + 1].max() - usual:.0f} dB beside the words). Is it in the original file too?")
        for w in W:
            i = int(w["start"] / .02); near = e[i:i + 8]
            if len(near) and near.max() < usual - 20: j = next((k for k in range(i, min(len(e), i + 60)) if e[k] > usual - 14), None); look.append(f"LATE          '{w['text'].strip()}' is written at {w['start']:.2f} s" + (f" but begins at {j * .02:.2f} s: move what belongs to it" if j else " but nothing is heard there"))
    print("\n".join(bad + look) or f"{len(x) / R:.1f} s of voice: nothing is played twice" + (", every sound has its word." if words else ". With a words.json it also finds sounds without a word."))
    if bad: sys.exit(1)
def listed(args):
    out = []
    for a in args:
        if os.path.isdir(a): out += [os.path.join(d, f) for d, _, fs in os.walk(a) for f in sorted(fs) if f.lower().endswith(KINDS)]
        elif a.lower().endswith((".json", ".txt")):
            t = open(a, encoding="utf-8").read(); here = os.path.dirname(os.path.abspath(a)); got = re.findall(r'"([^"\n]+\.(?:wav|mp3|ogg|flac|m4a|aac))"', t) or [l.strip() for l in t.splitlines() if l.strip().lower().endswith(KINDS)]
            if not got: sys.exit(f"No sound files are named in {a}")
            out += [g if os.path.isabs(g) or os.path.isfile(g) else os.path.join(here, g) for g in got]
        else: out.append(a)
    return out
def sounds(args, alike=.8):
    F = listed(args); bad = []; seen = {}
    if len(F) < 2: sys.exit("Two or more sounds are needed.")
    twin = sorted({f for f in F if F.count(f) > 1}); bad += [f"USED TWICE    {f}" for f in twin]; F = list(dict.fromkeys(F))
    for f in F:
        if not os.path.isfile(f): sys.exit(f"File not found: {f}")
        h = hashlib.md5(open(f, "rb").read()).hexdigest()
        if h in seen: bad.append(f"SAME FILE     {seen[h]}  =  {f}")
        else: seen[h] = f
    F = list(seen.values()); Q = []
    for f in F:
        x = read(f); a = np.flatnonzero(np.abs(x) > .03 * np.abs(x).max() + 1e-9); x = x[a[0]:a[-1] + 1][:3 * R] if len(a) else np.zeros(1); Q.append(x[:len(x) // 2 * 2].reshape(-1, 2).mean(1) if len(x) > 1 else x)
    m = 1 << int(np.ceil(np.log2(2 * max(map(len, Q))))); Z = np.array([np.fft.rfft(q / (np.linalg.norm(q) + 1e-9), m).astype("c8") for q in Q]); near = []
    for i in range(len(Z) - 1):
        c = np.abs(np.fft.irfft(Z[i + 1:] * Z[i].conj(), m)).max(1); near += [(float(c[j]), i, i + 1 + int(j)) for j in np.flatnonzero(c > alike)]
    look = [f"{'SAME SOUND   ' if v > .97 else 'ALIKE        '} {os.path.basename(F[i])}  and  {os.path.basename(F[j])} ({v:.2f})" for v, i, j in sorted(near, reverse=True)]; bad += [l for l in look if l.startswith("SAME")]
    print("\n".join(bad + [l for l in look if l.startswith("ALIKE")]) or f"{len(F)} sounds, all different."); print(f"{len(F)} different files looked at. ALIKE: only one of the two in a film." if look or bad else "", end="\n" if look or bad else "")
    if bad: sys.exit(1)
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) in (2, 3) and a[0] == "voice": voice(*a[1:])
    elif len(a) > 1 and a[0] == "sounds": sounds(a[1:])
    else: sys.exit(__doc__)
