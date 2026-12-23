"""Panels: pieces of interface drawn purely in code (SVG and GSAP) for edit.py, such as a stack of notifications the moment the speaker mentions them.

draw(P, s, i, box, look) returns SVG for a front layer. s["panel"] names the panel; its texts and numbers come from the plan and nowhere else.
validate(s) says in one line which option is missing, or gives None. ground(look) is a full-screen backdrop that suits all of them.
Every size below is in a space 920 wide that is scaled into the box, so 40 here is about 40 pixels on the film.
"""
import html, math, re
joined = lambda t: bool(re.search(r"[\u0600-\u06ff]", t))
def rgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def mix(a, b, k): return "#%02x%02x%02x" % tuple(round(p * (1 - k) + q * k) for p, q in zip(rgb(a), rgb(b)))
bright = lambda c: sum(v * k for v, k in zip(rgb(c), (.3, .59, .11))) / 255
def tone(c, back, far=.3):
    to = "#ffffff" if back < .5 else "#000000"
    return next((q for q in (mix(c, to, k / 10) for k in range(10)) if abs(bright(q) - back) >= far), to)

PANELS = {   # name: (what it is, the options it needs, spoken words that suggest it)
    "notifications": ("Phone notifications land on top and push the older ones down", 'items: 1-5 of {"title", "text"?, "time"?, "icon"?} or plain texts', "notification notifications alert alerts messages emails orders buzzing"),
    "chat": ("Bubbles, typing dots, then the dots grow into the answer", 'items: 2-5 of {"me": true, "text"} or plain texts, me first and in turn; name?', "chat text texted reply replied dm dms message whatsapp asked"),
    "comments": ("A comment is typed, sent, and stands under the video", 'text: what is typed; reply?: the answer that comes back', "comment comments type write below"),
    "search": ("A search is typed and the results drop out of the field", 'text: what is searched; items?: 1-4 results (without them: grey bars); pick?: number of the chosen one', "search searching google find looking lookup"),
    "counter": ("A big number rolls up to its value over a moving ruler", 'value; unit?; label?', "million thousand hundred views followers sales total made earned"),
    "progress": ("A ring or bar fills to a percentage", 'value: 0-100; label?; kind?: ring or bar', "percent percentage progress complete completed halfway done"),
    "linechart": ("A line draws itself, its tip carries the value", 'values: 3-12 numbers; labels?: one for each; unit?; label?', "growth grew growing chart graph trend increase dropped revenue"),
    "list": ("Items are ticked one by one", 'items: 2-6 texts, or {"text", "ok": false} for a cross; title?', "steps list checklist things todo reasons rules tasks"),
    "toggle": ("A cursor throws a switch", 'label; state?: on (default) or off', "switch enable disable activate autopilot automatic mode turn"),
    "slider": ("A cursor drags a slider to a value", 'label, value, max (not needed for "unit": "%"); unit?', "budget adjust level raise lower volume set"),
    "timeline": ("Years on a wheel, turning to the right one", 'items: 3-9 years or short labels; pick?: the one it stops at (default: the last); label?', "year years ago since started history back"),
    "map": ("A route draws itself through the streets to a pin", 'place: name at the pin; start?: name where it begins', "map location city street travel drive moved route address"),
    "browser": ("A page scrolls into place and a cursor clicks its button", 'button: its text; title?; url?', "website site page link click online landing"),
    "pricecard": ("The old price is struck out, the new one takes its place", 'old, price; unit?; title?; items?: up to 3 short lines', "price discount offer deal cheaper cost sale"),
    "profile": ("A profile, and its follow button is pressed", 'name; text?: role or handle; items?: up to 3 of {"value", "label"}; button?: ["Follow", "Following"]', "follow profile account creator page subscribe"),
    "versus": ("Two sides meet, one wins", 'items: 2 of {"title", "items"?: up to 3 lines, "value"?} or plain texts; win: 1 or 2; unit?', "versus vs better than compare instead difference"),
    "keyframes": ("An editing timeline, its playhead drives the picture above", 'items?: up to 4 layer names (without them: grey bars)', "edit editing keyframe keyframes timeline animation premiere"),
}
LEAST = dict(notifications=1.6, chat=2.2, comments=2.0, search=2.0, counter=1.2, progress=1.3, linechart=1.6, list=1.6, toggle=1.4, slider=1.6, timeline=1.4, map=1.9, browser=1.8, pricecard=1.7, profile=1.6, versus=1.6, keyframes=1.8)   # seconds a shot needs so the movement can be followed
ICONS = dict(bell="M-15 9C-11 4 -12 -2 -12 -6A12 12 0 0 1 12 -6C12 -2 11 4 15 9ZM-5 15A5.5 5.5 0 0 0 5 15", chat="M-17 -13H17V9H-3L-11 17V9H-17Z", mail="M-18 -12H18V13H-18ZM-18 -11L0 3L18 -11", heart="M0 16C-24 0 -18 -15 -8 -15C-3 -15 0 -11 0 -8C0 -11 3 -15 8 -15C18 -15 24 0 0 16Z",
    cart="M-20 -15H-14L-9 7H12L17 -9H-12M-6 15H-5M9 15H10", money="M-19 -12H19V12H-19ZM0 -6A6 6 0 1 0 0.1 -6M-12 0H-11M11 0H12", star="M0 -17L5 -6L17 -4.500L8 4L10.500 16L0 10L-10.500 16L-8 4L-17 -4.500L-5 -6Z", user="M0 -16A8 8 0 1 0 0.1 -16M-16 17C-15 5 15 5 16 17", check="M-14 1L-4 11L15 -10",
    cross="M-11 -11L11 11M11 -11L-11 11", search="M-3 -15A12 12 0 1 0 -2.900 -15M6 6L16 16", send="M0 15V-14M-12 -3L0 -15L12 -3", plus="M0 -14V14M-14 0H14", play="M-9 -14L14 0L-9 14Z", calendar="M-16 -12H16V16H-16ZM-16 -3H16M-8 -17V-9M8 -17V-9", phone="M-10 -18H10V18H-10ZM-2 12H2", lock="M-12 -2H12V15H-12ZM-7 -2V-8A7 7 0 0 1 7 -8V-2")
FRONT = ("$", "€", "£", "¥", "₹", "₨", "Rs", "Rs.", "PKR", "USD", "EUR")

# ---------- what the plan must say
def num(v):
    """(value, decimals) of 45000, "45,000" or "4.8"; None when it is not a plain number."""
    if isinstance(v, bool): return None
    t = str(v).replace(",", "").strip()
    return (float(t), len(t.partition(".")[2])) if re.fullmatch(r"-?\d+(\.\d+)?", t) else None
def say(v, unit="", dec=None):
    q, d = num(v); t = f"{abs(q):,.{d if dec is None else dec}f}"; u = str(unit or ""); minus = "-" if q < 0 else ""
    return minus + (f"{u}{' ' if len(u) > 1 else ''}{t}" if u in FRONT else f"{t}{' ' if len(u) > 1 else ''}{u}")
def rows(s, key="items"): return [dict(q) if isinstance(q, dict) else dict(text=str(q)) for q in s.get(key) or []] if isinstance(s.get(key) or [], (list, tuple)) else []
def validate(s):
    """None, or one line that says what is missing. Nothing is ever made up in its place."""
    n = s.get("panel")
    if n not in PANELS: return f"There is no panel '{n}'. Use: {' '.join(PANELS)}"
    it = rows(s); no = lambda what, eg: f'The \'{n}\' panel needs {what}, for example {eg}'
    words = lambda q: str(q.get("title") or q.get("text") or "").strip(); long = lambda key, most: f"The '{n}' panel: \"{key}\" is longer than {most} letters, make it shorter" if len(str(s.get(key) or "")) > most else None
    if s.get("items") is not None and not isinstance(s["items"], (list, tuple)): return no('"items" as a list', '"items": ["First", "Second"]')
    if n == "notifications" and (not 1 <= len(it) <= 5 or not all(map(words, it))): return no('1 to 5 "items"', '"items": [{"title": "New order", "text": "Two blue shirts", "icon": "cart"}]')
    if n == "notifications" and [q for q in it if q.get("icon") and q["icon"] not in ICONS]: return f"The 'notifications' panel has these icons: {' '.join(ICONS)}"
    if n == "chat" and (not 2 <= len(it) <= 5 or not all(q.get("text") for q in it)): return no('2 to 5 "items"', '"items": [{"me": true, "text": "Is it ready?"}, {"me": false, "text": "Sent it last night"}]')
    if n in ("comments", "search") and not str(s.get("text") or "").strip(): return no('"text", what is typed', '"text": "GUIDE"')
    if n == "search" and s.get("pick") is not None and not (isinstance(s["pick"], int) and 1 <= s["pick"] <= len(it)): return no('"pick" as the number of one of its "items"', '"pick": 1')
    if n in ("counter", "progress", "slider") and num(s.get("value", "")) is None: return no('"value" as a number', '"value": 45000, "unit": "$"' if n == "counter" else '"value": 72')
    if n == "progress" and not 0 <= num(s["value"])[0] <= 100: return no('a "value" from 0 to 100', '"value": 72')
    if n == "progress" and s.get("kind", "ring") not in ("ring", "bar"): return no('"kind" ring or bar', '"kind": "bar"')
    if n == "slider" and s.get("unit") != "%" and num(s.get("max", "")) is None: return no('"max", the end of the scale', '"value": 300, "max": 500, "unit": "$"')
    if n == "slider" and not 0 <= num(s["value"])[0] <= num(s.get("max", 100))[0] or n == "slider" and num(s.get("max", 100))[0] <= 0: return no('a "value" between 0 and "max"', '"value": 300, "max": 500')
    if n in ("toggle", "slider") and not s.get("label"): return no('"label", what is set', '"label": "Autopilot"')
    if n == "toggle" and s.get("state", "on") not in ("on", "off"): return no('"state" on or off', '"state": "off"')
    if n == "linechart":
        v = s.get("values")
        if not isinstance(v, (list, tuple)) or not 3 <= len(v) <= 12 or any(num(q) is None for q in v): return no('3 to 12 numbers in "values"', '"values": [120, 180, 340, 900], "labels": ["Jan", "Feb", "Mar", "Apr"]')
        if s.get("labels") and len(s["labels"]) != len(v): return no('as many "labels" as "values"', '"values": [1, 2, 5], "labels": ["Mon", "Tue", "Wed"]')
    if n == "list" and (not 2 <= len(it) <= 6 or not all(map(words, it))): return no('2 to 6 "items"', '"items": ["Record", "Cut", "Post"]')
    if n == "timeline" and (not 3 <= len(it) <= 9 or not all(map(words, it))): return no('3 to 9 "items"', '"items": [2021, 2022, 2023, 2024], "pick": 2023')
    if n == "timeline" and s.get("pick") is not None and str(s["pick"]) not in [words(q) for q in it]: return no('a "pick" that is one of its "items"', '"items": [2021, 2022, 2023], "pick": 2022')
    if n == "map" and not s.get("place"): return no('"place", the name at the pin', '"place": "Old Town"')
    if n == "browser" and not s.get("button"): return no('"button", its text', '"button": "Book a call"')
    if n == "pricecard" and (num(s.get("old", "")) is None or num(s.get("price", "")) is None): return no('"old" and "price" as numbers', '"old": 120, "price": 79, "unit": "$" (only one price: use counter)')
    if n == "pricecard" and num(s["price"])[0] >= num(s["old"])[0]: return no('a "price" below "old"', '"old": 120, "price": 79')
    if n == "profile" and not s.get("name"): return no('"name"', '"name": "THE NAME THEY GAVE", "text": "Pastry chef"')
    if n == "profile" and [q for q in it if q.get("value") in (None, "") or not q.get("label")]: return no('"items" with value and label', '"items": [{"value": "120", "label": "Posts"}]')
    if n == "profile" and s.get("button") and (not isinstance(s["button"], (list, tuple)) or len(s["button"]) != 2): return no('"button" as two texts, before and after', '"button": ["Follow", "Following"]')
    if n == "versus" and (len(it) != 2 or not all(map(words, it)) or s.get("win") not in (1, 2)): return no('two "items" and which one wins', '"items": ["Ads", "Referrals"], "win": 2')
    if n == "versus" and any(q.get("value") is not None for q in it) and any(num(q.get("value", "")) is None or num(q["value"])[0] < 0 for q in it): return no('a "value" on both sides, or on none', '"items": [{"title": "Ads", "value": 12}, {"title": "Referrals", "value": 48}], "win": 2')
    for key, most in dict(comments=(("text", 26), ("reply", 60)), search=(("text", 26),), toggle=(("label", 30),), slider=(("label", 26),), browser=(("button", 20), ("title", 44), ("url", 30)), map=(("place", 22), ("start", 22)), profile=(("name", 24), ("text", 34)), pricecard=(("title", 28),), counter=(("label", 40),), progress=(("label", 40),), linechart=(("label", 30),), timeline=(("label", 34),), list=(("title", 28),)).get(n, ()):
        if long(key, most): return long(key, most)
    most = dict(notifications=70, chat=90, search=34, list=34, timeline=8, pricecard=30, versus=16, keyframes=14).get(n)
    bad = next((words(q) for q in it if most and len(words(q)) > most), None) if n != "notifications" else next((q[k] for q in it for k in ("title", "text") if len(str(q.get(k) or "")) > (30 if k == "title" and q.get("text") else 70)), None)
    return f"The '{n}' panel: \"{bad}\" is too long to read in time, make it shorter" if bad else None
def texts(s):
    """Every text the panel will show, so the film can bring the Urdu letters when one of them needs these."""
    flat = lambda v: [q for e in v for q in flat(e)] if isinstance(v, (list, tuple)) else flat(list(v.values())) if isinstance(v, dict) else [v] if isinstance(v, str) else []
    return flat([s.get(k) for k in ("items", "labels", "text", "reply", "name", "label", "title", "place", "start", "button", "url", "unit")])
def suggest(words):
    """The panel a spoken line calls for, or None. The plan must still bring its texts and numbers."""
    said = {re.sub(r"\W+", "", w.lower()) for w in words}; got = {n: len(said & set(q[2].split())) for n, q in PANELS.items()}; n = max(got, key=got.get); return n if got[n] else None
def night(look): return look["grade"] in ("dark", "black") or bool(look.get("night"))
def ground(look):
    """A full-screen backdrop: (svg, its brightness)."""
    dk, acc = night(look), look["accent"]; base = mix(look["dark"], acc, .05) if dk else mix(look["light"], look["dark"], .055); g = "gnd" + base[1:]
    flat = look["shade"] in ("none", "sticker") or look["grade"] == "flat"; dots = f'<pattern id="{g}d" width="34" height="34" patternUnits="userSpaceOnUse"><circle cx="17" cy="17" r="3" fill="{mix(base, look["dark"], .16)}"/></pattern>' if flat else ""
    return (f'<defs><radialGradient id="{g}a"><stop offset="0" stop-color="{mix(acc, "#ffffff", .1)}" stop-opacity="{(.17 if bright(acc) > .5 else .26) if dk else .15}"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient><radialGradient id="{g}b"><stop offset="0" stop-color="#ffffff" stop-opacity="{.05 if dk else .85}"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>{dots}</defs><rect x="-300" y="-300" width="1680" height="2520" fill="{base}"/>'
        + (f'<rect x="-300" y="-300" width="1680" height="2520" fill="url(#{g}d)"/>' if flat else f'<ellipse cx="860" cy="1560" rx="980" ry="900" fill="url(#{g}a)"/><ellipse cx="280" cy="420" rx="900" ry="860" fill="url(#{g}b)"/>')), bright(base)

# ---------- the kit every panel is built from
class Kit:
    def __init__(k, P, s, box, look):
        k.P, k.s, k.box, k.L = P, s, box, look; k.tall = box[3] / (box[2] / 920); k.t0, k.t1 = s["t0"], s["t1"]; k.a = max(0, k.t0 - .12); k.len = k.t1 - k.t0; k.defs, k.least = [], 999
        k.dark = night(look); L = look; k.face = mix(L["dark"], "#ffffff", .12) if k.dark else mix(L["light"], "#ffffff", .7); k.ink = (L["light"] if bright(L["light"]) > .6 else "#ffffff") if k.dark else (L["dark"] if bright(L["dark"]) < .3 else "#111214")
        b = bright(k.face); k.acc = L["accent"]; k.sub = mix(k.ink, k.face, .34); k.hair = mix(k.face, k.ink, .13); k.bar = mix(k.face, k.ink, .17); k.well = mix(k.face, k.ink, .07)
        k.hot = k.ink if not k.dark and bright(k.acc) > .55 else tone(k.acc, b, .25); k.fill = tone(k.acc, b, .17); k.on = lambda c: (L["light"] if bright(L["light"]) > .8 else "#ffffff") if bright(c) < .56 else (L["dark"] if bright(L["dark"]) < .3 else "#111214")
        wall = s.get("on"); wall = ground(look)[1] if wall is None else wall; k.gink = k.ink if (wall < .5) == k.dark else (L["light"] if wall < .5 else L["dark"]); k.gsub = mix(k.gink, "#808080", .34); k.ghot = k.gink if wall > .5 and bright(k.acc) > .55 else tone(k.acc, wall, .3); k.gback = mix("#000000", "#ffffff", wall)
        k.sticker = L["shade"] == "sticker"; k.flat = L["shade"] == "none"; amp = L.get("amp", 1); k.spring = "back.out(2)" if L["move"] == "bounce" else "back.out(1.35)" if amp >= .8 else "power4.out"; k.u = P.id(); k.fonts = {}
        k.defs.append(f'<filter id="{k.u}s" x="-20%" y="-30%" width="140%" height="180%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#000" flood-opacity="{.4 if k.dark else .1}"/><feDropShadow dx="0" dy="26" stdDeviation="30" flood-color="#000" flood-opacity="{.5 if k.dark else .17}"/></filter><linearGradient id="{k.u}f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(k.face, "#ffffff", .07 if k.dark else .8)}"/><stop offset="1" stop-color="{k.face}"/></linearGradient><linearGradient id="{k.u}e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{.34 if k.dark else 1}"/><stop offset=".5" stop-color="#fff" stop-opacity="{.07 if k.dark else .5}"/></linearGradient><linearGradient id="{k.u}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{k.fill if k.flat else mix(k.fill, "#ffffff", .13)}"/><stop offset="1" stop-color="{k.fill}"/></linearGradient>')
    # movement
    def id(k): return k.P.id()
    def cue(k, *a): k.P.cue(*a)
    def ft(k, sel, a, b, at, dur, ease="expo.out", late=False, more=""):
        e = ease if "=>" in ease else f"'{ease}'"; k.P.move(f"tl.fromTo('{sel}',{{{a}}},{{{b},duration:{max(.02, dur):.3f},ease:{e}{more}{',immediateRender:false' if late else ''}}},{max(0, at):.3f});")
    def set(k, sel, v, at): k.P.move(f"tl.set('{sel}',{{{v}}},{max(0, at):.3f});")
    def pop(k, x, y, inner, at, dur=.34, a="scale:0", b="scale:1", ease=None):
        """A piece that has its own centre at (x, y) and springs up there."""
        j = k.id(); k.ft("#" + j, a + ",svgOrigin:'0 0'", b, at, dur, ease or k.spring); return f'<g transform="translate({x:.1f} {y:.1f})"><g id="{j}">{inner}</g></g>', j
    def come(k, inner, w, h, at=None, frm="y:190,scale:.86,rotation:3"):
        """The whole panel flies in from below and settles."""
        at = k.a if at is None else at; j, o = k.id(), k.id(); k.ft("#" + j, frm + f",svgOrigin:'{w / 2:.0f} {h / 2:.0f}'", "y:0,x:0,scale:1,rotation:0", at, .62); k.ft("#" + o, "opacity:0", "opacity:1", at, .12, "none"); return f'<g id="{o}"><g id="{j}">{inner}</g></g>'
    def beats(k, texts, first=.12, last=.55):
        """When each item comes: on the spoken word it contains, the rest spread evenly between."""
        n = len(texts); lo = k.t0 + first; hi = max(lo + .001, k.t1 - min(last, k.len * .32)); got = [None] * n; w0 = 0; ws = k.s.get("words") or []
        for q, t in enumerate(texts):
            have = {re.sub(r"\W+", "", v) for v in str(t).lower().split()}
            for z in range(w0, len(ws)):
                c = re.sub(r"\W+", "", ws[z]["show"].lower())
                if len(c) > 2 and c in have and lo - .1 <= ws[z]["t"] <= hi + .2 and ws[z]["t"] - lo >= q * .22 - .1:   # too early to leave room for the ones before it: another word
                    got[q] = max(lo, ws[z]["t"]); w0 = z + 1; break
        big = [w["t"] for w in ws if w.get("big") and lo - .1 <= w["t"] <= hi + .2]
        if not any(got) and len(big) >= n: got = [max(lo, t) for t in big[:n]]
        gap = min(.75, (hi - lo) / max(1, n - 1)); known = [(-1, lo - gap)] + [(q, t) for q, t in enumerate(got) if t is not None]
        for q in range(n):
            if got[q] is None:
                pq, pt = next(z for z in reversed(known) if z[0] < q); nx = next(((a, b) for a, b in known if a > q), None); got[q] = pt + (nx[1] - pt) * (q - pq) / (nx[0] - pq) if nx else min(pt + gap * (q - pq), pt + (hi - pt) * (q - pq) / (n - pq) if hi > pt else pt)
        least = min(.16, (hi - lo) / max(1, n))
        for q in range(1, n): got[q] = max(got[q], got[q - 1] + least)
        return got
    def land(k, test, lead, tail=.35):
        """The moment something should be finished: on the spoken word that `test` picks, else early enough to be read."""
        t = next((w["t"] + w.get("d", .15) for w in k.s.get("words") or [] if test(w)), None); return max(k.t0 + lead, min(k.t1 - tail, t if t else k.t0 + max(lead, k.len * .6)))
    # type
    def font(k, f):
        if f not in k.fonts:
            cm = k.P.t.font(f)[2]; up = lambda c: k.P.t.glyphs(c, f)[0][0][3]; cap = -up("H")[1] / 1000; ex = -up("x")[1] / 1000; k.fonts[f] = (cm, cap * (z := max(.92, min(1.16, .52 / ex)) if f == "sans" else 1), z)
        return k.fonts[f]
    def shapes(k, txt, f):
        out, x = [], 0
        for c in txt:
            g = next((q for q in (f, "sans", "news") if ord(c) in k.font(q)[0]), None)
            if g is None: continue   # no font has it: leave it out, never a question mark
            (d, _, w, b), = k.P.t.glyphs(c, g)[0]; out.append((d, x, w, b)); x += w
        return out, x
    def wide(k, txt, f, size, track=0): txt = str(txt); return (len(txt) * .46 * size if joined(txt) else (k.shapes(txt, f)[1] / 1000 + track * len(txt)) * size) * k.font(f)[2]
    def cap(k, f, size): return k.font(f)[1] * size
    def size(k, txt, f, most, wide, least=40): w = k.wide(txt, f, 1); return max(least, min(most, wide / max(.01, w)))
    def text(k, txt, x, y, size, fill, f="sans", anchor="start", mid=False, cls="", track=0):
        """One line. y is the baseline, or the middle of the capitals with mid."""
        txt = str(txt); z = size * k.font(f)[2]; w = k.wide(txt, f, size, track); x -= dict(start=0, middle=w / 2, end=w)[anchor]; y += k.cap(f, size) / 2 if mid else 0; k.least = min(k.least, size)
        if joined(txt): return f'<g class="{cls}"><text x="{x + w:.1f}" y="{y:.1f}" font-family="Urdu" direction="rtl" font-size="{z:.1f}" textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs" fill="{fill}">{html.escape(txt)}</text></g>'
        return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({z / 1000:.5f})">' + "".join(f'<path{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} transform="translate({gx + n * track * 1000:.0f} 0)" d="{d}"/>' for n, (d, gx, gw, b) in enumerate(k.shapes(txt, f)[0]) if d) + "</g>"
    def lines(k, txt, f, size, wide, most=2, least=40):
        """(lines, size): broken where it must be, smaller only when it does not fit."""
        while True:
            out, cur = [], ""
            for w in str(txt).split():
                if cur and k.wide(cur + " " + w, f, size) > wide: out.append(cur); cur = w
                else: cur = (cur + " " + w).strip()
            out.append(cur)
            if len(out) <= most and all(k.wide(q, f, size) <= wide for q in out) or size <= least: break
            size = max(least, size - 2)
        if len(out) == 2 and (ws := str(txt).split()):   # two even lines read better than one word left alone
            cut = min(range(1, len(ws)), key=lambda c: max(k.wide(" ".join(ws[:c]), f, size), k.wide(" ".join(ws[c:]), f, size))) if len(ws) > 1 else 0; out = [" ".join(ws[:cut]), " ".join(ws[cut:])] if cut else out
        return out, size
    def para(k, txt, x, y, size, fill, wide, f="sans", most=2, anchor="start", lead=1.24, least=40):
        """Several lines from the first baseline y. Returns drawing, number of lines, size."""
        ls, z = k.lines(txt, f, size, wide, most, least); return "".join(k.text(q, x, y + n * z * lead, z, fill, f, anchor) for n, q in enumerate(ls)), len(ls), z
    def typed(k, txt, x, y, size, fill, at, dur, caret=True, f="sans"):
        """Letter by letter with a caret, in the uneven rhythm of a hand. y is the middle. Returns drawing, group id."""
        txt = str(txt); g, c = k.id(), k.id(); w = [(1, .7, 1.25, .85, 1.1, .75)[n % 6] * (1.5 if ch == " " else 1) for n, ch in enumerate(txt)]; tot = sum(w) or 1; t = at; h = size * 1.12
        if joined(txt):
            W = k.wide(txt, f, size); q = k.id(); k.defs.append(f'<clipPath id="{q}"><rect id="{q}r" x="{x:.0f}" y="{y - size:.0f}" width="{W + 8:.0f}" height="{size * 2:.0f}"/></clipPath>'); k.ft(f"#{q}r", f"x:{W + 8:.0f}", "x:0", at, dur, f"steps({len(txt)})"); body = f'<g clip-path="url(#{q})">{k.text(txt, x, y, size, fill, f, mid=True)}</g>'; k.ft("#" + c, f"x:{W + 12:.0f},opacity:1", "x:-6,opacity:1", at, dur, f"steps({len(txt)})")
        else:
            z = size * k.font(f)[2]; body = f'<g fill="{fill}" transform="translate({x:.1f} {y + k.cap(f, size) / 2:.1f}) scale({z / 1000:.5f})">'; k.least = min(k.least, size)
            for n, (d, gx, gw, b) in enumerate(k.shapes(txt, f)[0]):
                body += f'<path id="{g}l{n}" opacity="0" transform="translate({gx:.0f} 0)" d="{d}"/>' if d else ""
                if d: k.set(f"#{g}l{n}", "opacity:1", t)
                k.set("#" + c, f"x:{(gx + gw) * z / 1000 + 5:.1f}", t); t += dur * w[n] / tot
            body += "</g>"
        for n in range(6): k.set("#" + c, f"opacity:{n % 2}", at + dur + .28 * (n + 1))
        n = 0
        while at - .24 * (n + 1) > k.t0: n += 1; k.set("#" + c, f"opacity:{n % 2 ^ 1}", at - .24 * n) if n > 1 else None
        for q in range(max(2, min(7, int(dur / .13)))): k.cue(at + q * .13, "type", "", "-3dB")
        return f'<g id="{g}">{body}' + (f'<g transform="translate({x:.1f} {y:.1f})"><rect id="{c}" x="0" y="{-h / 2:.0f}" width="5" height="{h:.0f}" fill="{k.hot}"/></g>' if caret else "") + "</g>", g
    def steps(k, texts, x, y, size, fill, at, dur, ease, f="big", anchor="middle", where=None):
        """A value that changes in whole steps, in time with what it measures. y is the baseline."""
        g, j, lh = k.strip(texts, x, y, size, fill, f, anchor); n = len(texts) - 1; go = where or f"Math.round(v*{n})/{n}"
        if n: k.ft("#" + j, "y:0", f"y:{-n * lh:.1f}", at, dur, f"p=>{{const v=gsap.parseEase('{ease}')(p);return {go}}}")
        return g
    def strip(k, texts, x, y, size, fill, f, anchor):
        """Values under each other behind a window one line high. Returns drawing, id, distance between them."""
        lh = size * 1.7; j, q = k.id(), k.id(); w = max(k.wide(t, f, size) for t in texts); x0 = x - dict(start=0, middle=w / 2, end=w)[anchor]
        k.defs.append(f'<clipPath id="{q}"><rect x="{x0 - 30:.0f}" y="{y - size * 1.12:.0f}" width="{w + 60:.0f}" height="{size * 1.5:.0f}"/></clipPath>')
        return f'<g clip-path="url(#{q})"><g id="{j}">' + "".join(k.text(t, x, y + a * lh, size, fill, f, anchor) for a, t in enumerate(texts)) + "</g></g>", j, lh
    def roll(k, txt, x, y, size, fill, at, dur, f="big", unit=None, anchor="middle"):
        """Digits on wheels, stopping from left to right. y is the baseline. Returns drawing, width."""
        cap = k.cap(f, size); lh = cap + size * .46; w = k.wide(txt, f, size); left = x - dict(start=0, middle=w / 2, end=w)[anchor]; q = k.id(); b = k.id(); z = size / 1000; out = side = ""; ds = [c for c in txt if c.isdigit()]; n = 0; k.least = min(k.least, size)
        top, high = y - cap - size * .2, cap + size * .4; k.defs.append(f'<linearGradient id="{q}l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset="{size * .17 / high:.3f}" stop-color="#fff"/><stop offset="{1 - size * .17 / high:.3f}" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="{q}" maskUnits="userSpaceOnUse" x="{left - size * .1:.0f}" y="{top:.0f}" width="{w + size * .2:.0f}" height="{high:.0f}"><rect x="{left - size * .1:.0f}" y="{top:.0f}" width="{w + size * .2:.0f}" height="{high:.0f}" fill="url(#{q}l)"/></mask><filter id="{b}" filterUnits="userSpaceOnUse" x="{left - size:.0f}" y="{y - cap - size:.0f}" width="{w + 2 * size:.0f}" height="{cap + 2 * size:.0f}"><feGaussianBlur id="{b}g" stdDeviation="0 0"/></filter>')
        k.ft(f"#{b}g", f"attr:{{stdDeviation:'0 {size * .07:.0f}'}}", "attr:{stdDeviation:'0 0'}", at, dur * .72, "power2.out"); dig = {c: k.shapes(c, f)[0][0] for c in "0123456789"}
        for d, gx, gw, bb in k.shapes(txt, f)[0]:
            c = txt[n]; n += 1; X = left + gx * z
            if not c.isdigit():
                if d: side += k.pop(X + gw * z / 2, y, f'<path transform="scale({z:.5f}) translate({-gw / 2:.0f} 0)" d="{d}" fill="{unit or fill}"/>', at + dur * .1 + n * .03, .3)[0]
                continue
            r = sum(ch.isdigit() for ch in txt[:n]) - 1; turn = 1 + min(2, r) if len(ds) > 1 else 1; go = turn * 10 + int(c); j = k.id(); take = dur * (.62 + .38 * (r + 1) / len(ds))
            out += f'<g id="{j}">' + "".join(f'<path transform="translate({X + (gw - dig[str(e % 10)][2]) * z / 2:.1f} {y + (e + 1) * lh:.1f}) scale({z:.5f})" d="{dig[str(e % 10)][0]}"/>' for e in range(go + 1)) + "</g>"; k.ft("#" + j, "y:0", f"y:{-(go + 1) * lh:.1f}", at, take, "expo.out")
        return f'<g mask="url(#{q})"><g filter="url(#{b})" fill="{fill}">{out}</g></g>{side}', w
    # shapes
    def r(k, h, most=1.0): R = k.L["rx"]; return min(h / 2, h / 2 if R >= 30 and most >= 1 else R * most)
    def rect(k, x, y, w, h, r, fill, more=""): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="{fill}"{more}/>'
    def card(k, x, y, w, h, r=None, fill=None, ids=""):
        """The body of a panel in the material of the look: glass edge and soft shadow, sticker, or printed twice."""
        r = min(h / 2, min(56, k.L["rx"])) if r is None else r; f = fill or f"url(#{k.u}f)"; i = lambda n: f' id="{ids}{n}" class="{ids}"' if ids else ""
        if k.sticker: return k.rect(x, y + 13, w, h, r, k.L["dark"], f' stroke="{k.L["dark"]}" stroke-width="9"' + i("a")) + k.rect(x, y, w, h, r, fill or k.face, f' stroke="{k.L["dark"]}" stroke-width="9"' + i("b"))
        if k.flat: return k.rect(x + 14, y + 14, w, h, r, k.L["alt"], i("a")) + k.rect(x, y, w, h, r, fill or k.face, f' stroke="{k.ink}" stroke-width="5"' + i("b"))
        return k.rect(x, y, w, h, r, f, f' filter="url(#{k.u}s)"' + i("a")) + k.rect(x + 1.2, y + 1.2, w - 2.4, h - 2.4, max(0, r - 1), "none", f' stroke="url(#{k.u}e)" stroke-width="2.4"' + i("b"))
    def icon(k, name, x, y, size, col, w=4.2, more=""): return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 40:.3f})" d="{ICONS[name]}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="{"round" if k.L["rx"] else "square"}" stroke-linejoin="{"round" if k.L["rx"] else "miter"}"{more}/>'
    def drawn(k, d, col, w, at, dur, ease="power2.inOut", more=""):
        j = k.id()   # a length of 1000, because GSAP rounds these to whole pixels
        k.ft("#" + j, "strokeDasharray:'1000 1100',strokeDashoffset:1004", "strokeDashoffset:0", at, dur, ease); k.ft("#" + j, "opacity:0", "opacity:1", at, .02, "none"); cap = "round" if k.L["rx"] else "butt"; return f'<path id="{j}" pathLength="1000" d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"{more}/>'
    def tick(k, x, y, size, col, at, name="check", w=5.4, dur=.24): return f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 40:.3f})">{k.drawn(ICONS[name], col, w, at, dur, "power3.out")}</g>'
    def face_of(k, x, y, r, tint=None):
        """An abstract person, never a real one."""
        c = tint or k.fill; q = k.id(); R = r if k.L["rx"] else r * .98; shape = f'<circle r="{r}"/>' if k.L["rx"] > 12 else f'<rect x="{-R}" y="{-R}" width="{2 * R}" height="{2 * R}" rx="{k.L["rx"]}"/>'; k.defs.append(f'<clipPath id="{q}">{shape}</clipPath>'); on = k.on(c)
        return f'<g transform="translate({x:.1f} {y:.1f})"><g clip-path="url(#{q})"><rect x="{-r}" y="{-r}" width="{2 * r}" height="{2 * r}" fill="{c}"/><circle cy="{-r * .16:.1f}" r="{r * .34:.1f}" fill="{on}"/><ellipse cy="{r * .86:.1f}" rx="{r * .66:.1f}" ry="{r * .56:.1f}" fill="{on}"/></g></g>'
    def cursor(k, pts, press, after=None):
        """An arrow that travels in a curve through (x, y, time) and presses. Returns drawing."""
        j, m = k.id(), k.id(); (x0, y0, a) = pts[0]
        for n, (p, q) in enumerate(zip(pts, pts[1:])):
            k.ft("#" + j, f"x:{p[0]:.0f}", f"x:{q[0]:.0f}", p[2], q[2] - p[2], "power2.inOut" if n == 0 else "power3.inOut", n > 0); k.ft("#" + m, f"y:{p[1]:.0f}", f"y:{q[1]:.0f}", p[2], q[2] - p[2], "power3.out" if n == 0 else "power3.inOut", n > 0)
        c = k.id(); k.ft("#" + c, "scale:1,svgOrigin:'0 0'", "scale:.8", press - .09, .09, "power2.in"); k.ft("#" + c, "scale:.8", "scale:1", (after or press) + .04, .26, "back.out(3)", True); k.ft("#" + j, "opacity:0", "opacity:1", a, .1, "none")
        return f'<g id="{j}"><g id="{m}"><g id="{c}"><path d="M0 0L4 66L20 52L32 80L47 73L35 46L57 43Z" fill="#fff" stroke="#111214" stroke-width="5.5" stroke-linejoin="round" filter="url(#{k.u}s)"/></g></g></g>'
    def tap(k, x, y, at):
        """A fingertip: it comes down, presses and lets go."""
        d, w = k.id(), k.id(); k.ft("#" + d, "scale:2.1,opacity:0,svgOrigin:'0 0'", "scale:1,opacity:.5", at - .24, .24, "power3.in"); k.ft("#" + d, "scale:1,opacity:.5", "scale:1.5,opacity:0", at + .07, .24, "power2.out", True); k.ft("#" + w, "scale:.5,opacity:0,svgOrigin:'0 0'", "scale:.5,opacity:.9", at, .01, "none"); k.ft("#" + w, "scale:.5,opacity:.9", "scale:1.9,opacity:0", at + .01, .5, "power3.out", True)
        return f'<g transform="translate({x:.1f} {y:.1f})"><circle id="{w}" r="62" fill="none" stroke="{k.hot}" stroke-width="5"/><circle id="{d}" r="44" fill="{k.gink if k.dark else "#5b5e66"}" stroke="#fff" stroke-width="5"/></g>'
    def done(k, w, h, inner, over=0):
        """Everything scaled into the box, in its middle."""
        x, y, bw, bh = k.box; z = min(bw / w, bh / h, 1.12); k.small = k.least * z
        if k.small < 33.5: print(f"  LOOK: the '{k.s['panel']}' panel has text of {k.small:.0f} px; give it a taller box or fewer items")
        return f'<g transform="translate({x + (bw - w * z) / 2:.1f} {y + (bh - h * z) / 2:.1f}) scale({z:.4f})"><defs>{"".join(k.defs)}</defs>{inner}</g>'
clamp = lambda v, a, b: max(a, min(b, v))
def smooth(pts):
    """A curve through all points that never swings past them (monotone), as path and as function of x."""
    n = len(pts); d = [(pts[q + 1][1] - pts[q][1]) / (pts[q + 1][0] - pts[q][0]) for q in range(n - 1)]; m = [d[0]] + [0 if d[q - 1] * d[q] <= 0 else 2 * d[q - 1] * d[q] / (d[q - 1] + d[q]) for q in range(1, n - 1)] + [d[-1]]; path = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for q in range(n - 1): h = (pts[q + 1][0] - pts[q][0]) / 3; path += f"C{pts[q][0] + h:.1f} {pts[q][1] + m[q] * h:.1f} {pts[q + 1][0] - h:.1f} {pts[q + 1][1] - m[q + 1] * h:.1f} {pts[q + 1][0]:.1f} {pts[q + 1][1]:.1f}"
    def at(x):
        q = min(n - 2, max(0, next((e for e in range(n - 1) if x <= pts[e + 1][0]), n - 2))); h = pts[q + 1][0] - pts[q][0]; t = (x - pts[q][0]) / h; a, b = pts[q][1], pts[q + 1][1]
        return a * (2 * t ** 3 - 3 * t * t + 1) + m[q] * h * (t ** 3 - 2 * t * t + t) + b * (3 * t * t - 2 * t ** 3) + m[q + 1] * h * (t ** 3 - t * t)
    return path, at

# ---------- the panels
def notifications(k):
    W = 920; it = rows(k.s); n = len(it); gap = 24; cards = []; T = k.beats([f"{q.get('title', '')} {q.get('text', '')}" for q in it], .02)
    for q in it:
        ti = q.get("title") or q.get("text"); tx = q.get("text") if q.get("title") else ""; tm = str(q.get("time") or ""); room = W - 176 - 44; tw = k.wide(tm, "sans", 40) + 24 if tm else 0; ls, z = k.lines(ti, "sans", 50 if tx else 48, room - tw, 1 if tx else 2, 42); bs, bz = k.lines(tx, "sans", 42, room, 2) if tx else ([], 0); cards.append((q, ls, z, bs, bz, tm, max(164, 56 + len(ls) * z * 1.2 + len(bs) * bz * 1.28)))
    H = sum(c[-1] for c in cards) + gap * (n - 1); out = ""; slot = lambda a, m: sum(cards[b][-1] + gap for b in range(a + 1, m + 1))   # the newest lies on top
    for a, (q, ls, z, bs, bz, tm, h) in enumerate(cards):
        j, d = k.id(), k.id(); t = k.a if a == 0 else T[a]; r = min(h / 2, min(50, k.L["rx"])); mid = h / 2; tile = 104; tr = min(30, k.L["rx"] * .62); y = mid - (len(ls) * z * 1.2 + len(bs) * bz * 1.28) / 2 + z * .92; g = k.id()
        body = k.card(0, 0, W, h, r) + k.rect(36, mid - tile / 2, tile, tile, tr, f"url(#{k.u}g)") + f'<g transform="translate({36 + tile / 2} {mid})"><g id="{g}">{k.icon(q.get("icon") or "bell", 0, 0, 54, k.on(k.fill))}</g></g>' + "".join(k.text(v, 172, y + e * z * 1.2, z, k.ink) for e, v in enumerate(ls)) + "".join(k.text(v, 172, y + len(ls) * z * 1.2 + e * bz * 1.28 - 2, bz, k.sub) for e, v in enumerate(bs)) + (k.text(tm, W - 40, y, 40, k.sub, anchor="end") if tm else "")
        k.ft("#" + j, f"y:-230,scale:.8,rotation:{(-4, 3, -3, 4, -2)[a]},svgOrigin:'{W / 2} {h / 2:.0f}'", "y:0,scale:1,rotation:0", t, .5, k.spring); k.ft("#" + d, "opacity:0", "opacity:1", t, .09, "none"); k.ft("#" + g, "rotation:0,svgOrigin:'0 -14'", "keyframes:{rotation:[0,20,-16,10,-5,0]}", t + .2, .55, "none"); k.cue(t + .1, "pop")
        for m in range(a + 1, n): k.ft("#" + d, f"y:{slot(a, m - 1):.0f}", f"y:{slot(a, m):.0f}", T[m] + .02 + .035 * (m - a), .46, k.spring, m > a + 1)
        out += f'<g id="{d}"><g id="{j}">{body}</g></g>'
    if n > 1:   # how many there are, counted as they come
        b = k.id(); r = 44; f, on = (k.ink, k.face); out += f'<g transform="translate({W - 22} 4)"><g id="{b}">' + (f'<circle r="{r}" fill="{f}" stroke="{k.gback}" stroke-width="7"/>' if k.L["rx"] else k.rect(-r, -r, 2 * r, 2 * r, 0, f, f' stroke="{k.gback}" stroke-width="7"'))
        for a in range(n): c = k.id(); out += f'<g id="{c}" opacity="0">{k.text(a + 1, 0, 0, 46, on, anchor="middle", mid=True)}</g>'; k.set("#" + c, "opacity:1", T[a] + .12 if a else k.a); a < n - 1 and k.set("#" + c, "opacity:0", T[a + 1] + .12); a and k.ft("#" + b, "scale:1.45", "scale:1", T[a] + .12, .34, "back.out(2)", True)
        k.ft("#" + b, "scale:0,svgOrigin:'0 0'", "scale:1", k.a + .2, .3, k.spring); out += "</g></g>"
    g = k.id(); up = lambda m: (H - sum(c[-1] for c in cards[:m + 1]) - gap * m) / 2   # the stack stays in the middle while it grows
    for m in range(1, n): k.ft("#" + g, f"y:{up(m - 1):.0f}", f"y:{up(m):.0f}", T[m] + .02, .5, "expo.out", m > 1)
    return k.done(W, H, f'<g id="{g}">{out}</g>')
def chat(k):
    W = 920; it = rows(k.s); [q.setdefault("me", e % 2 == 0) for e, q in enumerate(it)]; name = k.s.get("name"); T = k.beats([q["text"] for q in it], .05, .5); ys, y = [], 124 if name else 0; bub = []; out = ""
    for q in it:
        ls, z = k.lines(q["text"], "sans", 54, 640, 4, 44); w = max(k.wide(v, "sans", z) for v in ls) + 84; h = len(ls) * z * 1.26 + 58; bub.append((ls, z, max(w, 150), h)); ys.append(y); y += h + 30
    H = y - 30; ends = [a + b[3] for a, b in zip(ys, bub)]; g = k.id(); off = lambda e: (H - ends[e]) / 2
    for e, (q, (ls, z, w, h)) in enumerate(zip(it, bub)):
        me = q["me"]; f = k.fill if me else k.face; ink = k.on(k.fill) if me else k.ink; R = min(54, k.L["rx"] * 1.35); land = T[e]; dots = not me and e; t = land - min(.8, (land - (T[e - 1] if e else k.t0)) * .62) if dots else (k.a if e == 0 else land); j = k.id(); x0 = W if me else 96
        if e: k.ft("#" + g, f"y:{off(e - 1):.0f}", f"y:{off(e):.0f}", t - .02, .5, "expo.out", e > 1)
        tail = min(10, R); shape = lambda w, h: f"M{R} 0H{w - R}Q{w} 0 {w} {R}V{h - R}Q{w} {h} {w - R} {h}H{R}Q0 {h} 0 {h - R}V{tail}Q0 0 {tail} 0Z"; box = k.id(); sw = f' stroke="{k.L["dark"]}" stroke-width="8"' if k.sticker else f' stroke="{k.ink}" stroke-width="5"' if k.flat else f' filter="url(#{k.u}s)"'
        c = k.id(); k.defs.append(f'<clipPath id="{c}"><path id="{c}p" d="{shape(w, h)}"/></clipPath>'); lead = (z * 1.26 - z) / 2; words = "".join(k.text(v, 42, 29 + z * .97 + n * z * 1.26, z, ink) for n, v in enumerate(ls)); tx = k.id(); out += f'<g transform="translate({W - w if me else 96:.0f} {ys[e]:.0f})"><g id="{j}">' + (f'<g transform="translate({w:.0f} 0) scale(-1 1)"><path id="{box}" d="{shape(w, h)}" fill="{f}"{sw}/></g>' if me else f'<path id="{box}" d="{shape(w, h)}" fill="{f}"{sw}/>')
        if dots:   # the dots grow into the answer
            dw, dh = 178, z * 1.26 + 58; k.P.move(f"tl.fromTo(['#{box}','#{c}p'],{{attr:{{d:'{shape(dw, dh)}'}}}},{{attr:{{d:'{shape(w, h)}'}},duration:.34,ease:'expo.out'}},{land:.3f});"); d3 = k.id(); reps = max(1, int((land - t) / .3))
            out += f'<g id="{d3}">' + "".join(f'<circle id="{d3}{n}" cx="{48 + n * 41}" cy="{dh / 2:.0f}" r="12" fill="{ink}"/>' for n in range(3)) + "</g>"
            for n in range(3): k.ft(f"#{d3}{n}", "y:7,opacity:.35", "y:-11,opacity:1", t + .1 + n * .09, .19, "sine.inOut", more=f",yoyo:true,repeat:{2 * reps + 1}")
            k.set("#" + d3, "autoAlpha:0", land); k.ft("#" + tx, "opacity:0,x:-26", "opacity:1,x:0", land + .03, .3); k.cue(t + .05, "tick", "", "-3dB"); k.cue(land, "pop")
        else: k.cue(land + .05, "pop" if e else "slide", "", "-2dB")
        out += f'<g clip-path="url(#{c})"><g id="{tx}">{words}</g></g></g></g>'; k.ft("#" + j, f"scale:.2,opacity:0,y:{120 if me else 0},svgOrigin:'{w if me else 0:.0f} 0'", "scale:1,opacity:1,y:0", t, .42, k.spring)
        if not me: out += k.pop(40, ys[e] + 40, k.face_of(0, 0, 40, mix(k.ink, k.face, .55)), t, .3)[0]
    k.ft("#" + g, f"y:{off(0):.0f}", f"y:{off(0):.0f}", 0, .02, "none")
    if name: out = k.come(k.face_of(48, 44, 48, mix(k.ink, k.face, .55)) + k.text(name, 122, 44, 52, k.gink, mid=True), W, 90, frm="y:-120") + out
    return k.done(W, H, f'<g id="{g}">{out}</g>')
def comments(k):
    W, h = 920, 140; txt = k.s["text"]; rep = k.s.get("reply"); start = k.t0 + .3; send = k.land(lambda w: False, .95, .75 if not rep else 1.05); send = k.t0 + clamp(k.len * (.5 if rep else .58), .95, .5 + .13 * len(txt) + .3); dur = send - .22 - start; f, p, r, g = k.id(), k.id(), k.id(), k.id(); R = k.r(h); z = k.size(txt, "sans", 56, W - 330, 40); pz = k.size(txt, "sans", 58, W - 330, 42); ph = 200
    rl, rz = k.lines(rep, "sans", 48, W - 300, 2) if rep else ([], 0); rh = 56 + len(rl) * rz * 1.26 if rep else 0; H = ph + 34 + (rh + 34 if rep else 0) + h; fy = H - h; q = k.id()
    # the field opens out of its own button
    k.ft(f".{q}", f"attr:{{x:{W - h},width:{h}}}", f"attr:{{x:0,width:{W}}}", k.a + .06, .5); k.ft("#" + p, "opacity:0,scale:.3,svgOrigin:'76 70'", "opacity:1,scale:1", k.a + .3, .3, k.spring); word, wid = k.typed(txt, 144, h / 2, z, k.ink, start, dur); b = k.id(); k.ft("#" + b, "scale:1,svgOrigin:'0 0'", "scale:.8", send - .03, .08, "power2.in"); k.ft("#" + b, "scale:.8", "scale:1", send + .05, .32, "back.out(3)", True); k.set("#" + wid, "autoAlpha:0", send + .04); arrow = k.id(); k.ft("#" + arrow, "y:0", "y:-76", send + .02, .16, "power2.in"); k.ft("#" + arrow, "y:76", "y:0", send + .2, .3, "expo.out", True); bc = k.id(); br = h / 2 - 16; k.defs.append(f'<clipPath id="{bc}">{f"<circle r={chr(34)}{br}{chr(34)}/>" if k.L["rx"] > 12 else k.rect(-br, -br, 2 * br, 2 * br, k.L["rx"], "#000")}</clipPath>')
    hint, ok = k.id(), k.id(); k.ft("#" + ok, "opacity:0", "opacity:1", k.a + .3, .1, "none"); k.set("#" + hint, "autoAlpha:0", start); k.set("#" + hint, "autoAlpha:1", send + .06)
    field = k.card(0, 0, W, h, R, ids=q) + f'<g id="{p}">{k.face_of(76, h / 2, 44, mix(k.ink, k.face, .5))}</g><g id="{ok}"><g id="{hint}">{k.rect(156, h / 2 - 9, 260, 18, k.r(18), k.bar)}</g>{word}</g><g transform="translate({W - h / 2} {h / 2})"><g id="{b}" clip-path="url(#{bc})"><rect x="{-br}" y="{-br}" width="{2 * br}" height="{2 * br}" fill="url(#{k.u}g)"/><g id="{arrow}">{k.icon("send", 0, 0, 58, k.on(k.fill), 5)}</g></g></g>' + k.tap(W - h / 2, h / 2, send)
    mid = -(ph + 34 + (rh + 34 if rep else 0)) / 2; k.ft("#" + f, f"y:{mid:.0f}", "y:0", send + .04, .55); k.ft("#" + g, "opacity:0,scale:.7,y:120,svgOrigin:'460 200'", "opacity:1,scale:1,y:0", k.a, .5, k.spring)
    post = k.card(0, 0, W, ph) + k.face_of(88, ph / 2, 52, mix(k.ink, k.face, .5)) + k.rect(172, 52, 190, 20, k.r(20), k.bar) + k.text(txt, 172, 124, pz, k.ink, mid=True); hb = k.id(); hx, hy = W - 82, ph / 2; k.ft("#" + hb, "scale:0,svgOrigin:'0 0'", "scale:1", send + .5, .4, "back.out(3)")
    post += k.icon("heart", hx, hy, 60, k.sub, 3.6) + f'<g transform="translate({hx} {hy})"><g id="{hb}">{k.icon("heart", 0, 0, 60, k.hot, 3.6).replace("fill=" + chr(34) + "none", "fill=" + chr(34) + k.fill)}</g></g>'; pj, po = k.id(), k.id(); k.ft("#" + pj, f"y:{fy + mid:.0f},scale:.7,svgOrigin:'460 100'", "y:0,scale:1", send + .04, .55, k.spring); k.ft("#" + po, "opacity:0", "opacity:1", send + .04, .08, "none")
    out = f'<g id="{po}"><g id="{pj}">{post}</g></g>'; k.cue(send, "click"); k.cue(send + .1, "slide")
    if rep:
        t = send + .62; body = k.card(96, 0, W - 96, rh, fill=k.fill) + "".join(k.text(v, 96 + 118 + 24, 28 + rz * .98 + e * rz * 1.26, rz, k.on(k.fill)) for e, v in enumerate(rl)) + k.face_of(96 + 66, rh / 2, 40, mix(k.fill, k.on(k.fill), .3)); g2, _ = k.pop(96, ph + 34, f'<g transform="translate(-96 0)">{body}</g>', t, .46, "scale:.3,opacity:0,x:-40", "scale:1,opacity:1,x:0"); out += k.drawn(f"M46 {ph + 8}V{ph + 34 + rh / 2 - 26}Q46 {ph + 34 + rh / 2} 72 {ph + 34 + rh / 2}H84", k.gsub, 6, t - .14, .24) + g2; k.cue(t + .05, "pop")
    return k.done(W, H, out + f'<g transform="translate(0 {fy:.0f})"><g id="{f}"><g id="{g}">{field}</g></g></g>')
def search(k):
    W, h = 920, 148; it = rows(k.s)[:4]; grey = not it; it = it or [{}, {}, {}]; txt = k.s["text"]; pick = k.s.get("pick"); start = k.t0 + .22; open_ = k.t0 + clamp(k.len * .42, .7, .4 + .13 * len(txt) + .2); rh = 158 if any(q.get("title") and q.get("text") for q in it) else 128; H = h + 22 + rh * len(it) + 22; R = min(56, k.L["rx"]); q, c = k.id(), k.id(); z = k.size(txt, "sans", 58, W - 290, 40)
    k.defs.append(f'<clipPath id="{c}"><rect id="{c}r" class="{q}" width="{W}" height="{H}" rx="{R}"/></clipPath>'); k.ft(f".{q}", f"attr:{{height:{h}}}", f"attr:{{height:{H}}}", open_, .6); word, _ = k.typed(txt, 138, h / 2, z, k.ink, start, open_ - .16 - start); m = k.id(); k.ft("#" + m, "rotation:0,scale:1,svgOrigin:'0 0'", "keyframes:{rotation:[0,-22,14,0],scale:[1,1.25,1.1,1]}", open_ - .14, .5, "power1.inOut")
    out = k.card(0, 0, W, H, R, ids=q) + f'<g transform="translate(78 {h / 2})"><g id="{m}">{k.icon("search", 0, 0, 56, k.hot, 5)}</g></g>' + word; xb = k.pop(W - 76, h / 2, (f'<circle r="34" fill="{k.well}"/>' if k.L["rx"] else k.rect(-34, -34, 68, 68, 0, k.well)) + k.icon("cross", 0, 0, 32, k.sub, 5), start + .1, .26)[0]; inner = k.drawn(f"M40 {h}H{W - 40}", k.hair, 3, open_ + .02, .4); hi = k.id(); t2 = min(k.t1 - .4, open_ + .3 + .09 * len(it) + .15)
    if pick: inner += f'<g transform="translate({W / 2} {h + 11 + rh * (pick - .5) :.0f})">' + k.rect(-W / 2 + 22, -rh / 2 + 6, W - 44, rh - 12, min(34, R * .7), k.fill, f' id="{hi}"') + "</g>"; k.ft("#" + hi, "scaleX:0,svgOrigin:'-438 0'", "scaleX:1", t2, .36); k.cue(t2, "click")
    for e, v in enumerate(it):
        t = open_ + .1 + e * .09; g = k.id(); y = h + 11 + rh * e; cy = rh / 2; ti, tx = (v.get("title"), v.get("text")) if v.get("title") else (v.get("text"), ""); room = W - 250; lit = pick == e + 1
        def row(col, sub, ic, bg): return k.rect(50, cy - 38, 76, 76, min(22, R * .5), bg) + k.icon(v.get("icon") if v.get("icon") in ICONS else "search", 88, cy, 36, ic, 4.6) + (k.rect(156, cy - 24, (430, 350, 480)[e % 3], 20, k.r(20), k.bar) + k.rect(156, cy + 12, (560, 610, 400)[e % 3], 16, k.r(16), k.well) if grey else k.text(ti, 156, cy - (27 if tx else 0), k.size(ti, "sans", 50, room), col, mid=True) + (k.text(tx, 156, cy + 31, k.size(tx, "sans", 40, room), sub, mid=True) if tx else "")) + (f'<path d="M{W - 84} {cy + 11}L{W - 62} {cy - 11}M{W - 80} {cy - 11}H{W - 62}V{cy + 7}" fill="none" stroke="{sub}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
        body = row(k.ink, k.sub, k.sub, k.well)
        if lit: d = k.id(); o = k.on(k.fill); body = f'<g id="{d}a">{body}</g><g id="{d}b" opacity="0">{row(o, mix(o, k.fill, .2), k.ink, k.face)}</g>'; k.ft(f"#{d}b", "opacity:0", "opacity:1", t2 + .02, .12, "none"); k.ft(f"#{d}a", "opacity:1", "opacity:0", t2 + .02, .12, "none")
        elif pick: k.ft("#" + g, "opacity:1", "opacity:.45", t2, .25, "none", True)
        o2 = k.id(); k.ft("#" + g, "y:-74", "y:0", t, .46, k.spring); k.ft("#" + o2, "opacity:0", "opacity:1", t, .1, "none"); inner += f'<g transform="translate(0 {y:.0f})"><g id="{o2}"><g id="{g}">{body}</g></g></g>'; e < 3 and k.cue(t + .06, "tick")
    lift = k.id(); k.ft("#" + lift, f"y:{(H - h) / 2:.0f}", "y:0", open_, .6); k.cue(open_, "slide"); return k.done(W, H, f'<g id="{lift}">' + k.come(out + xb + f'<g clip-path="url(#{c})">{inner}</g>', W, h, frm="scaleX:.2,y:60") + "</g>")
def ruler(k, cx, y, w, at, dur):
    """A measuring tape running under a fixed needle."""
    g, m = k.id(), k.id(); n = 130; gap = 23; end = int(n * .66); k.defs.append(f'<linearGradient id="{m}l"><stop offset="0" stop-color="#000"/><stop offset=".25" stop-color="#fff"/><stop offset=".75" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="{m}" maskUnits="userSpaceOnUse" x="{cx - w / 2}" y="{y - 20}" width="{w}" height="140"><rect x="{cx - w / 2}" y="{y - 20}" width="{w}" height="140" fill="url(#{m}l)"/></mask>')
    k.ft("#" + g, "x:0", f"x:{-end * gap}", at, dur, "expo.out"); return f'<g mask="url(#{m})"><g id="{g}"><path d="' + "".join(f"M{cx + q * gap} {y}v{54 if q % 10 == 0 else 38 if q % 5 == 0 else 24}" for q in range(-12, n)) + f'" stroke="{k.gsub}" stroke-width="5"/></g></g>' + k.pop(cx, y - 14, f'<path d="M0 0V88" stroke="{k.ghot}" stroke-width="11" stroke-linecap="{"round" if k.L["rx"] else "butt"}"/><path d="M-19 -20H19L0 8Z" fill="{k.ghot}"/>', at, .4, "scaleY:0", "scaleY:1")[0]
def counter(k):
    W = 920; v, u, lab = k.s["value"], k.s.get("unit") or "", k.s.get("label"); txt = say(v, u); end = k.land(lambda w: re.search(r"\d", w["show"]) or w.get("big"), .85, .3); at = max(k.a, end - 1.15); dur = end - at; size = min(420, 880 / k.wide(txt, "big", 1)); cap = k.cap("big", size); y = 0; out = ""
    if lab: ls, z = k.lines(lab, "sans", 60, W, 2, 44); out += k.come("".join(k.text(q, W / 2, z * .8 + e * z * 1.2, z, k.gsub, anchor="middle") for e, q in enumerate(ls)), W, z, frm="y:90"); y = len(ls) * z * 1.2 + 34
    g, w = k.roll(txt, W / 2, y + cap + 20, size, k.gink, at, dur, unit=k.ghot); b = k.id(); k.ft("#" + b, f"scale:.94,svgOrigin:'{W / 2} {y + cap / 2:.0f}'", "scale:1", at, dur, "power2.out"); k.ft("#" + b, "scale:1", "keyframes:{scale:[1,1.045,1]}", end - .02, .3, "power2.out", True); k.cue(end, "hit"); [k.cue(at + dur * q, "tick", "", "-4dB") for q in (.1, .25, .42)]
    return k.done(W, y + cap + 210, out + f'<g id="{b}">{g}</g>' + ruler(k, W / 2, y + cap + 118, W, at, dur))
def progress(k):
    W = 920; v, dec = num(k.s["value"]); lab = k.s.get("label"); end = k.land(lambda w: re.search(r"\d|percent", w["show"].lower()), .8, .3); at = max(k.a + .14, end - 1.1); dur = end - at; E = "power2.inOut"; n = max(1, math.ceil(v)); vals = [f"{q}%" for q in range(n)] + [say(k.s["value"], "%")]; go = f"Math.round(v*{n})/{n}"; k.cue(end, "hit", "", "-3dB"); [k.cue(at + dur * q, "tick", "", "-5dB") for q in (.3, .5, .68)]
    if k.s.get("kind") == "bar" or k.tall < 380:
        H = 380; bh = 66; y = 252; x0, x1 = 56, W - 56; full = x1 - x0; g, c = k.id(), k.id(); R = k.r(bh); lw = max(bh if R > 12 else 4, full * v / 100); k.defs.append(f'<clipPath id="{c}">{k.rect(x0, y, full, bh, R, "#000")}</clipPath><pattern id="{c}h" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="skewX(-24)"><rect width="22" height="44" fill="{k.on(k.fill)}" opacity=".12"/></pattern>'); ls, z = k.lines(lab, "sans", 56, W - 150 - k.wide(vals[-1], "big", 150), 2, 42) if lab else ([], 0); num_ = k.steps(vals, x1, 190, 150, k.ink, at, dur, E, anchor="end"); strip = k.id(); k.ft("#" + strip, "x:-88", "x:0", at, k.t1 - at + .3, "none"); k.ft("#" + g, f"x:{-lw:.0f}", "x:0", at, dur, E); tip = k.id(); k.ft("#" + tip, "scaleY:1,svgOrigin:'0 0'", "keyframes:{scaleY:[1,1.5,1]}", end - .04, .4, "power2.out")
        bar = k.rect(x0, y, full, bh, R, k.well, f' stroke="{k.hair}" stroke-width="3"') + f'<g clip-path="url(#{c})"><g id="{g}">{k.rect(x0, y, lw, bh, R, f"url(#{k.u}g)")}<g id="{strip}">{k.rect(x0 - 90, y, 90 + lw - R, bh, 0, f"url(#{c}h)")}</g></g></g>' + f'<path d="' + "".join(f"M{x0 + full * q / 20:.0f} {y + bh + 18}v{20 if q % 5 == 0 else 11}" for q in range(21)) + f'" stroke="{k.bar}" stroke-width="4"/>'
        return k.done(W, H, k.come(k.card(0, 0, W, H) + "".join(k.text(q, x0, (150 if len(ls) == 1 else 104) + e * z * 1.2, z, k.sub) for e, q in enumerate(ls)) + num_ + bar, W, H))
    side = k.tall < 760; d = clamp(k.tall - 90, 300, 400) if side else 560; w = d * .115; r = (d - w) / 2; H = d + 90 if side else d + (270 if lab else 150); cx, cy = (45 + d / 2, H / 2) if side else (W / 2, 75 + d / 2); a = 359.9 * v / 100; R = lambda q, rr: f"{rr * math.sin(math.radians(q)):.2f} {-rr * math.cos(math.radians(q)):.2f}"
    arc = f"M{R(0, r)}A{r:.1f} {r:.1f} 0 {int(a > 180)} 1 {R(a, r)}"; ti = k.id(); k.ft("#" + ti, "rotation:0,svgOrigin:'0 0'", f"rotation:{a:.2f}", at, dur, E); ts = "".join(f'<path id="{ti}t{q}" d="M{R(q * 6, r - w * .5 - 14)}L{R(q * 6, r - w * .5 - (30 if q % 5 else 38))}" stroke="{k.bar}" stroke-width="5"/>' for q in range(60)); lit = "".join(f"M{R(q * 6, r - w * .5 - 14)}L{R(q * 6, r - w * .5 - (30 if q % 5 else 38))}" for q in range(60) if q * 6 <= a + .1); mk = k.id()
    k.defs.append(f'<mask id="{mk}" maskUnits="userSpaceOnUse" x="{-d}" y="{-d}" width="{2 * d}" height="{2 * d}">{k.drawn(f"M{R(0, r - w * .5 - 26)}A{r - w * .5 - 26:.1f} {r - w * .5 - 26:.1f} 0 {int(a > 180)} 1 {R(a, r - w * .5 - 26)}", "#fff", 50, at, dur, E).replace("round", "butt")}</mask>'); ns = d * .27 * min(1, 1.9 / max(k.wide(vals[-1], "big", 1), 1.3)); pulse = k.id(); k.ft("#" + pulse, "scale:1,opacity:0,svgOrigin:'0 0'", "scale:1,opacity:.6", end - .03, .02, "none"); k.ft("#" + pulse, "scale:1,opacity:.6", "scale:1.13,opacity:0", end, .5, "power2.out", True)
    ring = f'<g transform="translate({cx:.0f} {cy:.0f})"><circle id="{pulse}" r="{r}" fill="none" stroke="{k.fill}" stroke-width="{w * .6:.0f}"/><circle r="{r}" fill="none" stroke="{k.well}" stroke-width="{w:.0f}"/>{ts}<path d="{lit}" stroke="{k.hot}" stroke-width="5" mask="url(#{mk})"/>{k.drawn(arc, f"{k.fill}", f"{w:.0f}", at, dur, E)}<g id="{ti}"><circle cy="{-r}" r="{w * .24:.1f}" fill="{k.on(k.fill)}"/></g>{k.steps(vals, 0, k.cap("big", ns) / 2, ns, k.ink, at, dur, E)}</g>'
    out = k.card(0, 0, W, H) if side else k.card(110, 0, W - 220, H)
    if lab: ls, z = k.lines(lab, "sans", 60 if side else 56, W - d - 150 if side else W - 320, 3 if side else 2, 42); out += k.come("".join(k.text(q, d + 105 if side else W / 2, (cy - (len(ls) - 1) * z * .6 + z * .35 if side else d + 158 + (0 if len(ls) > 1 else 14)) + e * z * 1.2, z, k.sub, anchor="start" if side else "middle") for e, q in enumerate(ls)), W, H, k.a + .12, "y:70")
    return k.done(W, H, k.come(out + ring, W, H))
def linechart(k):
    W = 920; H = clamp(k.tall, 520, 860); vs = [num(v)[0] for v in k.s["values"]]; dec = max(num(v)[1] for v in k.s["values"]); u = k.s.get("unit") or ""; n = len(vs); labs = k.s.get("labels"); lab = k.s.get("label"); lo, hi = min(vs), max(vs); lo = min(lo, 0) if lo >= 0 and lo < hi * .5 else lo; span = (hi - lo) or 1
    big = 150 if H > 620 else 118; top = 58 + (62 if lab else 0) + k.cap("big", big) + 66; x0, x1, y1 = 64, W - 84, H - (118 if labs else 70); X = [x0 + (x1 - x0) * q / (n - 1) for q in range(n)]; Y = [y1 - (v - lo) / span * (y1 - top) for v in vs]; path, at_ = smooth(list(zip(X, Y))); at = k.t0 + .22; end = k.land(lambda w: w.get("big"), 1.0, .35); dur = end - at; E = "power2.inOut"; c, g, t = k.id(), k.id(), k.id()
    k.defs.append(f'<clipPath id="{c}"><rect id="{c}r" x="0" y="{top - 60:.0f}" width="{x1}" height="{H}"/></clipPath><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{k.fill}" stop-opacity=".5"/><stop offset="1" stop-color="{k.fill}" stop-opacity="0"/></linearGradient>'); k.ft(f"#{c}r", f"attr:{{width:{x0}}}", f"attr:{{width:{x1}}}", at, dur, E)
    N = 48; k.ft("#" + t, f"x:{x0}", f"x:{x1}", at, dur, E); k.ft(f"#{t}y", f"y:{Y[0]:.1f}", "keyframes:{y:[" + ",".join(f"{at_(x0 + (x1 - x0) * q / N):.1f}" for q in range(N + 1)) + "],easeEach:'none'}", at, dur, E); vals = [say(f"{v:.{dec}f}", u) for v in vs]; val = k.steps(vals, x0 - 4, 58 + (62 if lab else 0) + k.cap("big", big), big * min(1, 760 / max(k.wide(q, "big", big) for q in vals)), k.ink, at, dur, E, anchor="start", where=f"Math.floor(v*{n - 1}+1e-4)/{n - 1}")
    out = k.card(0, 0, W, H) + (k.text(lab, x0, 58 + 30, k.size(lab, "sans", 50, W - 130), k.sub) if lab else "") + val + "".join(f'<path d="M{x0} {y1 - (y1 - top) * q / 3:.0f}H{x1}" stroke="{k.hair}" stroke-width="3"{"" if q == 0 else " stroke-dasharray=" + chr(34) + "4 14" + chr(34)}/>' for q in range(4)) + f'<g clip-path="url(#{c})"><path d="{path}V{y1}H{x0}Z" fill="url(#{g})"/><path d="{path}" fill="none" stroke="{k.hot}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/></g>'
    when = lambda q: at + dur * ((q / 4) ** (1 / 3) if q < .5 else 1 - ((1 - q) / 4) ** (1 / 3))
    for q in range(1, n - 1): out += k.pop(X[q], Y[q], f'<circle r="11" fill="{k.face}" stroke="{k.hot}" stroke-width="7"/>', when(q / (n - 1)), .3)[0]; k.cue(when(q / (n - 1)), "tick", "", "-4dB")
    if labs:
        skip = next(z for z in range(1, n + 1) if all((X[b] - X[a]) > (k.wide(labs[a], "sans", 40) + k.wide(labs[b], "sans", 40)) / 2 + 22 for a, b in zip(range(n - 1 - (n - 1) // z * z, n, z), range(n - 1 - (n - 1) // z * z + z, n, z))) ) if n > 1 else 1
        for q in range((n - 1) % skip, n, skip): w = k.wide(labs[q], "sans", 40); x = clamp(X[q], 40 + w / 2, W - 40 - w / 2); j = k.id(); out += k.text(labs[q], x, H - 50, 40, mix(k.ink, k.face, .5), anchor="middle") + f'<g id="{j}">{k.text(labs[q], x, H - 50, 40, k.ink, anchor="middle")}</g>'; k.ft("#" + j, "opacity:0", "opacity:1", when(q / (n - 1)) if q else at, .15, "none")
    p = k.id(); k.ft("#" + p, "scale:.6,opacity:0,svgOrigin:'0 0'", "scale:.6,opacity:.8", end - .02, .01, "none"); k.ft("#" + p, "scale:.6,opacity:.8", "scale:2.4,opacity:0", end, .6, "power2.out", True, ",repeat:2"); k.cue(end, "hit", "", "-3dB"); k.cue(at, "slide")
    out += f'<g id="{t}"><path d="M0 {top - 24:.0f}V{y1}" stroke="{k.hot}" stroke-width="3" stroke-dasharray="3 12" opacity=".7"/><g id="{t}y"><circle id="{p}" r="30" fill="{k.fill}"/><circle r="25" fill="{k.hot}"/><circle r="12" fill="{k.face}"/></g></g>'
    return k.done(W, H, k.come(out, W, H))
def list_(k):
    W = 920; it = rows(k.s); n = len(it); title = k.s.get("title"); T = k.beats([q.get("text") or q.get("title") for q in it], .3, .42); rh = clamp((k.tall - (190 if title else 60)) / n, 112, 148); top = 178 if title else 34; H = top + rh * n + 30; y0 = top; out = k.card(0, 0, W, H); hi = k.id(); R = min(36, k.L["rx"] * .75)
    if title: z = k.size(title, "sans", 62, 600, 44); out += k.text(title, 58, 88, z, k.ink, mid=True) + k.rect(58, 142, W - 116, 8, k.r(8), k.hair) + k.rect(58, 142, W - 116, 8, k.r(8), k.hot, f' id="{hi}p"'); g, cnt, lh = k.strip([f"{q}/{n}" for q in range(n + 1)], W - 58, 88 + k.cap("sans", 50) / 2, 50, k.sub, "sans", "end"); out += g
    band = k.rect(22, 0, W - 44, rh, R, k.well, f' id="{hi}"'); out += f'<g transform="translate(0 {y0})">{band}</g>'; k.ft("#" + hi, "opacity:0", "opacity:1", k.t0 + .1, .15, "none")
    for e, q in enumerate(it):
        t = T[e]; ok = q.get("ok", True); y = y0 + rh * (e + .5); txt = q.get("text") or q.get("title"); z = k.size(txt, "sans", 56, W - 250, 42); a, b, bx = k.id(), k.id(), k.id(); s = 72; r = min(s / 2, k.L["rx"] * .5) if k.L["rx"] < 60 else s / 2; col = k.fill if ok else k.bar; g = k.id()
        if e: k.ft("#" + hi, f"y:{rh * (e - 1):.0f}", f"y:{rh * e:.0f}", t - .1, .3, "expo.out", e > 1)
        row = f'<g transform="translate(94 {y:.0f})">{k.rect(-s / 2, -s / 2, s, s, r, k.face, f""" stroke="{mix(k.face, k.ink, .34)}" stroke-width="5" """)}<g id="{bx}">{k.rect(-s / 2 - 2, -s / 2 - 2, s + 4, s + 4, r + 1, f"url(#{k.u}g)" if ok else col)}</g>{k.tick(0, 0, 44, k.on(k.fill) if ok else k.ink, t + .05, "check" if ok else "cross", 6.6)}</g><g id="{a}">{k.text(txt, 164, y, z, mix(k.ink, k.face, .55), mid=True)}</g><g id="{b}">{k.text(txt, 164, y, z, k.ink, mid=True)}</g>'
        k.ft("#" + bx, "scale:0,svgOrigin:'0 0'", "scale:1", t, .32, "back.out(2.2)"); k.ft("#" + b, "opacity:0", "opacity:1", t, .12, "none"); k.ft(f"#{g}", "x:0", "keyframes:{x:[0,16,0]}", t, .4, "power2.out"); k.cue(t + .04, "click"); out += f'<g id="{g}">{k.come(row, W, 60, k.a + .06 + e * .05, "y:90")}</g>'
        if not ok: j = k.id(); w = k.wide(txt, "sans", z); out += k.drawn(f"M160 {y + 3:.0f}H{170 + w:.0f}", k.ink, 6, t + .12, .25)
        if title: k.ft(f"#{hi}p", f"scaleX:{e / n:.4f},transformOrigin:'0% 50%'", f"scaleX:{(e + 1) / n:.4f}", t, .35, "expo.out", e > 0); k.set("#" + cnt, f"y:{-(e + 1) * lh:.1f}", t + .05)
    return k.done(W, H, k.come(out, W, H))
def toggle(k):
    W, H = 920, 330; on = k.s.get("state", "on") == "on"; lab = k.s["label"]; t = k.land(lambda w: w.get("big"), .85, .42); sw, sh = 300, 168; x, y = W - 60 - sw, (H - sh) / 2; r = k.r(sh); pad = 15; kw = sh - 2 * pad; far = sw - sh; a, b = (0, far) if on else (far, 0); c, w, kn = k.id(), k.id(), k.id(); off_ = mix(k.face, k.ink, .2); k.defs.append(f'<clipPath id="{c}">{k.rect(x, y, sw, sh, r, "#000")}</clipPath>')
    grow = k.id(); cx = x + pad + kw / 2 + b; k.ft("#" + grow, f"scale:{0 if on else 1},svgOrigin:'0 0'", f"scale:{1 if on else 0}", t + .03, .42, "power3.out")
    k.ft("#" + kn, f"attr:{{x:{x + pad + a:.0f},width:{kw}}}", f"attr:{{x:{x + pad + (a if on else a - 34):.0f},width:{kw + 34}}}", t - .08, .1, "power2.out"); k.ft("#" + kn, f"attr:{{x:{x + pad + (a if on else a - 34):.0f},width:{kw + 34}}}", f"attr:{{x:{x + pad + b:.0f},width:{kw}}}", t + .03, .36, "back.out(1.5)", True)
    ls, z = k.lines(lab, "sans", 78, W - sw - 170, 2, 44); L1, L2 = k.id(), k.id(); ty = H / 2 - (len(ls) - 1) * z * .59 + k.cap("sans", z) / 2; put = lambda col: "".join(k.text(q, 62, ty + e * z * 1.18, z, col) for e, q in enumerate(ls)); k.ft("#" + L2, f"opacity:{0 if on else 1}", f"opacity:{1 if on else 0}", t + .05, .2, "none"); wave = k.id(); wc = k.id(); k.defs.append(f'<clipPath id="{wc}">{k.rect(0, 0, W, H, min(56, k.L["rx"]), "#000")}</clipPath>'); k.ft("#" + wave, "scale:0,opacity:0,svgOrigin:'0 0'", "scale:0,opacity:.34", t + .02, .01, "none"); k.ft("#" + wave, "scale:0,opacity:.34", "scale:1,opacity:0", t + .03, .75, "power2.out", True)
    ic = "".join(f'<g id="{kn}{q}">{k.icon(q, 0, 0, 50, k.hot if q == "check" else k.sub, 6)}</g>' for q in ("check", "cross")); mv = k.id(); k.ft("#" + mv, f"x:{a:.0f}", f"x:{b:.0f}", t + .03, .36, "back.out(1.5)"); s1, s2 = ("check", "cross") if on else ("cross", "check"); k.ft(f"#{kn}{s1}", "scale:0,svgOrigin:'0 0'", "scale:1", t + .14, .26, "back.out(2)"); k.ft(f"#{kn}{s2}", "scale:1,svgOrigin:'0 0'", "scale:0", t, .14, "power2.in")
    knob = "#ffffff" if not k.flat else k.face; edge = f' stroke="{k.L["dark"]}" stroke-width="8"' if k.sticker else f' filter="url(#{k.u}s)"'; ghost = mix("#ffffff", "#000000", .5)
    if bright(knob) > .5: ic = ic.replace(k.hot, k.acc if bright(k.acc) < .55 else "#15161a").replace(k.sub, "#6b6e76")
    out = k.card(0, 0, W, H) + f'<g clip-path="url(#{wc})"><g transform="translate({cx:.0f} {H / 2})"><circle id="{wave}" r="1000" fill="{k.fill}"/></g></g><g>{put(mix(k.ink, k.face, .5))}</g><g id="{L2}">{put(k.ink)}</g>' + k.rect(x, y, sw, sh, r, off_) + f'<g clip-path="url(#{c})"><g transform="translate({cx:.0f} {H / 2})"><g id="{grow}"><circle r="330" fill="url(#{k.u}g)"/></g></g></g>' + (k.rect(x, y, sw, sh, r, "none", f' stroke="{k.L["dark"]}" stroke-width="8"') if k.sticker else "") + k.rect(x + pad, y + pad, kw, kw, max(0, r - pad), knob, f' id="{kn}"' + edge) + f'<g transform="translate({x + pad + kw / 2:.0f} {H / 2})"><g id="{mv}">{ic}</g></g>'
    k.cue(t, "click"); k.cue(t + .16, "pop", "", "-3dB"); sx = x + pad + kw / 2
    return k.done(W, H + 60, k.come(out, W, H) + k.cursor([(sx - 330, H + 250, k.a + .12), (sx + a + 6, H / 2 + 26, t - .1), (sx + b + 30, H / 2 + 60, t + .5)], t, t + .1))
def slider(k):
    W, H = 920, 430; v, d = num(k.s["value"]); mx = num(k.s.get("max", 100))[0]; u = k.s.get("unit") or ""; x0, x1, y = 88, W - 88, 316; at = k.t0 + .42; end = k.land(lambda w: re.search(r"\d", w["show"]) or w.get("big"), .95, .35); dur = end - at; E = "power2.inOut"; q = v / mx; X = x0 + (x1 - x0) * q; n = min(60, max(1, int(v))) if not d else 40; vals = [say(f"{v * e / n:.{d}f}", u) for e in range(n + 1)]; vals[-1] = say(k.s["value"], u); th = 34; f, kn = k.id(), k.id()
    k.ft("#" + f, "attr:{width:0}", f"attr:{{width:{X - x0:.1f}}}", at, dur, E); k.ft("#" + kn, "x:0", f"x:{X - x0:.1f}", at, dur, E); g = k.id(); k.ft("#" + g, "scale:1,svgOrigin:'0 0'", "scale:1.22", at - .1, .16, "power2.out"); k.ft("#" + g, "scale:1.22", "scale:1", end, .3, "back.out(2.5)", True); size = 150 * min(1, 430 / max(k.wide(e, "big", 150) for e in vals)); size = max(76, size); lw = W - 200 - max(k.wide(e, "big", size) for e in vals); ls, z = k.lines(k.s["label"], "sans", 58, max(250, lw), 2, 42)
    ks = 86; kr = k.r(ks); out = k.card(0, 0, W, H) + "".join(k.text(t, 58, (136 if len(ls) == 1 else 112) + e * z * 1.18, z, k.sub) for e, t in enumerate(ls)) + k.steps(vals, W - 58, 102 + k.cap("big", size) / 2 + 14, size, k.ink, at, dur, E, anchor="end") + f'<path d="' + "".join(f"M{x0 + (x1 - x0) * e / 20:.0f} {y + 50}v{20 if e % 5 == 0 else 11}" for e in range(21)) + f'" stroke="{k.bar}" stroke-width="4"/>' + k.rect(x0 - 17, y - th / 2, x1 - x0 + 34, th, k.r(th), mix(k.face, k.ink, .14)) + k.rect(x0 - 17, y - th / 2, 34, th, k.r(th), k.fill) + k.rect(x0, y - th / 2, X - x0, th, 0, k.fill, f' id="{f}"') + f'<g id="{kn}"><g transform="translate({x0} {y})"><g id="{g}">{k.rect(-ks / 2, -ks / 2, ks, ks, kr, "#ffffff", f""" stroke="{k.L["dark"]}" stroke-width="7" """ if k.sticker or k.flat else f""" filter="url(#{k.u}s)" """)}{k.rect(-15, -15, 30, 30, k.r(30), k.fill if bright(k.fill) < .8 else k.L["dark"])}</g></g></g>'
    k.cue(at - .06, "click"); k.cue(end, "pop"); [k.cue(at + dur * e, "tick", "", "-4dB") for e in (.3, .45, .6, .75)]
    c = k.id(); m = k.id(); k.ft("#" + c, "x:240,y:230", "x:0,y:0", k.a + .1, at - .12 - k.a, "power3.out"); k.ft("#" + m, "x:0", f"x:{X - x0:.1f}", at, dur, E); k.ft("#" + c, "x:0,y:0", "x:34,y:44", end + .1, .4, "power3.inOut", True); k.ft("#" + c, "opacity:0", "opacity:1", k.a + .1, .1, "none")
    return k.done(W, H + 40, k.come(out, W, H) + f'<g id="{m}"><g transform="translate({x0 + 4} {y + 10})"><g id="{c}"><path d="M0 0L4 66L20 52L32 80L47 73L35 46L57 43Z" fill="#fff" stroke="#111214" stroke-width="5.500" stroke-linejoin="round" filter="url(#{k.u}s)"/></g></g></g>')
def timeline(k):
    W = 920; H = clamp(k.tall, 460, 1000); it = [str(q.get("text") or q.get("title")) for q in rows(k.s)]; n = len(it); pick = it.index(str(k.s["pick"])) if k.s.get("pick") is not None else n - 1; lab = k.s.get("label"); r = 600; cx, cy = -330, H / 2; st = 17 if H > 620 else 14; t = k.land(lambda w: w["show"].strip(".,") == it[pick] or w.get("big"), .85, .35); at = max(k.a, t - 1.1); g, m = k.id(), k.id(); first = 0 if pick else n - 1; big = min(250, (W - 330) / k.wide(it[pick], "big", 1)); z = 70
    k.defs.append(f'<linearGradient id="{m}l" x1="0" y1="0" x2="0" y2="1"><stop offset=".09" stop-color="#000"/><stop offset=".34" stop-color="#fff"/><stop offset=".66" stop-color="#fff"/><stop offset=".91" stop-color="#000"/></linearGradient><mask id="{m}" maskUnits="userSpaceOnUse" x="-100" y="0" width="1200" height="{H}"><rect x="-100" width="1200" height="{H}" fill="url(#{m}l)"/></mask>')
    pt = lambda deg, rr: f"{rr * math.cos(math.radians(deg)):.1f} {rr * math.sin(math.radians(deg)):.1f}"; lo, hi = -40 - st * n, 40 + st * n; mn = "".join(f"M{pt(q, r)}L{pt(q, r - 22)}" for q in [st * e / 5 for e in range(-15, 5 * n + 15)] if abs(q / st - round(q / st)) > .01 or not 0 <= round(q / st) < n); inner = f'<circle r="{r}" fill="none" stroke="{k.gink}" stroke-width="5"/><path d="{mn}" stroke="{k.gsub}" stroke-width="4"/>'
    turn = lambda e: -st * e; k.ft("#" + g, f"rotation:{turn(first)},svgOrigin:'0 0'", f"rotation:{turn(pick)}", at, t - at, "back.out(1.15)" if abs(pick - first) < 3 else "power4.inOut")
    for e, q in enumerate(it):
        j, o1 = k.id(), k.id(); inner += f'<g transform="rotate({st * e:.2f})"><g id="{o1}"><circle cx="{r}" r="15" fill="{k.gink}"/><g id="{j}">{k.text(q, r + 62, 0, z, k.gsub, "sans", mid=True)}</g></g></g>'
        if e == pick: k.ft("#" + j, "opacity:1", "opacity:0", t - .16, .1, "none")
        else: k.ft("#" + o1, "rotation:0,svgOrigin:'0 0'", f"rotation:{(1 if e > pick else -1) * (10 if lab else 6)}", t - .14, .42, k.spring)   # the others make room for the big one
    for e in range(min(abs(pick - first), 5)): k.cue(at + (t - at) * (.35 + .5 * e / max(1, abs(pick - first))), "tick")
    B = k.id(); k.ft("#" + B, f"scale:{z / big:.3f},x:32,opacity:0,svgOrigin:'0 0'", "scale:1,x:0,opacity:1", t - .16, .42, k.spring); hub = cx + r; o = k.id(); k.ft("#" + o, "scale:0,svgOrigin:'0 0'", "scale:1", t - .1, .4, k.spring); w = k.id(); k.ft("#" + w, "scale:.5,opacity:0,svgOrigin:'0 0'", "scale:.5,opacity:.9", t - .02, .01, "none"); k.ft("#" + w, "scale:.5,opacity:.9", "scale:2.3,opacity:0", t, .6, "power2.out", True); k.cue(t, "hit")
    out = f'<g mask="url(#{m})"><g transform="translate({cx} {cy:.0f})"><g id="{g}">{inner}</g></g></g><g transform="translate({hub} {cy:.0f})"><circle id="{w}" r="44" fill="none" stroke="{k.ghot}" stroke-width="6"/><g id="{o}"><circle r="38" fill="{k.ghot}"/><circle r="14" fill="{k.gback}"/></g></g><g transform="translate({hub + 62} {cy:.0f})"><g id="{B}">{k.text(it[pick], 0, 0, big, k.gink, "big", mid=True)}</g></g>'
    if lab: ls, lz = k.lines(lab, "sans", 52, W - 350, 2, 42); q = k.id(); y = cy + k.cap("big", big) / 2 + 34; out += f'<g transform="translate({hub + 66} {y:.0f})"><g id="{q}">' + "".join(k.text(v, 0, lz * .8 + e * lz * 1.2, lz, k.gsub) for e, v in enumerate(ls)) + "</g></g>"; k.ft("#" + q, "opacity:0,y:-40", "opacity:1,y:0", t + .1, .36)
    return k.done(W, H, k.come(out, W, H, frm="x:-300"))
def map_(k):
    W = 920; H = clamp(k.tall, 560, 1000); acc = k.fill; land_, road, house = (mix(k.face, k.ink, .02), mix(k.face, k.ink, .2), mix(k.face, k.ink, .085)) if k.dark else (mix(k.face, k.ink, .09), "#ffffff", mix(k.face, k.ink, .17)); water, park = mix(land_, k.acc, .28), mix(land_, k.acc, .13); th = math.radians(-13); C, S = math.cos(th), math.sin(th); mx, my = W / 2, H / 2; to = lambda x, y: (mx + (x - mx) * C - (y - my) * S, my + (x - mx) * S + (y - my) * C)
    xs = [-360, -230, -110, 40, 170, 320, 440, 600, 730, 850, 990, 1120, 1260]; ys = [q + (H - 900) / 2 for q in (-330, -190, -70, 70, 190, 330, 460, 590, 730, 850, 990, 1130, 1260)]; major = {3, 7}, {4, 8}; b = ""
    for a in range(len(xs) - 1):
        for c in range(len(ys) - 1):
            if (a, c) in ((5, 2), (5, 3), (6, 2), (6, 3)): continue
            x, y, w, h = xs[a] + 20, ys[c] + 20, xs[a + 1] - xs[a] - 40, ys[c + 1] - ys[c] - 40; v = (a * 7 + c * 13) % 5
            for (px, py, pw, ph) in (((0, 0, .46, 1), (.56, 0, .44, .42), (.56, .54, .44, .46)), ((0, 0, 1, .4), (0, .52, .6, .48)), ((0, 0, .6, .55), (.7, 0, .3, 1), (0, .67, .6, .33)), ((0, 0, 1, 1),), ((0, 0, .3, 1), (.4, .3, .6, .7)))[v]: b += f"M{x + px * w:.0f} {y + py * h:.0f}h{pw * w:.0f}v{ph * h:.0f}h{-pw * w:.0f}z"
    rd = lambda sel, wd, col: f'<path d="' + "".join(f"M{x} -500V1700" for q, x in enumerate(xs) if (q in major[0]) == sel) + "".join(f"M-500 {y:.0f}H1500" for q, y in enumerate(ys) if (q in major[1]) == sel) + f'" stroke="{col}" stroke-width="{wd}"/>'; px, py = xs[5] + 14, ys[2] + 14; pw, ph = xs[7] - xs[5] - 28, ys[4] - ys[2] - 28; trees = "".join(f'<circle cx="{px + 30 + (q * 67) % (pw - 60):.0f}" cy="{py + 30 + (q * 41 + q * q * 7) % (ph - 60):.0f}" r="{11 + q % 3 * 4}"/>' for q in range(16))
    base = f'<g transform="rotate(-13 {mx} {my})"><rect x="-600" y="-600" width="2200" height="2400" fill="{land_}"/><path d="{b}" fill="{house}"/>{rd(False, 15, road)}<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{min(30, k.L["rx"])}" fill="{park}"/><g fill="{mix(park, k.acc, .22)}">{trees}</g><path d="M-500 {ys[10]:.0f}C100 {ys[10] - 60:.0f} 300 {ys[11]:.0f} 620 {ys[10]:.0f}S1200 {ys[8]:.0f} 1500 {ys[9]:.0f}" fill="none" stroke="{water}" stroke-width="96"/>{rd(True, 34, road)}</g>'
    low = H < 800; P0, seq = ((90, ys[6]), [(xs[5], ys[6]), (xs[5], ys[7]), (xs[8], ys[7]), (xs[8], ys[6]), (xs[9] - 20, ys[6])]) if low else ((xs[4], ys[8] - 20), [(xs[4], ys[7]), (xs[7], ys[7]), (xs[7], ys[6]), (xs[8], ys[6]), (xs[8], ys[5] + 10)]); pts = [P0] + seq; pts = [to(*q) for q in pts]; d, dense, R = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}", [pts[0]], 34
    for a, q, c in zip(pts, pts[1:], pts[2:] + [None]):   # corners are driven round, not turned on the spot
        if c is None: d += f"L{q[0]:.1f} {q[1]:.1f}"; dense.append(q); break
        u = lambda p, r: ((r[0] - p[0]) / math.dist(p, r), (r[1] - p[1]) / math.dist(p, r)); i1, i2 = u(q, a), u(q, c); e, f = (q[0] + i1[0] * R, q[1] + i1[1] * R), (q[0] + i2[0] * R, q[1] + i2[1] * R); d += f"L{e[0]:.1f} {e[1]:.1f}Q{q[0]:.1f} {q[1]:.1f} {f[0]:.1f} {f[1]:.1f}"; dense += [tuple((1 - t) ** 2 * e[z] + 2 * t * (1 - t) * q[z] + t * t * f[z] for z in (0, 1)) for t in [v / 6 for v in range(7)]]
    L = [0]; [L.append(L[-1] + math.dist(a, c)) for a, c in zip(dense, dense[1:])]; N = 60; way = []
    for q in range(N + 1): l = L[-1] * q / N; a = max(0, next((e for e in range(1, len(L)) if L[e] >= l - .001), len(L) - 1) - 1); z = (l - L[a]) / max(.001, L[a + 1] - L[a]); way.append(tuple(dense[a][v] + (dense[a + 1][v] - dense[a][v]) * z for v in (0, 1)))
    end = k.land(lambda w: re.sub(r"\W", "", w["show"].lower()) in str(k.s["place"]).lower().split() or w.get("big"), 1.1, .45); at = k.t0 + .3; dur = end - at; E = "power2.inOut"; tip = k.id(); fr = lambda z: ",".join(f"{q[z]:.1f}" for q in way); k.ft("#" + tip, f"x:{way[0][0]:.1f},y:{way[0][1]:.1f}", f"keyframes:{{x:[{fr(0)}],y:[{fr(1)}],easeEach:'none'}}", at, dur, E); c, cam = k.id(), k.id(); k.defs.append(f'<clipPath id="{c}">{k.rect(0, 0, W, H, min(56, k.L["rx"]), "#000")}</clipPath>')
    (sx, sy), (ex, ey) = pts[0], pts[-1]; k.ft("#" + cam, f"scale:1.32,svgOrigin:'{sx:.0f} {sy:.0f}'", "scale:1", k.a, end - k.a, "power2.inOut"); casing = (k.ink if bright(k.fill) < .5 else k.L["dark"]) if k.dark else mix(k.face, "#ffffff", .5); route = k.fill if abs(bright(k.fill) - bright(casing)) > .25 else k.ink
    def tag(txt, x, y, col, ink, t, up=True):
        z = k.size(txt, "sans", 54, 480, 42); w = k.wide(txt, "sans", z) + 60; h = 92; X = clamp(x, 34 + w / 2, W - 34 - w / 2); return k.pop(X, y, k.card(-w / 2, -h / 2, w, h, k.r(h, .8) if k.L["rx"] < 30 else h / 2, col) + k.text(txt, 0, 0, z, ink, anchor="middle", mid=True), t, .36, f"scale:0,y:{40 if up else -40}", "scale:1,y:0")[0]
    pin = k.id(); sh = k.id(); rip = k.id(); k.ft("#" + sh, "opacity:0,scale:2,svgOrigin:'0 0'", "opacity:.3,scale:1", end - .14, .2, "power2.in"); k.ft("#" + pin, "y:-330,scaleY:1.3,opacity:0,svgOrigin:'0 0'", "y:0,scaleY:1,opacity:1", end - .14, .2, "power2.in"); k.ft("#" + pin, "scaleY:1,scaleX:1", "keyframes:{scaleY:[1,.72,1.1,1],scaleX:[1,1.2,.95,1]}", end + .06, .42, "none", True); k.ft("#" + rip, "scale:.3,opacity:0,svgOrigin:'0 0'", "scale:.3,opacity:.9", end + .05, .01, "none"); k.ft("#" + rip, "scale:.3,opacity:.9", "scale:2.6,opacity:0", end + .06, .7, "power2.out", True, ",repeat:1")
    body = base + k.drawn(d, casing, 36, at, dur, E) + k.drawn(d, route, 22, at, dur, E) + f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="24" fill="{casing}" stroke="{route}" stroke-width="12"/><g transform="translate({ex:.0f} {ey:.0f}) scale(1 .6)"><circle id="{rip}" r="50" fill="none" stroke="{route}" stroke-width="9"/></g><g id="{tip}"><circle r="27" fill="{casing}"/><circle r="17" fill="{route}"/></g>'
    pc = route; body += f'<g transform="translate({ex:.0f} {ey:.0f})"><ellipse id="{sh}" rx="30" ry="11" fill="#000"/><g id="{pin}"><path d="M0 0C-14 -34 -58 -60 -58 -104A58 58 0 1 1 58 -104C58 -60 14 -34 0 0Z" fill="{pc}" stroke="{casing}" stroke-width="8"/><circle cy="-104" r="22" fill="{k.on(pc)}"/></g></g>'
    body = f'<g clip-path="url(#{c})"><g id="{cam}">{body}</g></g>'; body += tag(k.s["place"], ex - 90 - (k.wide(k.s["place"], "sans", k.size(k.s["place"], "sans", 54, 480, 42)) + 60) / 2 if low else ex, ey - 106 if low else ey - 232, k.ink, k.face, end + .16); start = k.s.get("start")
    if start: body += tag(start, sx, min(H - 76, sy + 104), None, k.ink, k.a + .3, False)
    k.cue(at, "slide"); k.cue(end + .06, "hit", "", "-2dB"); k.cue(end + .2, "pop"); return k.done(W, H, k.come(k.card(0, 0, W, H) + body, W, H))
def browser(k):
    W = 920; H = clamp(k.tall, 560, 900); bar = 104; c = k.id(); R = min(48, k.L["rx"]); url, title, but = k.s.get("url"), k.s.get("title"), k.s["button"]; t = k.land(lambda w: w.get("big") or w["show"].lower().startswith("click"), 1.05, .5); k.defs.append(f'<clipPath id="{c}"><path d="M0 {bar}H{W}V{H - R}Q{W} {H} {W - R} {H}H{R}Q0 {H} 0 {H - R}Z"/></clipPath>'); y = bar + 64; g = ""
    if title: ls, z = k.lines(title, "big", 108 if H > 700 else 88, W - 130, 2, 56); cap = k.cap("big", z); g += "".join(k.text(q, 62, y + cap + e * z * 1.06, z, k.ink, "big") for e, q in enumerate(ls)); y += cap + (len(ls) - 1) * z * 1.06 + 52
    else: g += k.rect(62, y, 640, 58, min(18, R), k.bar) + k.rect(62, y + 80, 420, 58, min(18, R), k.bar); y += 186
    g += k.rect(62, y, 690, 22, k.r(22), k.well) + k.rect(62, y + 42, 560, 22, k.r(22), k.well); y += 112; z = k.size(but, "sans", 54, 480, 42); bw, bh = k.wide(but, "sans", z) + 150, 124; bx, by = 62 + bw / 2, y + bh / 2; b, lb, ok, rp, rc = (k.id() for _ in range(5)); br = k.r(bh, .8) if k.L["rx"] < 30 else bh / 2; on = k.on(k.fill)
    k.defs.append(f'<clipPath id="{rc}">{k.rect(-bw / 2, -bh / 2, bw, bh, br, "#000")}</clipPath>'); k.ft("#" + b, "scale:1,svgOrigin:'0 0'", "scale:1.05", t - .3, .2, "power2.out"); k.ft("#" + b, "scale:1.05", "scale:.92", t - .05, .08, "power2.in", True); k.ft("#" + b, "scale:.92", "scale:1", t + .05, .4, "back.out(3)", True); k.ft("#" + rp, "scale:0,opacity:.5,svgOrigin:'0 0'", "scale:1,opacity:0", t, .55, "power2.out"); k.ft("#" + lb, "y:0", f"y:{-bh}", t + .22, .3, "expo.inOut"); k.ft("#" + ok, f"y:{bh}", "y:0", t + .22, .3, "expo.inOut")
    g += f'<g transform="translate({bx:.0f} {by:.0f})"><g id="{b}">{k.card(-bw / 2, -bh / 2, bw, bh, br, f"url(#{k.u}g)")}<g clip-path="url(#{rc})"><circle id="{rp}" cx="10" cy="6" r="{bw:.0f}" fill="{on}"/><g id="{lb}">{k.text(but, -26, 0, z, on, anchor="middle", mid=True)}<path d="M{bw / 2 - 68:.0f} -15L{bw / 2 - 53:.0f} 0L{bw / 2 - 68:.0f} 15" fill="none" stroke="{on}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g><g id="{ok}">{k.tick(0, 0, 58, on, t + .36, "check", 6)}</g></g></g></g>'; y += bh + 76
    for q in range(3): w = (W - 124 - 48) / 3; x = 62 + q * (w + 24); g += k.rect(x, y, w, 420, min(28, R), k.well) + k.icon(("star", "heart", "play")[q], x + 62, y + 66, 50, mix(k.ink, k.face, .5), 4) + k.rect(x + 34, y + 124, w * .6, 20, k.r(20), k.bar) + k.rect(x + 34, y + 160, w * .4, 20, k.r(20), k.bar)
    s = k.id(); k.ft("#" + s, "y:330", "y:0", k.a + .1, max(.4, min(.75, t - .3 - k.a)), "power3.out"); ld = k.id(); k.ft("#" + ld, "scaleX:0,transformOrigin:'0% 50%'", "scaleX:1", t + .08, max(.3, min(.7, k.t1 - t - .1)), "power2.inOut")
    head = "".join(f'<circle cx="{58 + q * 38}" cy="{bar / 2}" r="12" fill="{(k.fill, mix(k.face, k.ink, .3), mix(k.face, k.ink, .2))[q]}"/>' for q in range(3)) + k.rect(186, 20, W - 240, bar - 40, k.r(64), k.well) + k.icon("lock", 226, bar / 2, 30, k.sub, 4.4) + (k.text(url, 260, bar / 2, k.size(url, "sans", 42, W - 340), k.sub, mid=True) if url else k.rect(262, bar / 2 - 9, 300, 18, k.r(18), k.bar)); k.cue(t, "click"); k.cue(k.a + .15, "slide"); k.cue(t + .4, "pop", "", "-2dB")
    return k.done(W, H, k.come(k.card(0, 0, W, H, R) + head + f'<rect y="{bar - 3}" width="{W}" height="3" fill="{k.hair}"/><g clip-path="url(#{c})"><g id="{s}">{g}</g></g><rect id="{ld}" y="{bar - 6}" width="{W}" height="8" fill="{k.hot}"/>', W, H) + k.cursor([(W - 70, H - 30, k.a + .3), (bx + min(bw * .3, 130), by + 28, t - .14), (bx + min(bw * .28, 120) + 60, by + 90, t + .75)], t))
def pricecard(k):
    W = 920; u = k.s.get("unit") or ""; old, new = say(k.s["old"], u), say(k.s["price"], u); title = k.s.get("title"); feats = [q.get("text") for q in rows(k.s)][:3] if k.tall > 760 else []; cut = k.land(lambda w: False, .5, .9); cut = k.t0 + clamp(k.len * .32, .45, .8); w_ = lambda v: k.wide(v, "big", 1); size = min(330, 780 / w_(new)); cap = k.cap("big", size); oz = min(150, 560 / w_(old)); ocap = k.cap("big", oz); y = 54; out = ""
    if title: z = k.size(title, "sans", 58, W - 330, 44); out += k.text(title, 64, y + 46, z, k.ink); y += 112
    else: y += 14
    oy = y + ocap; ny = oy + 70 + cap; H = ny + 70 + (len(feats) * 84 + 34 if feats else 0); o = k.id(); ow = w_(old) * oz; zoom = min(1.7, 780 / ow); mid = (ny - (oy - ocap)) / 2 + (cap * 0)
    k.ft("#" + o, f"scale:{zoom:.3f},y:{(ny - oy) * .55:.0f},svgOrigin:'0 0'", "scale:1,y:0", cut + .22, .46); od = k.id(); k.ft("#" + od, "opacity:1", "opacity:.62", cut + .22, .2, "none"); st = k.drawn(f"M-14 {-ocap * .36:.0f}L{ow + 14:.0f} {-ocap * .64:.0f}", k.hot if k.hot != k.ink else k.ink, 15, cut, .2, "power3.inOut"); out += f'<g transform="translate(64 {oy:.0f})"><g id="{o}"><g id="{od}">{k.text(old, 0, 0, oz, k.ink, "big")}</g>{st}</g></g>'
    t = cut + .26; dur = min(.95, k.t1 - .3 - t); g, w = k.roll(new, 64, ny, size, k.ink, t, dur, unit=k.hot, anchor="start"); out += g; end = t + dur; pc = round((1 - num(k.s["price"])[0] / num(k.s["old"])[0]) * 100); lab = f"-{pc}%"
    if pc:   # plain arithmetic from the two prices, nothing more
        bz = 66; bw = k.wide(lab, "big", bz) + 64; bh = 108; f = k.id(); out += f'<g transform="translate({W - 62 - bw / 2:.0f} {(62 + bh / 2):.0f})"><g id="{f}">{k.card(-bw / 2, -bh / 2, bw, bh, k.r(bh), f"url(#{k.u}g)")}{k.text(lab, 0, 0, bz, k.on(k.fill), "big", "middle", True)}</g></g>'; k.ft("#" + f, "scale:0,rotation:-40,svgOrigin:'0 0'", "scale:1,rotation:6", end - .25, .45, "back.out(2)"); k.cue(end - .18, "pop")
    if feats:
        out += k.drawn(f"M64 {ny + 60:.0f}H{W - 64}", k.hair, 3, k.a + .2, .5)
        for e, q in enumerate(feats): yy = ny + 122 + e * 84; tt = min(end + e * .1, k.t1 - .3); out += k.come(k.text(q, 134, yy, k.size(q, "sans", 48, W - 200), k.ink, mid=True), W, H, k.a + .12 + e * .05, "x:70") + k.tick(88, yy, 40, k.hot, tt, "check", 6)
    k.cue(cut + .06, "slide"); k.cue(end, "hit"); return k.done(W, H, k.come(k.card(0, 0, W, H) + out, W, H))
def profile(k):
    it = rows(k.s)[:3]; name, sub = k.s["name"], k.s.get("text"); b0, b1 = k.s.get("button") or ("Follow", "Following"); t = k.land(lambda w: w.get("big") or w["show"].lower().startswith("follow"), .85, .5); W = 920; side = k.tall < 700; bh = 120
    def ava(x, y, r):
        w = k.id(); k.ft("#" + w, "scale:1,opacity:0,svgOrigin:'0 0'", "scale:1,opacity:.8", t + .05, .01, "none"); k.ft("#" + w, "scale:1,opacity:.8", "scale:1.42,opacity:0", t + .06, .7, "power2.out", True); q = r + 20; sq = k.L["rx"] <= 12; d = f"M0 {-q}A{q} {q} 0 1 1 -0.1 {-q}" if not sq else f"M0 {-q}H{q}V{q}H{-q}V{-q}Z"
        a, _ = k.pop(0, 0, k.face_of(0, 0, r), k.a + .1, .46, "scale:.4,rotation:-30", "scale:1,rotation:0"); return f'<g transform="translate({x} {y})"><path id="{w}" d="{d}" fill="none" stroke="{k.hot}" stroke-width="8"/><path d="{d}" fill="none" stroke="{k.hair}" stroke-width="7"/>{k.drawn(d, k.hot, 9, t + .04, .5, "power3.inOut")}{a}</g>'
    def button(x, y, bw, z):
        f, a, b, sq, c = (k.id() for _ in range(5)); r = k.r(bh); k.defs.append(f'<clipPath id="{c}">{k.rect(-bw / 2, -bh / 2, bw, bh, r, "#000")}</clipPath>'); k.ft("#" + sq, "scale:1,svgOrigin:'0 0'", "scale:.93", t - .02, .07, "power2.in"); k.ft("#" + sq, "scale:.93", "scale:1", t + .05, .4, "back.out(3)", True); k.ft("#" + f, "scale:0,svgOrigin:'0 0'", "scale:1", t + .03, .4, "power3.out"); k.ft("#" + a, "y:0", f"y:{-bh}", t + .05, .32, "expo.out"); k.ft("#" + b, f"y:{bh}", "y:0", t + .05, .36, "expo.out"); on = k.on(k.fill)
        def lbl(txt, how, ic, col, last): x = -k.wide(txt, "sans", z) / 2 - 8; return (how(ic, x, 0, 40, col, last) if ic else how(x, 0, 40, col, last)) + k.text(txt, 26, 0, z, col, anchor="middle", mid=True)
        return f'<g transform="translate({x:.0f} {y:.0f})"><g id="{sq}">{k.card(-bw / 2, -bh / 2, bw, bh, r, k.ink)}<g clip-path="url(#{c})"><circle id="{f}" r="{bw * .75:.0f}" fill="{k.fill}"/><g id="{a}">{lbl(b0, k.icon, "plus", k.face, 6)}</g><g id="{b}">{lbl(b1, k.tick, "", on, t + .2)}</g></g></g></g>'
    k.cue(t, "click"); k.cue(t + .12, "pop"); k.cue(k.a + .2, "slide")
    if side:
        z = 50; bw = max(k.wide(b0, "sans", z), k.wide(b1, "sans", z)) + 130; H = 480 if k.tall > 440 else 440; out = k.card(0, 0, W, H) + ava(170, 158, 98); nz = k.size(name, "sans", 68, W - 350, 46); out += k.come(k.text(name, 312, 158 - (36 if sub else 0), nz, k.ink, mid=True) + (k.text(sub, 312, 200, k.size(sub, "sans", 44, W - 350), k.sub, mid=True) if sub else ""), W, H, k.a + .14, "x:90") + button(W / 2, H - 60 - bh / 2, W - 120, 54); return k.done(W, H, k.come(out, W, H) + k.tap(W / 2 + 150, H - 56 - bh / 2, t))
    w, x0 = 780, 70; y = 200; out = ava(W / 2, y, 126); y += 126 + 84; nz = k.size(name, "sans", 78, w - 100, 48); body = k.text(name, W / 2, y + 26, nz, k.ink, anchor="middle"); y += 62
    if sub: body += k.text(sub, W / 2, y + 34, k.size(sub, "sans", 48, w - 100), k.sub, anchor="middle"); y += 66
    out += k.come(body, W, y, k.a + .14, "y:80")
    if it:
        cw = (w - 80) / len(it); y += 30
        for e, q in enumerate(it): cx = x0 + 40 + cw * (e + .5); v = str(q["value"]); out += k.come(k.text(v, cx, y + 60, k.size(v, "big", 76, cw - 30, 44), k.ink, "big", "middle") + k.text(q["label"], cx, y + 118, k.size(q["label"], "sans", 42, cw - 20), k.sub, anchor="middle"), W, y, k.a + .2 + e * .06, "y:80") + (f'<path d="M{x0 + 40 + cw * e:.0f} {y + 14}V{y + 116}" stroke="{k.hair}" stroke-width="3"/>' if e else "")
        y += 140
    by = y + 40 + bh / 2; H = by + bh / 2 + 56; return k.done(W, H, k.come(k.card(x0, 0, w, H) + out + button(W / 2, by, w - 112, 56), W, H) + k.tap(W / 2 + 170, by + 8, t))
def versus(k):
    W = 920; it = rows(k.s); win = k.s["win"] - 1; u = k.s.get("unit") or ""; vals = [q.get("value") for q in it]; has = vals[0] is not None; pts = [[str(v) for v in (q.get("items") or [])[:3]] for q in it]; cw = 436; t = k.land(lambda w: w.get("big"), .9, .5); hit = k.a + .3; body = []; most = max((num(v)[0] for v in vals), default=0) if has else 0; ls = [[k.lines(v, "sans", 44, cw - 130, 2, 40) for v in p] for p in pts]; ph = max((sum(len(a) * z * 1.18 + 26 for a, z in l) for l in ls), default=0)
    H = clamp(k.tall - 60, 420, 700) if has else clamp(250 + ph, 340, k.tall - 60 if k.tall > 420 else 420); out = [None, None]
    for e, q in enumerate(it):
        w = e == win; ti = str(q.get("title") or q.get("text")); g, a, b = k.id(), k.id(), k.id(); z = k.size(ti, "sans", 64, cw - (175 if w else 90), 42)
        def side(ink, sub, line, ic):
            o = ""; ty = 96; yy = 96 + 86
            if has:
                bt, bb = 268, H - 48; full = bb - bt; hgt = max(12, full * num(vals[e])[0] / (most or 1)); v = say(vals[e], u); vz = min(116, (cw - 90) / k.wide(v, "big", 1)); o += k.text(v, 46, 96 + 70 + k.cap("big", vz) / 2 - 6, vz, ink, "big"); o += k.rect(46, bt, cw - 92, full, min(24, k.L["rx"] * .6), line) + f'<g transform="translate(0 {bb})"><g class="{g}h">{k.rect(46, -hgt, cw - 92, hgt, min(24, k.L["rx"] * .6), ic)}</g></g>'
            else:
                for l, lz in ls[e]: o += f'<circle cx="60" cy="{yy - lz * .33 + 22:.0f}" r="9" fill="{ic}"/>' + "".join(k.text(v, 88, yy + 22 + n * lz * 1.18, lz, sub) for n, v in enumerate(l)); yy += len(l) * lz * 1.18 + 26
                if not ls[e]: o += k.rect(46, 190, 250, 22, k.r(22), line) + k.rect(46, 232, 180, 22, k.r(22), line)
            return k.text(ti, 46, ty, z, ink) + o
        plain = side(k.ink, k.sub, k.well, mix(k.face, k.ink, .4)); on = k.on(k.fill); won = k.card(0, 0, cw, H, fill=f"url(#{k.u}g)") + side(on, on, mix(k.fill, on, .16), on) if w else ""
        if has: k.ft(f".{g}h", "scaleY:0,svgOrigin:'0 0'", "scaleY:1", hit + .02, max(.3, t - hit - .05), "power2.inOut")
        x = 0 if e == 0 else W - cw; sg = -1 if e == 0 else 1; k.ft("#" + g, f"x:{sg * 330},rotation:{sg * 14},svgOrigin:'{cw / 2} {H / 2:.0f}'", "x:0,rotation:0", k.a, hit - k.a, "power2.in"); k.ft("#" + g, "x:0,rotation:0", f"keyframes:{{x:[0,{sg * 26},0],rotation:[0,{sg * 1.6},0]}}", hit, .4, "power2.out", True)
        if w: k.ft("#" + b, "opacity:0", "opacity:1", t, .1, "none"); k.ft("#" + a, f"scale:1,y:0,svgOrigin:'{cw if e == 0 else 0} {H / 2:.0f}'", "scale:1.06,y:-14", t, .5, "back.out(2)")
        else: k.ft("#" + a, f"scale:1,y:0,rotation:0,opacity:1,svgOrigin:'{0 if e == 0 else cw} {H:.0f}'", f"scale:.88,y:22,rotation:{sg * 2.4},opacity:.62", t + .02, .5, "power3.out")
        out[e] = f'<g transform="translate({x} 40)"><g id="{g}"><g id="{a}">{k.card(0, 0, cw, H)}{plain}' + (f'<g id="{b}">{won}</g>' if w else "") + "</g></g></g>"
    r = 62; dsc = (f'<circle r="{r}" fill="{k.ink}" stroke="{k.gback}" stroke-width="10"/>' if k.L["rx"] > 12 else k.rect(-r, -r, 2 * r, 2 * r, k.L["rx"], k.ink, f' stroke="{k.gback}" stroke-width="10"')); cy = 40 + H - 6 if not has else 40 + 4; v0 = k.id(); vx = W / 2; bd, bid = k.pop(vx, 40 + (H * .5 if not has else (268 + H - 48) / 2), dsc + k.text("VS", 0, 0, 52, k.face, "sans", "middle", True), hit - .02, .4, "scale:0,rotation:-90", "scale:1,rotation:0"); k.ft("#" + bid, "scale:1", "scale:0", t - .06, .18, "power2.in", True); cx = W - 42 if win else 42; mk = k.pop(cx, 34, (f'<circle r="54" fill="{k.ink}" stroke="{k.gback}" stroke-width="9"/>' if k.L["rx"] > 12 else k.rect(-54, -54, 108, 108, k.L["rx"], k.ink, f' stroke="{k.gback}" stroke-width="9"')) + k.tick(0, 0, 56, k.face, t + .2, "check", 7), t + .1, .4)[0]
    k.cue(hit, "hit", "", "-3dB"); k.cue(t, "pop"); k.cue(k.a, "slide"); return k.done(W, H + 90, out[1 - win] + out[win] + bd + mk)
def keyframes(k):
    W = 920; it = [str(q.get("text") or q.get("title") or "") for q in rows(k.s)][:4]; n = len(it) or 4; view = k.tall > 700; vh = clamp(k.tall - 90 - n * 104 - 70, 300, 460) if view else 0; y0 = vh + 92; rh = 104; H = y0 + n * rh + 34; nx = 60 if not it else 74 + max(k.wide(q, "sans", 40) for q in it); x0, x1 = (nx + 20 if it else 132), W - 50; full = x1 - x0; at = k.t0 + .3; dur = max(.6, k.t1 - at + .25); out = k.card(0, 0, W, H); R = min(16, k.L["rx"] * .4); keys = (.12, .4, .68, .9); when = lambda q: at + dur * q
    out += "".join(f'<path d="M{x0 + full * q / 40:.1f} {y0 - 34}v{20 if q % 10 == 0 else 14 if q % 5 == 0 else 8}" stroke="{mix(k.face, k.ink, .4)}" stroke-width="3"/>' for q in range(41)) + (f'<path d="M0 {vh}H{W}" stroke="{k.hair}" stroke-width="3"/>' if view else "")
    cols = [k.fill, mix(k.face, k.ink, .3), mix(k.fill, k.face, .45), mix(k.face, k.ink, .2)]; cl = [((0, .52), (.55, 1)), ((.1, .74),), ((.22, .47), (.5, .93)), ((0, 1),)]; dia = lambda s, c: f'<path d="M0 {-s}L{s} 0L0 {s}L{-s} 0Z" fill="{c}"/>'
    for e in range(n):
        yy = y0 + rh * e; ch = 78; out += f'<path d="M{x0} {yy + rh - 8}H{x1}" stroke="{k.well}" stroke-width="3"/>' + (k.text(it[e], 50, yy + 46, 40, k.sub, mid=True) if it else k.icon(("star", "play", "chat", "bell")[e], 82, yy + 46, 44, mix(k.ink, k.face, .45), 4))
        for m, (a, b) in enumerate(cl[e]):
            col = cols[e]; on = k.on(col); x, w = x0 + full * a, full * (b - a) - 6; inner = k.rect(0, 0, w, ch, R, col)
            if e == n - 1 and n > 1: inner += '<path d="' + "".join(f"M{10 + q * 9} {ch / 2 - (h := 5 + 27 * abs(math.sin(q * .61) * math.sin(q * .17 + 1))):.1f}v{2 * h:.1f}" for q in range(int((w - 12) / 9))) + f'" stroke="{mix(col, k.ink, .55)}" stroke-width="4.5" stroke-linecap="round"/>'
            elif e != 0: inner += k.rect(20, ch / 2 - 7, min(w * .4, 120), 14, 7 if k.L["rx"] else 0, mix(col, on, .45))
            j = k.id(); k.ft("#" + j, f"x:{620 + 90 * e}", "x:0", k.a + .05 + e * .05 + m * .06, .5, "expo.out"); q = k.id(); k.defs.append(f'<clipPath id="{q}"><rect x="{x0 - 4}" y="{yy}" width="{full + 8:.0f}" height="{rh}"/></clipPath>'); out += f'<g clip-path="url(#{q})"><g transform="translate({x:.1f} {yy + 7})"><g id="{j}">{inner}</g></g></g>'
    ky = y0 + 7 + 39; line = "".join(f"{'L' if e else 'M'}{x0 + full * q:.0f} {ky}" for e, q in enumerate(keys)); on = k.on(k.fill); j = k.id(); out += f'<path id="{j}" d="{line}" stroke="{mix(k.fill, on, .5)}" stroke-width="4"/>'; k.ft("#" + j, "opacity:0", "opacity:1", k.a + .5, .15, "none")
    for q in keys:   # each key swells as the playhead crosses it
        j, r2 = k.id(), k.id(); x = x0 + full * q; k.ft("#" + j, "scale:1,svgOrigin:'0 0'", "keyframes:{scale:[1,1.75,1.15]}", when(q) - .02, .36, "power2.out"); k.ft("#" + r2, "scale:.6,opacity:0,svgOrigin:'0 0'", "scale:.6,opacity:1", when(q) - .01, .01, "none"); k.ft("#" + r2, "scale:.6,opacity:1", "scale:2.2,opacity:0", when(q), .4, "power2.out", True); k.cue(when(q), "click", "", "-2dB")
        out += f'<g transform="translate({x:.0f} {ky})"><g id="{r2}"><path d="M0 -26L26 0L0 26L-26 0Z" fill="none" stroke="{on}" stroke-width="5"/></g></g>' + k.pop(x, ky, f'<g id="{j}">{dia(17, on)}</g>', k.a + .3 + q * .2, .3)[0]
    if view:   # what the keys do: a shape travels its path above
        px = [150, 350, 570, 770]; py = [vh * .68, vh * .32, vh * .66, vh * .4]; rot = [0, 90, 200, 360]; sc = [.7, 1.15, .85, 1.3]; path, _ = smooth(list(zip(px, py))); s = k.id(); out += f'<path d="{path}" fill="none" stroke="{mix(k.face, k.ink, .4)}" stroke-width="4" stroke-dasharray="3 13" stroke-linecap="round"/>' + "".join(f'<g transform="translate({a} {b:.0f})">{dia(12, mix(k.face, k.ink, .5))}</g>' for a, b in zip(px, py)); z = 62
        for v in range(3): a, b = when(keys[v]), when(keys[v + 1]); k.ft("#" + s, f"x:{px[v]},rotation:{rot[v]},scale:{sc[v]}" + (",svgOrigin:'0 0'" if v == 0 else ""), f"x:{px[v + 1]},rotation:{rot[v + 1]},scale:{sc[v + 1]}", a, b - a, "power2.inOut", v > 0); k.ft(f"#{s}y", f"y:{py[v]:.0f}", f"y:{py[v + 1]:.0f}", a, b - a, "power2.inOut", v > 0)
        hd = "".join(f'<rect x="{a * (z + 16) - 9}" y="{b * (z + 16) - 9}" width="18" height="18" fill="{k.face}" stroke="{k.hot}" stroke-width="5"/>' for a in (-1, 1) for b in (-1, 1)); out += f'<g id="{s}y"><g id="{s}">{k.rect(-z, -z, 2 * z, 2 * z, min(30, k.L["rx"] * .6), f"url(#{k.u}g)")}<rect x="{-z - 16}" y="{-z - 16}" width="{2 * z + 32}" height="{2 * z + 32}" fill="none" stroke="{k.hot}" stroke-width="4"/>{hd}</g></g>'
    p = k.id(); k.ft("#" + p, "x:0", f"x:{full:.0f}", at, dur, "none"); out += f'<g id="{p}"><path d="M{x0} {y0 - 30}V{H - 30}" stroke="{k.L["dark"] if not k.dark else "#000"}" stroke-opacity=".25" stroke-width="13"/><path d="M{x0} {y0 - 30}V{H - 30}" stroke="{k.ink}" stroke-width="6"/><path d="M{x0 - 21} {y0 - 62}H{x0 + 21}V{y0 - 40}L{x0} {y0 - 18}L{x0 - 21} {y0 - 40}Z" fill="{k.ink}"/></g>'; k.cue(k.a + .15, "slide"); return k.done(W, H, k.come(out, W, H))
MAKE = dict(notifications=notifications, chat=chat, comments=comments, search=search, counter=counter, progress=progress, linechart=linechart, list=list_, toggle=toggle, slider=slider, timeline=timeline, map=map_, browser=browser, pricecard=pricecard, profile=profile, versus=versus, keyframes=keyframes)
def draw(P, s, i, box, look):
    """SVG of the panel for shot i, inside box = (x, y, width, height); its movement goes on P's timeline."""
    bad = validate(s)
    if bad: raise ValueError(bad)
    return MAKE[s["panel"]](Kit(P, s, box, look))
if __name__ == "__main__":
    for n, (what, needs, call) in PANELS.items(): print(f"{n:14} {what}\n{'':14} needs {needs}\n{'':14} said: {call}")
