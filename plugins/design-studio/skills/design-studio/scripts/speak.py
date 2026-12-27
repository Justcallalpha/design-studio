"""A computer voice for a film, free and on this computer. English. Only when the user asks for one; their own voice is always better.

  python speak.py voices
  python speak.py try "One strong line of the script" --voices eve,anna,paul     the same line in several voices, to choose from
  python speak.py lines.txt --voice eve [--out voice.wav] [--takes 4]            the whole script
  python speak.py lines.txt --voice eve --use 3=2,5=1                            other takes for lines 3 and 5; nothing is spoken again

lines.txt, one spoken line each:   pause before it in seconds | speed | text        0.4 | 0.95 | Then the seat was empty.
Every line is spoken several times. A take in which speech recognition hears other words is thrown out, and of the rest the one whose
melody moves most is used. Writes voice.wav, voice.json (time of every line) and voice.credits.txt (this must go with the film).
There is no copying of a real person's voice here, and none is to be added: for the user's own voice, let them record it.
"""
import plain
import argparse, difflib, json, os, re, subprocess, sys, wave
import numpy as np
VCTK = "VCTK recordings, University of Edinburgh, CC BY 4.0"; ZERO = "Voice-Zero, CC0"
VOICES = {"eve": ("woman, lively", VCTK), "anna": ("woman", VCTK), "vera": ("woman", VCTK), "fantine": ("woman", VCTK), "eponine": ("woman", VCTK), "azelma": ("woman", VCTK),
          "mary": ("woman", VCTK), "jane": ("woman", VCTK), "caro_davy": ("woman, reads a book", ZERO), "alba": ("woman, casual", "Alba MacKenna, CC BY 4.0"),
          "charles": ("man", VCTK), "paul": ("man", VCTK), "michael": ("man", VCTK), "bill_boerst": ("man, reads a book", ZERO), "peter_yearsley": ("man, reads a book", ZERO), "stuart_bell": ("man, reads a book", ZERO)}
WORK = r'''
import json, sys, numpy as np, torch
from pocket_tts import TTSModel
m = TTSModel.load_model(); state = {}
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    s = state.get(j["voice"]) or state.setdefault(j["voice"], m.get_state_for_audio_prompt(j["voice"]))
    torch.manual_seed(j["seed"]); a = m.generate_audio(s, j["text"]).numpy().reshape(-1); np.save(j["file"], a.astype("float32")); print("SR", m.sample_rate, flush=True)
'''
def speak(jobs, folder):
    import extras
    exe = extras.need("voice"); f = os.path.join(folder, "jobs.json"); json.dump(jobs, open(f, "w", encoding="utf-8"))
    p = subprocess.run([exe, "-c", WORK, f], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "HF_HUB_DISABLE_SYMLINKS_WARNING": "1", "PYTHONUTF8": "1"})
    if p.returncode: sys.exit("The voice stopped: " + (p.stderr.strip().splitlines() or ["no reason given"])[-1])
    return int(re.findall(r"^SR (\d+)", p.stdout, re.M)[-1])
def trim(a, sr):
    e = np.convolve(np.abs(a), np.ones(sr // 100) / (sr // 100), "same"); on = np.where(e > .012 * np.abs(a).max() + 1e-4)[0]
    return a[max(0, on[0] - sr // 50): on[-1] + int(.06 * sr)] if len(on) else a
def melody(a, sr):
    """How far the pitch moves, in half tones: a flat voice sounds like a machine."""
    n, h = int(.04 * sr), int(.02 * sr); lo, hi = int(sr / 400), int(sr / 70); f = []; top = np.abs(a).max() * .1
    for i in range(0, len(a) - n - hi, h):
        w = a[i:i + n + hi]
        if np.abs(w[:n]).max() < top: continue
        c = np.array([np.dot(w[:n], w[k:k + n]) / (np.linalg.norm(w[:n]) * np.linalg.norm(w[k:k + n]) + 1e-9) for k in range(lo, hi, 2)]); k = int(np.argmax(c > .93 * c.max()))   # the first good match, not the best: later ones are an octave too low
        while k + 1 < len(c) and c[k + 1] > c[k]: k += 1
        if c[k] > .6: f.append(12 * np.log2(sr / (lo + 2 * k)))
    f = np.array(f); f = f[np.abs(f - np.median(f)) < 9] if len(f) else f
    return float(np.percentile(f, 90) - np.percentile(f, 10)) if len(f) > 8 else 0.
def plainwords(t): return re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split()
def ff():
    import shutil
    if p := os.environ.get("HYPERFRAMES_FFMPEG_PATH") or shutil.which("ffmpeg"): return p
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def change(a, sr, to=None, speed=1.):
    """Another sample rate or speed; the pitch stays."""
    return np.frombuffer(subprocess.run([ff(), "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-i", "-", "-af", f"atempo={speed:.4f}", "-ar", str(to or sr), "-f", "f32le", "-"], input=a.astype("<f4").tobytes(), capture_output=True, check=True).stdout, "<f4")
def save(path, a, sr):
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
def known(v): return v if v in VOICES else sys.exit(f"No voice '{v}'. There are: {', '.join(VOICES)}")
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("what"); p.add_argument("text", nargs="?")
    p.add_argument("--voice", default="eve"); p.add_argument("--voices", default="eve,anna,alba,paul,michael"); p.add_argument("--out", default="voice.wav"); p.add_argument("--takes", type=int, default=4); p.add_argument("--use", default="")
    a = p.parse_args(); base = os.path.splitext(os.path.abspath(a.out))[0]
    if a.what == "voices":
        for v, (k, c) in VOICES.items(): print(f"{v:15} {k:20} {c}")
        return
    if a.what == "try":
        if not a.text: sys.exit('Write the line to try:  python speak.py try "..."')
        names = [known(v.strip()) for v in a.voices.split(",")]; folder = base + "_try"; os.makedirs(folder, exist_ok=True)
        sr = speak([{"voice": v, "seed": 1, "text": a.text, "file": os.path.join(folder, v + ".npy")} for v in names], folder)
        for v in names: f = os.path.join(folder, v + ".npy"); save(f[:-4] + ".wav", trim(np.load(f), sr), sr); os.remove(f)
        os.remove(os.path.join(folder, "jobs.json")); print(f"{len(names)} voices in {folder}: {', '.join(names)}"); return
    known(a.voice); L = []
    for n, s in enumerate(open(a.what, encoding="utf-8-sig"), 1):
        if not s.strip(): continue
        c = [x.strip() for x in s.split("|", 2)]
        try: L.append((float(c[0]), float(c[1]), c[2]) if len(c) == 3 else (.25, 1., s.strip()))
        except ValueError: sys.exit(f"{a.what} line {n}: write  pause | speed | text   for example  0.4 | 0.95 | Then the seat was empty.")
        if not c[-1] or not .7 <= L[-1][1] <= 1.5 or not 0 <= L[-1][0] <= 10: sys.exit(f"{a.what} line {n}: the speed goes from 0.7 to 1.5, the pause from 0 to 10 seconds, and the text cannot be empty.")
    if not L: sys.exit(f"{a.what} is empty.")
    folder = base + "_takes"; note = os.path.join(folder, "takes.json"); key = [a.voice, [x[2] for x in L]]
    old = json.load(open(note, encoding="utf-8")) if os.path.isfile(note) else {}
    try: use = {int(x.split("=")[0]): int(x.split("=")[1]) for x in a.use.split(",") if x}
    except (ValueError, IndexError): sys.exit("--use is written like 3=2,5=1 (line=take)")
    if old.get("key") != key:
        if use: sys.exit("The words or the voice changed, so there are no takes to choose from yet. Run it once without --use.")
        os.makedirs(folder, exist_ok=True); jobs = [{"voice": a.voice, "seed": 7 * i + t, "text": x[2], "file": os.path.join(folder, f"{i + 1}_{t + 1}.npy")} for i, x in enumerate(L) for t in range(max(1, a.takes))]
        sr = speak(jobs, folder); os.remove(os.path.join(folder, "jobs.json"))
        from faster_whisper import WhisperModel
        ear = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=6); T = []
        for j in jobs:
            w = trim(np.load(j["file"]), sr); os.remove(j["file"]); save(j["file"][:-4] + ".wav", w, sr)
            heard = " ".join(s.text for s in ear.transcribe(change(np.pad(w, sr // 4), sr, 16000), language="en", beam_size=5)[0]).strip()
            T.append({"right": round(difflib.SequenceMatcher(None, plainwords(j["text"]), plainwords(heard)).ratio(), 2), "melody": round(melody(w, sr), 1), "heard": heard, "seconds": round(len(w) / sr, 2)})
        k = max(1, a.takes); old = {"key": key, "sr": sr, "lines": [T[i * k:i * k + k] for i in range(len(L))]}; json.dump(old, open(note, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    sr = old["sr"]; parts, t, log = [], 0, []
    for i, (pause, speed, text) in enumerate(L, 1):
        takes = old["lines"][i - 1]; best = max(x["right"] for x in takes); n = use.get(i) or 1 + max((q for q, x in enumerate(takes) if x["right"] == best), key=lambda q: takes[q]["melody"])
        if not 1 <= n <= len(takes): sys.exit(f"Line {i} has takes 1 to {len(takes)}.")
        with wave.open(os.path.join(folder, f"{i}_{n}.wav")) as w: s = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
        s = change(s, sr, speed=speed) if speed != 1 else s; q = int(pause * sr); parts += [np.zeros(q), s]; t += q
        log.append({"text": text, "start": round(t / sr, 3), "end": round((t + len(s)) / sr, 3), "take": n}); t += len(s); x = takes[n - 1]
        print(f"{log[-1]['start']:7.2f}  line {i}, take {n}, melody {x['melody']}, {len(text.split()) / (len(s) / sr):.1f} words a second: {text}" + ("" if x["right"] == 1 else f"\n         CHECK: heard as \"{x['heard']}\". Numbers and names are often only written differently; otherwise write the word as it sounds"))
    save(base + ".wav", np.concatenate(parts + [np.zeros(int(.3 * sr))]), sr); json.dump(log, open(base + ".json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    open(base + ".credits.txt", "w", encoding="utf-8").write(f'Voice: computer voice, Pocket TTS by Kyutai (CC BY 4.0), voice "{a.voice}" ({VOICES[a.voice][1]})\n')
    print(f"{t / sr:.1f} s in {base}.wav. All takes: {folder}. Delete that folder when the film is approved.")
if __name__ == "__main__": main()
