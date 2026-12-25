"""Plays a built film inside the browser without rendering it, and finds what would look wrong. A few seconds for a whole film.
edit.py does this by itself before every render. After changing any script of this skill:  python proof.py clip.mp4   (every kind of scene into every other, all ways in, several looks)"""
import plain
import itertools, json, os, re, shutil, subprocess, sys, tempfile
JS = """<script>(()=>{const S=%s,T=%s,out=[],W=document.getElementById('stage').getBoundingClientRect(),tl=window.__timelines.main,seen=new Set();
const say=(t,k,n)=>{const q=k+n;if(!seen.has(q)){seen.add(q);out.push([+t.toFixed(2),k,n])}};
const vis=e=>{let o=1;for(let q=e;q&&q.nodeType===1;q=q.parentElement){const c=getComputedStyle(q);if(c.visibility==='hidden'&&q===e||c.display==='none')return 0;o*=+c.opacity}return o};
const part=r=>Math.max(0,Math.min(r.right,W.right)-Math.max(r.left,W.left))*Math.max(0,Math.min(r.bottom,W.bottom)-Math.max(r.top,W.top))/(W.width*W.height);
const cover=i=>{let m=0;for(const e of document.querySelectorAll('.s'+i)){const v=vis(e);if(v>.02)m=Math.max(m,v*Math.min(1,part(e.getBoundingClientRect())))}return m};
const box=e=>{const l=[...e.querySelectorAll('rect,path,circle,ellipse,text,image')].filter(q=>!q.closest('defs,clipPath,mask,[clip-path],[mask],[style*="mask"]')).map(q=>[q,q.getBoundingClientRect()]).filter(([q,r])=>r.width>3&&r.bottom>W.top&&r.top<W.bottom&&vis(q)>.4).map(q=>q[1]),f=(k,g)=>g(...l.map(r=>r[k]));
 return l.length?{left:f('left',Math.min),right:f('right',Math.max),top:f('top',Math.min),bottom:f('bottom',Math.max),width:f('right',Math.max)-f('left',Math.min)}:{width:0}};
const look=(s,i)=>{tl.time(s.still);const b=[...document.querySelectorAll('.s'+i+' [data-w]')].map(e=>[e.dataset.w,box(e)]).filter(q=>q[1].width>4);
 b.forEach(([k,r],a)=>{if(k!=='panel'&&(r.left<W.left-4||r.right>W.right+4||r.top<W.top-4||r.bottom>W.bottom+4))say(s.still,'outside',i);
  for(const [k2,q] of b.slice(a+1)){const x=Math.min(r.right,q.right)-Math.max(r.left,q.left),y=Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top);if(x>8&&y>10)say(s.still,'cross',i)}})};
let k=0;   /* forwards only, as the render does: jumping back shows places that never exist */
for(let i=1;i<S.length;i++){const t0=S[i].t0;let top=0,low=9;for(let t=Math.max(0,t0-.6);t<Math.min(T,t0+.7);t+=1/60){while(k<S.length&&S[k].still<=t){look(S[k],k);k++}tl.time(t);const n=cover(i),o=cover(i-1);
 if(top-n>.2)say(t,'flash',i);top=Math.max(top,n);if(t>t0-.4&&o-low>.2)say(t,'back',i);if(t>t0-.4)low=Math.min(low,o);
 if(t>t0+.62&&S[i].full&&n<.9)say(t,'open',i);if(t>t0+.62&&t<S[i].t1-.4&&o>.05)say(t,'stays',i)}}
while(k<S.length){look(S[k],k);k++}
const p=document.createElement('pre');p.id='proof';p.textContent=JSON.stringify(out);document.body.appendChild(p)})()</script>"""
SAID = dict(flash="the new scene shows for a moment before its transition", back="the old scene comes back during the transition", open="the full-screen scene does not fill the picture after its transition", stays="the old scene is still there after the transition", outside="words stand outside the picture", cross="words lie over each other or over the panel: use fewer words in this shot, or \"words_on\": false")
def browser():
    pf = [os.environ.get(k, "") for k in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData")]; more = [os.path.join(p, q) for q in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe") for p in pf if p]
    return next((p for p in [os.environ.get("HYPERFRAMES_BROWSER_PATH") or "", *more, *(shutil.which(n) or "" for n in ("google-chrome", "chromium", "chrome")), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"] if p and os.path.isfile(p)), None)
def proof(proj, shots, total, still, full):
    """List of (second, kind, shot number from 0, sentence). None when no browser could be started: then nothing was tested."""
    exe = browser()
    if not exe: return None
    page = os.path.join(os.path.abspath(proj), ".proof.html"); S = [dict(t0=s["t0"], t1=s["t1"], still=still(s), full=s["shot"] in full) for s in shots]
    s = open(os.path.join(proj, "index.html"), encoding="utf-8").read(); open(page, "w", encoding="utf-8").write(s.replace("</body>", JS % (json.dumps(S), total) + "</body>"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        try: p = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--mute-audio", "--allow-file-access-from-files", "--user-data-dir=" + d, "--window-size=1080,1920", "--virtual-time-budget=4000", "--dump-dom", "file:///" + page.replace("\\", "/").replace("#", "%23").replace(" ", "%20")], capture_output=True, timeout=90)
        except subprocess.TimeoutExpired: return None
        finally: os.remove(page)
    m = re.search(r'<pre id="proof">(.*?)</pre>', p.stdout.decode("utf-8", "replace"), re.S)
    return [(t, k, i, SAID[k]) for t, k, i in json.loads(m[1])] if m else None
PANELS = dict(notifications=dict(items=[dict(title="First", text="A line of text", icon="cart"), dict(title="Second", text="Another line")]), chat=dict(name="Test", items=["Can you finish it by Friday?", "Sent it last night", "How?"]), comments=dict(text="WORD", reply="Check your messages"), search=dict(text="how to do it", items=[dict(title="One"), dict(title="Two")], pick=1),
    counter=dict(value=45000, unit="$", label="a label of some length"), progress=dict(value=72, label="of all people"), linechart=dict(values=[1, 3, 2, 5, 9], labels=["A", "B", "C", "D", "E"], label="A label"), list=dict(title="A title", items=["First thing", "Second thing", dict(text="Not this", ok=False), "Last thing"]), toggle=dict(label="Test"), slider=dict(label="A label here", value=300, max=500, unit="$"),
    timeline=dict(items=[2019, 2020, 2021, 2022], pick=2021, label="a label"), map=dict(place="There", start="Here"), browser=dict(title="A page title", url="example.com", button="Press"), pricecard=dict(old=120, price=79, unit="$", title="A thing", items=["One part", "Other part"]), profile=dict(name="A Name", text="A role", items=[dict(value="1", label="One")]), versus=dict(items=[dict(title="This", items=["One", "Two"]), dict(title="That", items=["One", "Two"])], win=2), keyframes={})
CINE = "--cinema" in sys.argv   # also test the scenes of the cinema-mode skill between all other shots
def matrix(clip):
    """Every kind of scene into every other one, by every soft way in, in looks of each kind."""
    import edit; words = json.load(open(os.path.splitext(clip)[0] + ".words.json", encoding="utf-8")); dur = edit.info(clip)[0]; n = max(3, min(9, int(dur / 1.35))); step = len(words) / n; cut = [" ".join(w["text"] for w in words[round(q * step):round((q + 1) * step)]) for q in range(n)]
    kinds = [dict(shot="behind"), dict(shot="object", object="clock"), dict(shot="studio"), dict(shot="panel"), dict(shot="poster"), dict(shot="object", object="words")]+ [dict(shot="scene", scene="plain")] * CINE; K = len(kinds)
    pairs = [(a, b, h) for h in (None, "slide", "dive") for a in range(K) for b in range(K) if a != b]; films = []
    turn = itertools.cycle(PANELS.items()); fill = lambda k: {**k, "panel": (v := next(turn))[0], **v[1]} if k["shot"] == "panel" else k
    while pairs:   # chains of scenes that use up all pairs
        a, b, h = pairs.pop(0); chain = [(a, None), (b, h)]
        while len(chain) < n and (q := next((p for p in pairs if p[0] == chain[-1][0]), None)): pairs.remove(q); chain.append((q[1], q[2]))
        while len(chain) < n: chain.append(((chain[-1][0] + 1) % K, None))
        films.append(chain)
    looks = ["duo", "mono:1", "mono:2", "candy", "film", "swiss"]; bad = 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for f, chain in enumerate(films):
            st, _, k = looks[f % len(looks)].partition(":"); pp = os.path.join(d, "p.json"); json.dump(dict(**({"cinema": "Cinema Mode, test of joins"} if CINE else {}), look={"style": st, **({"palette": int(k)} if k else {})}, shots=[{"say": s, **fill(kinds[a]), **({"in": h} if h else {})} for s, (a, h) in zip(cut, chain)]), open(pp, "w", encoding="utf-8")); so = sys.stdout; sys.stdout = open(os.devnull, "w", encoding="utf-8")
            try: shots, total, *_ = edit.build(clip, pp, os.path.join(d, "p"), None)
            finally: sys.stdout = so
            got = proof(os.path.join(d, "p"), shots, total, edit.still, edit.FULL)   # one folder for all: the clip is prepared once
            if not CINE and (os.path.exists(os.path.join(d, "p/assets/scenes.js")) or "scenes.js" in open(os.path.join(d, "p/index.html"), encoding="utf-8").read()): sys.exit("A scene entered a normal edit. The wall to cinema-mode is broken.")
            if got is None: sys.exit("The browser gave no answer: nothing was tested.")
            for t, k, i, say in got: bad += 1; print(f"{st:6} {t:6.2f} s  {shots[i - 1]['shot'] if i else '-'} -> {shots[i]['shot']} {shots[i].get('panel', '')} ({shots[i]['how']}): {say}", flush=True)
    print(f"{len(films)} films, {sum(len(c) - 1 for c in films)} transitions, {len(PANELS)} panels: " + (f"{bad} mistakes. Repair them in edit.py before anything else." if bad else "all clean.")); return bad
if __name__ == "__main__": sys.exit(1 if matrix(sys.argv[1]) else 0)
