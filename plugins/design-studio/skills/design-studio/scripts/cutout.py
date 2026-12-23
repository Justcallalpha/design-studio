"""Cut a person out of a video or photo on this computer. Nothing is uploaded.

  python cutout.py clip.mp4 cut.webm        transparent video for the web and HyperFrames
  python cutout.py photo.jpg cut.png        transparent picture
  python cutout.py clip.mp4 cut.webm --test  only checks that a finished cutout has the colours of its clip
  python cutout.py clip.mp4 cut.webm --check check.jpg    also saves six frames on bright green to inspect

Needs once:  python -m pip install onnxruntime opencv-python numpy imageio-ffmpeg
The first run downloads two models, 270 MB together, and resumes if interrupted: Robust Video Matting (GPL-3.0, sees every finger and remembers the frame before) and U-2-Net human (Apache-2.0, for photos and for legs).
Sound is not kept: use the original clip as the voice track.
"""
import plain
import argparse, hashlib, os, re, shutil, subprocess, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx"
SIZE = 175997641
MD5 = "c09ddc2e0104f800e3e1bb4652583d1f"
VIDEO = ("https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx", 107479165, "4fed662203745b880238f8e91061462f")
a = argparse.ArgumentParser()
a.add_argument("src"); a.add_argument("out"); a.add_argument("--check"); a.add_argument("--test", action="store_true"); a.add_argument("--threads", type=int, default=min(6, max(2, (os.cpu_count() or 4) // 2)))
a.add_argument("--start", type=float, default=0, help="for a quick test: begin at this second"); a.add_argument("--seconds", type=float, default=0, help="for a quick test: only this many seconds")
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

def fetch(url, size, md5):
    model = os.path.join(os.path.expanduser("~"), ".u2net", url.rsplit("/", 1)[1])
    if os.path.isfile(model): return model
    os.makedirs(os.path.dirname(model), exist_ok=True); part = model + ".part"
    for attempt in range(8):
        have = os.path.getsize(part) if os.path.isfile(part) else 0
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={have}-"}), timeout=30) as r, open(part, "ab" if r.status == 206 else "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            if os.path.getsize(part) >= size: break
        except Exception as e:
            if "416" in str(e): break
            print(f"Download paused ({e}), trying again")
    if not os.path.isfile(part): sys.exit("The model could not be downloaded. Check the internet and run again.")
    if os.path.getsize(part) < size: sys.exit("The download stopped early. Run the same command again to continue it.")
    if hashlib.md5(open(part, "rb").read()).hexdigest() != md5: sys.exit(f"The model did not download correctly. Delete {part} and run again.")
    os.replace(part, model); return model

opt = ort.SessionOptions(); opt.intra_op_num_threads = a.threads
net = ort.InferenceSession(fetch(URL, SIZE, MD5), opt, providers=["CPUExecutionProvider"]); inp = net.get_inputs()[0].name
def raw_mask(bgr):
    x = cv2.resize(bgr, (320, 320), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype("float32"); x /= max(x.max(), 1)
    x = (x - (.485, .456, .406)) / (.229, .224, .225)
    m = net.run(None, {inp: x.transpose(2, 0, 1)[None].astype("float32")})[0][0, 0]
    return (m - m.min()) / (m.max() - m.min() + 1e-6)
def refine(bgr, m, fine=90):
    """Snap the small soft mask to real edges (guided filter), then lift background colour out of the edge. The wide, soft parts are worked out on a small copy: same result, much faster."""
    h, w = bgr.shape[:2]; q = 4 if min(h, w) >= 700 else 2 if min(h, w) >= 350 else 1; W, H = max(1, w // q), max(1, h // q); up = lambda z: cv2.resize(z, (w, h), interpolation=cv2.INTER_LINEAR)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype("float32") / 255; gs = cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA); r = max(3, round(min(h, w) / fine)); ms = cv2.resize(m.astype("float32"), (W, H), interpolation=cv2.INTER_CUBIC); rs = max(1, round(r / q)); box = lambda z: cv2.blur(z, (2 * rs + 1,) * 2)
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

cap = cv2.VideoCapture(a.src); fps = cap.get(cv2.CAP_PROP_FPS) or 30; total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); a.start and cap.set(cv2.CAP_PROP_POS_FRAMES, round(a.start * fps)); total = min(total, round(a.seconds * fps)) if a.seconds else total; ok, frame = cap.read()
if not ok: sys.exit("That video could not be read.")
h, w = frame.shape[:2]
enc = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-", "-an",
    # OpenCV always reads with the bt601 table. Written back with the same table the values are the clip's own; then they get the clip's own label.
    "-vf", "scale=out_color_matrix=bt601:out_range=tv,format=yuva420p,setparams=range=tv:colorspace={}:color_primaries={}:color_trc={}".format(*label(a.src)), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-crf", "16", "-b:v", "0", "-g", str(round(fps)), "-deadline", "realtime", "-cpu-used", "6", "-row-mt", "1", "-threads", str(a.threads), a.out], stdin=subprocess.PIPE)
# The video model remembers what it saw, so fingers and hair stay steady. After a cut it must forget, and look at the first picture a few times.
# Its one weakness: legs in light trousers against a light floor. Below the waist the photo model, which is good at whole bodies, helps.
rvm = ort.InferenceSession(fetch(*VIDEO), opt, providers=["CPUExecutionProvider"]); blank = [np.zeros((1, 1, 1, 1), "float32")] * 4; memory = blank; SHORT = min(720, w, h)
def see(bgr):
    global memory
    z = SHORT / min(w, h); q = cv2.resize(bgr, (round(w * z), round(h * z)), interpolation=cv2.INTER_AREA); x = (q[:, :, ::-1].astype("float32") / 255).transpose(2, 0, 1)[None]
    out = rvm.run(None, {"src": x, **dict(zip(("r1i", "r2i", "r3i", "r4i"), memory)), "downsample_ratio": np.array([min(1, 512 / max(q.shape[:2]))], "float32")}); memory = out[2:]; return out[1][0, 0]
face = None
try: face = cv2.FaceDetectorYN.create("onnx", np.fromfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "face", "yunet.onnx"), "uint8"), np.zeros(0, "uint8"), (320, 320), .6)
except Exception: pass
faces = []
def alone(m):
    """Takes away figures beside the person that have no face: a reflection in a mirror, a poster, a coat on a chair. A hand of the person stays."""
    k = cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); n, lab, st, _ = cv2.connectedComponentsWithStats((k > .35).astype("uint8"))
    if n < 3 or not faces: return m
    H1, W1 = k.shape; own = [q for q in range(1, n) if any(st[q, 0] <= x * W1 <= st[q, 0] + st[q, 2] and st[q, 1] <= y * H1 <= st[q, 1] + st[q, 3] and (lab[max(0, int(y * H1) - 3):int(y * H1) + 4, max(0, int(x * W1) - 3):int(x * W1) + 4] == q).any() for x, y in faces)]
    if not own: return m
    pad = W1 * .06; near = lambda q: any(st[q, 0] + st[q, 2] > st[p, 0] - pad and st[q, 0] < st[p, 0] + st[p, 2] + pad for p in own); drop = [q for q in range(1, n) if q not in own and not (near(q) and st[q, 4] < max(st[p, 4] for p in own) * .1)]
    return m * (1 - cv2.resize(cv2.dilate(np.isin(lab, drop).astype("float32"), np.ones((5, 5))), (m.shape[1], m.shape[0]))) if drop else m
def waist(bgr, before):
    """Where the legs begin, from the size of the face."""
    global faces
    if face is None: return before
    z = 640 / max(h, w); q = cv2.resize(bgr, (round(w * z), round(h * z))); face.setInputSize((q.shape[1], q.shape[0])); r = face.detect(q)[1]
    if r is None: return before
    faces = [((v[0] + v[2] / 2) / q.shape[1], (v[1] + v[3] / 2) / q.shape[0]) for v in r if v[2] > max(u[2] for u in r) * .5]   # a much smaller one is a reflection or a picture
    x, y, fw, fh = max(r, key=lambda v: v[2] * v[3])[:4]; return (y + fh * 2.7) / q.shape[0]
from collections import deque
from concurrent.futures import ThreadPoolExecutor
i, shots, picks = 0, [], {int(max(total, 1) * p) for p in (.04, .2, .4, .6, .8, .95)}
jobs, pool, sent = deque(), ThreadPoolExecutor(3), 0
def put(rgba):
    global sent
    enc.stdin.write(rgba.tobytes())
    if a.check and sent in picks: al = rgba[..., 3:] / 255; shots.append((rgba[..., :3] * al + np.array([80, 230, 60]) * (1 - al)).astype("uint8"))
    sent += 1
tiny = lambda f: cv2.resize(f, (64, 64), interpolation=cv2.INTER_AREA).astype("int16"); last, legs, goal, low, mended = None, None, None, .75, 0; STEP = 5
while ok and (i < total or not a.seconds):
    now = tiny(frame); cut = last is None or np.abs(now - last).mean() > 24; last = now
    if cut:
        memory = blank; [see(frame) for _ in range(4)]
    m = see(frame)
    if cut or i % STEP == 0:
        goal = cv2.resize(raw_mask(frame), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_CUBIC); low = waist(frame, low); legs = goal if cut else legs
    legs = legs + (goal - legs) * .35; hh = m.shape[0]; ramp = np.clip((np.arange(hh)[:, None] / hh - low) / .05, 0, 1); help_ = np.clip((legs - .75) / .2, 0, 1) * ramp; m = alone(m)
    row = np.flatnonzero(m[int(hh * max(0, low - .1)):max(1, int(hh * min(.98, low)))].max(0) > .6) if low < 1 else []   # legs hang from the body: nothing wider than it, so no chair and no table
    if len(row): x = np.arange(m.shape[1]); e = m.shape[1] * .03; help_ = help_ * np.clip(np.minimum(x - row[0], row[-1] - x) / e, 0, 1)
    if (help_ - m > .5).mean() > .002: mended += 1
    if m.mean() < .01 < .03 < goal.mean(): m = np.clip(goal, 0, 1)   # a figure the video model does not know
    m = np.maximum(m, help_).astype("float32"); jobs.append(pool.submit(refine, frame, m, 300))
    while len(jobs) > 6: put(jobs.popleft().result())
    i += 1; ok, frame = cap.read()
    if i % 30 == 0: print(f"{i} of about {total} frames", flush=True)
while jobs: put(jobs.popleft().result())
enc.stdin.close()
if enc.wait(): sys.exit("The transparent video could not be written.")
if not a.start and not a.seconds: judge()
if a.check and shots:
    shots += [np.zeros_like(shots[0])] * (-len(shots) % 3)
    cv2.imencode(".jpg", np.vstack([np.hstack(shots[j:j + 3]) for j in range(0, len(shots), 3)]))[1].tofile(a.check)
print(f"{i} frames at {fps:.3g} fps saved to {a.out}" + (f", legs helped in {mended}" if mended else ""))
