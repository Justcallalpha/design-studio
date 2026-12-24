"""Finds every cut in a clip, also the ones that were in it before anyone here touched it, and looks whether a finished film hides them.

  python cuts.py clip.mp4                    where the picture jumps
  python cuts.py clip.mp4 --film film.mp4    is each of those jumps hidden in the finished film?
"""
import plain
import argparse, json, os, sys
import numpy as np, cv2
import flow

def pace(path, side=72):
    """How much each frame differs from the one before, and how sharp each frame is."""
    d, sharp, prev = [0.], [], None
    for f in flow.frames(path, 30, side):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype("f4"); sharp.append(float(cv2.Laplacian(g, cv2.CV_32F).std()))
        if prev is not None: d.append(float(np.abs(f.astype("f4") - prev).mean()))
        prev = f.astype("f4")
    return np.array(d), np.array(sharp)
def find(clip, known=()):
    """[{t, hard}]: hard = the place, the size or the light jumps. Known joins are listed too, hard or not."""
    st = os.stat(clip); stamp = f"2-{st.st_size}-{int(st.st_mtime)}-{sorted(known)}"; mem = os.path.splitext(clip)[0] + ".cuts.json"
    try:
        q = json.load(open(mem, encoding="utf-8"))
        if q["clip"] == stamp: return q["cuts"]
    except (OSError, ValueError, KeyError): pass
    d, _ = pace(clip); out = []
    for i in range(1, len(d)):
        near = np.r_[d[max(1, i - 8):i], d[i + 1:i + 9]]; usual = float(np.median(near)) if len(near) else 0; most = float(near.max()) if len(near) else 0
        told = any(abs(i / 30 - t) < .034 for t in known)
        if d[i] > (6 if told else 9) and d[i] > 2.6 * usual + 3 and d[i] > 1.5 * most: out.append(dict(t=round(i / 30, 3), hard=True))
    out = [q for n, q in enumerate(out) if not n or q["t"] - out[n - 1]["t"] > .12]
    out += [dict(t=round(t, 3), hard=False) for t in known if not any(abs(q["t"] - t) < .05 for q in out)]; out.sort(key=lambda q: q["t"])
    json.dump(dict(clip=stamp, cuts=out), open(mem, "w", encoding="utf-8")); return out
def seen(film, times):
    """The cuts a viewer still sees in the finished film: one frame jumps while the picture is sharp and calm around it."""
    d, sharp = pace(film); bad = []
    for t in times:
        i = min(range(max(2, round(t * 30) - 2), min(len(d) - 2, round(t * 30) + 3)), key=lambda i: -d[i], default=None)
        if i is None: continue
        beside = min(d[max(1, i - 3):i].max(initial=0), d[i + 1:i + 4].max(initial=0)); clear = min(sharp[i - 1], sharp[i]) / (np.median(sharp[max(0, i - 25):i + 25]) + 1e-6)
        if d[i] > 7 and d[i] > 1.7 * beside + 2 and clear > .45: bad.append((round(i / 30, 2), round(float(d[i]), 1), round(float(beside), 1), round(float(clear), 2)))
    return bad

if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("clip"); A.add_argument("--film"); a = A.parse_args()
    jp = os.path.splitext(a.clip)[0] + ".joins.json"; got = find(a.clip, [q["t"] for q in json.load(open(jp, encoding="utf-8"))] if os.path.isfile(jp) else [])
    print("Cuts: " + (", ".join(f"{q['t']:.2f}{'' if q['hard'] else ' (small)'}" for q in got) or "none"))
    if a.film:
        bad = seen(a.film, [q["t"] for q in got if q["hard"]]); print("\n".join(f"SEEN at {t:.2f} s (jump {x}, beside it {y}, sharpness {z})" for t, x, y, z in bad) or "All of them are hidden.")
