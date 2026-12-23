"""Worked example of a talking clip turned into a designed vertical ad (1080x1920, HyperFrames).

  python edit_example.py <project folder>      then:  npx hyperframes snapshot <project folder>

Put in <project folder>/assets first:  cut.webm (from cutout.py), gsap.min.js. The sound stays out of the
page: render silent, then add the voice and sfx.wav with ffmpeg (see references/video.md, Sound). The script downloads three free fonts. Needs: python -m pip install fonttools

Shows: rising person, number behind the head, card fan, silhouette, room of letters, whip to the end line.
It is a lesson in construction, not a template to reuse. For a real job: take the times from words.py,
the words, colours, type and shots from the brief, and keep only what suits it.
"""
import os, sys, urllib.request
if len(sys.argv) < 2: sys.exit(__doc__)
P = sys.argv[1].rstrip("/\\"); os.makedirs(P + "/assets/fonts", exist_ok=True)
for name, path in (("Anton-Regular.ttf", "anton/Anton-Regular.ttf"), ("MrDafoe-Regular.ttf", "mrdafoe/MrDafoe-Regular.ttf"), ("Grotesk.ttf", "familjengrotesk/FamiljenGrotesk%5Bwght%5D.ttf")):
    if not os.path.isfile(f"{P}/assets/fonts/{name}"):
        urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/ofl/" + path, f"{P}/assets/fonts/{name}")
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
F={'A':TTFont(P+'/assets/fonts/Anton-Regular.ttf'),'S':TTFont(P+'/assets/fonts/MrDafoe-Regular.ttf')}
def path(txt,f='A',track=0):
    f=F[f];gs=f.getGlyphSet();cm=f.getBestCmap();x=0;sp=SVGPathPen(gs,ntos=lambda v:str(int(round(v))));bp=BoundsPen(gs)
    for c in txt:
        g=gs[cm[ord(c)]];T=(1,0,0,-1,x,0);g.draw(TransformPen(sp,T));g.draw(TransformPen(bp,T));x+=g.width+track
    return sp.getCommands(),bp.bounds
def svg(txt,cls='',f='A',stretch=False,id=''):
    d,(a,b,c,e)=path(txt,f)
    return f'<svg {f"id={id}" if id else ""} class="{cls}" viewBox="{a:.0f} {b:.0f} {c-a:.0f} {e-b:.0f}" {"preserveAspectRatio=none" if stretch else ""} aria-label="{txt}"><path d="{d}"/></svg>'
glyphs=['<path d="M70 14 176 80 70 146Z"/>', '<path d="M4 84C34-20 64-20 94 84s60 104 90 0 30-60 48-60"/>', '<path d="M10 30h216M10 84h130M10 138h180"/>', '<path d="M8 150C90 150 70 14 230 14"/>', '<circle cx="60" cy="84" r="46"/><circle cx="176" cy="84" r="46"/>', '<path d="M6 140 60 40l50 70 44-90 76 120"/>', '<path d="M20 20h196v128H20zM20 62h196"/>', '<path d="M118 6 210 58v76l-92 26-92-26V58zM26 58l92 40 92-40M118 98v62"/>', '<path d="M20 146 96 20l56 90 68-96"/><circle cx="96" cy="20" r="9"/>', '<path d="M30 20h100v100H30zM90 60h110v90H90z"/>', '<path d="M6 84h224"/><circle cx="60" cy="84" r="20"/><circle cx="180" cy="84" r="34"/>', '<path d="M8 150C30 0 60 20 230 20"/>', '<path d="M4 110q28-70 56 0t56 0 56 0 56 0"/>', '<path d="M206 84a88 74 0 1 1-28-52M206 6v40h-42"/>']
repos=['play','rhythm','list','ease','echo','scene','layout','depth','path','layers','slider','spring','wave','loop']
cards=''.join(f'<div class="card c{i%4}" id="card{i}"><i>{i+1:02d}</i><b>{r}</b><svg viewBox="0 0 236 168">{glyphs[i]}</svg></div>' for i,r in enumerate(repos))
D=4.6
html=f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=1080,height=1920">
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Anton";src:url("assets/fonts/Anton-Regular.ttf")}}
@font-face{{font-family:"Mr Dafoe";src:url("assets/fonts/MrDafoe-Regular.ttf")}}
@font-face{{font-family:"Familjen Grotesk";src:url("assets/fonts/Grotesk.ttf");font-weight:400 700}}
:root{{--red:#d8351f;--deep:#8f1a0d;--cream:#f4ead6;--navy:#121a3a}}
*{{box-sizing:border-box;margin:0}}body{{background:#d8351f}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Familjen Grotesk"}}
.w,.l{{position:absolute;inset:0;overflow:hidden}}svg{{position:absolute;display:block;overflow:visible}}
#w1{{background:radial-gradient(ellipse 90% 60% at 50% 62%,#ee5233 0,#d8351f 45%,#a92312 100%)}}
#w2{{background:var(--cream)}}#w3{{background:#080c1f}}#w4{{background:radial-gradient(ellipse 90% 60% at 50% 60%,#ee5233 0,#d8351f 45%,#a92312 100%)}}
#hereare{{position:absolute;left:92px;top:196px;font-size:104px;font-weight:600;letter-spacing:-.045em;color:var(--cream)}}
#n14{{left:70px;top:330px;width:940px;height:1130px;fill:var(--cream)}}
.card{{position:absolute;left:400px;top:560px;width:280px;height:372px;border-radius:26px;padding:24px;background:var(--cream);color:var(--navy);box-shadow:0 26px 50px #4a0a0266}}
.card i{{font:400 72px/1 Anton;display:block}}.card b{{display:block;margin-top:8px;font-size:35px;white-space:nowrap;letter-spacing:-.03em;font-weight:700}}
.card svg{{left:22px;right:22px;bottom:22px;width:236px;height:168px;overflow:visible;fill:none;stroke:var(--red);stroke-width:9;stroke-linecap:round;stroke-linejoin:round}}
.c1{{background:var(--navy);color:var(--cream)}}.c2 svg{{stroke:var(--navy)}}.c1 svg{{stroke:#ffb629}}.c3{{background:#ffb629}}.c3 svg{{stroke:var(--deep)}}
#idea{{left:88px;top:150px;width:904px;height:200px;fill:var(--cream)}}
#make,#your{{position:absolute;font-weight:700;color:var(--navy);letter-spacing:-.045em}}
#make{{left:84px;top:170px;font-size:118px}}#your{{left:392px;top:170px;font-size:118px}}
#ad{{left:80px;top:340px;width:920px;height:900px;fill:var(--red)}}#loud{{left:250px;top:1560px;width:750px;height:230px;fill:var(--cream)}}
#room{{position:absolute;inset:0;perspective:760px;perspective-origin:50% 56%}}
.wall{{position:absolute;width:2400px;height:1920px;top:0}}.wall svg{{left:0;top:3%;width:100%;height:94%}}
#wl{{left:0;transform-origin:0 50%;transform:rotateY(84deg);fill:var(--cream)}}#wr{{left:-1320px;transform-origin:100% 50%;transform:rotateY(-84deg);fill:var(--cream)}}
#wt{{left:0;top:0;width:1080px;height:2400px;transform-origin:50% 0;transform:rotateX(-84deg);fill:var(--red)}}#wt svg{{left:3%;width:94%;top:0;height:100%}}
#fog{{position:absolute;inset:0;background:radial-gradient(ellipse 46% 30% at 50% 50%,#080c1f 25%,#080c1f00 100%)}}
#good{{left:210px;top:1560px;width:700px;height:300px;fill:var(--red);stroke:var(--cream);stroke-width:46;stroke-linejoin:round;paint-order:stroke;filter:drop-shadow(0 14px 22px #0008)}}
#anim{{left:44px;top:250px;width:992px;height:900px;fill:var(--cream)}}
#at{{position:absolute;left:84px;top:128px;font-size:112px;font-weight:600;letter-spacing:-.045em;color:var(--cream)}}
#man{{position:absolute;left:-118px;bottom:0;width:1368px;height:1094px;transform-origin:52% 100%}}
#man video{{clip-path:polygon(0 0,76% 0,76% 40%,69.5% 46%,66% 50.5%,74% 56%,86% 61.5%,100% 69.5%,100% 100%,0 100%);position:absolute;inset:0;width:100%;height:100%}}
#floor{{position:absolute;left:0;right:0;bottom:0;height:520px;background:linear-gradient(#0000,#30060299)}}
#flash{{position:absolute;inset:0;background:var(--cream);opacity:0}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920" data-fps="30">
<div class="w" id="w1"><div id="hereare">Here are</div>{svg('14',stretch=True,id='n14')}<div class="l" id="fan">{cards}</div>{svg('SMALL IDEAS',stretch=True,id='idea')}</div>
<div class="w" id="w2"><div id="make">make</div><div id="your">your</div>{svg('AD',stretch=True,id='ad')}</div>
<div class="w" id="w3"><div id="room"><div class="wall" id="wl">{svg('SURPRISINGLY',stretch=True)}</div><div class="wall" id="wr">{svg('SURPRISINGLY',stretch=True)}</div><div class="wall" id="wt">{svg('SURPRISINGLY',stretch=True)}</div></div><div id="fog"></div></div>
<div class="w" id="w4">{svg('MOVING',stretch=True,id='anim')}</div>
<div id="man"><video id="cut" class="clip" src="assets/cut.webm" muted playsinline data-start="0" data-duration="{D}" data-track-index="1"></video></div>
<div class="l" id="front"><div id="floor"></div>{svg('LOUD',stretch=True,id='loud')}{svg('good',f='S',id='good')}
<div id="at">at</div></div>
<div id="flash"></div>
</div>
<script>
const tl=gsap.timeline({{paused:true}}),B=a=>`blur(${{a}}px)`;
const show=(id,t)=>{{tl.set(['#w1','#w2','#w3','#w4'].filter(x=>x!==id),{{autoAlpha:0}},t);tl.set(id,{{autoAlpha:1}},t)}};
gsap.set(['#good','#loud','#at','#idea','#fan','#w2','#w3','#w4'],{{autoAlpha:0}});
// 1. he rises out of the floor as the number slams in behind his head
tl.fromTo('#man',{{y:340,scale:1.12}},{{y:0,scale:1,duration:.5,ease:'expo.out'}},0);
tl.fromTo('#hereare',{{x:-90,opacity:0,filter:B(14)}},{{x:0,opacity:1,filter:B(0),duration:.24,ease:'power4.out'}},0);
tl.fromTo('#n14',{{scale:1.9,opacity:0,filter:B(26),transformOrigin:'50% 60%'}},{{scale:1,opacity:1,filter:B(0),duration:.34,ease:'expo.out'}},.17);
// 2. the number drops away; fourteen cards fan out from behind his shoulders
tl.to('#n14',{{y:1500,filter:B(18),duration:.26,ease:'power3.in'}},.6);tl.to('#hereare',{{y:-420,filter:B(10),duration:.2,ease:'power3.in'}},.6);
tl.set(['#fan','#idea'],{{autoAlpha:1}},.72);
tl.fromTo('#idea',{{y:-260,scaleY:1.7,transformOrigin:'50% 0',filter:B(16)}},{{y:0,scaleY:1,filter:B(0),duration:.36,ease:'expo.out'}},.74);
for(let i=0;i<14;i++){{const a=(i-6.5)*12.4,r=a*Math.PI/180;
 tl.fromTo('#card'+i,{{x:0,y:620,rotation:0,scale:.5}},{{x:Math.sin(r)*430,y:232-Math.cos(r)*320,rotation:a*.8,scale:.86,duration:.5,ease:'back.out(1.25)'}},.74+i*.018);
 tl.to('#card'+i,{{rotation:a*.8,x:Math.sin(r)*452,duration:.42,ease:'none'}},1.26);}}
tl.to('#man',{{scale:1.05,duration:.9,ease:'sine.inOut'}},.78);
// 3. hard cut to paper: silhouette, one red letterform pair
show('#w2',1.74);tl.set('#man',{{filter:'brightness(0)',scale:1.16}},1.74);tl.set('#floor',{{opacity:0}},1.74);
tl.to('#man',{{scale:1.08,duration:.94,ease:'power2.out'}},1.741);
tl.fromTo('#make',{{x:-70,opacity:0,filter:B(10)}},{{x:0,opacity:1,filter:B(0),duration:.18,ease:'power4.out'}},1.74);
tl.fromTo('#your',{{x:70,opacity:0,filter:B(10)}},{{x:0,opacity:1,filter:B(0),duration:.18,ease:'power4.out'}},1.94);
tl.fromTo('#ad',{{scaleY:0,transformOrigin:'50% 100%'}},{{scaleY:1,duration:.32,ease:'expo.out'}},2.06);
tl.set('#loud',{{autoAlpha:1}},2.32);tl.fromTo('#loud',{{y:420}},{{y:0,duration:.3,ease:'expo.out'}},2.32);
// 4. the room of letters
tl.fromTo('#flash',{{opacity:0}},{{opacity:1,duration:.05}},2.63);tl.to('#flash',{{opacity:0,duration:.16,ease:'power2.out'}},2.69);
show('#w3',2.68);tl.set('#loud',{{autoAlpha:0}},2.68);tl.set('#man',{{filter:'brightness(.94) contrast(1.06)',scale:.86}},2.68);
tl.fromTo('#wl',{{x:-700}},{{x:0,duration:.42,ease:'expo.out'}},2.68);tl.fromTo('#wr',{{x:700}},{{x:0,duration:.42,ease:'expo.out'}},2.72);tl.fromTo('#wt',{{y:-800}},{{y:0,duration:.42,ease:'expo.out'}},2.78);
tl.fromTo('#room',{{scale:1.0}},{{scale:1.16,transformOrigin:'50% 56%',duration:1.16,ease:'sine.inOut'}},2.68);tl.to('#man',{{scale:.96,duration:1.14,ease:'sine.inOut'}},2.69);
tl.set('#good',{{autoAlpha:1}},3.66);tl.fromTo('#good',{{scale:1.7,rotation:-13,opacity:0,filter:B(18),transformOrigin:'50% 50%'}},{{scale:1,rotation:-6,opacity:1,filter:B(0),duration:.22,ease:'expo.out'}},3.66);
// 5. whip out to colour; last line lands and holds
show('#w4',3.86);tl.set('#good',{{autoAlpha:0}},3.86);tl.set('#floor',{{opacity:1}},3.86);tl.set('#man',{{filter:'none'}},3.86);
tl.fromTo('#man',{{x:520,scale:1.1}},{{immediateRender:false,x:0,scale:1,duration:.36,ease:'expo.out'}},3.86);
tl.fromTo('#anim',{{x:-1100,skewX:24,filter:B(20)}},{{x:0,skewX:0,filter:B(0),duration:.38,ease:'expo.out'}},3.86);
tl.set('#at',{{autoAlpha:1}},3.84);tl.fromTo('#at',{{x:-70,filter:B(12)}},{{x:0,filter:B(0),duration:.2,ease:'power4.out'}},3.84);
window.__timelines=window.__timelines||{{}};window.__timelines.main=tl;
</script></body></html>'''
open(P+'/index.html','w',encoding='utf-8').write(html);print(len(html))
