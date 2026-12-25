"""Does something tremble in the finished film? A person, an object or the whole picture going to and fro by a few pixels.

  python shake.py film.mp4            every stretch that trembles, where in the picture, and the likely cause
  python shake.py --path path.json    before the render: does a figure or camera wobble slowly? {"fps": 30, "width": 1080, "top": [[x, y], ...], "bottom": [...], "camera": [...]}, one point a frame, in pixels

Real movement keeps its direction for many frames; trembling turns round every one to three frames.
"""
import json, sys
import numpy as np

COLS, ROWS = 4, 6


def turns(x, least):
    """The frames at which a path turns round after going at least that far."""
    out, far, way = [], x[0], 0
    for i, v in enumerate(x):
        if way == 0 and abs(v - far) > least: way = 1 if v > far else -1; far = v
        elif way and (v - far) * way >= 0: far = v
        elif way and abs(v - far) > least: way = -way; far = v; out.append(i)
    return out


def path(file):
    """A body that turns round more than twice a second wobbles; a slow float turns round about every two seconds."""
    d = json.load(open(file, encoding="utf-8")); fps, least, bad = d.pop("fps", 30), 1.4 * d.pop("width", 1080) / 1080, False; n = round(1.5 * fps)
    for name, p in d.items():
        p = np.array(p, float)
        if p.ndim != 2 or len(p) < 5: sys.exit(f"{name}: a list of [x, y], one for each frame, is needed.")
        for j, axis in enumerate(("sideways", "up and down")[:p.shape[1]]):
            t = turns(p[:, j], least); worst = max((sum(a <= i < a + n for i in t), a) for a in t) if t else (0, 0); wob = worst[0] > 3; bad |= wob      # 3 in 1.5 s = twice a second
            print(f"{name}, {axis}: {len(t)} turns in {len(p) / fps:.1f} s" + (f"   WOBBLES at {worst[1] / fps:.1f} s: {worst[0]} turns in 1.5 s. Tied to the voice, several waves on each other, or a loose spring?" if wob else ""))
    print("Not finished." if bad else "Calm."); sys.exit(1 if bad else 0)


def moves(path):
    """Per frame and field of a 4 x 6 grid: how far the picture went, in pixels of a 540 px wide film. nan = nothing to hold on to."""
    import cv2
    c = cv2.VideoCapture(path); fps = c.get(cv2.CAP_PROP_FPS) or 30; old = None; out = []
    while True:
        ok, x = c.read()
        if not ok: break
        w = 540; h = round(x.shape[0] * w / x.shape[1]); g = cv2.cvtColor(cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if old is not None:
            row = np.full((ROWS, COLS, 2), np.nan); p = cv2.goodFeaturesToTrack(old, 400, .01, 8)
            if p is not None and np.abs(g.astype(int) - old).mean() < 28:      # above that it is a cut
                q, s, _ = cv2.calcOpticalFlowPyrLK(old, g, p, None, winSize=(21, 21)); b, _, _ = cv2.calcOpticalFlowPyrLK(g, old, q, None, winSize=(21, 21))
                good = (s.ravel() == 1) & (np.abs(b - p).reshape(-1, 2).max(1) < .5); p, d = p.reshape(-1, 2)[good], (q - p).reshape(-1, 2)[good]
                cy, cx = (p[:, 1] * ROWS // h).astype(int), (p[:, 0] * COLS // w).astype(int)
                for r in range(ROWS):
                    for k in range(COLS):
                        m = (cy == r) & (cx == k)
                        if m.sum() >= 5: row[r, k] = np.median(d[m], 0)
            out.append(row)
        old = g
    return np.array(out), fps


def trembling(v, fps):
    """How often per second a field turns round by a visible amount, over windows of .6 s."""
    a, b = v[:-1], v[1:]; turn = (a * b < 0) & (np.minimum(np.abs(a), np.abs(b)) > .3)
    n = max(4, round(.6 * fps)); t = np.nan_to_num(turn.astype(float)).max(-1)
    return np.array([t[i:i + n].sum(0) for i in range(0, max(1, len(t) - n + 1))]) / n


def main():
    v, fps = moves(sys.argv[1])
    if len(v) < 5: sys.exit("Too short to judge.")
    rate = trembling(v, fps); bad = rate >= .22; hot = bad.sum((1, 2)) >= 2; spans = []
    for i in np.where(hot)[0]:
        if spans and i <= spans[-1][1] + round(.3 * fps): spans[-1][1] = i
        else: spans.append([i, i])
    names = ["top", "upper part", "above the middle", "below the middle", "lower part", "bottom"]
    for a, b in spans:
        f = bad[a:b + 1].any(0); rows = np.where(f.any(1))[0]; held = ~np.isnan(v[a:b + 2]).all((0, 3)); whole = f.sum() >= .8 * max(1, held.sum())
        print(f"SHAKES: {a / fps:.1f}-{(b / fps) + .6:.1f} s, " + ("the whole picture: smooth the camera path (measured values shake, an eased curve does not)."
              if whole else f"{names[rows[0]]} to {names[rows[-1]]}, while the rest is still: a cut-out person or object is not in the same place in every frame. Line every frame up on something that must stand still (chair, feet, table), then smooth the camera path."))
    print("Nothing trembles. (A slow wobble does not show here: --path, before the render.)" if not spans else "Not finished. (Hand-held footage shakes by itself: steady it, or say that it is meant.)"); sys.exit(1 if spans else 0)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--path": path(sys.argv[2])
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"): sys.exit(__doc__)
    main()
