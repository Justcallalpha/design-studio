"""Keeps every state of a piece of work, so "go back" always works.

  python versions.py save FOLDER "bigger title, blue"    keeps the folder as it is now
  python versions.py list FOLDER
  python versions.py back FOLDER 3                       brings number 3 back; the present state is kept first

Copies lie in FOLDER/_versions. Program folders, rendered picture sequences (0001.jpg, 0002.jpg ...) and files over 60 MB (raw films) are not copied and never touched.
"""
import sys; sys.dont_write_bytecode = True
import plain
import argparse, datetime, filecmp, json, os, re, shutil, sys
SKIP = {"_versions", "node_modules", ".git", "__pycache__", ".next", "dist", ".cache", ".venv"}; BIG = 60e6; FRAME = re.compile(r"\d{3,}\.(jpe?g|png|webp|exr|tiff?)$", re.I)
def files(top):
    for d, ds, fs in os.walk(top):
        ds[:] = [q for q in ds if q not in SKIP]; many = [f for f in fs if FRAME.search(f)]; fs = sorted(set(fs) - set(many)) if len(many) > 120 else fs   # the frames of a render: made again from the files that are kept
        for f in fs: p = os.path.join(d, f); yield os.path.relpath(p, top), p
def book(top):
    p = os.path.join(top, "_versions", "versions.json"); return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else []
def save(top, note, quiet=False):
    B = book(top); now = {r: p for r, p in files(top)}; small = {r: p for r, p in now.items() if os.path.getsize(p) <= BIG}
    left = [d for d, ds, fs in os.walk(top) if not set(os.path.relpath(d, top).split(os.sep)) & SKIP and sum(bool(FRAME.search(f)) for f in fs) > 120]
    if left and not quiet: print("Not copied, more than 120 numbered pictures: " + ", ".join(os.path.relpath(d, top) for d in left) + ". If they are originals and not a render, keep a copy yourself.")
    if not now: sys.exit(f"Nothing to keep: {top} is empty.")
    if B:
        old = os.path.join(top, "_versions", B[-1]["dir"]); was = {r for r, _ in files(old)}
        if was == set(small) and all(filecmp.cmp(os.path.join(old, r), p, shallow=False) for r, p in small.items()): quiet or print(f"Nothing has changed since number {B[-1]['n']} ({B[-1]['note']})."); return B[-1]["n"]
    n = B[-1]["n"] + 1 if B else 1; name = f"{n:02d} {re.sub(r'[^\w -]+', '', note)[:40].strip() or 'version'}"; out = os.path.join(top, "_versions", name)
    if shutil.disk_usage(top).free < sum(os.path.getsize(p) for p in small.values()) + 1e9: sys.exit("The disk is nearly full, so no copy was made. Tell the user before changing anything.")
    for r, p in small.items(): q = os.path.join(out, r); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy2(p, q)
    B.append(dict(n=n, note=note, dir=name, when=datetime.datetime.now().strftime("%d %b %Y, %H:%M"), large=sorted(set(now) - set(small)))); p = os.path.join(top, "_versions", "versions.json"); json.dump(B, open(p + ".new", "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(p + ".new", p)
    print(f"Kept as number {n}: {note}" + (f" (large files not copied: {', '.join(B[-1]['large'])})" if B[-1]["large"] else "")); return n
def back(top, n):
    B = book(top); v = next((b for b in B if b["n"] == n), None) or sys.exit(f"There is no number {n}. See: python versions.py list \"{top}\""); src = os.path.join(top, "_versions", v["dir"]); os.path.isdir(src) or sys.exit(f"The copy of number {n} is gone from {src}.")
    save(top, f"before going back to {n}", quiet=True); want = {r for r, _ in files(src)}
    for r, p in list(files(top)):   # what did not exist then goes away; it is safe in the version just kept. Large files stay
        if r not in want and os.path.getsize(p) <= BIG: os.remove(p)
    for r, p in files(src): q = os.path.join(top, r); os.makedirs(os.path.dirname(q) or top, exist_ok=True); shutil.copy2(p, q)
    print(f"Number {n} is back: {v['note']}")
if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("do", choices=["save", "list", "back"]); A.add_argument("folder"); A.add_argument("what", nargs="?", default=""); a = A.parse_args(); top = os.path.abspath(a.folder)
    os.path.isdir(top) or sys.exit(f"Folder not found: {a.folder}")
    if os.path.dirname(top) == top or os.path.normcase(top) == os.path.normcase(os.path.expanduser("~")): sys.exit("Choose the folder of this piece of work, not the whole disk or home folder.")
    if a.do == "save": save(top, a.what or "version")
    elif a.do == "back": back(top, int(a.what) if a.what.isdigit() else sys.exit("Which number? For example: back FOLDER 3"))
    else: print("\n".join(f"{b['n']:3d}  {b['when']}  {b['note']}" for b in book(top)) or "Nothing kept yet.")
