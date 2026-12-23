// Design Studio WebGL liquid glass engine. For one hero or full-page glass concept; use Kit.glass() for ordinary controls.
// One fixed WebGL canvas behind the page renders a scrolling "field" (drawn once per resize by the page)
// and refracts it through every element marked data-glass, plus a cluster of liquid drops.
//   data-glass          clear control glass
//   data-glass="tint"   brand-tinted control glass (primary actions)
//   data-glass="panel"  frosted panel glass (content sits on it)
// The page supplies: drawField(ctx, W, P), and drops.target(state) -> { x, y, chain, size }.
(() => {
  const MAXB = 16

  const FS = `
precision highp float;
uniform sampler2D uTex, uSoft;
uniform vec2 uRes;
uniform float uDpr, uOff, uTexH, uPeriod;
uniform vec4 uDrop[5];
uniform float uAng[5];
uniform vec4 uBox[${MAXB}];
uniform vec2 uBoxRK[${MAXB}];
uniform int uN;
uniform vec2 uLight;
uniform vec3 uBrand, uFrost, uGround, uGlow;
uniform float uLightTheme, uOutSoft, uOutGain, uInGain, uFrostAmt, uPanelFrost, uEdgeFade, uDropK;

float sdBox(vec2 p, vec2 b, float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
float smin(float a,float b,float k){ float h=clamp(.5+.5*(b-a)/k,0.,1.); return mix(b,a,h)-k*h*(1.-h); }

float dDrops(vec2 p){
  float d=1e5;
  for(int i=0;i<5;i++){
    vec4 c=uDrop[i]; if(c.z<1.) continue;
    vec2 q=p-c.xy; float a=uAng[i];
    vec2 r=vec2(cos(a)*q.x+sin(a)*q.y, -sin(a)*q.x+cos(a)*q.y);
    float s=c.w; r=vec2(r.x/s, r.y*sqrt(s));
    d=smin(d,(length(r)-c.z)*min(1.,1./sqrt(s)), uDropK*uDpr);
  }
  return d;
}
float gInner;                 // distance to the innermost glass element containing p (nested controls)
float dUI(vec2 p, out float kind){
  float d=1e5; kind=0.; float kIn=-1.; gInner=1e5;
  for(int i=0;i<${MAXB};i++){
    if(i>=uN) break;
    vec4 b=uBox[i];
    float di=sdBox(p-b.xy,b.zw,uBoxRK[i].x);
    // later in DOM order and inside an earlier (deeper) one = a nested control: it owns its own kind
    if(di<1.5*uDpr && d<0. && d<di-.5){ kIn=uBoxRK[i].y; gInner=di; }
    if(di<d){ d=di; kind=uBoxRK[i].y; }
  }
  if(kIn>-.5) kind=kIn;
  return d;
}
float scene(vec2 p, out float w, out float kind){
  float a=dDrops(p), b=dUI(p,kind);
  float k=46.*uDpr;
  w=clamp(.5+.5*(b-a)/k,0.,1.);
  return smin(a,b,k);
}
vec2 fuv(vec2 p){
  float yScr=(uRes.y-p.y)/uDpr;
  float yTop=mod(yScr+uOff,uPeriod);
  return clamp(vec2(p.x/uRes.x, yTop/uTexH),vec2(.001),vec2(.999));
}
vec3 sharp(vec2 p){ return texture2D(uTex,fuv(p)).rgb*uInGain + uGround; }
vec3 soft(vec2 p){ return texture2D(uSoft,fuv(p)).rgb; }
vec3 outside(vec2 p){
  vec3 c=mix(texture2D(uTex,fuv(p)).rgb, soft(p), uOutSoft)*uOutGain;
  float yScr=(uRes.y-p.y)/uDpr;
  float edge=smoothstep(0.,140.,yScr)*smoothstep(0.,110.,uRes.y/uDpr-yScr);
  return c*mix(1.,mix(.3,1.,edge),uEdgeFade) + uGround;
}
void main(){
  vec2 p=gl_FragCoord.xy;
  float w,k; float d=scene(p,w,k);
  vec3 base=outside(p);
  if(d>70.*uDpr){ gl_FragColor=vec4(base,1.); return; }

  // contact shadow: lighter under big panels, lighter still on a light ground
  float ws,ks; float dsh=scene(p+vec2(0.,14.*uDpr),ws,ks);
  float shA=(k>1.5 && w<.5 ? .26 : .4)*mix(1.,.45,uLightTheme);
  float sh=(1.-smoothstep(-10.*uDpr,42.*uDpr,dsh))*shA;
  vec3 outc=base*(1.-sh);
  if(d>1.5*uDpr){ gl_FragColor=vec4(outc,1.); return; }

  bool panel=k>1.5;
  float bezel=mix(panel?14.:18., 64., w)*uDpr;
  float t=clamp(-d/bezel,0.,1.);
  float e=1.5*uDpr, tw, tk;
  vec2 g=vec2(scene(p+vec2(e,0.),tw,tk)-scene(p-vec2(e,0.),tw,tk), scene(p+vec2(0.,e),tw,tk)-scene(p-vec2(0.,e),tw,tk));
  vec2 n=g/max(length(g),1e-4);
  float u=1.-t;
  float slope=u/sqrt(max(1.-u*u,.02));
  vec3 N=normalize(vec3(n*slope*.85,1.));
  float thick=mix(panel?16.:24., 52., w)*uDpr;
  vec2 off=-N.xy*thick;

  vec3 col=vec3(0.);
  if(w>.02){                                   // the drop: a clear lens onto the sharp field
    col.r=sharp(p+off).r;
    col.g=sharp(p+off*1.018).g;
    col.b=sharp(p+off*1.036).b;
  }
  if(w<.98){                                   // controls and panels: the same glass, frosted for legibility
    vec3 f=soft(p+off)*mix(uOutGain*1.25,1.,uLightTheme) + uGround;
    f=mix(f, uFrost, panel ? uPanelFrost : uFrostAmt);
    col = w>.02 ? mix(f,col,smoothstep(.1,.9,w)) : f;
  }
  float kc; scene(p,w,kc); float inner=gInner;  // re-sample the centre: the gradient taps overwrote gInner
  if(k>.5 && k<1.5) col=mix(col, uBrand, mix(.52,.86,uLightTheme)*(1.-w)*(inner<1e4 ? 1.-smoothstep(-1.5*uDpr,1.*uDpr,inner) : 1.));
  if(inner<1e4){
    col+=(1.-smoothstep(0.,1.6*uDpr,abs(inner)))*.35;                        // the nested control's own rim
    col-=vec3(.04)*smoothstep(-8.*uDpr,0.,inner)*(1.-smoothstep(0.,6.*uDpr,inner))*(1.-uLightTheme);
  }

  vec3 L=normalize(vec3(uLight-p, 420.*uDpr));
  float spec=pow(max(dot(N,L),0.),90.)*1.1 + pow(max(dot(N,normalize(vec3(-.4,.7,.6))),0.),24.)*.18;
  // flat controls and panels only catch light on their curved edge; the domed drop catches it anywhere
  spec*=mix(smoothstep(.15,.7,u), 1., w);
  float fres=pow(1.-N.z,2.6)*mix(.42,.3,uLightTheme);
  float rim=(1.-smoothstep(0.,2.2*uDpr,-d))*mix(.55,.9,uLightTheme);
  col+=spec+fres+rim;
  col+=uGlow*.10*w*(1.-t*.6);
  // light ground: a hairline of shade just outside the rim so white glass still has an edge
  float aa=clamp(.5-d/(1.2*uDpr),0.,1.);
  gl_FragColor=vec4(mix(outc,col,aa),1.);
}`
  const VS = `attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}`

  window.LiquidGlass = function (o) {
    const canvas = o.canvas
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
    const reduceT = matchMedia('(prefers-reduced-transparency: reduce)').matches
    const gl = !reduceT && canvas.getContext('webgl', { antialias: false, premultipliedAlpha: false })
    const fail = () => { document.documentElement.classList.add('no-gl'); return null }
    if (!gl) return fail()
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s }
    const prog = gl.createProgram()
    try {
      gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog)
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog))
    } catch (err) { console.error(err); return fail() }
    gl.useProgram(prog)
    const U = n => gl.getUniformLocation(prog, n)
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf)
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
    const loc = gl.getAttribLocation(prog, 'a'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)
    const mkTex = unit => {
      const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t)
      ;[gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(k => gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE))
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
      return t
    }
    const texSharp = mkTex(0), texSoft = mkTex(1)
    gl.uniform1i(U('uTex'), 0); gl.uniform1i(U('uSoft'), 1)

    const look = Object.assign({
      brand: [47, 107, 255], frost: [13, 15, 24], ground: [0, 0, 0], glow: [41, 71, 158],
      light: 0, outSoft: 1, outGain: .5, inGain: 1.08, frostAmt: .22, panelFrost: .45, edgeFade: 1, blur: 4, drift: 11, parallax: .4, dropK: 70
    }, o.look || {})
    const c3 = (n, v) => gl.uniform3f(U(n), v[0] / 255, v[1] / 255, v[2] / 255)
    const setLook = () => {
      c3('uBrand', look.brand); c3('uFrost', look.frost); c3('uGround', look.ground); c3('uGlow', look.glow)
      gl.uniform1f(U('uLightTheme'), look.light); gl.uniform1f(U('uOutSoft'), look.outSoft)
      gl.uniform1f(U('uOutGain'), look.outGain); gl.uniform1f(U('uInGain'), look.inGain)
      gl.uniform1f(U('uFrostAmt'), look.frostAmt); gl.uniform1f(U('uPanelFrost'), look.panelFrost)
      gl.uniform1f(U('uEdgeFade'), look.edgeFade); gl.uniform1f(U('uDropK'), look.dropK)
    }

    /* field */
    const tex2d = document.createElement('canvas'), soft2d = document.createElement('canvas')
    let W = 0, H = 0, DPR = 1, P = 900, quality = 1
    const coarse = matchMedia('(pointer: coarse)').matches
    const resize = () => {
      DPR = Math.max(.75, Math.min(coarse ? 1.25 : 1.75, devicePixelRatio || 1) * quality)
      W = innerWidth; H = innerHeight
      canvas.width = Math.round(W * DPR); canvas.height = Math.round(H * DPR)
      gl.viewport(0, 0, canvas.width, canvas.height)
      P = Math.max(H, 900)
      tex2d.width = Math.round(W * DPR); tex2d.height = Math.round(P * 2 * DPR)
      const c = tex2d.getContext('2d'); c.setTransform(DPR, 0, 0, DPR, 0, 0)
      o.drawField(c, W, P, H)
      soft2d.width = Math.max(2, tex2d.width >> 1); soft2d.height = Math.max(2, tex2d.height >> 1)
      const sc = soft2d.getContext('2d'); sc.filter = `blur(${Math.round(look.blur * DPR)}px)`
      sc.drawImage(tex2d, 0, 0, soft2d.width, soft2d.height)
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texSharp); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tex2d)
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texSoft); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, soft2d)
      radii = new WeakMap()
    }

    /* glass elements */
    let radii = new WeakMap()
    const KIND = { '': 0, tint: 1, panel: 2 }
    const boxData = new Float32Array(MAXB * 4), boxRK = new Float32Array(MAXB * 2)
    const readBoxes = () => {
      let n = 0
      for (const el of document.querySelectorAll('[data-glass]')) {
        if (n >= MAXB) break
        const b = el.getBoundingClientRect()
        if (b.bottom < -80 || b.top > H + 80 || b.width < 2 || el.offsetParent === null && getComputedStyle(el).position !== 'fixed') continue
        let r = radii.get(el)
        if (r === undefined) { r = parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0; radii.set(el, r) }
        const s = el.matches(':active') ? .97 : 1
        const hw = b.width / 2 * s, hh = b.height / 2 * s
        boxData.set([(b.left + b.width / 2) * DPR, (H - (b.top + b.height / 2)) * DPR, hw * DPR, hh * DPR], n * 4)
        boxRK.set([Math.min(r * s, hw, hh) * DPR, KIND[el.dataset.glass] ?? 0], n * 2)
        n++
      }
      return n
    }

    /* drops */
    const dconf = o.drops || { sizes: [] }
    const drops = dconf.sizes.map(d => ({ ...d, x: 0, y: 0, vx: 0, vy: 0, s: 0, vs: 0 }))
    const st = { px: -1, py: -1, pointerIn: false, W: 0, H: 0, t: 0, scrollY: 0, pointerType: 'mouse' }
    addEventListener('pointermove', e => { st.px = e.clientX; st.py = e.clientY; st.pointerIn = true; st.pointerType = e.pointerType }, { passive: true })
    document.addEventListener('pointerleave', () => { st.pointerIn = false })
    addEventListener('blur', () => { st.pointerIn = false })
    addEventListener('pointerdown', e => {
      if (e.pointerType === 'mouse') return
      st.px = e.clientX; st.py = e.clientY; st.pointerIn = true; st.pointerType = e.pointerType
      clearTimeout(st._t); st._t = setTimeout(() => { st.pointerIn = false }, 2600)
    }, { passive: true })
    let light = [innerWidth * .3, -100]
    const spring = (d, tx, ty, ts, dt) => {
      const w0 = 2 * Math.PI / d.T
      d.vx += (w0 * w0 * (tx - d.x) - 2 * d.z * w0 * d.vx) * dt
      d.vy += (w0 * w0 * (ty - d.y) - 2 * d.z * w0 * d.vy) * dt
      d.x += d.vx * dt; d.y += d.vy * dt
      const ws = 2 * Math.PI / .5
      d.vs += (ws * ws * (ts - d.s) - 2 * .8 * ws * d.vs) * dt
      d.s += d.vs * dt
    }
    const stepDrops = dt => {
      if (!drops.length) return
      const tg = dconf.target(st)
      if (!tg) return
      drops.forEach((d, i) => {
        let tx, ty
        if (i === 0) { tx = tg.x; ty = tg.y }
        else if (tg.chain) { tx = drops[i - 1].x; ty = drops[i - 1].y }
        else { const a = st.t * .5 + i * 1.9; tx = tg.x + Math.cos(a) * (tg.spread ?? 34); ty = tg.y + Math.sin(st.t * .6 + i * 1.3) * (tg.spread ?? 34) * .75 }
        spring(d, tx, ty, tg.size ?? 1, dt)
      })
    }
    const placeDrops = () => {
      if (!drops.length) return
      st.W = W; st.H = H; st.scrollY = scrollY
      const tg = dconf.target(st) || { x: W / 2, y: H / 2 }
      drops.forEach((d, i) => {
        d.x = tg.x; d.y = tg.y - (reduce ? 0 : H * .7 + i * 60); d.s = tg.size ?? 1
      })
    }

    /* loop */
    const dropData = new Float32Array(20), ang = new Float32Array(5)
    let off = 0, last = performance.now(), lost = false
    // adaptive quality: if the device can't hold ~40fps, render fewer pixels (twice at most)
    let slowT = 0, frames = 0
    const watch = raw => {
      if (raw > .1) return                                   // a tab switch or a hitch, not a slow GPU
      frames++; slowT = slowT * .95 + raw * .05
      if (frames > 90 && slowT > 1 / 40 && quality > .65) { quality *= .8; frames = 0; resize() }
    }
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; document.documentElement.classList.add('no-gl') })
    const frame = now => {
      if (lost) return
      const raw = (now - last) / 1000
      watch(raw)
      const dt = Math.min(.033, raw); last = now
      st.W = W; st.H = H; st.scrollY = scrollY
      if (!reduce) { st.t += dt; off += dt * look.drift }
      if (!reduce) stepDrops(dt)
      else if (drops.length) { const tg = dconf.target(st); if (tg) drops.forEach(d => { d.x = tg.x; d.y = tg.y; d.s = tg.size ?? 1 }) }
      if (st.pointerIn) light = [st.px, st.py - 120]
      const sr = dconf.scale ? dconf.scale(W, H) : 1
      dropData.fill(0)
      drops.forEach((d, i) => {
        const v = Math.hypot(d.vx, d.vy)
        const s = reduce ? 1 : 1 + Math.min(.4, v / 1800)
        dropData.set([d.x * DPR, (H - d.y) * DPR, Math.max(0, d.r * sr * d.s) * DPR, s], i * 4)
        ang[i] = Math.atan2(-d.vy, d.vx)
      })
      const n = readBoxes()
      gl.uniform2f(U('uRes'), canvas.width, canvas.height)
      gl.uniform1f(U('uDpr'), DPR)
      const o2 = ((scrollY * look.parallax + off) % P + P) % P
      gl.uniform1f(U('uOff'), o2)
      gl.uniform1f(U('uTexH'), P * 2); gl.uniform1f(U('uPeriod'), P)
      gl.uniform4fv(U('uDrop'), dropData); gl.uniform1fv(U('uAng'), ang)
      gl.uniform4fv(U('uBox'), boxData); gl.uniform2fv(U('uBoxRK'), boxRK); gl.uniform1i(U('uN'), n)
      gl.uniform2f(U('uLight'), light[0] * DPR, (H - light[1]) * DPR)
      if (o.onFrame) o.onFrame(st, look)
      setLook()
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
      requestAnimationFrame(frame)
    }
    let rt
    addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(resize, 120) })
    ;(document.fonts ? document.fonts.ready : Promise.resolve()).then(() => {
      resize(); placeDrops()
      requestAnimationFrame(t => { last = t; frame(t) })
    })
    return { look, state: st }
  }
})()
