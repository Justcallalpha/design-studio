// Virtual clock. Runs before page scripts in every frame; the recorder calls __step(ms).
(() => {
  let now = 0, id = 1; const raf0 = window.requestAnimationFrame.bind(window), timers = new Map(); let rafs = new Map();
  const epoch = 1767225600000;
  performance.now = () => now; const D = Date;
  window.Date = class extends D { constructor(...a) { a.length ? super(...a) : super(epoch + now); } static now() { return epoch + now; } };
  window.requestAnimationFrame = (f) => { rafs.set(++id, f); return id; };
  window.cancelAnimationFrame = (i) => rafs.delete(i);
  window.setTimeout = (f, ms = 0, ...a) => { timers.set(++id, { at: now + Math.max(0, ms || 0), f, a }); return id; };
  window.setInterval = (f, ms = 0, ...a) => { timers.set(++id, { at: now + Math.max(1, ms), f, a, every: Math.max(1, ms) }); return id; };
  window.clearTimeout = window.clearInterval = (i) => timers.delete(i);
  const known = new WeakSet();
  const anims = (dt) => { for (const a of document.getAnimations()) {
    try {
      if (!known.has(a)) { known.add(a); if (a.playState === 'finished') continue; a.pause(); a.currentTime = 0; }
      if (a.playState !== 'paused') continue;
      const end = a.effect.getComputedTiming().endTime, t = +a.currentTime + dt * (a.playbackRate || 1);
      if (t >= end) a.finish(); else a.currentTime = t;
    } catch (e) { console.error('clock', e.message); }
  } };
  window.__settle = (n = 2) => new Promise((r) => { const f = () => (n-- > 0 ? raf0(f) : r()); f(); });
  window.__step = (ms, sub = 4) => { for (let i = 0; i < sub; i++) { now += ms / sub;
    for (const [k, t] of [...timers].sort((a, b) => a[1].at - b[1].at)) if (t.at <= now && timers.has(k)) { if (t.every) t.at += t.every; else timers.delete(k); t.f(...t.a); }
    const q = rafs; rafs = new Map(); for (const f of q.values()) f(now);
    anims(ms / sub); } };
})();
