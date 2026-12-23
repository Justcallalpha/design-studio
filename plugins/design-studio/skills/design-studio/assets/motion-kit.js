/* Design Studio motion kit: springs, gestures, liquid glass, haptics and ready-made effects. No dependencies.
   Load motion-kit.css too. Everything animates transform, opacity and clip-path (plus a short blur on small text). Usage: gallery.html. */
(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const live = new Set();
  let raf = 0, last = 0;
  const tick = (t) => {
    const dt = Math.min(0.032, (t - last) / 1000 || 0.016);
    last = t;
    for (const s of [...live]) s._step(dt);
    raf = live.size ? requestAnimationFrame(tick) : 0;
  };
  const wake = () => { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };

  /* Interruptible spring. damping 1 = no overshoot. response in seconds (Apple style).
     s.to(target, {velocity, damping, response}) keeps the current value and velocity, so it can be redirected at any time.
     s.set(v) jumps (use while dragging; it also tracks nothing: pass velocity to .to() on release). */
  class Spring {
    constructor(value, onChange, { damping = 1, response = 0.36, eps = 0.01 } = {}) {
      Object.assign(this, { value, target: value, velocity: 0, onChange, damping, response, eps });
    }
    set(v) { this.value = this.target = v; this.velocity = 0; live.delete(this); this.onChange(v, this); return this; }
    to(target, o = {}) {
      this.target = target;
      if (o.velocity !== undefined) this.velocity = o.velocity;
      this.damping = o.damping ?? this.damping; this.response = o.response ?? this.response; this.done = o.done;
      if (reduced.matches) { this.value = target; this.velocity = 0; live.delete(this); this.onChange(target, this); this.done?.(); return this; }
      live.add(this); wake(); return this;
    }
    stop() { live.delete(this); this.target = this.value; this.velocity = 0; return this; }
    _step(dt) {
      const w = (2 * Math.PI) / this.response, n = Math.max(1, Math.ceil(dt / 0.004)), h = dt / n;
      for (let i = 0; i < n; i++) {
        const a = -w * w * (this.value - this.target) - 2 * this.damping * w * this.velocity;
        this.velocity += a * h; this.value += this.velocity * h;
      }
      if (Math.abs(this.value - this.target) < this.eps && Math.abs(this.velocity) < this.eps * 20) {
        this.value = this.target; this.velocity = 0; live.delete(this); this.onChange(this.value, this); this.done?.();
      } else this.onChange(this.value, this);
    }
  }

  const project = (v, rate = 0.998) => (v / 1000) * rate / (1 - rate);
  const rubber = (over, dim, c = 0.55) => (over * dim * c) / (dim + c * Math.abs(over));
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;

  /* Drag with 1:1 tracking, 8px hysteresis, axis lock and release velocity (px/s).
     drag(el, {axis:'x'|'y'|'both', start(e,g), move(g,e), end(g,e), tap(e)})  g = {dx,dy,vx,vy,x,y} */
  function drag(el, { axis = 'both', start, move, end, tap, threshold = 8 }) {
    let id = null, sx, sy, on = false, hist = [], dead = false;
    if (axis === 'x') el.style.touchAction = 'pan-y'; else if (axis === 'y') el.style.touchAction = 'pan-x'; else el.style.touchAction = 'none';
    const g = (e) => {
      const now = e.timeStamp; hist.push([now, e.clientX, e.clientY]); hist = hist.filter((p) => now - p[0] < 90);
      const f = hist[0], dt = Math.max(1, now - f[0]) / 1000;
      return { dx: e.clientX - sx, dy: e.clientY - sy, x: e.clientX, y: e.clientY, vx: hist.length > 1 ? (e.clientX - f[1]) / dt : 0, vy: hist.length > 1 ? (e.clientY - f[2]) / dt : 0 };
    };
    el.addEventListener('pointerdown', (e) => { if (id !== null || e.button) return; id = e.pointerId; sx = e.clientX; sy = e.clientY; on = dead = false; hist = [[e.timeStamp, sx, sy]]; });
    el.addEventListener('pointermove', (e) => {
      if (e.pointerId !== id || dead) return; const s = g(e);
      if (!on) {
        const ax = Math.abs(s.dx), ay = Math.abs(s.dy); if (Math.max(ax, ay) < threshold) return;
        if ((axis === 'x' && ay > ax) || (axis === 'y' && ax > ay)) { dead = true; return; }
        on = true; el.setPointerCapture(id); start?.(e, s);
      }
      move?.(s, e);
    });
    const up = (e) => { if (e.pointerId !== id) return; const s = g(e); id = null; if (on) { el._dragged = performance.now(); end?.(s, e); } else if (!dead && e.type === 'pointerup') tap?.(e); on = false; };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('click', (e) => { if (performance.now() - (el._dragged || 0) < 60) { e.stopPropagation(); e.preventDefault(); } }, true);
    el.addEventListener('dragstart', (e) => e.preventDefault());
  }

  /* Squash on press: scales down on pointer-down, springs back on release. */
  function press(el, scale = 0.94) {
    const s = new Spring(1, (v) => { el.style.scale = v; }, { damping: 0.62, response: 0.32, eps: 0.0005 });
    el.addEventListener('pointerdown', () => s.to(scale, { damping: 1, response: 0.14 }));
    for (const t of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(t, () => s.target !== 1 && s.to(1, { damping: 0.62, response: 0.32 }));
    return s;
  }

  /* Hold to confirm. onProgress(0..1); fires onDone once. Releasing early rewinds quickly. */
  function hold(el, { ms = 900, onProgress, onDone }) {
    let t0 = 0, p = 0, r = 0, dir = 0, prev = 0, fired = false;
    const loop = (t) => { const dt = t - prev; prev = t; p = clamp(p + (dir > 0 ? dt / ms : -dt / 180), 0, 1); onProgress(p);
      if (p === 1 && !fired) { fired = true; dir = 0; r = 0; haptic(18); onDone(); return; }
      r = (dir > 0 || p > 0) ? requestAnimationFrame(loop) : 0; };
    const go = (d) => { if (fired) return; dir = d; if (!r) { prev = performance.now(); r = requestAnimationFrame(loop); } };
    el.style.touchAction = 'none'; el.addEventListener('contextmenu', (e) => e.preventDefault());
    el.addEventListener('pointerdown', (e) => { el.setPointerCapture(e.pointerId); go(1); });
    el.addEventListener('pointerup', () => go(-1)); el.addEventListener('pointercancel', () => go(-1));
    el.addEventListener('keydown', (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); go(1); } });
    el.addEventListener('keyup', () => go(-1));
    return { reset() { fired = false; p = 0; dir = 0; onProgress(0); } };
  }

  const haptic = (ms = 6) => { try { navigator.vibrate?.(ms); } catch {} };

  /* Liquid glass: real edge refraction in Chromium (backdrop-filter + displacement map), frosted fallback elsewhere.
     glass(el, {depth, blur, saturate, bezel}). Call once per element after layout; it follows size changes.
     Use on a few small floating controls only, never on a scrolling list or large sheet. Set border-radius in CSS first. */
  const NS = 'http://www.w3.org/2000/svg'; let defs, n = 0;
  const chromium = !!navigator.userAgentData || /Chrome\//.test(navigator.userAgent);
  function glass(el, { depth = 34, blur = 2, saturate = 1.5, bezel = 18 } = {}) {
    const frosted = `blur(${Math.max(16, blur)}px) saturate(${saturate})`;
    const soft = matchMedia('(prefers-reduced-transparency: reduce)').matches;
    el.classList.add('glass');
    if (!chromium || soft) { el.style.backdropFilter = el.style.webkitBackdropFilter = frosted; el.classList.add('glass-frost'); return; }
    if (!defs) { const s = document.createElementNS(NS, 'svg'); s.setAttribute('width', 0); s.setAttribute('height', 0); s.style.cssText = 'position:absolute;pointer-events:none'; s.setAttribute('aria-hidden', 'true'); document.body.append(s); defs = s; }
    const id = 'lg' + ++n, f = document.createElementNS(NS, 'filter'); f.id = id; f.setAttribute('color-interpolation-filters', 'sRGB');
    for (const [k, v] of [['x', 0], ['y', 0]]) f.setAttribute(k, v); f.setAttribute('filterUnits', 'userSpaceOnUse'); f.setAttribute('primitiveUnits', 'userSpaceOnUse');
    f.innerHTML = `<feImage result="m" preserveAspectRatio="none"/><feGaussianBlur in="SourceGraphic" stdDeviation="${blur}" result="b"/><feDisplacementMap in="b" in2="m" scale="${depth}" xChannelSelector="R" yChannelSelector="G"/>`;
    defs.append(f);
    let W = 0, H = 0;
    const draw = () => {
      const w = Math.round(el.offsetWidth), h = Math.round(el.offsetHeight); if (!w || !h || (w === W && h === H)) return; W = w; H = h;
      const r = Math.min(parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0, w / 2, h / 2), c = document.createElement('canvas'); c.width = w; c.height = h;
      const x = c.getContext('2d'), im = x.createImageData(w, h), d = im.data, bz = Math.min(bezel, h / 2, w / 2);
      for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
        const px = i + 0.5 - w / 2, py = j + 0.5 - h / 2, qx = Math.abs(px) - (w / 2 - r), qy = Math.abs(py) - (h / 2 - r);
        const ox = Math.max(qx, 0), oy = Math.max(qy, 0), len = Math.hypot(ox, oy), sd = r - len - Math.min(Math.max(qx, qy), 0);
        let nx, ny; if (len > 0) { nx = (ox / len) * Math.sign(px); ny = (oy / len) * Math.sign(py); } else if (qx > qy) { nx = Math.sign(px); ny = 0; } else { nx = 0; ny = Math.sign(py); }
        const t = clamp(1 - sd / bz, 0, 1), k = 1 - Math.sqrt(1 - t * t), o = (j * w + i) * 4;
        d[o] = 128 - nx * k * 127; d[o + 1] = 128 - ny * k * 127; d[o + 2] = 128; d[o + 3] = 255;
      }
      x.putImageData(im, 0, 0); const fi = f.firstChild;
      for (const e of [f, fi]) { e.setAttribute('width', w); e.setAttribute('height', h); } fi.setAttribute('href', c.toDataURL());
      el.style.backdropFilter = `url(#${id}) saturate(${saturate})`;
    };
    draw(); new ResizeObserver(draw).observe(el);
  }

  /* ---------- Ready-made effects. All are original code, interruptible, and jump to the end state with reduced motion.
     Effects that listen outside their own element return { destroy } : call it when a framework unmounts the element. ---------- */
  const q = (r, s) => r.querySelector(s), qa = (r, s) => [...r.querySelectorAll(s)];
  const mk = (cls, tag = 'span') => { const e = document.createElement(tag); e.className = cls; return e; };
  const S = (v, fn, damping = 1, response = 0.36, eps = 0.01) => new Spring(v, fn, { damping, response, eps });
  const seen = (el, fn, o = { threshold: 0.2 }) => { const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); } }), o); [].concat(el).forEach((x) => io.observe(x)); return io; };

  /* Magnetic: the control leans toward the mouse. Mouse only; pair with press() so touch gets feedback too. */
  function magnetic(el, { strength = 0.3 } = {}) {
    let x = 0, y = 0, c; const put = () => { el.style.translate = `${x}px ${y}px`; };
    const sx = S(0, (v) => { x = v; put(); }, 0.7, 0.4), sy = S(0, (v) => { y = v; put(); }, 0.7, 0.4);
    el.addEventListener('pointerenter', () => { const r = el.getBoundingClientRect(); c = [r.left - x + r.width / 2, r.top - y + r.height / 2]; });
    el.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse' || !c) return; sx.to((e.clientX - c[0]) * strength); sy.to((e.clientY - c[1]) * strength); });
    el.addEventListener('pointerleave', () => { sx.to(0); sy.to(0); });
  }

  /* Tilt: follows the mouse, or the finger while it is down. Sets --gx/--gy (percent) for a glare layer. */
  function tilt(el, { max = 9 } = {}) {
    let a = 0, b = 0, r; const put = () => { el.style.transform = `perspective(900px) rotateX(${a}deg) rotateY(${b}deg)`; };
    const sa = S(0, (v) => { a = v; put(); }, 0.75, 0.45), sb = S(0, (v) => { b = v; put(); }, 0.75, 0.45);
    const at = (e) => { if (!r) return; const u = clamp((e.clientX - r.left) / r.width, 0, 1), v = clamp((e.clientY - r.top) / r.height, 0, 1); sa.to((0.5 - v) * 2 * max); sb.to((u - 0.5) * 2 * max); el.style.setProperty('--gx', u * 100 + '%'); el.style.setProperty('--gy', v * 100 + '%'); };
    const out = () => { r = null; sa.to(0); sb.to(0); }; el.style.touchAction = 'pan-y';
    for (const t of ['pointerenter', 'pointerdown']) el.addEventListener(t, (e) => { r ??= el.getBoundingClientRect(); at(e); });
    el.addEventListener('pointermove', at); el.addEventListener('pointerleave', out); el.addEventListener('pointercancel', out);
    el.addEventListener('pointerup', (e) => e.pointerType !== 'mouse' && out());
  }

  /* Spotlight: sets --mx/--my (px) so CSS can light a border or surface under the pointer. */
  function spotlight(el) { let r; el.addEventListener('pointerenter', () => { r = el.getBoundingClientRect(); }); el.addEventListener('pointermove', (e) => { if (!r) return; el.style.setProperty('--mx', e.clientX - r.left + 'px'); el.style.setProperty('--my', e.clientY - r.top + 'px'); }); el.addEventListener('pointerleave', () => { r = null; }); }

  /* Tab pill glide: the leading edge arrives first, so the pill stretches like liquid. Children: button[role=tab]. */
  function tabs(root, { onChange } = {}) {
    const items = qa(root, '[role=tab]'), pill = mk('k-pill'); root.prepend(pill); let l = 0, r = 0, cur = Math.max(0, items.findIndex((i) => i.ariaSelected === 'true'));
    const put = () => { pill.style.clipPath = `inset(0 ${r}px 0 ${l}px round 999px)`; }, L = S(0, (v) => { l = v; put(); }, 0.86), R = S(0, (v) => { r = v; put(); }, 0.86);
    const ends = (i) => { const o = pill.offsetLeft; return [items[i].offsetLeft - o, pill.offsetWidth - (items[i].offsetLeft - o) - items[i].offsetWidth]; };
    const pick = (i, jump) => { const [a, b] = ends(i), fwd = i > cur; items.forEach((t, k) => { t.ariaSelected = String(k === i); t.tabIndex = k === i ? 0 : -1; });
      if (jump) { L.set(a); R.set(b); } else { L.to(a, { response: fwd ? 0.46 : 0.28 }); R.to(b, { response: fwd ? 0.28 : 0.46 }); if (i !== cur) onChange?.(i); } cur = i; };
    items.forEach((t, i) => { t.addEventListener('click', () => pick(i)); t.addEventListener('keydown', (e) => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const n = (i + d + items.length) % items.length; pick(n); items[n].focus(); } }); });
    pick(cur, true); new ResizeObserver(() => pick(cur, true)).observe(root); return { pick };
  }

  /* Toggle squash: <button role=switch aria-checked><span class=k-thumb></span></button>. Tap or drag. */
  function toggle(el, { onChange } = {}) {
    const th = q(el, '.k-thumb'); let on = el.ariaChecked === 'true', p = +on, fat = 0;
    const travel = () => el.clientWidth - th.offsetWidth - 2 * th.offsetLeft;
    const put = () => { const st = clamp(Math.abs(P.velocity) * 0.03, 0, 0.28) + fat; th.style.transform = `translateX(${p * travel() + (0.5 - p) * fat * th.offsetWidth}px) scale(${1 + st},${1 - st * 0.45})`; el.style.setProperty('--on', clamp(p, 0, 1)); };
    const P = S(p, (v) => { p = v; put(); }, 0.72, 0.38, 0.001), F = S(0, (v) => { fat = v; put(); }, 0.8, 0.22, 0.001);
    const set = (v, vel) => { const ch = v !== on; on = v; el.ariaChecked = String(v); P.to(+v, vel === undefined ? {} : { velocity: vel }); if (ch) { haptic(); onChange?.(v); } };
    let p0 = 0; el.addEventListener('pointerdown', () => F.to(0.22)); for (const t of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(t, () => F.to(0));
    drag(el, { axis: 'x', threshold: 4, start: () => { p0 = p; }, move: (g) => P.set(clamp(p0 + g.dx / travel(), 0, 1)), end: (g) => { F.to(0); set(p + project(g.vx) / travel() > 0.5, g.vx / travel()); } });
    el.addEventListener('click', () => set(!on)); put(); return { set };
  }

  /* Button to progress: label -> ring -> tick (or a shake on failure). task(report) returns a promise; report(0..1) is optional. */
  function progress(btn, task, { reset = 1400 } = {}) {
    const lab = btn.innerHTML; btn.innerHTML = `<span class="k-lab">${lab}</span><svg class="k-ring" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="13" pathLength="1"/><path d="M12 18.5l4.2 4.2L24.5 14" pathLength="1"/></svg>`;
    const c = q(btn, 'circle'), k = q(btn, 'path'), L = q(btn, '.k-lab'), R = q(btn, '.k-ring'); let busy = false;
    const m = S(0, (v) => { const x = Math.max(0, (btn.offsetWidth - btn.offsetHeight) / 2 * v); btn.style.clipPath = v < 0.002 ? '' : `inset(0 ${x}px round 999px)`; L.style.opacity = clamp(1 - v * 2, 0, 1); R.style.opacity = clamp(v * 2 - 1, 0, 1); }, 0.85, 0.42, 0.001);
    const f = S(0, (v) => { c.style.strokeDashoffset = 1 - clamp(v, 0, 1); }, 1, 0.5, 0.001), tick = S(0, (v) => { k.style.strokeDashoffset = 1 - clamp(v, 0, 1); }, 1, 0.32, 0.001);
    btn.addEventListener('click', async () => { if (busy) return; busy = true; btn.ariaBusy = 'true'; f.set(0); tick.set(0); m.to(1); f.to(0.25, { response: 1.2 });
      try { await task((v) => f.to(v)); f.to(1); tick.to(1); haptic(12); await new Promise((r) => setTimeout(r, reset)); }
      catch { if (!reduced.matches) btn.animate({ translate: ['0', '-7px', '6px', '-3px', '0'] }, { duration: 320 }); }
      m.to(0); btn.ariaBusy = 'false'; busy = false; });
  }

  /* Origin-aware menu: grows out of the control that opened it, on whichever side has room. panel holds [role=menuitem]. */
  function menu(btn, panel, { gap = 8, onPick } = {}) {
    let open = false; const ac = new AbortController(), sig = { signal: ac.signal }; panel.popover = 'manual'; btn.ariaExpanded = 'false'; btn.ariaHasPopup = 'menu';
    const s = S(0, (v) => { panel.style.transform = `scale(${0.5 + 0.5 * v})`; panel.style.opacity = clamp(v * 1.6, 0, 1); }, 0.8, 0.3, 0.001);
    const show = () => { panel.showPopover(); const b = btn.getBoundingClientRect(), w = panel.offsetWidth, h = panel.offsetHeight, up = b.bottom + gap + h > innerHeight && b.top > h + gap, x = clamp(b.left, 12, innerWidth - w - 12);
      Object.assign(panel.style, { left: x + 'px', top: (up ? b.top - gap - h : b.bottom + gap) + 'px', transformOrigin: `${b.left + b.width / 2 - x}px ${up ? '100%' : '0%'}` }); open = true; btn.ariaExpanded = 'true'; s.to(1, { damping: 0.8, response: 0.3 }); s.done = null; q(panel, '[role=menuitem]')?.focus({ preventScroll: true }); };
    const hide = (back) => { if (!open) return; open = false; btn.ariaExpanded = 'false'; s.to(0, { damping: 1, response: 0.2, done: () => !open && panel.matches(':popover-open') && panel.hidePopover() }); if (back) btn.focus({ preventScroll: true }); };
    btn.addEventListener('click', () => (open ? hide(true) : show())); panel.addEventListener('click', (e) => { const i = e.target.closest('[role=menuitem]'); if (i) { onPick?.(i); hide(true); } });
    panel.addEventListener('keydown', (e) => { const it = qa(panel, '[role=menuitem]'), i = it.indexOf(document.activeElement), d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); it[(i + d + it.length) % it.length].focus(); } if (e.key === 'Escape') hide(true); });
    addEventListener('pointerdown', (e) => { if (open && !panel.contains(e.target) && !btn.contains(e.target)) hide(); }, sig); addEventListener('scroll', () => hide(), { ...sig, passive: true, capture: true });
    return { hide, destroy: () => ac.abort() };
  }

  /* Search expand: root holds .k-field (full width, with an input) and a button on the right. The field opens out of the button. */
  function search(root) {
    const f = q(root, '.k-field'), i = q(root, 'input'), b = q(root, 'button'); let open = false; f.inert = true;
    const s = S(0, (v) => { f.style.clipPath = `inset(0 0 0 ${Math.max(0, (1 - v) * (root.offsetWidth - root.offsetHeight))}px round 999px)`; i.style.opacity = clamp(v * 2 - 1, 0, 1); }, 0.86, 0.42, 0.001); s.set(0);
    const go = (v) => { open = v; f.inert = !v; b.ariaExpanded = String(v); s.to(+v); if (v) i.focus({ preventScroll: true }); else i.value = ''; };
    b.addEventListener('click', () => go(!open)); i.addEventListener('keydown', (e) => { if (e.key === 'Escape') { go(false); b.focus(); } }); return { open: () => go(true), close: () => go(false) };
  }

  /* Skeleton handoff: el holds .k-skel and .k-real, stacked. Real content sharpens in where its placeholder was; fast loads skip the skeleton. */
  async function skeleton(el, promise, render, { wait = 150 } = {}) {
    const sk = q(el, '.k-skel'), re = q(el, '.k-real'); el.ariaBusy = 'true'; re.style.opacity = 0; sk.style.opacity = 0;
    const t = setTimeout(() => { sk.style.opacity = 1; }, wait), d = await promise; clearTimeout(t); render?.(d, re); el.ariaBusy = 'false';
    S(0, (v) => { re.style.opacity = v; re.style.filter = v > 0.98 ? '' : `blur(${(1 - v) * 6}px)`; re.style.scale = 0.985 + 0.015 * v; sk.style.opacity = Math.min(+sk.style.opacity, 1 - v); }, 1, 0.45, 0.002).to(1);
  }

  /* Bottom sheet: throw it closed, pull it back mid-flight. handle defaults to the whole sheet; pass a grab bar if the sheet scrolls. */
  function sheet(el, { backdrop, handle = el, onClose } = {}) {
    let y = 0, y0 = 0, h = 1, open = false, from; el.inert = true;
    const s = S(1e4, (v) => { y = v; el.style.transform = `translateY(${v}px)`; if (backdrop) { const o = clamp(1 - v / h, 0, 1); backdrop.style.opacity = o; backdrop.style.pointerEvents = open ? 'auto' : 'none'; } }, 1, 0.4, 0.3);
    const go = (v, vel) => { h = el.offsetHeight || 1; if (v && !open && y > h) s.set(h); if (v && !open) from = document.activeElement; open = v; el.inert = !v; s.to(v ? 0 : h + 40, { damping: vel ? 0.82 : 1, response: 0.4, ...(vel === undefined ? {} : { velocity: vel }) }); if (!v) { onClose?.(); from?.focus?.({ preventScroll: true }); } };
    drag(handle, { axis: 'y', start: () => { y0 = y; h = el.offsetHeight; }, move: (g) => { const v = y0 + g.dy; s.set(v < 0 ? -rubber(-v, h) : v); }, end: (g) => go(y + project(g.vy) < h / 2, g.vy) });
    backdrop?.addEventListener('click', () => go(false)); el.addEventListener('keydown', (e) => e.key === 'Escape' && go(false)); s.set(1e4); return { open: () => go(true), close: () => go(false) };
  }

  /* FLIP: run change() and every child glides from where it was, even if it was already moving. */
  const flips = new WeakMap();
  function flip(root, change, { response = 0.42, damping = 0.86 } = {}) {
    const old = new Map([...root.children].map((c) => [c, c.getBoundingClientRect()])); change();
    for (const c of root.children) { flips.get(c)?.stop(); const vis = c.style.transform; c.style.transform = ''; const n = c.getBoundingClientRect(), o = old.get(c); if (!n.width) continue;
      const dx = o?.width ? o.left - n.left : 0, dy = o?.width ? o.top - n.top : 0, fresh = !o?.width; if (!fresh && Math.abs(dx) + Math.abs(dy) < 0.5) { if (vis) c.style.transform = ''; continue; }
      const s = S(1, (v) => { c.style.transform = v ? `translate(${dx * v}px,${dy * v}px)${fresh ? ` scale(${1 - 0.1 * v})` : ''}` : ''; if (fresh) c.style.opacity = clamp(1 - v, 0, 1); }, damping, response, 0.001); flips.set(c, s); s.set(1); s.to(0); }
  }

  /* Card to page: `page` (position:fixed) grows out of `card` and returns to it. Swipe down on the page to close. */
  function morph(card, page, { radius = 24, onClose } = {}) {
    let a, b, r = 0, open = false, t = 0, dy = 0; page.inert = true; page.style.visibility = 'hidden'; page.style.transformOrigin = '0 0';
    const put = () => { if (!a) return; const k = lerp(a.width / b.width, 1, t) * (1 - clamp(dy, 0, 400) / 2600), w = lerp(a.width, b.width, t), x = lerp(a.left, b.left, t) + (w - b.width * k) / 2 * (dy > 0 ? 1 : 0), y = lerp(a.top, b.top, t) + dy * 0.6; page.style.transform = `translate(${x - b.left}px,${y - b.top}px) scale(${k})`; page.style.clipPath = `inset(0 0 ${Math.max(0, b.height - lerp(a.height, b.height * k, t) / k)}px round ${lerp(r / k, radius, t)}px)`; };
    const T = S(0, (v) => { t = v; put(); }, 0.84, 0.46, 0.0008), D = S(0, (v) => { dy = v; put(); }, 1, 0.36);
    const show = () => { if (!open && t < 0.01) { page.style.transform = ''; b = page.getBoundingClientRect(); } a = card.getBoundingClientRect(); r = parseFloat(getComputedStyle(card).borderTopLeftRadius) || 0; open = true; page.inert = false; page.style.visibility = 'visible'; card.style.visibility = 'hidden'; T.to(1, { damping: 0.84, response: 0.46 }); T.done = null; page.focus?.({ preventScroll: true }); };
    const hide = () => { if (!open) return; open = false; page.inert = true; card.style.visibility = ''; a = card.getBoundingClientRect(); card.style.visibility = 'hidden'; D.to(0); T.to(0, { damping: 0.92, response: 0.4, done: () => { if (open) return; page.style.visibility = 'hidden'; card.style.visibility = ''; onClose?.(); card.focus?.({ preventScroll: true }); } }); };
    card.addEventListener('click', show); page.addEventListener('keydown', (e) => e.key === 'Escape' && hide());
    drag(page, { axis: 'y', move: (g) => D.set(g.dy > 0 ? g.dy : -rubber(-g.dy, 300)), end: (g) => (g.dy + project(g.vy) > 180 ? hide() : D.to(0, { velocity: g.vy })) }); return { open: show, close: hide };
  }

  /* Dynamic island: el holds [data-state] layers, centred at the top. to('name') reshapes the pill around that layer. */
  function island(el, first) {
    const st = Object.fromEntries(qa(el, '[data-state]').map((n) => [n.dataset.state, n])); let w = 0, h = 0; const put = () => { const W = el.offsetWidth, H = el.offsetHeight; el.style.clipPath = `inset(0 ${Math.max(0, (W - w) / 2)}px ${Math.max(0, H - h)}px round ${Math.min(h / 2, 34)}px)`; };
    const sw = S(0, (v) => { w = v; put(); }, 0.72, 0.42), sh = S(0, (v) => { h = v; put(); }, 0.78, 0.42);
    const fade = new Map(Object.values(st).map((n) => [n, S(0, (v) => { n.style.opacity = clamp(v, 0, 1); n.style.filter = v > 0.98 ? '' : `blur(${(1 - clamp(v, 0, 1)) * 8}px)`; n.style.scale = 0.9 + 0.1 * v; }, 1, 0.34, 0.003).set(0)]));
    const to = (k, jump) => { for (const [n, s] of fade) { const on = n === st[k]; n.inert = !on; jump ? s.set(+on) : s.to(+on, { response: on ? 0.42 : 0.2 }); } const n = st[k]; jump ? (sw.set(n.offsetWidth), sh.set(n.offsetHeight)) : (sw.to(n.offsetWidth), sh.to(n.offsetHeight)); };
    to(first ?? Object.keys(st)[0], true); return { to };
  }

  /* Rolling number. set(1290) rolls each digit the short way round. format() may add commas or a currency. */
  function odometer(el, value = 0, { format = (n) => n.toLocaleString('en') } = {}) {
    let cols = []; const col = (d) => { const c = mk('k-digit'), r = mk('k-reel'); r.innerHTML = [...'01234567890'].map((x) => `<i>${x}</i>`).join(''); c.append(r); c._d = d; c._p = d; c._s = S(d, (v) => { c._p = v; r.style.transform = `translateY(${-(((v % 10) + 10) % 10) / 11 * 100}%)`; }, 0.9, 0.6, 0.002).set(d); return c; };
    const set = (n, jump) => { const s = format(n); el.setAttribute('role', 'img'); el.ariaLabel = s; const old = cols.filter((c) => c._s).reverse(); let k = 0;
      cols = [...s].reverse().map((ch) => { if (!/\d/.test(ch)) { const t = mk('k-sep'); t.textContent = ch; return t; } const c = old[k++] ?? col(0), d = +ch, cur = ((Math.round(c._s.target) % 10) + 10) % 10, m = ((d - cur + 15) % 10) - 5; jump ? c._s.set(d) : c._s.to(Math.round(c._s.target) + m, { response: 0.5 + k * 0.06 }); return c; }).reverse(); el.replaceChildren(...cols); };
    set(value, true); return { set };
  }

  /* Swipe deck: throw the top card left or right; it returns to the back of the pile. onSwipe(card, 1|-1). */
  function deck(root, { onSwipe } = {}) {
    const order = [...root.children]; const st = new Map();
    order.forEach((c) => { const o = { x: 0, d: 0 }; const put = () => { c.style.transform = `translate(${o.x}px,${o.d * 14}px) rotate(${o.x / 18}deg) scale(${1 - o.d * 0.05})`; c.style.opacity = clamp(3.2 - o.d, 0, 1); }; o.X = S(0, (v) => { o.x = v; put(); }, 0.75, 0.42, 0.2); o.D = S(0, (v) => { o.d = v; put(); }, 0.8, 0.42, 0.002); st.set(c, o); });
    const lay = (jump) => order.forEach((c, i) => { c.style.zIndex = order.length - i; c.inert = i > 0; jump ? st.get(c).D.set(i) : st.get(c).D.to(i); });
    const fling = (dir, v = 0) => { const c = order[0], o = st.get(c), W = root.offsetWidth; if (o.busy) return; o.busy = true; const back = () => { order.push(order.splice(order.indexOf(c), 1)[0]); lay(); o.X.to(0, { damping: 1, response: 0.4 }); o.busy = false; onSwipe?.(c, dir); }; if (reduced.matches) return back(); o.X.to(dir * W * 1.15, { damping: 1, response: 0.3, velocity: v }); const w = () => (Math.abs(o.x) > W * 0.85 ? back() : requestAnimationFrame(w)); w(); };
    order.forEach((c) => { const o = st.get(c); drag(c, { axis: 'x', move: (g) => !o.busy && o.X.set(g.dx), end: (g) => { if (o.busy) return; const p = g.dx + project(g.vx) * 0.5; Math.abs(p) > root.offsetWidth * 0.45 ? fling(Math.sign(p), g.vx) : o.X.to(0, { damping: 0.75, response: 0.42, velocity: g.vx }); } }); });
    lay(true); return { next: () => fling(1), prev: () => fling(-1) };
  }

  /* Dock magnify: neighbours make room. Works with a mouse, or by sliding a finger along it. */
  function dock(root, { max = 1.45, reach = 100 } = {}) {
    const it = [...root.children]; let cx = [], w = []; const sc = it.map(() => 1), sp = it.map((_, i) => S(1, (v) => { sc[i] = v; put(); }, 0.85, 0.26, 0.001)); let dirty = false;
    const put = () => { if (dirty) return; dirty = true; queueMicrotask(() => { dirty = false; const ex = sc.map((s, i) => (s - 1) * (w[i] || 0)), tot = ex.reduce((a, b) => a + b, 0); let run = -tot / 2; root.style.setProperty('--dock', 1 + tot / (root.offsetWidth || 1)); it.forEach((e, i) => { e.style.transform = `translateX(${run + ex[i] / 2}px) scale(${sc[i]})`; run += ex[i]; }); }); };
    const meas = () => { const l = root.getBoundingClientRect().left; cx = it.map((e) => l + e.offsetLeft + e.offsetWidth / 2); w = it.map((e) => e.offsetWidth); };
    const at = (e) => { if (!cx.length) meas(); sp.forEach((s, i) => { const k = clamp(1 - Math.abs(e.clientX - cx[i]) / reach, 0, 1); s.to(1 + (max - 1) * k * k * (3 - 2 * k)); }); }, off = () => { cx = []; sp.forEach((s) => s.to(1)); };
    root.style.touchAction = 'pan-y'; it.forEach((e) => { e.style.transformOrigin = '50% 100%'; }); root.addEventListener('pointerenter', meas); root.addEventListener('pointerdown', at); root.addEventListener('pointermove', at); root.addEventListener('pointerleave', off); root.addEventListener('pointercancel', off);
  }

  /* Reveal on scroll, queued so items that enter together arrive one after another. Content stays visible without JS. */
  function reveal(els, { y = 22, gap = 70 } = {}) {
    let next = 0; els = [...els]; if (reduced.matches) return; els.forEach((e) => { e.style.opacity = 0; });
    return seen(els, (e) => { const now = performance.now(), at = Math.max(now, next); next = at + gap; setTimeout(() => S(1, (v) => { e.style.translate = v ? `0 ${v * y}px` : ''; e.style.opacity = clamp(1 - v, 0, 1); }, 1, 0.6, 0.001).to(0), at - now); }, { threshold: 0.12 });
  }

  /* Masked headline: words rise out of a line mask. Keep for one headline per page. */
  function split(el, { gap = 45, auto = true } = {}) {
    const txt = el.textContent.trim(); const v = mk('k-split'); v.ariaHidden = 'true'; const sr = mk('k-sr'); sr.textContent = txt;
    v.innerHTML = txt.split(/\s+/).map(() => '<span class="k-mask"><span></span></span>').join(' '); const w = qa(v, '.k-mask>span'); txt.split(/\s+/).forEach((t, i) => { w[i].textContent = t; }); el.replaceChildren(sr, v);
    const play = () => w.forEach((s, i) => { const p = S(1, (k) => { s.style.transform = k ? `translateY(${k * 110}%) rotate(${k * 5}deg)` : ''; }, 0.95, 0.75, 0.001); p.set(1); setTimeout(() => p.to(0), i * gap); });
    if (!reduced.matches && auto) { w.forEach((s) => { s.style.transform = 'translateY(110%)'; }); seen(el, play); } return { play };
  }

  /* Scroll progress 0..1 while el crosses the screen. fn must only write transform / opacity / clip-path. from,to = viewport fractions. */
  function scrub(el, fn, { from = 1, to = 0, smooth = true } = {}) {
    let top = 0, h = 0, on = false; const ac = new AbortController(), s = S(0, fn, 1, 0.22, 0.0005); const meas = () => { let y = 0, n = el; while (n) { y += n.offsetTop; n = n.offsetParent; } top = y; h = el.offsetHeight; upd(true); };
    const upd = (jump) => { const a = top - innerHeight * from, b = top + h - innerHeight * to, p = clamp((scrollY - a) / (b - a || 1), 0, 1); smooth && jump !== true && !reduced.matches ? s.target !== p && s.to(p) : s.set(p); };
    const io = new IntersectionObserver(([e]) => { on = e.isIntersecting; upd(); }, { rootMargin: '20%' }); io.observe(el); const ro = new ResizeObserver(meas); ro.observe(document.body); addEventListener('scroll', () => on && upd(), { passive: true, signal: ac.signal }); meas();
    return { destroy() { ac.abort(); io.disconnect(); ro.disconnect(); s.stop(); } };
  }

  /* Stacking cards: children are position:sticky; each one sinks back as the next covers it. */
  function stack(root, { shrink = 0.06 } = {}) { const c = [...root.children], ds = c.slice(1).map((n, i) => { const wrap = c[i].firstElementChild; return scrub(n, (p) => { const k = clamp(p * 2, 0, 1); wrap.style.transform = `scale(${1 - shrink * k})`; wrap.style.setProperty('--dim', k); }, { from: 1, to: 0 }); }); return { destroy: () => ds.forEach((d) => d.destroy()) }; }

  /* Elastic slider: the track stretches when you pull past the end. el holds .k-track > .k-fill. */
  function slider(el, { min = 0, max = 100, step = 1, value: start = 50, onChange } = {}) {
    let value = NaN;
    const tr = q(el, '.k-track'), fi = q(el, '.k-fill'); let r; el.setAttribute('role', 'slider'); el.tabIndex = 0; el.ariaValueMin = min; el.ariaValueMax = max;
    const F = S(0, (v) => { fi.style.transform = `scaleX(${clamp(v, 0, 1)})`; }, 1, 0.2, 0.0005), O = S(0, (v) => { const k = Math.abs(v) / (el.offsetWidth || 1); tr.style.transformOrigin = v > 0 ? '0 50%' : '100% 50%'; tr.style.transform = v ? `scale(${1 + k},${1 - k * 1.6})` : ''; }, 0.55, 0.4);
    const set = (v, quiet) => { v = clamp(Math.round((v - min) / step) * step + min, min, max); if (v !== value && !quiet) onChange?.(v); value = v; el.ariaValueNow = v; F.to((v - min) / (max - min)); }, at = (x) => { const u = (x - r.left) / r.width; set(min + clamp(u, 0, 1) * (max - min)); const o = u < 0 ? u * r.width : u > 1 ? (u - 1) * r.width : 0; O.set(Math.sign(o) * rubber(Math.abs(o), 90, 0.4)); };
    el.addEventListener('pointerdown', (e) => { r = el.getBoundingClientRect(); at(e.clientX); }); drag(el, { axis: 'x', threshold: 2, move: (g) => at(g.x), end: () => O.to(0) });
    el.addEventListener('keydown', (e) => { const d = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (d) { e.preventDefault(); set(value + d * step); } }); set(start, true); return { set };
  }

  /* Swipe row: el holds .k-front over an action. Short swipe parks it open, long swipe commits. Give the action a real button too. */
  function swipeRow(el, { open = 84, onCommit } = {}) {
    const f = q(el, '.k-front'); let x = 0, x0 = 0, armed = false; const s = S(0, (v) => { x = v; f.style.transform = `translateX(${v}px)`; el.style.setProperty('--pull', clamp(-v / open, 0, 1)); }, 0.85, 0.38, 0.2);
    drag(f, { axis: 'x', start: () => { x0 = x; }, move: (g) => { const v = x0 + g.dx, W = el.offsetWidth; s.set(v > 0 ? rubber(v, W) : v); const a = -v > W * 0.55; if (a !== armed) { armed = a; haptic(8); el.toggleAttribute('data-armed', a); } },
      end: (g) => { if (armed) { armed = false; s.to(-el.offsetWidth * 1.1, { damping: 1, response: 0.28, velocity: g.vx, done: () => onCommit?.(el) }); } else s.to(x + project(g.vx) < -open / 2 ? -open : 0, { damping: 0.85, response: 0.38, velocity: g.vx }); } }); return { close: () => s.to(0) };
  }

  /* Toast stack: newest in front, older ones tuck behind; swipe down to dismiss. */
  let tray; const toasts = [];
  function toast(text, { ms = 3600 } = {}) {
    tray ??= document.body.appendChild(Object.assign(mk('k-tray', 'div'), { role: 'status' })); const t = mk('k-toast', 'div'); t.textContent = text; tray.append(t); let y = 0, d = 0;
    const put = () => { t.style.transform = `translateY(${y - d * 12}px) scale(${1 - d * 0.05})`; t.style.opacity = clamp(3 - d, 0, 1); }; const Y = S(90, (v) => { y = v; put(); }, 0.8, 0.42, 0.2), D = S(0, (v) => { d = v; put(); }, 0.85, 0.4, 0.002); const o = { D };
    const lay = () => toasts.forEach((k, i) => k.D.to(toasts.length - 1 - i)); const close = (v = 0) => { const i = toasts.indexOf(o); if (i < 0) return; toasts.splice(i, 1); lay(); Y.to(110, { damping: 1, response: 0.3, velocity: v, done: () => t.remove() }); };
    drag(t, { axis: 'y', move: (g) => Y.set(g.dy > 0 ? g.dy : -rubber(-g.dy, 60)), end: (g) => (g.dy + project(g.vy) > 50 ? close(g.vy) : Y.to(0, { velocity: g.vy })) }); toasts.push(o); lay(); Y.set(90); Y.to(0); setTimeout(close, ms); return { close };
  }

  /* Fly to bag: a copy of the picture arcs into the target, and the target bumps when it lands. */
  function fly(from, target, { onLand } = {}) {
    const a = from.getBoundingClientRect(), b = target.getBoundingClientRect(), bump = () => { onLand?.(); if (!reduced.matches) S(1, (v) => { target.style.scale = v; }, 0.45, 0.34, 0.001).to(1, { velocity: 5 }); }; if (reduced.matches) return bump();
    const c = from.cloneNode(true); c.removeAttribute('id'); c.ariaHidden = 'true'; Object.assign(c.style, { position: 'fixed', left: a.left + 'px', top: a.top + 'px', width: a.width + 'px', height: a.height + 'px', margin: 0, zIndex: 9999, pointerEvents: 'none' }); document.body.append(c);
    const dx = b.left + b.width / 2 - a.left - a.width / 2, dy = b.top + b.height / 2 - a.top - a.height / 2, k = Math.max(0.08, 22 / a.width), up = Math.min(140, 60 + Math.abs(dx) * 0.2);
    S(0, (t) => { t = clamp(t, 0, 1); c.style.transform = `translate(${dx * t}px,${dy * t - Math.sin(t * Math.PI) * up}px) scale(${lerp(1, k, t)}) rotate(${Math.sign(dx) * t * 14}deg)`; c.style.opacity = t > 0.9 ? (1 - t) * 10 : 1; }, 1, 0.62, 0.004).to(1, { done: () => { c.remove(); bump(); } });
  }

  /* Marquee that speeds up and leans with scroll speed. Pauses off screen and on hover or focus. el holds one .k-run. */
  function marquee(el, { speed = 46, boost = 5 } = {}) {
    const run = q(el, '.k-run'), copies = Math.max(1, Math.ceil(el.offsetWidth / (run.offsetWidth || 1))); for (let i = 0; i < copies; i++) { const c = run.cloneNode(true); c.ariaHidden = 'true'; c.inert = true; el.append(c); } if (reduced.matches) return { destroy() {} };
    let x = 0, on = false, hov = false, r = 0, l = 0, ly = scrollY, v = 0, W = run.offsetWidth; const all = [...el.children], ro = new ResizeObserver(() => { W = run.offsetWidth; }); ro.observe(run);
    const loop = (t) => { const dt = Math.min(0.05, (t - l) / 1000); l = t; const sv = (scrollY - ly) / (dt || 0.016); ly = scrollY; v += (clamp(sv / 900, -1, 1) - v) * Math.min(1, dt * 7); if (!hov) x = (x + speed * (1 + Math.abs(v) * boost) * dt) % W; const tr = `translateX(${-x}px) skewX(${-v * 9}deg)`; for (const c of all) c.style.transform = tr; r = on ? requestAnimationFrame(loop) : 0; };
    const io = new IntersectionObserver(([e]) => { on = e.isIntersecting; if (on && !r) { l = performance.now(); ly = scrollY; r = requestAnimationFrame(loop); } }); io.observe(el); el.addEventListener('pointerenter', (e) => { hov = e.pointerType === 'mouse'; }); el.addEventListener('pointerleave', () => { hov = false; }); el.addEventListener('focusin', () => { hov = true; }); el.addEventListener('focusout', () => { hov = false; });
    return { destroy() { on = false; io.disconnect(); ro.disconnect(); } };
  }

  /* Scramble: letters settle left to right. Short labels only. */
  function scramble(el, text, { ms = 600, set = 'abcdefghkmnoprstuvxyz' } = {}) { el.ariaLabel = text; if (reduced.matches) { el.textContent = text; return; } const t0 = performance.now(), id = (el._scr = (el._scr || 0) + 1); const f = (t) => { if (id !== el._scr) return; const p = clamp((t - t0) / ms, 0, 1), n = Math.floor(p * text.length); el.textContent = text.slice(0, n) + [...text.slice(n)].map((c) => (c === ' ' ? ' ' : set[(Math.random() * set.length) | 0])).join(''); if (p < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); }

  /* Accordion: children hold a button[aria-expanded] then a .k-body[hidden]. Neighbours glide, the body unrolls; no height animation. */
  function accordion(root, { single = true } = {}) {
    const it = [...root.children]; const toggle = (n) => { const b = q(n, '.k-body'), was = !b.hidden; flip(root, () => { it.forEach((m) => { if (m === n || single) { q(m, '.k-body').hidden = m === n ? was : true; q(m, 'button').ariaExpanded = String(m === n && !was); } }); }, { damping: 1, response: 0.4 });
      if (!was) S(1, (v) => { b.style.clipPath = v ? `inset(0 0 ${v * 100}% 0)` : ''; b.style.opacity = clamp(1.3 - v * 1.3, 0, 1); }, 1, 0.42, 0.002).to(0); }; it.forEach((n) => q(n, 'button').addEventListener('click', () => toggle(n)));
  }

  /* Slide to commit: el holds .k-knob and .k-hint. Enter also works. */
  function slideCommit(el, onDone) {
    const k = q(el, '.k-knob'), h = q(el, '.k-hint'); let x = 0, ok = false; const max = () => el.clientWidth - k.offsetWidth - 2 * k.offsetLeft, s = S(0, (v) => { x = v; k.style.transform = `translateX(${v}px)`; h.style.opacity = clamp(1 - (v / max()) * 1.6, 0, 1); el.style.setProperty('--p', clamp(v / max(), 0, 1)); }, 0.7, 0.4, 0.2);
    const fin = (v) => { ok = true; s.to(max(), { damping: 1, response: 0.25, ...(v ? { velocity: v } : {}) }); haptic(16); onDone?.(); }; drag(k, { axis: 'x', threshold: 2, move: (g) => !ok && s.set(clamp(g.dx, -6, max())), end: (g) => { if (!ok) x + project(g.vx) * 0.25 > max() * 0.85 ? fin(g.vx) : s.to(0, { damping: 0.7, response: 0.4, velocity: g.vx }); } });
    k.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !ok) { e.preventDefault(); fin(); } }); return { reset: () => { ok = false; s.to(0); } };
  }

  /* Before/after wipe: el holds two stacked layers, the second is .k-after, plus an optional .k-bar. */
  function compare(el, { value = 0.5 } = {}) {
    const a = q(el, '.k-after'), b = q(el, '.k-bar'); let r; el.setAttribute('role', 'slider'); el.tabIndex = 0; el.ariaValueMin = 0; el.ariaValueMax = 100; const s = S(value, (v) => { v = clamp(v, 0, 1); a.style.clipPath = `inset(0 0 0 ${v * 100}%)`; if (b) b.style.transform = `translateX(${v * el.offsetWidth}px)`; el.ariaValueNow = Math.round(v * 100); }, 0.9, 0.3, 0.0005); s.set(value); new ResizeObserver(() => s.onChange(s.value)).observe(el);
    el.addEventListener('pointerdown', (e) => { r = el.getBoundingClientRect(); s.to((e.clientX - r.left) / r.width); }); drag(el, { axis: 'x', threshold: 3, move: (g) => s.set(clamp((g.x - r.left) / r.width, 0, 1)) }); el.addEventListener('keydown', (e) => { const d = { ArrowRight: 0.05, ArrowLeft: -0.05 }[e.key]; if (d) { e.preventDefault(); s.to(clamp(s.target + d, 0, 1)); } });
  }

  /* Circle reveal for a theme or page change, growing from the click point. Falls back to an instant change. */
  function circle(e, change) { if (!document.startViewTransition || reduced.matches) return change(); const x = e.clientX || innerWidth / 2, y = e.clientY || 0, R = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)); document.documentElement.classList.add('k-circle'); const v = document.startViewTransition(change); v.ready.then(() => document.documentElement.animate({ clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${R}px at ${x}px ${y}px)`] }, { duration: 520, easing: 'cubic-bezier(.3,0,.1,1)', pseudoElement: '::view-transition-new(root)' })).catch(() => {}); v.finished.finally(() => document.documentElement.classList.remove('k-circle')); }

  window.Kit = { Spring, project, rubber, clamp, lerp, drag, press, hold, haptic, glass, reduced, magnetic, tilt, spotlight, tabs, toggle, progress, menu, search, skeleton, sheet, flip, morph, island, odometer, deck, dock, reveal, split, scrub, stack, slider, swipeRow, toast, fly, marquee, scramble, accordion, slideCommit, compare, circle };
})();
