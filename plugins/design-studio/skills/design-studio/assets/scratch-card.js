/* Design Studio scratch card: Kit.scratch(el, options). Load motion-kit.js and motion-kit.css first.
   Markup: <div class="k-scratch"> the prize </div>, with a width, height and border-radius in CSS. The prize is any HTML.
   Options: label, brush (px), threshold (0-1, then the rest clears by itself), foil [light, dark, print], hover, crumbs, sound,
   onProgress(0-1), onReveal(). Returns { reveal, reset, destroy, sound(on) }.
   The prize stays hidden from the keyboard and screen readers until it is revealed; a "Reveal" button appears on focus.
   Decide the real prize on the server: anything in the page can be read before scratching. */
(() => {
  const K = window.Kit, { clamp, haptic, reduced } = K, TAU = Math.PI * 2, rnd = (a = 1, b = 0) => b + Math.random() * (a - b);
  K.scratch = function scratch(el, { label = 'Scratch here', brush = 20, threshold = 0.55, foil = ['#e3e5e8', '#a9adb4', '#7d828b'], hover = false, crumbs = true, sound = false, onProgress, onReveal } = {}) {
    const ac = new AbortController(), on = (t, k, f, o) => t.addEventListener(k, f, { signal: ac.signal, ...o });
    const prize = document.createElement('div'); prize.className = 'k-prize'; prize.append(...el.childNodes);
    const cv = document.createElement('canvas'), dust = document.createElement('canvas'), btn = document.createElement('button'), live = document.createElement('span');
    cv.className = 'k-foil'; dust.className = 'k-dust'; cv.ariaHidden = dust.ariaHidden = 'true'; btn.type = 'button'; btn.className = 'k-reveal'; btn.textContent = 'Reveal without scratching';
    live.className = 'k-live'; live.setAttribute('role', 'status'); el.append(prize, cv, dust, btn, live);
    const c = cv.getContext('2d'), d = dust.getContext('2d'), sheet = document.createElement('canvas'), hole = document.createElement('canvas'), sx = sheet.getContext('2d'), hx = hole.getContext('2d');
    let PAD = 0, FALL = 0, W = 0, H = 0, D = 1, grid, cols, rows, cleared = 0, state = 'covered', dirty = true, raf = 0, prev = 0, light = -0.4, lightTo = 0.35, bits = [], last = null, wipe = null, carry = 0, tips = [];

    /* A worn-coin tip: a rough edge with gaps inside, so one pass leaves streaks and specks and a second pass cleans them. */
    const makeTips = () => { tips = Array.from({ length: 6 }, () => { const s = Math.ceil(brush * 2.4 * D), t = document.createElement('canvas'); t.width = t.height = s; const x = t.getContext('2d'); x.translate(s / 2, s / 2);
      x.beginPath(); for (let i = 0; i <= 26; i++) { const a = i / 26 * TAU, r = brush * D * rnd(1.06, .84); x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill();
      x.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 26; i++) { const a = rnd(TAU), r = Math.sqrt(Math.random()) * brush * D; x.beginPath(); x.ellipse(Math.cos(a) * r, Math.sin(a) * r, rnd(3.4, .8) * D, rnd(1.4, .5) * D, rnd(TAU), 0, TAU); x.fill(); } return t; }); };

    const paint = () => { // the printed foil, drawn once per size
      const g = sx.createLinearGradient(0, 0, W * .7, H); g.addColorStop(0, foil[0]); g.addColorStop(.5, foil[1]); g.addColorStop(1, foil[0]);
      sx.setTransform(D, 0, 0, D, 0, 0); sx.fillStyle = g; sx.fillRect(0, 0, W, H);
      sx.lineWidth = .7; for (let i = 0; i < H * 1.6; i++) { const y = rnd(H), x = rnd(W, -40); sx.strokeStyle = Math.random() > .5 ? '#ffffff24' : '#00000012'; sx.beginPath(); sx.moveTo(x, y); sx.lineTo(x + rnd(W * .5, 20), y); sx.stroke(); }
      const f = Math.min(H * .16, W * .075), font = `700 ${f}px ${getComputedStyle(el).fontFamily}`; sx.font = font; sx.textAlign = 'center'; sx.textBaseline = 'middle';
      const lw = label ? sx.measureText(label).width + f * 1.6 : 0; // fine wave print, kept clear of the label
      sx.save(); sx.beginPath(); sx.rect(0, 0, W, H); if (label) sx.roundRect(W / 2 - lw / 2, H / 2 - f, lw, f * 2, f); sx.clip('evenodd'); sx.globalAlpha = .34; sx.strokeStyle = foil[2]; sx.lineWidth = .8;
      for (let k = -2; k < H / 7 + 2; k++) { sx.beginPath(); for (let x = 0; x <= W; x += 4) sx.lineTo(x, k * 7 + Math.sin(x / 23 + k * .55) * 5 + Math.sin(x / 61) * 4); sx.stroke(); } sx.restore();
      if (label) { sx.fillStyle = '#ffffffa0'; sx.fillText(label, W / 2, H / 2 + 1); sx.fillStyle = foil[2]; sx.filter = 'brightness(.62)'; sx.fillText(label, W / 2, H / 2); sx.filter = 'none'; }
    };
    const size = () => {
      const w = el.clientWidth, h = el.clientHeight; if (!w || !h || (w === W && h === H)) return; const old = W ? Object.assign(document.createElement('canvas'), { width: hole.width, height: hole.height }) : null; old?.getContext('2d').drawImage(hole, 0, 0);
      W = w; H = h; D = Math.min(2, devicePixelRatio || 1); dust.style.display = 'none'; // room for falling rubbings, never wider or taller than the page itself
      const b = el.getBoundingClientRect(), page = document.documentElement; PAD = clamp(Math.min(b.left, page.clientWidth - b.right, b.top + scrollY), 0, 70); FALL = clamp(Math.max(page.scrollHeight, innerHeight) - b.bottom - scrollY, 0, 260); dust.style.display = '';
      for (const q of [cv, sheet, hole]) { q.width = W * D; q.height = H * D; } dust.width = (W + PAD * 2) * D; dust.height = (H + PAD + FALL) * D;
      Object.assign(dust.style, { left: -PAD + 'px', top: -PAD + 'px', width: W + PAD * 2 + 'px', height: H + PAD + FALL + 'px' }); if (old) hx.drawImage(old, 0, 0, hole.width, hole.height); else { cols = 40; rows = Math.max(8, Math.round(40 * H / W)); grid = new Uint8Array(cols * rows); }
      makeTips(); paint(); wake();
    };

    const stamp = (x, y) => { const t = tips[Math.random() * 6 | 0]; hx.setTransform(1, 0, 0, 1, x * D, y * D); hx.rotate(rnd(TAU)); hx.drawImage(t, -t.width / 2, -t.height / 2); };
    const mark = (x, y) => { let fresh = 0; const cw = W / cols, ch = H / rows, r = brush * .92; for (let j = Math.max(0, (y - r) / ch | 0); j <= Math.min(rows - 1, (y + r) / ch | 0); j++) for (let i = Math.max(0, (x - r) / cw | 0); i <= Math.min(cols - 1, (x + r) / cw | 0); i++) if (!grid[j * cols + i] && Math.hypot((i + .5) * cw - x, (j + .5) * ch - y) < r) { grid[j * cols + i] = 1; fresh++; } cleared += fresh; return fresh; };
    const bit = (x, y, vx, vy, free) => { if (!crumbs || reduced.matches) return; if (bits.length > 170) bits.splice(bits.findIndex((b) => !b.free), 1); bits.push({ x, y, vx, vy, a: rnd(TAU), w: rnd(26, -26), l: rnd(5.5, 1.6), t: rnd(1.9, .9), k: rnd(.9, -.9), dark: Math.random() > .45, free, gone: 1 }); };

    const rub = (x, y) => {
      const a = last || { x, y }, dx = x - a.x, dy = y - a.y, len = Math.hypot(dx, dy), n = Math.max(1, Math.ceil(len / (brush * .62))), ux = len ? dx / len : 0, uy = len ? dy / len : 0; let fresh = 0;
      for (let i = last ? 1 : 0; i <= n; i++) { const px = a.x + dx * i / n, py = a.y + dy * i / n; stamp(px, py); fresh += mark(px, py); }
      carry += fresh * .42; while (carry > 1) { carry--; const s = Math.random() > .5 ? 1 : -1, o = brush * rnd(1, .55), v = rnd(170, 40); bit(x - uy * o * s + ux * brush * .5, y + ux * o * s + uy * brush * .5, (ux - uy * s * .8) * v, (uy + ux * s * .8) * v); }
      for (const b of bits) if (!b.free) { const bx = b.x - x, by = b.y - y, q = Math.hypot(bx, by) || 1; if (q < brush * 1.05) { b.vx += bx / q * 60 + ux * 130; b.vy += by / q * 60 + uy * 130; b.w = rnd(20, -20); } } // the coin pushes loose rubbings along
      last = { x, y }; noise(len); if (fresh) { haptic(3); onProgress?.(cleared / grid.length); } if (state === 'covered' && cleared / grid.length >= threshold) finish(x, y); wake();
    };

    /* The rest lets go: a torn edge runs out from where you stopped and throws off rubbings as it goes. */
    const finish = (x = W / 2, y = H / 2) => { if (state !== 'covered') return; state = 'clearing'; haptic(16); hush();
      if (reduced.matches) { cv.style.transition = 'opacity .25s'; cv.style.opacity = 0; setTimeout(done, 250); return; }
      wipe = { x, y, p: 0, r: 0, max: Math.max(...[[0, 0], [W, 0], [0, H], [W, H]].map(([i, j]) => Math.hypot(i - x, j - y))) + 24, e: Array.from({ length: 72 }, () => rnd(1, -1)) };
      for (const b of bits) { b.free = true; b.vx += (b.x - x) * rnd(1.6, .4); b.vy += (b.y - y) * .8 - rnd(170, 40); } wake(); };
    const done = () => { if (state !== 'clearing') return; state = 'open'; const had = el.contains(document.activeElement); prize.inert = false; el.classList.add('is-open'); btn.hidden = true; if (had) { prize.tabIndex = -1; prize.focus({ preventScroll: true }); } live.textContent = 'Revealed: ' + prize.innerText.replace(/\s+/g, ' ').trim(); cv.style.pointerEvents = 'none'; onProgress?.(1); onReveal?.(); };

    const frame = (t) => { raf = 0; const dt = Math.min(.032, (t - prev) / 1000 || .016); prev = t; let again = false;
      const dl = lightTo - light; if (Math.abs(dl) > .002) { light += dl * (1 - Math.exp(-dt * 7)); dirty = again = true; }
      if (wipe) { wipe.p = Math.min(1, wipe.p + dt / .62); const r0 = wipe.r, e = wipe.p, r = wipe.r = wipe.max * (e * e * (3 - 2 * e)); hx.setTransform(D, 0, 0, D, 0, 0); hx.beginPath(); wipe.e.forEach((q, i) => { const a = i / 72 * TAU, R = Math.max(0, r + q * Math.min(11, r * .2)); hx.lineTo(wipe.x + Math.cos(a) * R, wipe.y + Math.sin(a) * R); }); hx.fill();
        for (let i = 0; i < 9; i++) { const a = rnd(TAU), x = wipe.x + Math.cos(a) * rnd(r, r0), y = wipe.y + Math.sin(a) * rnd(r, r0); if (x < 0 || y < 0 || x > W || y > H || grid[Math.min(rows - 1, y / H * rows | 0) * cols + Math.min(cols - 1, x / W * cols | 0)]) continue; bit(x, y, Math.cos(a) * rnd(190, 40), Math.sin(a) * 90 - rnd(150, 30), true); }
        dirty = again = true; if (wipe.p === 1) { wipe = null; hx.setTransform(1, 0, 0, 1, 0, 0); hx.fillRect(0, 0, hole.width, hole.height); done(); } }
      if (dirty) { dirty = false; c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, cv.width, cv.height);
        if (state !== 'open') { c.drawImage(sheet, 0, 0); const w = cv.width, m = light * w * 1.3, g = c.createLinearGradient(m - w * .1, 0, m + w * .42, cv.height * .9); // light bands slide with the pointer
          for (const [p, q] of [[0, 0], [.28, .5], [.36, .12], [.44, .72], [.52, .1], [.7, .3], [1, 0]]) g.addColorStop(p, `rgba(255,255,255,${q})`); c.fillStyle = g; c.fillRect(0, 0, w, cv.height); c.globalCompositeOperation = 'destination-out'; c.drawImage(hole, 0, 0); } }
      if (bits.length || dust._used) { d.setTransform(1, 0, 0, 1, 0, 0); d.clearRect(0, 0, dust.width, dust.height); dust._used = bits.length > 0; d.lineCap = 'round';
        bits = bits.filter((b) => { const moving = b.free || Math.abs(b.vx) + Math.abs(b.vy) > 3; if (moving) { again = true; if (b.free) { b.vy += 1150 * dt; b.vx *= Math.exp(-dt * 1.4); b.vx += Math.sin(b.a) * 14; } else { const f = Math.exp(-dt * 11); b.vx *= f; b.vy *= f; b.w *= f; } b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.w * dt; }
          if (!b.free && (b.x < 0 || b.x > W || b.y < 0 || b.y > H)) { b.free = true; again = true; } if (b.free && b.y > H + FALL * .35) b.gone -= dt * 4; if (b.gone <= 0 || b.y > H + FALL) return false;
          const co = Math.cos(b.a), si = Math.sin(b.a), l = b.l; d.globalAlpha = b.gone; d.setTransform(D * co, D * si, -D * si, D * co, (b.x + PAD) * D, (b.y + PAD) * D); d.lineWidth = b.t; d.strokeStyle = '#0000002e'; d.beginPath(); d.moveTo(-l, 1.3); d.quadraticCurveTo(0, b.k * l * 2 + 1.3, l, 1.3); d.stroke(); d.strokeStyle = b.dark ? foil[2] : foil[0]; d.beginPath(); d.moveTo(-l, 0); d.quadraticCurveTo(0, b.k * l * 2, l, 0); d.stroke(); return true; }); d.globalAlpha = 1; }
      if (again) wake(); };
    const wake = () => { dirty = true; if (!raf) raf = requestAnimationFrame(frame); };

    /* Rubbing sound made on the spot from noise, so no sound file is loaded. Starts only after a touch. */
    let au, gain, tone, quiet; const noise = (len) => { if (!sound || reduced.matches) return; if (!au) { au = new AudioContext(); const b = au.createBuffer(1, au.sampleRate, au.sampleRate), q = b.getChannelData(0); for (let i = 0; i < q.length; i++) q[i] = rnd(1, -1) * (Math.random() > .82 ? 1 : .35); const s = au.createBufferSource(); s.buffer = b; s.loop = true; tone = au.createBiquadFilter(); tone.type = 'bandpass'; tone.Q.value = .8; gain = au.createGain(); gain.gain.value = 0; s.connect(tone).connect(gain).connect(au.destination); s.start(); }
      const v = clamp(len / 26, 0, 1); gain.gain.setTargetAtTime(.02 + v * .1, au.currentTime, .015); tone.frequency.setTargetAtTime(1700 + v * 2300, au.currentTime, .03); clearTimeout(quiet); quiet = setTimeout(hush, 60); };
    const hush = () => gain?.gain.setTargetAtTime(0, au.currentTime, .03);

    let id = null, box; const at = (e) => ({ x: (e.clientX - box.left) * W / box.width, y: (e.clientY - box.top) * H / box.height });
    const move = (e) => { if (state === 'covered') { box = cv.getBoundingClientRect(); const p = at(e); lightTo = clamp(p.x / W, 0, 1); if (id === e.pointerId || (hover && e.pointerType === 'mouse')) for (const q of e.getCoalescedEvents?.().length ? e.getCoalescedEvents() : [e]) { const g = at(q); if (state === 'covered') rub(g.x, g.y); } else wake(); } };
    on(cv, 'pointerdown', (e) => { if (e.button || id !== null || state !== 'covered') return; id = e.pointerId; cv.setPointerCapture(id); box = cv.getBoundingClientRect(); last = null; const p = at(e); rub(p.x, p.y); });
    on(cv, 'pointermove', move); on(cv, 'pointerleave', () => { if (id === null) last = null; }); for (const k of ['pointerup', 'pointercancel']) on(cv, k, (e) => { if (e.pointerId === id) { id = null; last = null; hush(); } });
    on(btn, 'click', () => finish()); const ro = new ResizeObserver(size); ro.observe(el);
    const reset = () => { state = 'covered'; cleared = 0; grid?.fill(0); hx.setTransform(1, 0, 0, 1, 0, 0); hx.clearRect(0, 0, hole.width, hole.height); wipe = last = null; bits.forEach((b) => (b.free = true)); prize.inert = true; btn.hidden = false; live.textContent = ''; el.classList.remove('is-open'); cv.style.pointerEvents = ''; light = -.4; lightTo = .35; onProgress?.(0);
      if (!reduced.matches && W) cv.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: 'ease-out' }); cv.style.opacity = 1; wake(); };
    reset(); size(); document.fonts?.ready.then(() => { if (!ac.signal.aborted && W) { paint(); wake(); } });
    return { reveal: () => finish(), reset, sound: (v) => { sound = v; if (!v) hush(); }, destroy() { ac.abort(); ro.disconnect(); cancelAnimationFrame(raf); clearTimeout(quiet); au?.close(); el.replaceChildren(...prize.childNodes); } };
  };
})();
