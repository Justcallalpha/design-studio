"""Makes a spoken voice clear and alive without changing who is speaking: only louder, softer and cleaner, never pitch, speed or an AI voice.

  python voice.py clip.mp4 [plan.json] [--out better.wav]    says what it does to every line, writes the voice and a before/after sample

A shot of the plan may carry "tone": "strong" (hook, punchline, number, promise) or "soft" (a feeling, a secret, a doubt). Everything else stays normal.
"voice": false in the plan leaves the voice as it was recorded.
"""
import plain
import argparse, json, os, re, sys, wave
import numpy as np
import sound
R = sound.R; HOP = .01
TONE = dict(strong=2.5, normal=0.0, soft=-1.5)
def lines(words, tones=()):
    """The speech in breaths: up to a full stop, a pause, or a change of tone. tones = [(from, to, tone)]."""
    out, cur = [], []; of = lambda w: next((k for a, b, k in tones if a <= (w["start"] + w["end"]) / 2 < b), "normal")
    for i, w in enumerate(words):
        cur.append(w); last = i + 1 == len(words)
        if last or re.search(r"[.!?,;:]$", w["text"]) or words[i + 1]["start"] - w["end"] > .3 or of(words[i + 1]) != of(w): out.append(dict(words=cur, tone=of(cur[0]), t0=cur[0]["start"], t1=cur[-1]["end"], text=" ".join(q["text"] for q in cur))); cur = []
    return out
def melody(x, a, b):
    """How much the voice goes up and down in a line, in semitones (0 = a flat reading). None when it cannot be told."""
    y = x[int(a * R):int(b * R)]; y = y[:len(y) // 6 * 6].reshape(-1, 6).mean(1); r = R // 6; n = int(.045 * r); f0 = []
    if len(y) < n * 6: return None
    top = np.sqrt(np.mean(y ** 2))
    for i in range(0, len(y) - n, int(.012 * r)):
        s = y[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(s ** 2)) < top * .35: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2)[:n]; w = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n), 2 * n)) ** 2)[:n]; c = c / (c[0] + 1e-12) / np.maximum(w / w[0], .1); lo, hi = int(r / 420), min(n - 2, int(r / 75)); k = lo + int(c[lo:hi].argmax())
        if c[k] > .55: f0.append(12 * np.log2(r / k))
    if len(f0) < 12: return None
    f0 = np.array(f0); f0 = f0[np.abs(f0 - np.median(f0)) < 9]; return float(np.percentile(f0, 90) - np.percentile(f0, 10))
def treat(x, words, tones=()):
    """(better voice, lines with what was done, notes). The length never changes, so pictures and words stay in time."""
    if not words: return x, [], ["no words found: the voice was left alone"]
    x = np.asarray(x, float); e = sound.env(sound.heard(x), HOP); n = len(e); at = lambda t: int(np.clip(round(t / HOP), 0, n - 1)); lev = lambda a, b, p=80: float(np.percentile(e[at(a):max(at(a) + 2, at(b))], p)); L = lines(words, tones); say = np.zeros(n, bool)
    for w in words: say[at(w["start"]):at(w["end"]) + 1] = True
    W = [dict(w, lv=lev(w["start"], w["end"])) for w in words]; usual = float(np.median([w["lv"] for w in W]))
    if usual < -75: return x, L, ["nothing is heard where the words should be: the voice was left alone"]
    quiet = e[~say]; floor = float(np.percentile(quiet, 30)) if len(quiet) > 20 else usual - 40; clean = usual - floor; most = float(np.clip(clean - 20, 2, 9)); g = np.full(n, np.nan); i = 0   # a noisy recording is lifted less, or its noise comes up too
    for q in L:
        q["lv"] = lev(q["t0"], q["t1"]); base = float(np.clip((usual - q["lv"]) * .5, -3, 4)) + TONE[q["tone"]]; q["lost"] = []; many = len(q["words"])
        for z, w in enumerate(W[i:i + many]):   # the ends of lines are what gets lost. Small words inside a line are soft by nature: lifting them all would make the speech flat and robotic
            small = len(re.sub(r"\W", "", w["text"])) < 4; want = usual - ((5 if z >= many - 2 else 13 if small else 8) + 2 * (q["tone"] == "soft")); up = max(0.0, min(want - (w["lv"] + base), 8)); tot = float(np.clip(base + up, -4, most)); g[at(w["start"]):at(w["end"]) + 1] = tot
            if up > 2.5: q["lost"].append(w["text"].strip(".,!?;:"))
        i += len(q["words"])
    ok = np.flatnonzero(~np.isnan(g)); full = np.interp(np.arange(n), ok, g[ok]); gap = np.isnan(g); full[gap] = np.minimum(full[gap], np.maximum(0, full[gap]) * .3)   # breaths and room are not lifted with the words
    k = np.hanning(17); full = np.convolve(np.pad(full, 8, "edge"), k / k.sum(), "valid"); y = x * 10 ** (np.interp(np.arange(len(x)), (np.arange(n) + .5) * HOP * R, full) / 20)[:, None]; notes = []
    # tone colour: only what is measured to be missing or too much
    S = np.abs(np.fft.rfft(np.pad(y.mean(1), (0, 1))[:len(y)])) ** 2; f = np.fft.rfftfreq(len(y), 1 / R); part = lambda a, b: 10 * np.log10(S[(f >= a) & (f < b)].sum() + 1e-9); body = part(250, 2000); warm, clear = part(110, 250) - body, part(2500, 5000) - body
    dw, dc = float(np.clip((-6 - warm) * .35, 0, 2)), float(np.clip((-13 - clear) * .35, 0, 2.5)); bell = lambda q, c, w: np.exp(-.5 * (np.log2(np.maximum(q, 1) / c) / w) ** 2)
    y = sound.spectrum_gain(y, lambda q: 1 / np.sqrt(1 + (65 / np.maximum(q, 1)) ** 6) * 10 ** ((dw * bell(q, 180, .5) + dc * bell(q, 3500, .6)) / 20)); notes += ["a little warmth"] * (dw > .4) + ["a little clearness"] * (dc > .4)
    hiss = sound.spectrum_gain(y, lambda q: 1 / (1 + np.exp(-(q - 5500) / 250))); eh, ev = sound.env(hiss, HOP), sound.env(y, HOP); lim = np.median((eh - ev)[say[:len(eh)]]) if say.any() else 0; over = np.clip(eh - ev - max(lim + 11, -7), 0, 12) * .5; over[ev < usual - 25] = 0
    if (over > 1).mean() > .004: over = np.convolve(np.pad(over, 2, "edge"), np.ones(5) / 5, "valid"); y -= hiss * (1 - 10 ** (-np.interp(np.arange(len(y)), (np.arange(len(over)) + .5) * HOP * R, over) / 20))[:, None]; notes.append("softer s sounds")
    if (np.abs(x).max(1) > .985 * np.abs(x).max()).mean() > .002: notes.append("the recording itself is distorted (too loud into the microphone); that cannot be repaired, only recorded again")
    if clean < 26: notes.append(f"the room is loud (only {clean:.0f} dB under the voice), so it was lifted less; heavy cleaning would make the voice watery")
    top = np.abs(y).max(); y = y * min(1, .97 / (top + 1e-9)) if top > .97 else y
    # is it better, and is it still the same voice?
    e2 = sound.env(sound.heard(y), HOP)[:n]; lv2 = np.array([np.percentile(e2[at(w["start"]):max(at(w["start"]) + 2, at(w["end"]))], 80) for w in W]); lv1 = np.array([w["lv"] for w in W]); weak = lambda v: int((v < np.median(v) - 7).sum()); jump = float(np.abs(np.diff(full)).max() / HOP)
    if weak(lv2) > weak(lv1) or jump > 180: return x, L, ["the change made it worse by measurement, so the voice was left as recorded"]
    pace = np.median([len(q["words"]) / max(.3, q["t1"] - q["t0"]) for q in L]); whole = [dict(q, lv=lev(q["t0"], q["t1"]), tone="strong" if any(k == "strong" and min(b, q["t1"]) - max(a, q["t0"]) > .4 * (q["t1"] - q["t0"]) for a, b, k in tones) else "") for q in lines(words)]; mel = [melody(x.mean(1), q["t0"], q["t1"]) for q in whole]; known = [m for m in mel if m]; mid = np.median(known) if known else 0
    for q in L: q["db"] = float(np.percentile(e2[at(q["t0"]):max(at(q["t0"]) + 2, at(q["t1"]))], 80)) - q["lv"]
    for q, m in zip(whole, mel):   # a retake is judged on whole sentences, never on a scrap
        why = []
        if q["tone"] == "strong" and len(q["words"]) > 2:
            if m and m < min(3.0, mid * .7): why.append("it is read flat: let the voice rise or fall on the main word")
            if q["lv"] < usual - 5: why.append("it was said very softly")
            if len(q["words"]) / max(.3, q["t1"] - q["t0"]) > pace * 1.35 and len(q["words"]) > 3: why.append("it was rushed: slower, with a breath before it")
        if why: next(p for p in L if p["t1"] > q["t0"])["maybe"] = (q["text"], why)
    notes.insert(0, f"{weak(lv1)} words were too quiet to hear well, {weak(lv2)} now"); return y, L, notes
def tones_of(shots):
    """From the plan: what the user or Claude marked; else the first line, the lines said eye to eye and the great moment are strong."""
    return [(s["t0"], s["t1"], s.get("tone") or ("strong" if s["shot"] == "eyes" or s.get("drop") or i == 0 else "normal")) for i, s in enumerate(shots)]
def report(L, notes):
    print("Voice: " + "; ".join(notes) + ".")
    for q in L:
        if q.get("lost") or q["tone"] != "normal": print(f"  {q['t0']:6.2f}  {q['tone']:<6} {q.get('db', 0):+.1f} dB  {q['text'][:60]}" + (f"   (brought back: {', '.join(q['lost'])})" if q.get("lost") else ""))
    for q in L:
        if q.get("maybe"): print(f"  OPTIONAL, only if they like to: '{q['maybe'][0][:70]}' could be stronger recorded again ({'; '.join(q['maybe'][1])}). Without it this take is used, and it works.")
def write(path, y):
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("clip"); A.add_argument("plan", nargs="?"); A.add_argument("--out"); a = A.parse_args()
    b = os.path.splitext(a.clip)[0]; wf = b + ".words.json"; os.path.isfile(wf) or sys.exit(f"The spoken words are missing. Run first:  python edit.py words \"{a.clip}\""); words = json.load(open(wf, encoding="utf-8")); x = sound.read(a.clip); tones = []
    if a.plan:
        import edit, contextlib, io; p = json.load(open(a.plan, encoding="utf-8-sig")); p["_joins"] = []; p["_dir"] = os.path.dirname(os.path.abspath(a.plan))
        with contextlib.redirect_stdout(io.StringIO()): tones = tones_of(edit.timeline(p, words, edit.info(a.clip)[0]))
    y, L, notes = treat(x, words, tones); report(L, notes); out = a.out or b + "_voice.wav"; write(out, y)
    pick = max((q for q in L if q.get("lost")), key=lambda q: len(q["lost"]), default=L[0]); i, j = int(max(0, pick["t0"] - 2.5) * R), int(min(len(x) / R, pick["t1"] + 2) * R); m = np.zeros((int(.7 * R), 2)); s = out[:-4] + "_before_after.wav"; write(s, np.vstack([x[i:j], m, y[i:j]])); print(f"Voice: {out}\nFirst as recorded, then better: {s}")
