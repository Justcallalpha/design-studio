"""The design book as pictures: whole designs taken from films people admired, drawn with the user's own words, to choose from BEFORE a film is built.

  python designs.py list [voice|words|product|shop|talk]             every design in one line
  python designs.py show sheet.jpg "small words|BIG|after" ... [--for voice] [--only rings,line,pages] [--pics a.jpg,b.jpg]
      One line for each design, in turn; three to six lines of the script are best. Without --only: every design for that job. Middle part: the ONE word that is the picture.
Then show the user the three to five that fit their subject (--only), with your pick. What makes each design, and what builds it: references/designs.md
Own designs of this user (updates never touch them): ~/.design-studio/designs.js, one line each:  DESIGNS.name = {for: "voice", say: "one line", draw: o => ...}"""
import plain
import html, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "Inter+Tight:ital,wght@0,300..900;1,300..900&family=Anton&family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Instrument+Serif:ital@0;1&family=Space+Mono:wght@400;700&family=Caprasimo&family=League+Gothic&family=Yellowtail&family=Archivo:ital,wdth,wght@0,62..125,900;1,62..125,900&family=Playfair+Display:ital,wght@0,400..900;1,400..900&family=Manrope:wght@300..800&family=Montserrat:wght@800"
SOFT = ["linear-gradient(160deg,#ffcf9a,#e2703a 55%,#5c1f2e)", "linear-gradient(180deg,#9fd3e8,#e9e2c2 52%,#5c7f3a 54%,#28451d)", "radial-gradient(circle at 60% 35%,#fff2c8 0 12%,#f4a63a 13% 40%,#7d2d12)", "linear-gradient(135deg,#d9e4ea,#7c97a8)", "radial-gradient(circle at 40% 60%,#f7c1d0 0 22%,#c2416b 24%,#4d1230)", "linear-gradient(200deg,#23324a,#5b7da0 60%,#d8c9a4)"]
OWN = os.path.expanduser("~/.design-studio/designs.js")
def code(): return open(os.path.join(HERE, "parts.js"), encoding="utf-8").read() + "\n" + open(os.path.join(HERE, "designs.js"), encoding="utf-8").read() + ("\n" + open(OWN, encoding="utf-8").read() if os.path.isfile(OWN) else "")
def book(): return re.findall(r'^(?:DESIGNS\.)?(\w+)(?: =|:) \{for: "([^"]*)", say: "((?:[^"\\]|\\.)*)"', code(), re.M)
def show(out, lines, names, pics):
    from proof import browser
    exe = browser() or sys.exit("No Chrome or Edge found: the sheet needs one.")
    said = []
    for l in lines:
        p = ([q.strip() for q in l.split("|")] + ["", ""])[:3]
        if not p[1]: sys.exit(f'"{l}": write it as "small words|BIG|after"; the middle part must not be empty.')
        said.append(p)
    pic = [f"url('file:///{os.path.abspath(p).replace(chr(92), '/').replace(' ', '%20').replace(chr(39), '%27')}') center/cover" for p in pics] or SOFT
    cols = min(6, len(names) if len(names) < 6 else 6); rows = -(-len(names) // cols)
    page = f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={FONTS}&display=block">
<style>body{{margin:0;background:#8b8b8b;width:{cols * 372 + 12}px;display:flex;flex-wrap:wrap;gap:12px;padding:12px;box-sizing:border-box}}.t{{position:relative;width:360px}}.f{{position:relative;width:360px;height:640px;overflow:hidden}}.n{{font:600 17px 'Inter Tight',sans-serif;color:#fff;padding:7px 2px 3px}}</style><body><script>{code()}</script><script>
const N={json.dumps(names)},L={json.dumps(said, ensure_ascii=False).replace("<", chr(92) + "u003c")},P={json.dumps(pic)},esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;");
(async()=>{{const need=["500 20px 'Bricolage Grotesque'","600 20px 'Bricolage Grotesque'","700 20px 'Bricolage Grotesque'","600 20px 'Inter Tight'","700 20px 'Inter Tight'","800 20px 'Inter Tight'","500 20px 'Inter Tight'","900 20px 'Inter Tight'","italic 400 20px 'Inter Tight'","20px Anton","italic 20px 'Instrument Serif'","20px 'Instrument Serif'","700 20px 'Space Mono'","20px 'Space Mono'","20px Caprasimo","20px 'League Gothic'","20px Yellowtail","900 20px Archivo","italic 900 20px Archivo","italic 700 20px 'Playfair Display'","900 20px 'Playfair Display'","400 20px Manrope","600 20px Manrope","800 20px Montserrat"];
const got=await Promise.all(need.map(f=>document.fonts.load(f).then(r=>r.length,()=>0)));if(got.includes(0))document.title="fonts";
N.forEach((n,i)=>{{const[S,B,T]=L[i%L.length].map(esc),job=[],o={{S,B,T,W:[S,B,T].join(" ").split(/\\s+/).filter(Boolean),pic:k=>P[((k%P.length)+P.length)%P.length],cv:f=>{{job.push(f);return'<canvas width="1080" height="1920" style="position:absolute;inset:0;width:360px;height:640px"></canvas>'}}}};
const t=document.createElement("div");t.className="t";t.innerHTML='<div class="f">'+DESIGNS[n].draw(o)+'</div><div class="n">'+(i+1)+"  "+n+"</div>";document.body.appendChild(t);
t.querySelectorAll("canvas").forEach((c,k)=>{{const x=c.getContext("2d");x.scale(3,3);job[k](x,360,640)}});
t.querySelectorAll("[data-fit]").forEach(e=>{{e.style.fontSize="100px";const w=e.scrollWidth||e.offsetWidth;e.style.fontSize=Math.min(+e.dataset.max,100*e.dataset.fit/w)+"px";if(e.dataset.c)e.style.left=parseFloat(e.style.left)+(e.dataset.fit-e.offsetWidth)/2+"px"}})}});document.body.insertAdjacentHTML("beforeend",'<i id="ok"></i>')}})()</script>"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        p = os.path.join(d, "book.html"); png = os.path.join(d, "s.png"); open(p, "w", encoding="utf-8").write(page)
        args = [exe, "--headless=new", "--no-first-run", "--mute-audio", "--hide-scrollbars", "--allow-file-access-from-files", "--user-data-dir=" + os.path.join(d, "u"), f"--window-size={cols * 372 + 12},{rows * 688 + 12}", "--virtual-time-budget=15000"]
        subprocess.run([*args, "--screenshot=" + png, "file:///" + p.replace("\\", "/").replace(" ", "%20")], capture_output=True, timeout=120)
        if not os.path.isfile(png): sys.exit("The browser made no picture.")
        from PIL import Image
        Image.open(png).convert("RGB").save(out, quality=90)
    print(f"{out}: {', '.join(names)}. Look at it before you send it: every word readable, nothing cut off that should not be. Letters look like Times or Arial: the fonts did not load (no internet).")
    print("Tell them: these are ideas. Colour, font and pictures become theirs; the one they choose is shown again in their colours.")
if __name__ == "__main__":
    a = sys.argv[1:]; B = book(); opt = lambda k: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else ""
    if len(a) > 0 and a[0] == "list":
        for n, f, s in B:
            if len(a) < 2 or a[1] in f.split(): print(f"{n:11} {s.replace(chr(92), '')}   [{f}]")
    elif len(a) > 2 and a[0] == "show":
        only, job, pics = opt("--only"), opt("--for"), opt("--pics"); all_ = [n for n, f, s in B if not job or job in f.split()]; names = [n.strip() for n in only.split(",")] if only else all_
        bad = [n for n in names if n not in [b[0] for b in B]]
        if bad or not names: sys.exit(f"Not in the book: {', '.join(bad) or job}. python designs.py list")
        __import__("brief").gate(os.path.dirname(os.path.abspath(a[1])), "."); show(a[1], a[2:], names, [p for p in pics.split(",") if p])
    else: print(__doc__)
