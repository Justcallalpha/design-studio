"""Ready canvas parts for films and pictures drawn by code (parts.js): standing 3D words, a leading point, pale living grounds, one thing becoming the next, wall letters, short joins.

  python parts.py list                                 every example in one line
  python parts.py show sheet.jpg [--only leader,wall]  pictures of them, to choose from
  python parts.py code leader                          the working code of one: copy it, then your own words, colours and times
  python parts.py page out.html leader                 a page with that one, ready to change; ?t=1.2 draws another second"""
import plain
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(os.path.join(HERE, n), encoding="utf-8").read()
FONTS = "https://fonts.googleapis.com/css2?family=Inter+Tight:ital,wght@0,300..900;1,300..900&family=Anton&family=Yellowtail&family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Instrument+Serif:ital@0;1&display=block"
NEED = ["700 20px 'Inter Tight'", "900 20px 'Inter Tight'", "20px Anton", "20px Yellowtail", "700 20px 'Bricolage Grotesque'", "italic 20px 'Instrument Serif'"]
def book(): return re.findall(r'^(\w+): \{say: "([^"]*)"', rd("parts_examples.js"), re.M)
def code(n):
    t = rd("parts_examples.js"); i = t.index(f"\n{n}: {{") + 1; j = re.compile(r"\n(?=\w+: \{say|\};)").search(t, i).start(); return t[i:j].rstrip(",")
def page(body): return f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}"><style>body{{margin:0;background:#777}}canvas{{display:block}}</style><body><script src="file:///{HERE.replace(chr(92), "/").replace(" ", "%20")}/parts.js"></script><script src="file:///{HERE.replace(chr(92), "/").replace(" ", "%20")}/glass.js"></script><script>{body}</script>'
START = f"Promise.all({json.dumps(NEED)}.map(f=>document.fonts.load(f))).then(()=>"
def helpers(): t = rd("parts_examples.js"); return t[t.index("\nfunction bg"):]
def show(out, names):
    from proof import browser
    from PIL import Image
    exe = browser() or sys.exit("No Chrome or Edge found: the sheet needs one."); cols = min(4, len(names)); rows = -(-len(names) // cols); w, h = cols * 492 + 12, rows * 312 + 12
    body = rd("parts_examples.js") + f"""
const bad=[];{START}{{{json.dumps(names)}.forEach((n,i)=>{{const c=document.createElement("canvas");c.width=1280;c.height=720;c.style.cssText=`position:absolute;left:${{12+i%{cols}*492}}px;top:${{12+Math.floor(i/{cols})*312}}px;width:480px;height:270px`;document.body.appendChild(c);
const x=c.getContext("2d");try{{x.save();EX[n].draw(x);x.restore()}}catch(e){{bad.push(n+": "+e.message)}}const d=document.createElement("div");d.textContent=n;d.style.cssText=`position:absolute;left:${{14+i%{cols}*492}}px;top:${{286+Math.floor(i/{cols})*312}}px;color:#fff;font:600 16px 'Inter Tight'`;document.body.appendChild(d)}});document.body.dataset.bad=bad.join(" | ")||"none"}});"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        p = os.path.join(d, "p.html"); png = os.path.join(d, "s.png"); open(p, "w", encoding="utf-8").write(page(body))
        args = [exe, "--headless=new", "--no-first-run", "--hide-scrollbars", "--allow-file-access-from-files", "--user-data-dir=" + os.path.join(d, "u"), f"--window-size={w},{h}", "--virtual-time-budget=20000"]; url = "file:///" + p.replace("\\", "/").replace(" ", "%20")
        subprocess.run([*args, "--screenshot=" + png, url], capture_output=True, timeout=170)
        if not os.path.isfile(png): sys.exit("The browser made no picture.")
        Image.open(png).convert("RGB").save(out, quality=88)
        m = re.search(r'data-bad="([^"]*)"', subprocess.run([*args, "--dump-dom", url], capture_output=True, timeout=170).stdout.decode("utf-8", "replace")); bad = m.group(1) if m else "the page did not finish"
    if bad != "none": sys.exit(f"Not drawn: {bad}")
    print(f"{out}: {', '.join(names)}. Look at it. Letters like Times or Arial: the fonts did not load (no internet).")
if __name__ == "__main__":
    a = sys.argv[1:]; B = [n for n, _ in book()]; only = (a.pop(a.index("--only") + 1), a.remove("--only"))[0].split(",") if "--only" in a else B
    want = only if a[:1] == ["show"] else a[-1:] if a[:1] in (["code"], ["page"]) else []
    if [n for n in want if n not in B]: sys.exit(f"No example called {', '.join(n for n in want if n not in B)}. python parts.py list")
    if a[:1] == ["list"]: print("\n".join(f"{n:10} {s}" for n, s in book()))
    elif a[:1] == ["show"] and len(a) == 2: show(a[1], only)
    elif a[:1] == ["code"] and len(a) == 2: print(code(a[1]) + "\n" + helpers().strip())
    elif a[:1] == ["page"] and len(a) == 3:
        open(a[1], "w", encoding="utf-8").write(page("const EX={\n" + code(a[2]) + "\n};" + helpers() + f"\n{START}{{const c=document.createElement('canvas');c.width=1280;c.height=720;document.body.appendChild(c);const t=new URLSearchParams(location.search).get('t');EX.{a[2]}.draw(c.getContext('2d'),t===null?undefined:+t)}});")); print(f"{a[1]}: copy parts.js beside it before you give it away.")
    else: print(__doc__)
