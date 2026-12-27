"""Takes the voice out of a recording with music or effects under it, on this computer. For films whose voice stays while music and effects are new.

  python vocals.py film.mp4 [--out FOLDER]      writes voice.wav and rest.wav (music, effects, room), exactly as long as the film

Only with a recording the user may use. Singing counts as voice. Listen to the pauses: what is left there will be heard under quiet new music.
"""
import plain
import argparse, os, subprocess, sys
WORK = r'''
import subprocess, sys, numpy as np, torch
from demucs.pretrained import get_model
from demucs.apply import apply_model
src, out, ff = sys.argv[1:4]; m = get_model("htdemucs").eval(); sr = m.samplerate
p = subprocess.run([ff, "-v", "error", "-i", src, "-vn", "-af", "aresample=async=1:first_pts=0", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"], capture_output=True)
if not p.stdout: sys.exit("no sound could be read from this file")
x = torch.from_numpy(np.frombuffer(p.stdout, "<f4").reshape(-1, 2).T.copy()); r = x.mean(0); d = r.std() + 1e-8; torch.manual_seed(1)
with torch.no_grad(): v = apply_model(m, ((x - r.mean()) / d)[None], shifts=1, split=True, overlap=.25, device="cpu")[0][m.sources.index("vocals")] * d
db = lambda a: 20 * float(torch.log10(a.pow(2).mean().sqrt() + 1e-9))
for n, a in (("voice", v), ("rest", x - v)):
    subprocess.run([ff, "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-i", "-", "-ar", "48000", "-c:a", "pcm_s24le", f"{out}/{n}.wav"], input=a.numpy().T.astype("<f4").tobytes(), check=True)
w = v.mean(0); k = sr // 4; e = w[:len(w) // k * k].reshape(-1, k).pow(2).mean(1).sqrt().sort().values
print(f"{x.shape[1] / sr:.1f} s. Voice {db(v):.0f} dB, the rest {db(x - v):.0f} dB, the quietest tenth of the voice track {20 * float(torch.log10(e[len(e) // 10] + 1e-9)):.0f} dB")
'''
if __name__ == "__main__":
    import extras, speak
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("film"); p.add_argument("--out", default="."); a = p.parse_args()
    if not os.path.isfile(a.film): sys.exit(f"File not found: {a.film}")
    exe = extras.need("vocals"); os.makedirs(a.out, exist_ok=True)
    if any(os.path.exists(os.path.join(a.out, n)) for n in ("voice.wav", "rest.wav")): sys.exit(f"{a.out} already has a voice.wav or rest.wav. Choose another folder with --out.")
    r = subprocess.run([exe, "-c", WORK, os.path.abspath(a.film), os.path.abspath(a.out), speak.ff()], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1", "HF_HUB_DISABLE_SYMLINKS_WARNING": "1"})
    if r.returncode: sys.exit("It stopped: " + (r.stderr.strip().splitlines() or ["no reason given"])[-1])
    print(r.stdout.strip() + f"\nvoice.wav and rest.wav are in {os.path.abspath(a.out)}")
