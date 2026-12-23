"""Does a film flow, or can you feel the joins? Reads every frame and measures it.

  python flow.py film.mp4                 report: every join, how it feels, dead stretches
  python flow.py film.mp4 --sheet out.jpg   the worst joins as strips of frames, to look at
  python flow.py a.mp4 b.mp4 ... --table    one line per film, to compare with a film they like

BARE     a hard cut with nothing moving into it or out of it: the viewer feels it
CARRIED  a hard cut inside a movement that goes on across it: hardly felt
JOINED   no cut at all: one picture turns into the next over several frames
"""
import plain
import argparse, os, shutil, subprocess, sys
import numpy as np, cv2

def ff():
    e = os.environ.get("HYPERFRAMES_FFMPEG_PATH")
    if e and os.path.exists(e): return e
    p = shutil.which("ffmpeg")
    if p: return p
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

def frames(path, fps=30, side=144):
    if not os.path.isfile(path): sys.exit(f"File not found: {path}")
    c = cv2.VideoCapture(path); w, h = c.get(3), c.get(4); c.release()
    if not w: sys.exit("cannot read " + path)
    s = side / min(w, h); W, H = int(round(w * s / 2) * 2), int(round(h * s / 2) * 2)
    p = subprocess.Popen([ff(), "-v", "error", "-i", path, "-an", "-vf", f"fps={fps},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, "uint8").reshape(H, W, 3)

def measure(path, fps=30):
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
    prev = pg = None; diff, res, mv = [0.], [0.], [(0., 0., 0.)]
    for f in frames(path, fps):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            fl = dis.calc(pg, g, None); h, w = g.shape
            yy, xx = np.mgrid[0:h, 0:w].astype("f4")
            back = cv2.remap(f, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            diff.append(float(np.abs(f.astype("i2") - prev).mean())); res.append(float(np.abs(back.astype("i2") - prev).mean()))
            m = np.hypot(fl[..., 0], fl[..., 1]) / w * 100       # % of the width a frame
            mv.append((float(m.mean()), float(fl[..., 0].mean() / w * 100), float(fl[..., 1].mean() / w * 100)))
        prev, pg = f, g
    return np.array(diff), np.array(res), np.array(mv)

def joins(diff, res, mv, fps=30):
    n = len(diff); out = []; i = 2
    base = lambda i, k=12: np.median(np.r_[diff[max(1, i - k):max(1, i - 3)], diff[i + 4:i + k]]) if n > i + 5 else 0
    while i < n - 2:
        d = diff[i]
        around = max(np.median(diff[max(1, i - 4):i]), np.median(diff[i + 1:i + 5]))
        if d > 9 and d > 2.6 * around + 3 and res[i] > 5:                                     # one frame jumps
            a = mv[max(1, i - 5):i, 0].max(initial=0); b = mv[i + 1:i + 6, 0].max(initial=0)
            va = mv[max(1, i - 4):i, 1:].mean(0); vb = mv[i + 1:i + 5, 1:].mean(0)
            same = float(va @ vb) / (np.linalg.norm(va) * np.linalg.norm(vb) + 1e-6)
            live = a > .55 and b > .55
            out.append((i, 1, "CARRIED" if live else "BARE", d, a, b, same)); i += 5; continue
        if d > 7 and d > 2.2 * base(i) + 2:                                                   # a change that takes several frames
            j = i
            while j < n - 1 and diff[j] > max(4, .30 * diff[i:j + 1].max()): j += 1
            if j - i >= 3: out.append((i, j - i, "JOINED", float(diff[i:j].max()), 0, 0, 1)); i = j + 3; continue
        i += 1
    return out

def stats(path):
    diff, res, mv = measure(path); J = joins(diff, res, mv); T = len(diff) / 30
    still = mv[:, 0] < .035; run = 0; dead = []
    for i, s in enumerate(list(still) + [False]):
        if s: run += 1
        else:
            if run >= 18 and not (i >= len(still) - 14 and run < 66): dead.append(((i - run) / 30, run / 30))   # a name that rests at the very end is right
            run = 0
    c = {k: sum(j[2] == k for j in J) for k in ("BARE", "CARRIED", "JOINED")}
    return dict(T=T, J=J, dead=dead, c=c, move=float(np.mean(mv[:, 0])), top=float(np.percentile(mv[:, 0], 90)), still=float(still.mean() * 100), per=60 * c["BARE"] / T)

def strip(path, J, out):
    c = cv2.VideoCapture(path); fps = c.get(5); rows = []
    for t, tag in J:
        r = []
        for k in range(-4, 6):
            c.set(0, max(0, (t + k / 30) * 1000)); ok, f = c.read()
            if ok: h = int(150 * f.shape[0] / f.shape[1]); r.append(cv2.resize(f, (150, h)))
        if len(r) == 10: r = np.hstack(r); cv2.putText(r, f"{t:.2f} s  {tag}", (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); rows.append(r)
    if rows: cv2.imencode(".jpg", np.vstack(rows))[1].tofile(out); print("sheet:", out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("films", nargs="+"); ap.add_argument("--table", action="store_true"); ap.add_argument("--sheet")
    a = ap.parse_args()
    if a.table: print(f"{'film':<34}{'sec':>6}{'bare/min':>9}{'carried':>8}{'joined':>7}{'still %':>8}{'move':>6}{'fast':>6}")
    for f in a.films:
        s = stats(f); c = s["c"]
        if a.table: print(f"{os.path.basename(f)[:33]:<34}{s['T']:>6.1f}{s['per']:>9.1f}{c['CARRIED']:>8}{c['JOINED']:>7}{s['still']:>8.0f}{s['move']:>6.2f}{s['top']:>6.2f}", flush=True); continue
        print(f"{f}: {s['T']:.1f} s")
        for i, n, k, d, x, y, same in s["J"]: print(f"  {i / 30:6.2f}  {k:<8}" + (f" over {n} frames" if k == "JOINED" else f" movement before {x:.2f}, after {y:.2f}" + ("  the direction turns round" if k == "CARRIED" and same < -.3 else "")))
        for t, l in s["dead"]: print(f"  {t:6.2f}  DEAD     nothing moves for {l:.1f} s")
        print(f"{c['BARE']} bare cuts ({s['per']:.1f} a minute), {c['CARRIED']} carried, {c['JOINED']} joined, still {s['still']:.0f}% of the time")
        if a.sheet: strip(f, [(j[0] / 30, j[2]) for j in s["J"] if j[2] == "BARE"][:10], a.sheet)
