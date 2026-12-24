"""Draws a floor plan from numbers: a DXF for AutoCAD, one in metres for Blender, a picture, and a check of the sums. Needs no AutoCAD.

  python plan.py plan.json OUT        writes OUT.dxf, OUT_metres.dxf, OUT.png

{"units": "ft", "outer": 0.75, "outside": [30, 24], "north": 90,
 "rooms":   [{"name": "Lounge", "x": 0, "y": 0, "w": 14, "d": 12}, ...],
 "doors":   [{"room": "Lounge", "side": "south", "at": 2, "w": 3, "hinge": "left", "swing": "in"}],
 "windows": [{"room": "Lounge", "side": "west", "at": 3, "w": 5}],
 "stairs":  [{"x": 14.4, "y": 0, "w": 3.5, "d": 10, "steps": 10, "up": "north"}]}

units ft or m, decimals (9 inches = 0.75). x, y = inner lower left corner of the room, w to the right, d upward: clear sizes inside the walls.
The wall between two rooms is the space left between them; "outer" is the thickness of outside walls. "at" is measured from the left or lower corner of that side.
"outside" (optional) is the total size it must come to. Needed: name, x, y, w, d for rooms; room, side, at, w for doors and windows. "north" is the direction of north in degrees, 90 = up. One floor in each file.
Seen from inside, hinge is left or right; swing in or out; "open": true leaves a gap without a door.
"""
import sys; sys.dont_write_bytecode = True
import plain
import argparse, json, math, sys
import numpy as np
try: import ezdxf, cv2
except ImportError: sys.exit("Run this once first:  python -m pip install ezdxf opencv-python")
EPS = 1e-6; LAYERS = dict(WALL_OUTER=7, WALL_INNER=8, DOORS=30, WINDOWS=4, STAIRS=6, TEXT=2, DIM=3)
def build(p):
    R = p["rooms"]; T = p.get("outer", .75 if p.get("units", "ft") == "ft" else .23); bad, note = [], []; by = {r["name"]: r for r in R}
    if len(by) < len(R): bad.append("two rooms have the same name")
    for i, a in enumerate(R):
        for b in R[i + 1:]:
            w, d = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]), min(a["y"] + a["d"], b["y"] + b["d"]) - max(a["y"], b["y"])
            if w > EPS and d > EPS: bad.append(f"{a['name']} and {b['name']} overlap by {w:.2f} x {d:.2f}")
            elif (abs(w) < EPS and d > EPS) or (abs(d) < EPS and w > EPS): bad.append(f"there is no wall between {a['name']} and {b['name']}: leave a space for it")
            elif w > EPS and T * 1.5 < -d < T * 4 or d > EPS and T * 1.5 < -w < T * 4: note.append(f"{max(-w if d > EPS else 0, -d if w > EPS else 0):.2f} lies empty between {a['name']} and {b['name']}: a very thick wall, or a wrong number?")
    inside = lambda x, y: next((r for r in R if r["x"] < x < r["x"] + r["w"] and r["y"] < y < r["y"] + r["d"]), None); wallish = lambda x, y: not inside(x, y) and any(r["x"] - T < x < r["x"] + r["w"] + T and r["y"] - T < y < r["y"] + r["d"] + T for r in R); O = []
    for kind in ("doors", "windows"):
        for q in p.get(kind, []):
            r = by.get(q["room"]); what = f"the {kind[:-1]} on the {q.get('side')} of {q['room']}"
            if not r or q.get("side") not in ("north", "south", "east", "west"): bad.append(f"{what}: unknown room or side"); continue
            flat = q["side"] in ("north", "south"); run = r["w"] if flat else r["d"]
            if q["at"] < -EPS or q["at"] + q["w"] > run + EPS: bad.append(f"{what} runs past the wall ({q['at']} + {q['w']} on {run})")
            sg = 1 if q["side"] in ("north", "east") else -1; edge = (r["y"] + (r["d"] if sg > 0 else 0)) if flat else (r["x"] + (r["w"] if sg > 0 else 0)); m = (r["x"] if flat else r["y"]) + q["at"] + q["w"] / 2; step = T / 60; deep = step
            while wallish(*((m, edge + sg * deep) if flat else (edge + sg * deep, m))) and deep < T * 4: deep += step
            deep = round(deep / step) * step - step / 2; beyond = inside(*((m, edge + sg * (deep + step * 2)) if flat else (edge + sg * (deep + step * 2), m)))
            deep = abs((beyond["y"] + (0 if sg > 0 else beyond["d"]) if flat else beyond["x"] + (0 if sg > 0 else beyond["w"])) - edge) if beyond else T
            if kind == "windows" and beyond: note.append(f"{what} looks into {beyond['name']}, not outside")
            a = (r["x"] if flat else r["y"]) + q["at"]; box = (a, min(edge, edge + sg * deep), a + q["w"], max(edge, edge + sg * deep)) if flat else (min(edge, edge + sg * deep), a, max(edge, edge + sg * deep), a + q["w"]); O.append(dict(q, kind=kind, box=box, flat=flat, sg=sg, edge=edge, a=a, deep=deep, into=beyond["name"] if beyond else None))
            if kind == "doors" and not q.get("open") and q.get("swing", "in") == "in" and q["w"] > (r["d"] if flat else r["w"]): bad.append(f"{what} cannot open: the room is too shallow")
    for i, a in enumerate(O):
        for b in O[i + 1:]:
            if min(a["box"][2], b["box"][2]) - max(a["box"][0], b["box"][0]) > EPS and min(a["box"][3], b["box"][3]) - max(a["box"][1], b["box"][1]) > EPS: bad.append(f"two openings lie on each other: {a['room']} {a['side']} and {b['room']} {b['side']}" + (" (the same door is written for both rooms: keep one)" if a["into"] == b["room"] else ""))
    way = {r["name"]: set() for r in R}; out = {o["room"] for o in O if o["kind"] == "doors" and not o["into"]}
    for o in O:
        if o["kind"] == "doors" and o["into"]: way[o["room"]].add(o["into"]); way[o["into"]].add(o["room"])
    seen, todo = set(out), list(out)
    while todo:
        for n in way[todo.pop()] - seen: seen.add(n); todo.append(n)
    if not out: bad.append("there is no door to the outside")
    else: bad += [f"nobody can get into {n}: no door leads there" for n in way if n not in seen]
    X = sorted({round(v, 6) for r in R for v in (r["x"] - T, r["x"], r["x"] + r["w"], r["x"] + r["w"] + T)} | {round(v, 6) for o in O for v in (o["box"][0], o["box"][2])}); Y = sorted({round(v, 6) for r in R for v in (r["y"] - T, r["y"], r["y"] + r["d"], r["y"] + r["d"] + T)} | {round(v, 6) for o in O for v in (o["box"][1], o["box"][3])})
    solid = np.zeros((len(X) - 1, len(Y) - 1), bool); edge_ = np.zeros_like(solid); empty = lambda x, y: not inside(x, y) and not wallish(x, y)
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            x, y = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2; w = wallish(x, y); edge_[i, j] = w and any(empty(x + u * T * 1.01, y + v * T * 1.01) for u in (-1, 0, 1) for v in (-1, 0, 1)); solid[i, j] = w and not any(o["box"][0] < x < o["box"][2] and o["box"][1] < y < o["box"][3] for o in O)
    W, groups = [], [(True, solid & edge_), (False, solid & ~edge_)]   # as few rectangles as possible: each is one wall you can select
    while groups:
        out_, left = groups[0]; best = None
        if not left.any(): groups.pop(0); continue
        for i, j in zip(*np.nonzero(left)):
            a = i; 
            while a < len(X) - 1 and left[a, j]: a += 1
            b = j
            while b < len(Y) - 1 and left[i:a, b].all(): b += 1
            c = j
            while c < len(Y) - 1 and left[i, c]: c += 1
            d = i
            while d < len(X) - 1 and left[d, j:c].all(): d += 1
            for q in ((i, a, j, b), (i, d, j, c)):
                L = max(X[q[1]] - X[q[0]], Y[q[3]] - Y[q[2]])
                if best is None or L > best[0] + EPS: best = (L, q)
        i0, i1, j0, j1 = best[1]; left[i0:i1, j0:j1] = False; W.append((X[i0], Y[j0], X[i1], Y[j1], out_))
    size = (X[-1] - X[0], Y[-1] - Y[0])
    if p.get("outside") and (abs(size[0] - p["outside"][0]) > .02 or abs(size[1] - p["outside"][1]) > .02): bad.append(f"rooms and walls come to {size[0]:.2f} x {size[1]:.2f}, but outside should be {p['outside'][0]} x {p['outside'][1]}")
    return W, O, (X[0], Y[0], X[-1], Y[-1]), bad, note
def say(v, units):
    if units != "ft": return f"{v:.2f} m"
    n = round(v * 12 * 2) / 2; f, i = int(n // 12), n % 12; return f"{f}'-{i:g}\""
def shapes(p, W, O, box):
    """Everything as simple drawing steps: (layer, kind, data)."""
    U = p.get("units", "ft"); k = 1 if U == "ft" else .3048; S = [("WALL_OUTER" if w[4] else "WALL_INNER", "box", w[:4]) for w in W]; at = lambda o, along, out: (o["a"] + along, o["edge"] + o["sg"] * out) if o["flat"] else (o["edge"] + o["sg"] * out, o["a"] + along)
    for o in O:
        if o["kind"] == "windows": S += [("WINDOWS", "line", (*at(o, 0, d), *at(o, o["w"], d))) for d in (0, o["deep"] / 2, o["deep"])]; continue
        if o.get("open"): continue
        near = (o.get("hinge", "left") == "left") == (o["side"] in ("north", "west")); h = 0 if near else o["w"]; face, d = (0, -1) if o.get("swing", "in") == "in" else (o["deep"], 1); c = at(o, h, face); tip = at(o, h, face + d * o["w"]); shut = at(o, o["w"] - h, face); a, b = (math.degrees(math.atan2(q[1] - c[1], q[0] - c[0])) % 360 for q in (tip, shut)); a, b = (a, b) if (b - a) % 360 < 180 else (b, a); S += [("DOORS", "line", (*c, *tip)), ("DOORS", "arc", (*c, o["w"], a, b))]
    for s in p.get("stairs", []):
        S.append(("STAIRS", "box", (s["x"], s["y"], s["x"] + s["w"], s["y"] + s["d"]))); up = s.get("up", "north"); tall = up in ("north", "south"); n = s["steps"]
        S += [("STAIRS", "line", (s["x"], s["y"] + s["d"] * q / n, s["x"] + s["w"], s["y"] + s["d"] * q / n) if tall else (s["x"] + s["w"] * q / n, s["y"], s["x"] + s["w"] * q / n, s["y"] + s["d"])) for q in range(1, n)]; S.append(("TEXT", "text", (s["x"] + s["w"] / 2, s["y"] + s["d"] / 2, min(.55 * k, s["w"] / 5), "UP " + dict(north="^", south="v", east=">", west="<")[up])))
    stop = [d for _, kind, d in S if kind == "box" and _ == "STAIRS"] + [(min(X_), min(Y_), max(X_), max(Y_)) for _, kind, d in S if kind == "arc" for X_, Y_ in [([d[0]] + [d[0] + d[2] * math.cos(math.radians(q)) for q in d[3:5]], [d[1]] + [d[1] + d[2] * math.sin(math.radians(q)) for q in d[3:5]])]]
    for r in p["rooms"]:   # the name goes to the free place nearest the middle: not on stairs, not where a door swings
        name, size = r["name"].upper(), f"{say(r['w'], U)} x {say(r['d'], U)}"; h = min(.75 * k, r["w"] / max(4, len(name)) / .95, r["d"] / 5, r["w"] / len(size) / .68); mx, my = r["x"] + r["w"] / 2, r["y"] + r["d"] / 2; spot = None
        while not spot and h > .2 * k:
            bw, bh = max(len(name) * .8, len(size) * .56) * h / 2 + .15 * k, h * 1.6; G = [(x, y) for x in np.linspace(r["x"] + bw, r["x"] + r["w"] - bw, 25) for y in np.linspace(r["y"] + bh, r["y"] + r["d"] - bh, 25)] if 2 * bw <= r["w"] and 2 * bh <= r["d"] else []
            G = [g for g in [(mx, my)] * bool(G) + G if not any(g[0] - bw < s[2] and g[0] + bw > s[0] and g[1] - bh < s[3] and g[1] + bh > s[1] for s in stop)]; spot = min(G, key=lambda g: math.hypot(g[0] - mx, g[1] - my), default=None); h *= 1 if spot else .9
        x, y = spot or (mx, my); S += [("TEXT", "text", (x, y + h * .7, h, name)), ("TEXT", "text", (x, y - h * .7, h * .72, size))]
    return S
def clear(S, box):
    """How far doors swing out below and to the left, so the size lines stay clear of them."""
    A = [d for _, kind, d in S if kind == "arc"]; return max([0] + [box[1] - d[1] + d[2] for d in A if d[1] <= box[1] + EPS]), max([0] + [box[0] - d[0] + d[2] for d in A if d[0] <= box[0] + EPS])
def dxf(p, S, box, path, scale, units):
    doc = ezdxf.new("R2013", setup=True); doc.header["$INSUNITS"] = units; doc.header["$LUNITS"] = 4 if units == 1 else 2; m = doc.modelspace(); z = lambda q: [v * scale for v in q]
    for n, c in LAYERS.items(): doc.layers.add(n, color=c)
    for lay, kind, d in S:
        a = {"layer": lay}
        if kind == "box": x0, y0, x1, y1 = z(d); m.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs=a)
        elif kind == "line": x0, y0, x1, y1 = z(d); m.add_line((x0, y0), (x1, y1), dxfattribs=a)
        elif kind == "arc": m.add_arc((d[0] * scale, d[1] * scale), d[2] * scale, d[3], d[4], dxfattribs=a)
        else: m.add_text(d[3], height=d[2] * scale, dxfattribs=a).set_placement((d[0] * scale, d[1] * scale), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    x0, y0, x1, y1 = z(box); low, left = clear(S, box); k = scale * (1 if p.get("units", "ft") == "ft" else .3048); o = {"dimtxt": .7 * k, "dimasz": .45 * k, "dimexe": .3 * k, "dimexo": .3 * k, "dimgap": .2 * k, "dimlunit": 4 if units == 1 else 2, "dimdec": 1 if units == 1 else 2, "dimscale": 1, "dimlfac": 1, "dimtad": 1}
    m.add_linear_dim(base=(x0, y0 - 3.2 * k - low * scale), p1=(x0, y0), p2=(x1, y0), override=o, dxfattribs={"layer": "DIM"}).render(); m.add_linear_dim(base=(x0 - 3.2 * k - left * scale, y0), p1=(x0, y0), p2=(x0, y1), angle=90, override=o, dxfattribs={"layer": "DIM"}).render()
    if doc.audit().has_errors: sys.exit("The drawing file came out damaged and was not saved.")
    doc.saveas(path)
def png(p, S, box, path):
    x0, y0, x1, y1 = box; M = max(x1 - x0, y1 - y0); s = 1500 / M; low, left = (int(q * s) for q in clear(S, box)); pad = 190 + max(low, left); W_, H_ = int((x1 - x0) * s) + 2 * pad, int((y1 - y0) * s) + 2 * pad; im = np.full((H_ * 2, W_ * 2, 3), 255, np.uint8); P = lambda x, y: (int((pad + (x - x0) * s) * 2), int((H_ - pad - (y - y0) * s) * 2)); U = p.get("units", "ft")
    def text(x, y, h, t, turn=False):
        f = cv2.FONT_HERSHEY_SIMPLEX; q = h / 22; (w, a), b = cv2.getTextSize(t, f, q, max(1, int(q * 2))); t_ = np.full((a + b + 8, w + 8, 3), 255, np.uint8); cv2.putText(t_, t, (4, a + 3), f, q, (40, 40, 40), max(1, int(q * 2)), cv2.LINE_AA); t_ = cv2.rotate(t_, cv2.ROTATE_90_COUNTERCLOCKWISE) if turn else t_; a, w = t_.shape[:2]; a0, w0 = max(0, y - a // 2), max(0, x - w // 2); c = im[a0:a0 + a, w0:w0 + w]; c[:] = np.minimum(c, t_[:c.shape[0], :c.shape[1]])
    for lay, kind, d in S:
        if kind == "box" and lay.startswith("WALL"): a, b = P(d[0], d[3]), P(d[2], d[1]); cv2.rectangle(im, a, b, (35, 35, 35) if lay == "WALL_OUTER" else (95, 95, 95), -1)
        elif kind == "box": cv2.rectangle(im, P(d[0], d[3]), P(d[2], d[1]), (120, 120, 120), 3)
        elif kind == "line": cv2.line(im, P(*d[:2]), P(*d[2:]), {"WINDOWS": (170, 110, 30), "DOORS": (40, 90, 190)}.get(lay, (150, 150, 150)), 6 if lay == "DOORS" else 4, cv2.LINE_AA)
        elif kind == "arc": cv2.ellipse(im, P(*d[:2]), (int(d[2] * s * 2),) * 2, 0, -d[3], -d[3] - (d[4] - d[3]) % 360, (40, 90, 190), 2, cv2.LINE_AA)
        else: text(*P(*d[:2]), d[2] * s * 2, d[3])
    a, b, c = P(x0, y0), P(x1, y0), P(x0, y1); o, o2 = 190 + low * 2, 190 + left * 2
    for u, v in (((a[0], a[1] + o), (b[0], b[1] + o)), ((a[0] - o2, a[1]), (c[0] - o2, c[1]))): cv2.arrowedLine(im, u, v, (60, 140, 60), 3, cv2.LINE_AA, 0, .012); cv2.arrowedLine(im, v, u, (60, 140, 60), 3, cv2.LINE_AA, 0, .012)
    text((a[0] + b[0]) // 2, a[1] + o + 55, 44, say(x1 - x0, U)); text(a[0] - o2 - 55, (a[1] + c[1]) // 2, 44, say(y1 - y0, U), True)
    n = math.radians(p.get("north", 90)); q = (W_ * 2 - 190, 190); cv2.arrowedLine(im, (int(q[0] - 70 * math.cos(n)), int(q[1] + 70 * math.sin(n))), (int(q[0] + 70 * math.cos(n)), int(q[1] - 70 * math.sin(n))), (35, 35, 35), 7, cv2.LINE_AA, 0, .3); text(int(q[0] + 110 * math.cos(n)), int(q[1] - 110 * math.sin(n)), 50, "N")
    cv2.imencode(".png", cv2.resize(im, (W_, H_), interpolation=cv2.INTER_AREA))[1].tofile(path)
if __name__ == "__main__":
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument("plan"); A.add_argument("out"); a = A.parse_args(); p = json.load(open(a.plan, encoding="utf-8-sig")); U = p.get("units", "ft"); U in ("ft", "m") or sys.exit("units is ft or m"); lack = [f"{k[:-1]} {i + 1} ({q.get('name') or q.get('room') or '?'}) has no {n}" for k, need in (("rooms", "name x y w d"), ("doors", "room side at w"), ("windows", "room side at w"), ("stairs", "x y w d steps")) for i, q in enumerate(p.get(k, [])) for n in need.split() if n not in q]
    if lack or not p.get("rooms"): sys.exit("The plan is not complete:\n- " + "\n- ".join(lack or ["there are no rooms"]))
    W, O, box, bad, note = build(p); S = shapes(p, W, O, box); png(p, S, box, a.out + ".png")
    for n in note: print("LOOK: " + n)
    if bad: print("NOT RIGHT YET:\n- " + "\n- ".join(dict.fromkeys(bad)) + f"\nPicture so far: {a.out}.png (no DXF was written)"); sys.exit(1)
    dxf(p, S, box, a.out + ".dxf", 12 if U == "ft" else 1, 1 if U == "ft" else 6); dxf(p, S, box, a.out + "_metres.dxf", .3048 if U == "ft" else 1, 6)
    area = sum(r["w"] * r["d"] for r in p["rooms"]); print(f"The numbers add up: {say(box[2] - box[0], U)} x {say(box[3] - box[1], U)} outside, {len(p['rooms'])} rooms, {area:.0f} sq {U} inside, {len(W)} walls, {len(O)} openings.\nWritten: {a.out}.dxf  {a.out}_metres.dxf  {a.out}.png")
