"""Cut a person out of a video or photo on this computer. Nothing is uploaded.

  python cutout.py clip.mp4 cut.webm        transparent video for the web and HyperFrames
  python cutout.py photo.jpg cut.png        transparent picture
  python cutout.py clip.mp4 cut.webm --test  only checks that a finished cutout has the colours of its clip
  python cutout.py clip.mp4 cut.webm --check check.jpg    also saves six frames on bright green to inspect

Needs once:  python -m pip install onnxruntime opencv-python numpy imageio-ffmpeg
The first run downloads a 168 MB model (U-2-Net human, Apache-2.0) and resumes if interrupted.
Sound is not kept: use the original clip as the voice track.
"""
import plain
import argparse, hashlib, os, re, shutil, subprocess, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx"
SIZE = 175997641
MD5 = "c09ddc2e0104f800e3e1bb4652583d1f"
a = argparse.ArgumentParser()
a.add_argument("src"); a.add_argument("out"); a.add_argument("--check"); a.add_argument("--test", action="store_true"); a.add_argument("--threads", type=int, default=min(6, max(2, (os.cpu_count() or 4) // 2)))
a.add_argument("--every", type=int, default=3, help="how often the model looks; frames between are filled in, but always looked at when something moves. 1 = every frame")
a.add_argument("--tight", type=float, default=.12, help="0-0.4, higher trims more edge if a halo shows")
a = a.parse_args()
if not os.path.isfile(a.src): sys.exit(f"File not found: {a.src}")
try:
    import cv2, numpy as np, onnxruntime as ort
    ff = os.environ.get("HYPERFRAMES_FFMPEG_PATH") or shutil.which("ffmpeg")
    if not ff:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError as e:
    sys.exit(f"Missing {e.name}. Run once:  python -m pip install onnxruntime opencv-python numpy imageio-ffmpeg")

model = os.path.join(os.path.expanduser("~"), ".u2net", "u2net_human_seg.onnx")
if not os.path.isfile(model):
    os.makedirs(os.path.dirname(model), exist_ok=True); part = model + ".part"
    for attempt in range(8):
        have = os.path.getsize(part) if os.path.isfile(part) else 0
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": f"bytes={have}-"}), timeout=30) as r, open(part, "ab" if r.status == 206 else "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            if os.path.getsize(part) >= SIZE: break
        except Exception as e:
            if "416" in str(e): break
            print(f"Download paused ({e}), trying again")
    if not os.path.isfile(part): sys.exit("The model could not be downloaded. Check the internet and run again.")
    if os.path.getsize(part) < SIZE: sys.exit("The download stopped early. Run the same command again to continue it.")
    if hashlib.md5(open(part, "rb").read()).hexdigest() != MD5:
        sys.exit(f"The model did not download correctly. Delete {part} and run again.")
    os.replace(part, model)

opt = ort.SessionOptions(); opt.intra_op_num_threads = a.threads
net = ort.InferenceSession(model, opt, providers=["CPUExecutionProvider"]); inp = net.get_inputs()[0].name
def raw_mask(bgr):
    x = cv2.resize(bgr, (320, 320), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype("float32"); x /= max(x.max(), 1)
    x = (x - (.485, .456, .406)) / (.229, .224, .225)
    m = net.run(None, {inp: x.transpose(2, 0, 1)[None].astype("float32")})[0][0, 0]
    return (m - m.min()) / (m.max() - m.min() + 1e-6)
def refine(bgr, m):
    """Snap the small soft mask to real edges (guided filter), then lift background colour out of the edge. The wide, soft parts are worked out on a small copy: same result, much faster."""
    h, w = bgr.shape[:2]; q = 4 if min(h, w) >= 700 else 2 if min(h, w) >= 350 else 1; W, H = max(1, w // q), max(1, h // q); up = lambda z: cv2.resize(z, (w, h), interpolation=cv2.INTER_LINEAR)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype("float32") / 255; gs = cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA); r = max(4, round(min(h, w) / 90)); ms = cv2.resize(m.astype("float32"), (W, H), interpolation=cv2.INTER_CUBIC); rs = max(1, round(r / q)); box = lambda z: cv2.blur(z, (2 * rs + 1,) * 2)
    mg, mm = box(gs), box(ms); A = (box(gs * ms) - mg * mm) / (box(gs * gs) - mg * mg + 4e-4); al = up(box(A)) * g + up(box(mm - A * mg))
    al = np.clip((al - a.tight) / (.94 - a.tight), 0, 1); al = al * al * (3 - 2 * al)
    n, lab, st, _ = cv2.connectedComponentsWithStats((cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA) > .3).astype("uint8"))
    if n > 2:
        big = st[1:, 4].max(); drop = np.isin(lab, [i for i in range(1, n) if st[i, 4] < big * .04]).astype("uint8")
        if drop.any(): al[cv2.resize(cv2.dilate(drop, np.ones((3, 3), "uint8")), (w, h), interpolation=cv2.INTER_NEAREST) > 0] = 0
    f = bgr.astype("float32"); fs = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA); core = (cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA) > .97).astype("float32"); K = (2 * max(1, round(3 * r / q)) + 1,) * 2; cb = cv2.blur(core, K)
    fill = up(cv2.blur(fs * core[..., None], K) / (cb[..., None] + 1e-3)); mix = (1 - al) * up(np.clip(cb * 8, 0, 1)) * .85; edge = (mix > .004) & (al > .002)
    out = np.dstack([bgr, np.zeros((h, w), "uint8")]); k = mix[edge][:, None]; out[..., :3][edge] = np.clip(f[edge] * (1 - k) + fill[edge] * k, 0, 255); out[..., 3] = al * 255
    return out

if a.src.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp")):
    img = cv2.imdecode(np.fromfile(a.src, "uint8"), cv2.IMREAD_COLOR)
    if img is None: sys.exit("That picture could not be read.")
    cv2.imencode(".png", refine(img, raw_mask(img)))[1].tofile(a.out); print(f"Saved {a.out}"); sys.exit()

def label(f):
    """Colour standard written in the file: matrix, primaries, curve. Players guess by size when it is missing, so the same guess is made here."""
    t = subprocess.run([ff, "-hide_banner", "-i", f], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    line = next((q for q in t.splitlines() if " Video: " in q), ""); q = re.search(r"yuv\w*\((?:(?:tv|pc), )?([\w-]+(?:/[\w-]+/[\w-]+)?)", line); v = (q[1].split("/") if q else [""]); v = v * 3 if len(v) == 1 else v
    size = re.search(r", (\d{2,5})x(\d{2,5})", line); std = "bt709" if not size or min(int(size[1]), int(size[2])) >= 700 else "smpte170m"; ok = lambda z: z and z not in ("unknown", "progressive", "tv", "pc", "gbr", "reserved")
    m = v[0] if ok(v[0]) else std; return m, v[1] if ok(v[1]) else m.replace("bt2020nc", "bt2020"), v[2] if ok(v[2]) else m.replace("bt2020nc", "bt709")
def colours(src, out):
    """Largest colour difference between clip and cutout inside the person, on three moments. The stored values are compared, before any player changes them."""
    c = cv2.VideoCapture(src); W, H, n = int(c.get(3)), int(c.get(4)), c.get(7) / (c.get(5) or 30); worst = 0
    if label(src)[0] != label(out)[0]: return 99
    def raw(f, t, pix, *more):
        b = np.frombuffer(subprocess.run([ff, "-v", "error", *more, "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-pix_fmt", pix, "-f", "rawvideo", "-"], capture_output=True).stdout, "uint8")
        return b.reshape(-1, H, W).astype("float32") if b.size and b.size % (W * H) == 0 else None
    for k in (.25, .5, .75):
        p, q = raw(src, n * k, "yuv444p"), raw(out, n * k, "yuva444p", "-c:v", "libvpx-vp9")
        if p is None or q is None: continue
        inside = cv2.erode((q[3] > 250).astype("uint8"), np.ones((9, 9), "uint8")) > 0
        if inside.sum() > 500: hue = inside & (np.abs(p[1:3] - 128).max(0) > 6); hue = hue if hue.sum() > 500 else inside; worst = max(worst, *(abs(float((p[j] - q[j])[hue].mean())) for j in (0, 1, 2)))
    return worst
def judge():
    d = colours(a.src, a.out)
    if d > 1.5: sys.exit(f"The person in {a.out} has other colours than the clip ({'another colour standard' if d == 99 else f'{d:.1f} steps off'}): skin would look wrong. Make the cutout again with this script.")
    print(f"Colours match the clip ({d:.1f} steps off).", flush=True)
if a.test: judge(); sys.exit()

cap = cv2.VideoCapture(a.src); fps = cap.get(cv2.CAP_PROP_FPS) or 30; total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); ok, frame = cap.read()
if not ok: sys.exit("That video could not be read.")
h, w = frame.shape[:2]
enc = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-", "-an",
    # OpenCV always reads with the bt601 table. Written back with the same table the values are the clip's own; then they get the clip's own label.
    "-vf", "scale=out_color_matrix=bt601:out_range=tv,format=yuva420p,setparams=range=tv:colorspace={}:color_primaries={}:color_trc={}".format(*label(a.src)), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-crf", "16", "-b:v", "0", "-g", str(round(fps)), "-deadline", "realtime", "-cpu-used", "6", "-row-mt", "1", "-threads", str(a.threads), a.out], stdin=subprocess.PIPE)
AHEAD = 8   # frames looked at before and after, to repair moments where the model loses a part of the body
looked = 0
def tiny(f): return cv2.blur(cv2.resize(f, (320, 320), interpolation=cv2.INTER_AREA), (3, 3)).astype("int16")
def look(f): global looked; looked += 1; return raw_mask(f)
last = None
def items(fs):
    """The model looks at the last picture of the group. Between two looks the mask is blended, unless the person moved: then it looks again."""
    global last
    sm = [tiny(f) for f in fs]; end = look(fs[-1]); out = []
    for n, (f, z) in enumerate(zip(fs[:-1], sm)):
        k = (n + 1) / len(fs); calm = last is not None and (np.abs(last[1] - end) > .5).mean() < .006 and (np.abs(z - last[2]).max(2) > 26).mean() < .03 and (np.abs(z - sm[-1]).max(2) > 26).mean() < .03
        out.append((f, last[1] * (1 - k) + end * k if calm else look(f), z))
    out.append((fs[-1], end, sm[-1])); last = out[-1]; return out
def body(m, small, others):
    """Where a neighbouring frame shows body and the picture there looks the same as now."""
    best = np.zeros_like(m)
    for _, m2, s2 in others: best = np.maximum(best, np.where((m2 > .8) & (np.abs(s2 - small).max(2) < 16), m2, 0))
    return best
from collections import deque
from concurrent.futures import ThreadPoolExecutor
past, queue, mended = deque(maxlen=AHEAD), deque(), 0
queue.extend(items([frame]))
prev, i, shots, picks = None, 0, [], {int(max(total, 1) * p) for p in (.04, .2, .4, .6, .8, .95)}
jobs, pool, sent = deque(), ThreadPoolExecutor(3), 0
def put(rgba):
    global sent
    enc.stdin.write(rgba.tobytes())
    if a.check and sent in picks: al = rgba[..., 3:] / 255; shots.append((rgba[..., :3] * al + np.array([80, 230, 60]) * (1 - al)).astype("uint8"))
    sent += 1
while queue:
    while ok and len(queue) <= AHEAD:
        fs = []
        while ok and len(fs) < max(1, a.every):
            ok, frame = cap.read()
            if ok: fs.append(frame)
        if fs: queue.extend(items(fs))
    frame, m, small = queue.popleft(); hole = np.minimum(body(m, small, past), body(m, small, list(queue)[:AHEAD])); lost = (m < .6) & (hole > .8)
    if lost.mean() > .002: m = np.where(cv2.dilate(lost.astype("uint8"), np.ones((5, 5), "uint8")) > 0, np.maximum(m, hole), m); mended += 1
    past.append((frame, m, small))
    if prev is not None:  # calm flicker where nothing really moved, follow at once where it did
        d = np.abs(m - prev); m = np.where(d < .35, .55 * m + .45 * prev, m)
    prev = m; jobs.append(pool.submit(refine, frame, m))
    while jobs and (len(jobs) > 6 or not queue): put(jobs.popleft().result())
    i += 1
    if i % 30 == 0: print(f"{i} of about {total} frames", flush=True)
enc.stdin.close()
if enc.wait(): sys.exit("The transparent video could not be written.")
judge()
if a.check and shots:
    shots += [np.zeros_like(shots[0])] * (-len(shots) % 3)
    cv2.imencode(".jpg", np.vstack([np.hstack(shots[j:j + 3]) for j in range(0, len(shots), 3)]))[1].tofile(a.check)
print(f"{i} frames at {fps:.3g} fps saved to {a.out}" + (f", {mended} frames mended" if mended else "") + f"; the model looked at {looked}")
