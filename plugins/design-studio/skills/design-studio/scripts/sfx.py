"""Sound effects for a film: made from scratch here, or public domain files from assets/sfx.

  python sfx.py out.wav --dur 4.6 "hit@0.2 whoosh@0.62:0.7 pop@0.8 riser@2.0 sub@2.7"

Each cue is name@seconds[:volume 0-1]. The time is the moment you should HEAR it land:
whooshes peak on the cut and risers end on it. Names: hit sub whoosh pop tick riser paper shutter bell.
Bells take a note: bell-C5, bell-F#6. Files: click_002, drop_001, switch_003, glass_001 and so on
(python sfx.py --list), by Kenney, CC0. Your own 16-bit sound: a path ending in .wav, without spaces. Needs numpy.
"""
import argparse, glob, os, sys, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = 48000
rng = np.random.default_rng(7)
t = lambda d: np.arange(int(d * R)) / R
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R)
    return np.fft.irfft(f / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), len(x))
def noise(d, lo, hi): return band(rng.standard_normal(int(d * R)), lo, hi)
norm = lambda x: x / (np.abs(x).max() + 1e-9)
def tone(d, f0, f1, k): x = t(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-x * k)) / R)
# each returns (samples, seconds from its start to the moment it lands)
def hit():     x = t(.5); return norm(tone(.5, 190, 46, 26) * np.exp(-x * 9) + .35 * noise(.5, 900, 7000) * np.exp(-x * 60)), 0
def sub():     x = t(1.1); return norm(tone(1.1, 95, 34, 9) * np.exp(-x * 3.6)), 0
def pop():     x = t(.09); return norm(tone(.09, 950, 380, 50) * np.exp(-x * 45)), 0
def tick():    x = t(.03); return norm(noise(.03, 2500, 9000) * np.exp(-x * 220)), 0
def shutter(): x = t(.12); return norm(noise(.12, 1200, 8000) * (np.exp(-x * 90) + .7 * np.exp(-np.abs(x - .055) * 160))), 0
def paper():   x = t(.22); return norm(noise(.22, 1800, 9500) * np.sin(np.pi * x / .22) ** 2 * (1 + .5 * np.sin(x * 260))), .1
def whoosh():
    d, p = .55, .3; x = t(d); e = np.where(x < p, (x / p) ** 2.6, np.exp(-(x - p) * 13))
    m = np.clip(e, 0, 1); return norm((noise(d, 180, 900) * (1 - m) * 1.2 + noise(d, 500, 4200) * m) * e), p
def riser():
    d = 1.1; x = t(d); return norm((noise(d, 400, 6000) * .6 + np.sin(2 * np.pi * np.cumsum(180 + 620 * (x / d) ** 2) / R) * .35) * (x / d) ** 2.4), d
def bell(note="E5"):
    names = "C C# D D# E F F# G G# A A# B".split(); f = 440 * 2 ** ((names.index(note[:-1].upper()) - 9 + 12 * (int(note[-1]) - 4)) / 12); x = t(2.2)
    return norm(sum(g * np.sin(2 * np.pi * f * r * x) * np.exp(-x * k) for r, g, k in ((1, 1, 2.2), (2.0, .55, 3.2), (2.76, .4, 5), (5.4, .22, 9), (8.9, .1, 16)))), 0
SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sfx")
def load(p):
    with wave.open(p, "rb") as w:
        if w.getsampwidth() != 2: sys.exit(f"{p} must be a 16-bit wav.")
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1); r = w.getframerate()
    return norm(np.interp(np.arange(0, len(x), r / R), np.arange(len(x)), x)), 0
def sound(name):
    if name in KIT: return KIT[name]()
    if name.startswith("bell-"): return bell(name[5:])
    p = name if name.lower().endswith(".wav") else os.path.join(SFX, name + ".wav")
    if not os.path.isfile(p): raise KeyError(name)
    return load(p)
KIT = dict(bell=bell, hit=hit, sub=sub, whoosh=whoosh, pop=pop, tick=tick, riser=riser, paper=paper, shutter=shutter)
def main():
    if "--list" in sys.argv: print(" ".join(sorted(os.path.basename(p)[:-4] for p in glob.glob(SFX + "/*.wav")))); sys.exit()
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("cues"); a.add_argument("--dur", type=float, required=True)
    a = a.parse_args(); mix = np.zeros((int(a.dur * R), 2))
    for i, c in enumerate(a.cues.split()):
        try: name, at = c.split("@"); at, _, v = at.partition(":"); snd, lead = sound(name); at = float(at); v = float(v or .8)
        except (ValueError, KeyError): sys.exit(f"Bad cue '{c}'. Use name@seconds[:volume]; names: {' '.join(KIT)}, or see --list")
        s = int((at - lead) * R); snd = snd[max(0, -s):]; s = max(0, s); snd = snd[: max(0, len(mix) - s)]
        pan = 0 if name in ("hit", "sub", "riser") else (.22 if i % 2 else -.22)
        mix[s:s + len(snd)] += (snd * v)[:, None] * [1 - max(0, pan), 1 + min(0, pan)]
    peak = np.abs(mix).max(); mix = mix / peak * .8 if peak > .8 else mix
    n = min(len(mix), int(.03 * R)); mix[-n:] *= np.linspace(1, 0, n)[:, None]
    with wave.open(a.out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix * 32767).astype("<i2").tobytes())
    print(f"{a.out}: {a.dur}s, {len(a.cues.split())} cues, peak {min(peak, .8):.2f}")
if __name__ == "__main__": main()
