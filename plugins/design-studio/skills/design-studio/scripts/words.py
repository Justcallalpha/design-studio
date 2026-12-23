"""Word-by-word timings for a video or audio file, made on this computer (nothing is uploaded).

  python words.py clip.mp4 [-o words.json] [--lang ur] [--model small]

Needs once:  python -m pip install faster-whisper imageio-ffmpeg
Writes [{"text","start","end"}] in seconds. Read it before using it: names and
mixed Urdu/English are the words it gets wrong. --lang keeps the spoken language;
leave it out and the language is detected.
"""
import plain
import argparse, json, os, shutil, subprocess, sys
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
a = argparse.ArgumentParser()
a.add_argument("media"); a.add_argument("-o", "--out"); a.add_argument("--lang")
a.add_argument("--model", default="small"); a.add_argument("--threads", type=int, default=6)
a = a.parse_args()
if not os.path.isfile(a.media): sys.exit(f"File not found: {a.media}")
try:
    import numpy as np
    from faster_whisper import WhisperModel
    ff = os.environ.get("HYPERFRAMES_FFMPEG_PATH") or shutil.which("ffmpeg")
    if not ff:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    sys.exit("Run this once first:  python -m pip install faster-whisper imageio-ffmpeg")
# FFmpeg decodes here because faster-whisper's own reader breaks with some versions of av.
pcm = subprocess.run([ff, "-v", "error", "-i", a.media, "-vn", "-ac", "1", "-ar", "16000", "-af", "aresample=async=1:first_pts=0", "-f", "s16le", "-"], capture_output=True)
if pcm.returncode or not pcm.stdout: sys.exit("No sound could be read: " + pcm.stderr.decode(errors="replace")[:300])
audio = np.frombuffer(pcm.stdout, np.int16).astype("float32") / 32768
model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=a.threads)
segs, info = model.transcribe(audio, language=a.lang, word_timestamps=True, vad_filter=True, beam_size=5)
words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in s.words]
out = a.out or os.path.splitext(a.media)[0] + ".words.json"
json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sys.stdout.reconfigure(encoding="utf-8")
print(f"{len(words)} words, language {info.language}, saved to {out}")
print(" ".join(w["text"] for w in words)[:2000])
