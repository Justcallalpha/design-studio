"""The optional helpers that need PyTorch: the computer voice (speak.py) and taking a voice out of music (vocals.py). Both share one folder, away from everything else.

  python extras.py                    what is installed
  python extras.py install voice      about 390 MB to download, about 1.2 GB on the disk
  python extras.py install vocals     about 245 MB to download, about 1 GB on the disk. The second of the two needs only about 100 to 250 MB more
  python extras.py remove             deletes the folder with both programs

Ask the user before installing, and say the size on the disk. Delete the folder ~/.cache/design-studio-extras to remove them by hand.
"""
import plain
import os, shutil, subprocess, sys
HOME = os.path.join(os.path.expanduser("~"), ".cache", "design-studio-extras")
PY = os.path.join(HOME, "Scripts", "python.exe") if os.name == "nt" else os.path.join(HOME, "bin", "python")
PARTS = {"voice": ("pocket_tts", "pocket-tts==4.0.1", "the computer voice"), "vocals": ("demucs", "demucs==4.1.0", "taking a voice out of music")}
def has(part):
    return os.path.isfile(PY) and not subprocess.run([PY, "-c", f"import {PARTS[part][0]}"], capture_output=True).returncode
def need(part):
    """The Python that has this part, or one plain line that says how to get it."""
    return PY if has(part) else sys.exit(f'{PARTS[part][2].capitalize()} is not installed. Ask the user, then run once:\n  "{sys.executable}" "{os.path.abspath(__file__)}" install {part}')
def install(part):
    if has(part): print(f"Already installed: {PARTS[part][2]}"); return
    free = shutil.disk_usage(os.path.expanduser("~")).free / 1e9
    if free < 4: sys.exit(f"Not installed: only {free:.1f} GB is free on the disk. This needs about 1.2 GB, and the computer should keep some room. Free some space first.")
    if not os.path.isfile(PY): subprocess.run([sys.executable, "-m", "venv", HOME], check=True)
    cpu = ["--extra-index-url", "https://download.pytorch.org/whl/cpu"] if sys.platform == "linux" else []   # the normal Linux package brings gigabytes for graphics cards
    if subprocess.run([PY, "-m", "pip", "install", "--disable-pip-version-check", "-q", PARTS[part][1], *cpu]).returncode or not has(part):
        sys.exit(f"It did not install: {PARTS[part][2]}. Check the internet connection and the free space on the disk, then run the same line again.")
    print(f"Installed: {PARTS[part][2]}")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["remove"]:
        if os.path.isfile(os.path.join(HOME, "pyvenv.cfg")): shutil.rmtree(HOME)
        print("Removed.")
    elif len(a) == 2 and a[0] == "install" and a[1] in PARTS: install(a[1])
    elif a: sys.exit(__doc__)
    else:
        for p in PARTS: print(f"{'installed    ' if has(p) else 'not installed'}  {p}: {PARTS[p][2]}")
