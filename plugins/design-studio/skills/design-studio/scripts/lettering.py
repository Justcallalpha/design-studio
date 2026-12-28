"""Why do our letters not sit in the picture like theirs? Two measurements on a still, original beside ours.

  python lettering.py font original.png "word" x1,y1,x2,y2,x3,y3,x4,y4 [--dark] [--top 6]
      which free font on this computer is nearest. The four corners of the word's own tight box: top left, top right, bottom right, bottom left (a tilted word is set straight first).
      Fonts with an optical size are tried at the small, the middle and the large cut: the same name can look like two fonts.
      wide = how much the font must be stretched: 1.00 is right, below .93 or above 1.07 choose another font or its narrow/wide axis, never stretch
  python lettering.py blend original.png ours.png x,y,w,h [--dark]
      the same box in both: edge = pixels from ground to letter (softness), halo = light the letter throws on its ground, weight = share of ink, grain. Says what to change. --dark: dark letters on light ground"""
import plain
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
DIRS = [os.path.expanduser("~/.cache/design-studio-fonts"), os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts"), "C:/Windows/Fonts", "/Library/Fonts", os.path.expanduser("~/Library/Fonts"), "/usr/share/fonts"] + os.environ.get("MORE_FONTS", "").split(os.pathsep)
def grey(p): return np.asarray(Image.open(p).convert("L"), float)
def levels(a):
    """ground and letter brightness, by the two groups that differ most"""
    h, _ = np.histogram(a, 256, (0, 256)); p = h / h.sum(); w = p.cumsum(); m = (p * np.arange(256)).cumsum(); t = np.nanargmax((m[-1] * w - m) ** 2 / np.maximum(w * (1 - w), 1e-9)); lo, hi = a[a <= t], a[a > t]
    return np.median(lo), np.percentile(hi, 60), t
def ink(a, dark):
    a = 255 - a if dark else a; lo, hi, _ = levels(a); return np.clip((a - lo) / max(hi - lo, 1), 0, 1)
def tight(m):
    y, x = np.where(m > .5); return m[y.min():y.max() + 1, x.min():x.max() + 1] if len(y) else m
def font(path, word, q, dark, top):
    q = np.array(q, float).reshape(4, 2); W = int(max(np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[3])))); H = int(max(np.hypot(*(q[3] - q[0])), np.hypot(*(q[2] - q[1])))); k = 120 / H; W, H = int(W * k), 120
    dst = np.array([[0, 0], [W, 0], [W, H], [0, H]], float); A = []; b = []
    for (x, y), (u, v) in zip(dst, q): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    im = Image.open(path).convert("L").transform((W, H), Image.PERSPECTIVE, np.linalg.solve(np.array(A), np.array(b)), Image.BICUBIC); ref = ink(np.asarray(im, float), dark); out = []
    files = {os.path.basename(f): f for d in DIRS if d for f in glob.glob(d + "/**/*.[to]tf", recursive=True)}
    for n, f in files.items():
        try:
            F = ImageFont.truetype(f, 200)
            try: ax = F.get_variation_axes()
            except Exception: ax = None
            sets = [None]
            if ax:
                wi = [i for i, a in enumerate(ax) if b"eight" in (a["name"] if isinstance(a["name"], bytes) else a["name"].encode())]; wd = [i for i, a in enumerate(ax) if b"idth" in (a["name"] if isinstance(a["name"], bytes) else a["name"].encode())]; base = [a["default"] for a in ax]; sets = []; oz = [i for i, a in enumerate(ax) if b"ptical" in (a["name"] if isinstance(a["name"], bytes) else a["name"].encode())]
                for w in ([400, 500, 600, 700, 800, 900] if wi else [0]):
                    for d in ([75, 85, 100, 115] if wd else [0]):
                      for z in (sorted({ax[oz[0]]["minimum"], min(max(32, ax[oz[0]]["minimum"]), ax[oz[0]]["maximum"]), ax[oz[0]]["maximum"]}) if oz else [0]):
                        s = list(base)
                        if oz: s[oz[0]] = z
                        if wi: s[wi[0]] = min(max(w, ax[wi[0]]["minimum"]), ax[wi[0]]["maximum"])
                        if wd: s[wd[0]] = min(max(d, ax[wd[0]]["minimum"]), ax[wd[0]]["maximum"])
                        if s not in sets: sets.append(s)
            for s in sets:
                if s: F.set_variation_by_axes(s)
                x0, y0, x1, y1 = F.getbbox(word)
                if x1 - x0 < 20: continue
                c = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(c).text((-x0, -y0), word, 255, F); wide = (W / H) / (c.width / c.height)
                if not .6 < wide < 1.6: continue
                g = np.asarray(c.resize((W, H), Image.LANCZOS), float) / 255; same = np.minimum(g, ref).sum() / np.maximum(g, ref).sum(); out.append((same - .35 * abs(np.log(wide)), same, wide, n, s, [(a['name'].decode() if isinstance(a['name'], bytes) else a['name']) for a in ax] if ax else []))
        except Exception: continue
    out.sort(key=lambda r: -r[0]); seen = {}; print(f"\"{word}\": {len(files)} font files compared. same = 1 would be the font itself; above about .8 the difference is hard to see.")
    for r in out:
        if r[3] in seen: continue
        seen[r[3]] = 1; print(f"  same {r[1]:.2f}  wide {r[2]:.2f}  {r[3]}  {', '.join(f'{k} {round(v)}' for k, v in zip(r[5], r[4])) if r[4] else ''}")
        if len(seen) == top: break
def look(p, box, dark):
    x, y, w, h = box; a = grey(p)[y:y + h, x:x + w]; b = 255 - a if dark else a; lo, hi, t = levels(b); m = np.clip((b - lo) / max(hi - lo, 1), -.5, 1.5); widths = []
    for M in (m, m.T):
        for r in M:
            up = np.where((r[:-1] < .5) & (r[1:] >= .5))[0]
            for i in up:
                a0 = i
                while a0 > 0 and r[a0] > .12 and i - a0 < 30: a0 -= 1
                b0 = i + 1
                while b0 < len(r) - 1 and r[b0] < .88 and b0 - i < 30: b0 += 1
                if r[a0] <= .2 and r[b0] >= .8: widths.append(b0 - a0)
    on = m > .5; d = np.full(on.shape, 99.); cur = on.copy()
    for k in range(1, 31):
        n = cur.copy(); n[1:] |= cur[:-1]; n[:-1] |= cur[1:]; n[:, 1:] |= cur[:, :-1]; n[:, :-1] |= cur[:, 1:]; d[n & ~cur] = k; cur = n
    e = np.median(widths) if widths else 0; s = int(e) + 2; near = b[(d > s) & (d <= s + 5)]; far = b[(d > 20) & (d < 99)]
    halo = (np.median(near) - np.median(far)) / max(hi - lo, 1) if len(near) > 20 and len(far) > 20 else 0
    f = a - (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4; g = f[(d > s) & (d < 99)]
    return {"edge": float(e), "halo": float(halo), "weight": float(on.mean()), "grain": float(np.median(np.abs(g)) * 1.48) if len(g) else 0.}
def blend(p, o, box, dark):
    A, B = look(p, box, dark), look(o, box, dark); say = []
    for k in A: print(f"  {k:7} original {A[k]:6.2f}   ours {B[k]:6.2f}")
    if abs(A["edge"] - B["edge"]) > max(1, .3 * A["edge"]): say.append(f"edges too {'hard' if B['edge'] < A['edge'] else 'soft'}: blur {'+' if B['edge'] < A['edge'] else '-'}{(abs(A['edge'] ** 2 - B['edge'] ** 2)) ** .5 / 2.6:.1f} px")
    if abs(A["halo"] - B["halo"]) > .04: say.append("too much glow on the ground: take it down" if B["halo"] > A["halo"] else "the ground beside the letters is too dark: more spill, less shadow")
    if abs(np.log(max(B["weight"], .001) / max(A["weight"], .001))) > .1: say.append("letters too " + ("heavy" if B["weight"] > A["weight"] else "thin") + ": other weight or font")
    if abs(A["grain"] - B["grain"]) > .8: say.append("too " + ("much" if B["grain"] > A["grain"] else "little") + " grain")
    print("Change: " + "; ".join(say) if say else "The letters sit alike."); return say
if __name__ == "__main__":
    a = [x for x in sys.argv[1:]]; dark = "--dark" in a; a = [x for x in a if x != "--dark"]; top = int((a.pop(a.index("--top") + 1), a.remove("--top"))[0]) if "--top" in a else 6
    if len(a) == 4 and a[0] == "font": font(a[1], a[2], [float(v) for v in a[3].split(",")], dark, top)
    elif len(a) == 4 and a[0] == "blend": blend(a[1], a[2], [int(v) for v in a[3].split(",")], dark)
    else: print(__doc__)
