"""Reads a song: how loud it is, its beats, its strongest moment, and where it should begin under a film.

  python music.py song.mp3
"""
import plain
import argparse, json, os, sys
import numpy as np
import sound
R, HOP = 22050, 256
def read(song):
    """{loud, level, bpm, beats, downs, power, top, dur}. Kept in the cache folder, nothing is written beside the song."""
    st = os.stat(song); home = os.path.join(os.path.expanduser("~"), ".cache", "design-studio-music"); os.makedirs(home, exist_ok=True)
    import hashlib; mem = os.path.join(home, hashlib.md5(f"3{os.path.abspath(song)}{st.st_size}{st.st_mtime}".encode()).hexdigest()[:16] + ".json")
    if os.path.isfile(mem): return json.load(open(mem, encoding="utf-8"))
    raw = sound.run("-i", song, "-vn", "-ac", "1", "-ar", str(R), "-f", "f32le", "-").stdout; x = np.frombuffer(raw, "<f4")
    if len(x) < R * 3 or np.abs(x).max() < 1e-3: sys.exit(f"{song} is silent, too short or not a sound file.")
    loud, _ = sound.loudness(song); F = np.lib.stride_tricks.sliding_window_view(np.pad(x, 512), 1024)[::HOP]; S = []; win = np.hanning(1024).astype("f4"); edge = np.unique(np.geomspace(2, 512, 33).astype(int))
    for k in range(0, len(F), 4000): p = np.abs(np.fft.rfft(F[k:k + 4000] * win, axis=1)); S.append(np.add.reduceat(p, edge[:-1], axis=1) / np.diff(edge))
    M = np.log1p(40 * np.vstack(S) / (np.percentile(np.vstack(S), 99) + 1e-9)); flux = np.maximum(0, np.diff(M, axis=0, prepend=M[:1])); on = flux.mean(1); low = flux[:, :8].mean(1); fps = R / HOP
    smooth = lambda v, n: np.convolve(v, np.ones(n) / n, "same"); on = np.maximum(0, on - smooth(on, int(fps * .8))); on /= on.std() + 1e-9; low = np.maximum(0, low - smooth(low, int(fps * .8))); low /= low.std() + 1e-9
    n = len(on); f = np.fft.rfft(on, 2 * n); ac = np.fft.irfft(np.abs(f) ** 2)[:n]; lags = np.arange(int(fps * 60 / 190), int(fps * 60 / 62)); want = np.exp(-.5 * (np.log2(lags / (fps * .52)) / .75) ** 2)
    q = (ac[lags] + .5 * ac[np.minimum(2 * lags, n - 1)] + .25 * ac[np.minimum(4 * lags, n - 1)]) * want; lag = int(lags[q.argmax()]); best = ac[lag - 1:lag + 2]; per = lag + float(.5 * (best[0] - best[2]) / (best[0] - 2 * best[1] + best[2] - 1e-9)); clear = float(ac[lag] / (ac[0] + 1e-9))
    C = on.copy(); back = np.full(n, -1); a, b = int(per * .5), int(per * 2); w = -90 * np.log(np.arange(b, a - 1, -1) / per) ** 2
    for i in range(b, n):
        c = C[i - b:i - a + 1] + w; k = int(c.argmax()); C[i] += c[k]; back[i] = i - b + k
    i = int(n - per + C[int(n - per):].argmax()); beats = []
    while i >= 0: beats.append(i); i = back[i]
    beats = np.array(beats[::-1]); hit = lambda v, i: float(v[max(0, i - 2):i + 3].max()); s = np.array([hit(on, i) for i in beats]); lo = np.array([hit(low, i) for i in beats]); one = max(range(4), key=lambda k: lo[k::4].mean() + .5 * s[k::4].mean())
    c = np.cumsum(np.r_[0, x.astype("f8") ** 2]); at = np.arange(0, len(x), R // 10); l, r = np.maximum(0, at - R // 4), np.minimum(len(x), at + R // 4); e = 10 * np.log10(np.maximum(1e-10, (c[r] - c[l]) / (r - l))); e = np.maximum(e, e.max() - 50)
    down = beats[one::4] / fps; rise = lambda t: (np.mean(e[int(t * 10):int(t * 10) + 40]) - np.mean(e[max(0, int(t * 10) - 40):int(t * 10)])) if 4 < t < len(x) / R - 4 else -99
    jump = [rise(t) + .4 * np.mean(e[int(t * 10):int(t * 10) + 40]) for t in down]; top = float(down[int(np.argmax(jump))]) if len(down) else 0.
    out = dict(loud=round(loud, 1), level=level(loud), bpm=round(60 * fps / per, 1), clear=round(clear, 2), dur=round(len(x) / R, 2), top=round(top, 2), beats=[round(float(v) / fps, 3) for v in beats], strong=[round(float(min(3, v)), 2) for v in s], downs=[round(float(v), 3) for v in down], power=[round(float(v), 1) for v in e])
    json.dump(out, open(mem, "w", encoding="utf-8")); return out
def level(loud):
    """The volume of the music while nobody speaks, against 100 for the voice: 60 for a loud, dense song, 70 for a normal or soft one."""
    return int(round(np.interp(loud, (-14, -9), (70, 60))))
def place(m, dur, keys, top=None):
    """Where in the song the film begins, so that the cuts fall on beats and the strongest moment on the big one. keys = [(second, weight)]."""
    room = m["dur"] - dur
    if room <= .5: return 0.0
    n = int((m["dur"] + 1) * 100); grid = np.zeros(n); down = {round(d, 3) for d in m["downs"]}
    for b, s in zip(m["beats"], m["strong"]):
        if b * 100 < n: grid[int(b * 100)] = .6 + .2 * min(2, s) + (.4 if b in down else 0)
    k = np.exp(-.5 * (np.arange(-12, 13) / 4) ** 2); grid = np.convolve(grid, k, "same"); off = np.arange(0, int(room * 100)); score = np.zeros(len(off))
    for t, w in keys: score += w * grid[np.minimum(n - 1, off + int(t * 100))]
    score /= sum(w for _, w in keys) or 1; p = np.array(m["power"]); q = lambda t: p[np.clip((t * 10).astype(int), 0, len(p) - 1)]; first = np.mean([q(off / 100 + z) for z in (.2, .8, 1.5)], axis=0); score -= np.clip((np.median(p) - 7 - first) / 10, 0, 1.5)   # not into a silent beginning
    if top is not None: score += 1.2 * np.exp(-.5 * ((m["top"] - off / 100 - top) / .06) ** 2)
    return round(float(off[int(score.argmax())]) / 100, 2)
def under(m, start, dur, y=None):
    """Beats in film time, with strength and whether they open a bar. A song shorter than the film goes round, from bar to bar."""
    down = set(m["downs"]); B = [(b, s, b in down) for b, s in zip(m["beats"], m["strong"])]; a, z = loop(m); out = [(b - start, s, d) for b, s, d in B if b < (z if start + dur > m["dur"] else 1e9)]; at = z - start
    while at < dur and z > a and start + dur > m["dur"]: out += [(at + b - a, s, d) for b, s, d in B if a <= b < z]; at += z - a
    return [(round(b, 3), s, d) for b, s, d in out if 0 <= b <= dur]
def loop(m): d = [q for q in m["downs"] if q < m["dur"] - .3]; return (d[min(1, len(d) - 1)], d[-1]) if len(d) > 2 else (0.0, m["dur"])
def lay(y, m, start, dur, rate):
    """The samples of the song for this film: from its start, going round bar by bar when it is too short."""
    n = int(dur * rate); a, z = loop(m)
    if start + dur <= m["dur"]: return y[int(start * rate):int(start * rate) + n]
    x = y[int(start * rate):int(z * rate)]; part = y[int(a * rate):int(z * rate)]; f = int(.012 * rate); up = np.linspace(0, 1, f)[:, None]
    while len(x) < n and len(part) > 2 * f: tail = y[int(z * rate):int(z * rate) + f]; g = part.copy(); g[:len(tail)] = g[:len(tail)] * up[:len(tail)] + tail * (1 - up[:len(tail)]); x = np.vstack([x, g])
    return x[:n]

if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("song"); m = read(A.parse_args().song)
    print(f"{m['dur']:.0f} s, {m['bpm']:.0f} beats a minute{'' if m['clear'] > .12 else ' (weak beat)'}, loudness {m['loud']} LUFS: volume {m['level']} % while nobody speaks. Strongest moment {m['top']:.1f} s.")
