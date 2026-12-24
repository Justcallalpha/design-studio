"""Imported first by every script: what is missing or wrong is said in one plain line instead of a page of code."""
import json, os, sys, urllib.error
NEED = "faster-whisper onnxruntime opencv-python numpy imageio-ffmpeg fonttools ezdxf"
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass
def say(kind, e, tb):
    if issubclass(kind, KeyboardInterrupt): sys.stderr.write("Stopped.\n"); return
    text = f"{kind.__name__} {e}"
    if issubclass(kind, ModuleNotFoundError): m = f'A part is missing: {e.name}. Ask the user, then run once:\n  "{sys.executable}" -m pip install {NEED}'
    elif issubclass(kind, json.JSONDecodeError): m = f"A .json file has a mistake in line {e.lineno}, column {e.colno}: {e.msg}. Near: {e.doc[max(0, e.pos - 40):e.pos + 20]!r}"
    elif issubclass(kind, (urllib.error.URLError, ConnectionError, TimeoutError)) or any(w in text for w in ("LocalEntryNotFound", "ConnectError", "getaddrinfo", "MaxRetry", "Max retries", "offline mode")): m = "Something has to be downloaded once and the internet cannot be reached. Connect and run the same line again; later runs need no internet."
    elif issubclass(kind, FileNotFoundError): m = f"File not found: {e.filename or e}"
    elif issubclass(kind, PermissionError): m = f"Not allowed to write {e.filename}. Is the file open in another program, or in a OneDrive folder that is syncing? Close it or work in another folder."
    elif "No space left" in text: m = "The disk is full."
    else:
        import traceback; last = traceback.extract_tb(tb)[-1]; sys.stderr.write("".join(traceback.format_exception(kind, e, tb)[-3:])); m = f"Stopped by a mistake in {os.path.basename(last.filename)}, line {last.lineno}. Do not guess round it: check the input against `-h`, then tell the user what stopped."
    sys.stderr.write(m + "\n")
sys.excepthook = say
