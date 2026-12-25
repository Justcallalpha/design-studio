"""Writes tex.hpp: what stands on the page and the notes, and the hour on the clock.
  python write.py --lines "It was a dark night|Nobody knew that|At midnight she" --time 12:03
Every line but the last is crossed out, the pen lies at the end of the last one. Up to 4 lines, Latin letters."""
import argparse, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(12)


def font(size, names, own=None):
    for n in ([own] if own else []) + names:
        for d in ("", "C:/Windows/Fonts/", "/System/Library/Fonts/", "/System/Library/Fonts/Supplemental/", "/Library/Fonts/"):
            try: return ImageFont.truetype(d + n, size)
            except OSError: pass
    raise SystemExit("No fitting font here. Give one: --font path/to/handwriting.ttf")


def pack(name, im):
    w, h = im.size; d = im.convert("L").tobytes()
    return f"constexpr int {name}_w={w},{name}_h={h};\nconst char* const {name}_rows[]={{\n" + "".join('"' + "".join(chr(65 + (v >> 4)) for v in d[y * w:y * w + w]) + '",\n' for y in range(h)) + "};\n"


p = argparse.ArgumentParser(); p.add_argument("--lines", default="It was a dark night|Nobody knew that|I was twelve when|At midnight she"); p.add_argument("--time", default="12:03"); p.add_argument("--font"); a = p.parse_args()
lines = [s.strip() for s in a.lines.split("|") if s.strip()]
if not 1 <= len(lines) <= 4: raise SystemExit("One to four lines.")
if any(ord(c) > 0x24F and c not in "\u2018\u2019\u201c\u201d\u2013\u2014\u2026" for c in a.lines): raise SystemExit("Only Latin letters: Hindi, Urdu and others would come out broken. Write it in Latin letters or show a page without words.")
W, H = 1300, 1840; page = Image.new("L", (W, H), 255); hand = ["segoesc.ttf", "Bradley Hand Bold.ttf", "Noteworthy.ttc", "Inkfree.ttf", "comic.ttf"]
size = 92
while max(font(size, hand, a.font).getlength(s) for s in lines) > 1010: size -= 4
if size < 56: raise SystemExit("A line is too long for a note by hand: about 25 letters at most.")
ft = font(size, hand, a.font); end = (0, 0)
for i, s in enumerate(lines):
    x, y, tilt = 120 + 8 * (i % 3), 330 + 235 * i, (.9, .4, 1.1, .7)[i]; lay = Image.new("L", (W + 200, 260), 0); d = ImageDraw.Draw(lay); cx = x
    for ch in s: d.text((cx, 70 + random.uniform(-3, 3)), ch, font=ft, fill=random.randint(215, 255)); cx += ft.getlength(ch) + random.uniform(-1.5, 1.5)
    if i < len(lines) - 1:
        for k in range(1 + (i == 1)): d.line([(x - 25 + (cx - x + 60) * j / 24, 144 + k * 16 + 9 * math.sin(j * .55 + k * 2) + random.uniform(-3, 3)) for j in range(25)], fill=250, width=7, joint="curve")
    page.paste(0, (0, y - 130), lay.rotate(tilt, center=(x, 130), resample=Image.BICUBIC).crop((0, 0, W, 260))); end = (cx / W, y / H)
C = 800; dial = Image.new("L", (C, C), 255); d = ImageDraw.Draw(dial); fn = font(92, ["georgia.ttf", "Georgia.ttf", "times.ttf", "DejaVuSerif.ttf"])
at = lambda deg, r: (C / 2 + C * r * math.sin(math.radians(deg)), C / 2 - C * r * math.cos(math.radians(deg)))
for i in range(60): d.line([at(i * 6, .455 if i % 5 else .435), at(i * 6, .475)], fill=20, width=4 if i % 5 else 10)
for i in range(1, 13): d.text(at(i * 30, .355), str(i), font=fn, fill=15, anchor="mm")
hh, mm = (int(v) for v in a.time.split(":"))
open(os.path.join(HERE, "tex.hpp"), "w").write(f"#pragma once\nconstexpr float LAST_U={end[0] + .002:.4f}f,LAST_V={end[1] + .038:.4f}f,HOUR_AT={hh % 12 * 30 + mm / 2:.2f}f,MINUTE_AT={mm * 6:.2f}f;\n" + pack("pagetx", page.filter(ImageFilter.GaussianBlur(.8))) + pack("clocktx", dial.filter(ImageFilter.GaussianBlur(.7))))
print(f"Written: {len(lines)} lines, the clock shows {hh}:{mm:02d}")
