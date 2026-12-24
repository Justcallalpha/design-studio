/* The ground of a film without footage: soft, slowly moving light on one dark colour, for big words, panels and solid objects. No scenes here: those belong to the cinema-mode skill. */
window.scene = (canvas, name, o = {}) => {
  const W = canvas.width, H = canvas.height, c = canvas.getContext('2d'), rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k));
  const dark = rgb(o.dark || '#101014'), light = rgb(o.light || '#f0ece4'), glow = o.mono ? light : mix(light, rgb(o.accent || o.light || '#f0ece4'), .45);
  const grain = document.createElement('canvas'); grain.width = grain.height = 256; const g = grain.getContext('2d'), d = g.createImageData(256, 256);
  for (let i = 0; i < 65536; i++) { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453, v = s - Math.floor(s); d.data.set([255 * (v > .5), 255 * (v > .5), 255 * (v > .5), 9 * Math.abs(v - .5) * 2], i * 4); }   // breaks the bands of a soft gradient
  g.putImageData(d, 0, 0); const tile = c.createPattern(grain, 'repeat');
  return t => {
    const x = W * (.42 + .16 * Math.sin(t * .35)), y = H * (.34 + .07 * Math.cos(t * .27)), q = c.createRadialGradient(x, y, 0, x, y, H * .72), at = k => `rgb(${mix(dark, glow, k)})`;
    q.addColorStop(0, at(.2)); q.addColorStop(.45, at(.09)); q.addColorStop(1, at(0)); c.fillStyle = q; c.fillRect(0, 0, W, H); c.fillStyle = tile; c.fillRect(0, 0, W, H);
  };
};
