"""Real, free pictures for what code cannot draw: animals, faces, food, streets, nature, history.

  python pictures.py "honey bee flower"                    looks and makes one numbered sheet, pictures.jpg
  python pictures.py "honey bee flower" --get 2,5 --to assets     saves those two in full size and writes credits.txt

  python pictures.py "Apis mellifera" --from nature        animals and plants, by their name
  python pictures.py "ocean" --from space                   space, earth from above, science (NASA; no logos, no astronauts' faces in adverts)

Without --from it asks Openverse: the best photos of everything, but only 10 searches a day for each internet connection, sounds included. So think of good words first, and use nature or space when they fit.
Public domain (CC0 or expired rights): free for paid work too, no account. At NASA a few pictures belong to someone named beside them: read the page in credits.txt. LOOK at the sheet first and choose by the picture: titles are sometimes wrong (two of twenty "honey bees" were hoverflies), which matters when the work teaches something.
Which source is the user's choice: their own, Pinterest, or these. Not for products, logos or named people of today: public domain says nothing about their marks or their faces."""
import argparse, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
API = "https://api.openverse.org/v1/images/?"; H = {"User-Agent": "picture-search/1.0"}

def get(u, limit=40_000_000, wait=20):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=wait) as r: return r.read(limit)
def ask(u, name):
    for go in (1, 2):   # they answer in seconds or hang: a second try helps
        try: return json.loads(get(u))
        except urllib.error.HTTPError as e: sys.exit(f"{name}: today's free searches are used up. " + OTHER if e.code == 429 else f"{name} answered {e.code}. " + OTHER)
        except OSError as e: bad = e; time.sleep(1)
    sys.exit(f"{name} cannot be reached ({bad}). " + OTHER)
OTHER = "Try --from nature or space if one fits, then by hand: Flickr with the licence filter (CC BY, public domain), Unsplash or Pexels, Mixkit for clips; or ask the user for a picture. Never fill the place with something else."
def look(words, where):
    q = urllib.parse.quote_plus(words)
    if where == "nature":
        out = []
        for o in ask(f"https://api.inaturalist.org/v1/observations?taxon_name={q}&photo_license=cc0&quality_grade=research&order_by=votes&per_page=20", "iNaturalist")["results"]:
            p = next((p for p in o["photos"] if p.get("license_code") == "cc0"), None)
            if p: d = p.get("original_dimensions") or {}; out.append(dict(id=str(p["id"]), title=(o.get("taxon") or {}).get("preferred_common_name") or words, creator=o["user"]["login"], license="cc0", source="inaturalist", url=p["url"].replace("/square.", "/original."), thumbnail=p["url"].replace("/square.", "/small."), foreign_landing_url=o["uri"], width=d.get("width"), height=d.get("height")))
        return out
    if where == "space":
        out = []
        for x in ask(f"https://images-api.nasa.gov/search?q={q}&media_type=image&page_size=20", "NASA")["collection"]["items"]:
            d = x["data"][0]; t = next((l["href"] for l in x.get("links", []) if l.get("render") == "image" and "~thumb" in l["href"]), None)
            if t: out.append(dict(id=re.sub(r"\W", "", d["nasa_id"])[-6:], title=d["title"], creator=d.get("secondary_creator") or d.get("center"), license="NASA, public domain unless a name is given", source="nasa", url=t.replace("~thumb", "~orig"), thumbnail=t, foreign_landing_url="https://images.nasa.gov/details/" + d["nasa_id"], width=None, height=None))
        return out
    return ask(API + urllib.parse.urlencode(dict(q=words, license="cc0,pdm", size="large", page_size=20)), "Openverse")["results"]
def sheet(found, out):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    def small(x):
        try: return Image.open(io.BytesIO(get(x["thumbnail"], wait=15))).convert("RGB")
        except Exception: return None
    with ThreadPoolExecutor(5) as pool: pics = list(pool.map(small, found))
    w, h, n = 320, 240, 5; S = Image.new("RGB", (w * n, (h + 26) * -(-len(found) // n)), "#111"); d = ImageDraw.Draw(S); font = ImageFont.load_default(16)
    for i, (x, p) in enumerate(zip(found, pics)):
        X, Y = i % n * w, i // n * (h + 26)
        if p: p = ImageOps.contain(p, (w - 6, h - 6)); S.paste(p, (X + (w - p.width) // 2, Y + (h - p.height) // 2))
        d.text((X + 6, Y + h + 2), f"{i + 1}   {x.get('width') or '?'} x {x.get('height') or '?'}" + ("" if p else "   no preview"), fill="#fff", font=font)
    S.save(out, quality=88); return sum(p is not None for p in pics)
def save(x, to):
    from PIL import Image
    for u in [x["url"]] + ([x["url"].replace("~orig", s) for s in ("~large", "~medium")] if "~orig" in x["url"] else []):   # NASA does not have every size
        try: data = get(u, wait=40); break
        except urllib.error.HTTPError as e: bad = e
    else: raise bad
    im = Image.open(io.BytesIO(data)); im.load()   # broken or not a picture: fails here
    kind = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}.get(im.format); name = (re.sub(r"[^a-z0-9]+", "-", (x["title"] or "").lower()).strip("-")[:40] or "picture") + "-" + x["id"][:6]
    p = os.path.join(to, f"{name}.{kind or 'png'}"); open(p, "wb").write(data) if kind else im.convert("RGB").save(p)
    open(os.path.join(to, "credits.txt"), "a", encoding="utf-8").write(f"{os.path.basename(p)}: {x['title']}, {x.get('creator') or 'unknown'}, {x['license']}, {x['foreign_landing_url']}\n"); print(f"saved {p}  {im.width} x {im.height}")

if __name__ == "__main__":
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument("words"); P.add_argument("--from", dest="where", choices=("all", "nature", "space"), default="all"); P.add_argument("--get", help="numbers from the sheet, such as 2,5"); P.add_argument("--to", default="found_pictures"); P.add_argument("--sheet", default="pictures.jpg"); a = P.parse_args()
    note = a.sheet + ".json"
    if a.get:   # the list the sheet was made from, so the numbers cannot shift
        old = json.load(open(note, encoding="utf-8")) if os.path.isfile(note) else {}
        if old.get("words") != a.words: sys.exit("First search with the same words, look at the sheet, then --get its numbers.")
        os.makedirs(a.to, exist_ok=True)
        for k in a.get.split(","):
            if not k.strip().isdigit() or not 0 < int(k) <= len(old["found"]): print(f"no number {k}"); continue
            try: save(old["found"][int(k) - 1], a.to)
            except Exception as e: print(f"number {k} not saved ({e}): take another")
        sys.exit()
    found = look(a.words, a.where)
    if not found: sys.exit("Nothing found. Use fewer, plainer words.")
    json.dump({"words": a.words, "found": [{k: x.get(k) for k in ("id", "title", "creator", "license", "url", "foreign_landing_url")} for x in found]}, open(note, "w", encoding="utf-8"))
    ok = sheet(found, a.sheet)
    for i, x in enumerate(found, 1): print(f"{i:2}  {x.get('width') or '?'} x {x.get('height') or '?'}  {(x['title'] or '')[:60]}  ({x['license']}, {x['source']})")
    print(f"{ok} previews on {a.sheet}. Look at it, then --get the best numbers.")
