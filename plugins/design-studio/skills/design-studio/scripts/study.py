"""Takes an admired video apart, to learn how it is made: its pictures, real cuts, loudness, and what sound and picture do together.

  python study.py reel.mp4 [more.mp4 ...] [--out folder]

For each video a folder NAME-study with sheet.jpg (the whole film, times on it), moments.jpg (the strongest changes frame by frame) and report.md.
Learn the way it is made. Never take over its words, marks, music, people or pictures.
"""
import plain
import argparse, os, sys
import numpy as np
import sound
FPS = 30
def picture(f):
    """How much each frame differs from the one before, the changes that stand out, and which of them are real cuts."""
    raw = sound.run("-i", f, "-an", "-vf", f"fps={FPS},scale=64:64,format=gray", "-f", "rawvideo", "-").stdout; v = np.frombuffer(raw, np.uint8).reshape(-1, 64, 64).astype("f4")
    if len(v) < FPS: sys.exit(f"{f} holds less than a second of picture.")
    n = len(v); d = np.r_[0, np.abs(np.diff(v, axis=0)).mean((1, 2))]; far = lambda a, b: float(np.abs(v[min(n - 1, max(0, a))] - v[min(n - 1, max(0, b))]).mean()); usual = np.median(d); M = []
    for i in range(2, n - 2):
        near = d[max(0, i - 12):i + 13]
        if d[i] < max(1.5, min(2 * np.median(near), max(2.5, 2.5 * usual))) or d[i] < d[max(0, i - 5):i + 6].max(): continue
        side = max(np.delete(d[i - 2:i + 3], 2).max(), .3); before, after = far(i - 1, i - 4), far(i, i + 3)   # a cut: one frame jumps, calm on both sides, and the new picture stays
        stays = far(i - 1, i + 2) > .6 * d[i]; kind = "cut" if d[i] > 6 and d[i] > 3 * side and stays and d[i] > 2 * max(before, after) else "flash" if d[i] > 6 and not stays else "move"
        M.append((i / FPS, float(d[i]), kind))
    return n / FPS, d, M
def turns(p):
    """Where the sound jumps up out of a quiet moment, and where it falls and stays down. p = loudness ten times a second."""
    p = np.array(p); R = []
    for i in range(8, len(p) - 6):
        up = p[i:i + 5].mean() - np.sort(p[max(0, i - 12):i])[:6].mean(); down = p[max(0, i - 20):i].mean() - p[i:i + 20].mean() if i > 15 and len(p) - i > 20 else 0
        if up >= 7: R.append((i / 10, float(up), "up"))
        if down >= 7: R.append((i / 10, -float(down), "down"))
    out = []
    for t, g, k in sorted(R, key=lambda r: -abs(r[1])):
        if all(abs(t - q[0]) > 1.5 for q in out): out.append((t, g, k))
    return sorted(out[:8])
def beat(M, m):
    """Do the changes fall on the half beat more often than the same changes in shuffled order would? Many editors sit a constant moment before the beat: one shift for the whole film is allowed, to the shuffled ones too."""
    t = np.array([q[0] for q in M]); b = np.array(m["beats"])
    if len(t) < 8 or len(b) < 8 or m["clear"] <= .12: return None
    g = 30 / m["bpm"]; off = float(np.median((b - b[0] + g / 2) % g)) + b[0] - g / 2; lead = np.arange(-.12, .061, .01); rng = np.random.default_rng(1); gaps = np.diff(np.r_[0, t])
    hit = lambda x: float((np.abs((x[None] - off - lead[:, None] + g / 2) % g - g / 2) <= .04).mean(1).max())
    luck = np.array([hit(np.cumsum(rng.permutation(gaps)) + rng.uniform(0, g)) for _ in range(500)]); return hit(t), float(luck.mean()), float((luck >= hit(t)).mean())
def sheets(f, dur, M, out):
    import cv2
    cap = cv2.VideoCapture(f); rate = cap.get(cv2.CAP_PROP_FPS) or FPS; W, H = cap.get(3), cap.get(4); w = 170 if H > W else 300; h = int(w * H / max(1, W)); last = cap.get(7) - 1
    n = max(16, min(48, int(dur * 2))); top = sorted(sorted(M, key=lambda q: -q[1])[:5]); whole = [k * dur / n for k in range(n)]; rows = [[t + (k - 4) / FPS for k in range(12)] for t, *_ in top]; want = {}
    for t in whole + [t for r in rows for t in r]: want.setdefault(int(min(last, max(0, round(t * rate)))), None)
    end, i = max(want), 0
    while i <= end and cap.grab():
        if i in want: want[i] = cv2.resize(cap.retrieve()[1], (w, h), interpolation=cv2.INTER_AREA)
        i += 1
    def cell(t):
        k = int(min(last, max(0, round(t * rate)))); im = want[k]; im = np.zeros((h, w, 3), np.uint8) if im is None else im.copy(); cv2.rectangle(im, (0, 0), (62, 18), (0, 0, 0), -1); cv2.putText(im, f"{max(0, t):.2f}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, .48, (255, 255, 255), 1, cv2.LINE_AA); return im
    def save(name, times, cols): C = [cell(t) for t in times]; C += [np.zeros((h, w, 3), np.uint8)] * (-len(C) % cols); cv2.imencode(".jpg", np.vstack([np.hstack(C[k:k + cols]) for k in range(0, len(C), cols)]), [1, 84])[1].tofile(os.path.join(out, name))
    save("sheet.jpg", whole, 12 if H > W else 6)
    if rows: save("moments.jpg", [t for r in rows for t in r], 12)
def study(f, home):
    name = os.path.splitext(os.path.basename(f))[0]; out = os.path.join(home or os.path.dirname(os.path.abspath(f)), name + "-study"); dur, d, M = picture(f); cuts = [q for q in M if q[2] == "cut"]; L = [f"# {name}", ""]
    try: import music; m = music.read(f)
    except SystemExit: m = None
    os.makedirs(out, exist_ok=True); sheets(f, dur, M, out); still = float((d[1:] < .35).mean())
    L += [f"- {dur:.1f} s, {len(cuts)} real cuts" + (f" (a shot lasts {dur / (len(cuts) + 1):.1f} s)" if cuts else ": it lives from movement, not from cuts") + f", {sum(q[2] == 'move' for q in M)} strong movements, {sum(q[2] == 'flash' for q in M)} flashes, {100 * still:.0f} % of the frames stand still", "- Cuts: " + (" ".join(f"{q[0]:.2f}" for q in cuts) or "none"), "- Strongest changes: " + " ".join(f"{q[0]:.2f}" for q in sorted(sorted(M, key=lambda q: -q[1])[:12]))]
    if m:
        L.append(f"- Sound: {m['loud']} LUFS, " + (f"{m['bpm']:.0f} beats a minute" if m["clear"] > .12 else "no clear beat"))
        if b := beat(M, m): L.append(f"- Changes on the half beat: {100 * b[0]:.0f} %, by luck {100 * b[1]:.0f} %. " + ("**It is cut to the beat.**" if b[2] < .02 else "Perhaps to the beat." if b[2] < .1 else "Not cut to the beat."))
        T = turns(m["power"]); L += ["", "## Where the loudness tells something", ""] + ([] if T else ["Nothing: about equally loud throughout."])
        for t, g, k in T:
            q = min(M, key=lambda q: abs(q[0] - t), default=None); L.append(f"- {t:.1f} s: " + (f"up by {g:.0f} dB out of the quiet" if k == "up" else f"falls by {-g:.0f} dB and stays down") + (f", together with a {q[2]} of the picture at {q[0]:.2f}" if q and abs(q[0] - t) <= .35 else ", the picture has no large change there"))
        p = np.array(m["power"]); p = [p[k:k + 5].mean() for k in range(0, len(p), 5)]; hi = max(p); L += ["", "Loudness every half second:", "```"] + [f"{k / 2:5.1f}  {'#' * max(0, int(30 + v - hi))}" for k, v in enumerate(p)] + ["```"]
    else: L.append("- No sound to measure.")
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L[:L.index("Loudness every half second:")] if m else L) + f"\nLook at every picture: {out}\n", flush=True)

if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("video", nargs="+"); A.add_argument("--out", help="folder for the results, else beside each video"); a = A.parse_args()
    if miss := [f for f in a.video if not os.path.isfile(f)]: sys.exit("Not found: " + ", ".join(miss))
    for f in a.video: study(f, a.out)
