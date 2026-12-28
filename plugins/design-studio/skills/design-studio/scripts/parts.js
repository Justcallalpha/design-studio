/* Ready parts for films drawn on a canvas (parts.js) in six groups. Copy it into the project, load the fonts, draw with a 2D context c.
   See them:   python parts.py show sheet.jpg            one picture of every example
   Copy one:   python parts.py code leader               the working call (parts_examples.js)
   PARTS.stand   words on four corners with bend and solid side, wave of colour through the letters, crumble, square join, pixel figures, tiled walls, moon, halftone, voxel room (needs three.js)
   PARTS.dot     the leading point with trail, landing rings and the hit on the word; dot grid, silk, glass pill, glossy solids, easing curve. One light: RAMP, measured
   PARTS.pale    living pale ground, soft words with a band of light, list wheel, panel on four corners, selection frame, pointer, clouds, laptop, planet
   PARTS.turn    one thing becomes the next: carrier (line, dot, caret), fan of pictures, search field, letters that search, phone, sideways blur
   PARTS.blocks  a word built of blocks, arcs that swing round a word, lamp, glass pane
   PARTS.wall    solid letters, shatter, letter walls, pinched words, lit ribbon script, words that grow along a curve, bent cards, one-frame joins. First PARTS.wall.size(w, h)
   Everything is a function of the second and of seeds: any frame can be drawn alone. fonts: PARTS.fonts([[name, url, weight], ...]) */
const PARTS = (() => {
const PIX = (() => {
const rng = seed => () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const hash = (a, b = 0) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const cv = (w, h) => { const c = document.createElement("canvas"); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
const mix = (a, b, k) => { const p = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)), A = p(a), B = p(b); return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, "0")).join(""); };
const lerp = (a, b, k) => a + (b - a) * k;

/* ---------- camera: a steady drift per second round the picture's middle (measured films drift, they do not ease here) */
function camera(c, t, {dx = 0, dy = 0, zoom = 0, deg = 0, cx = 640, cy = 360} = {}) {
  const s = 1 + zoom * t; c.translate(cx + dx * t, cy + dy * t); c.rotate(deg * t * Math.PI / 180); c.scale(s, s); c.translate(-cx, -cy);
}

/* ---------- true perspective: unit square -> quad [TL,TR,BR,BL] (homography), and its inverse */
function homog(q) {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3;
  const den = dx1 * dy2 - dx2 * dy1, g = (dx3 * dy2 - dx2 * dy3) / den, h = (dx1 * dy3 - dx3 * dy1) / den;
  const m = [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h, 1];
  const [a, b, c, d, e, f, i, j] = m, inv = [e - f * j, c * j - b, b * f - c * e, f * i - d, a - c * i, c * d - a * f, d * j - e * i, b * i - a * j, a * e - b * d];
  return {P: (u, v) => { const w = g * u + h * v + 1; return [(a * u + b * v + c) / w, (d * u + e * v + f) / w]; }, I: (x, y) => { const w = inv[6] * x + inv[7] * y + inv[8]; return [(inv[0] * x + inv[1] * y + inv[2]) / w, (inv[3] * x + inv[4] * y + inv[5]) / w]; }};
}
/* any flat picture onto four corners, pixel by pixel: real perspective, no triangle seams, no cut edges, and the
   context's shadow / filter / alpha act on the whole result. bend/bendB = sag of the top / bottom edge in px.
   img.pad = margin (source px) that lies OUTSIDE the quad (outlines). ss = samples per px (2 = smooth edges). */
function warp(c, img, quad, {bend = 0, bendB = bend, ss = 2} = {}) {
  const W = img.width, H = img.height, pad = img.pad || 0, iw = W - 2 * pad, ih = H - 2 * pad, {P, I} = homog(quad);
  const pu = pad / iw, pv = pad / ih, xs = [], ys = [];
  for (let k = 0; k <= 16; k++) for (const [u, v] of [[-pu + k / 16 * (1 + 2 * pu), -pv], [-pu + k / 16 * (1 + 2 * pu), 1 + pv], [-pu, -pv + k / 16 * (1 + 2 * pv)], [1 + pu, -pv + k / 16 * (1 + 2 * pv)]]) { const [x, y] = P(u, v); xs.push(x); ys.push(y + 4 * u * (1 - u) * lerp(bend, bendB, v)); }
  const x0 = Math.floor(Math.min(...xs)) - 1, y0 = Math.floor(Math.min(...ys)) - 1, w = Math.min(3000, Math.ceil(Math.max(...xs)) + 1 - x0), h = Math.min(3000, Math.ceil(Math.max(...ys)) + 1 - y0);
  if (w < 1 || h < 1) return;
  const src = img.getContext("2d").getImageData(0, 0, W, H).data, out = cv(w * ss, h * ss), o = out.getContext("2d"), d = o.createImageData(out.width, out.height), D = d.data;
  for (let j = 0; j < out.height; j++) for (let i = 0; i < out.width; i++) {
    const x = x0 + (i + .5) / ss, y = y0 + (j + .5) / ss; let [u, v] = I(x, y);
    if (bend || bendB) for (let n = 0; n < 3; n++) { const uu = Math.max(0, Math.min(1, u)); [u, v] = I(x, y - 4 * uu * (1 - uu) * lerp(bend, bendB, Math.max(0, Math.min(1, v)))); }
    const sx = pad + u * iw - .5, sy = pad + v * ih - .5; if (!(sx > -1 && sy > -1 && sx < W && sy < H)) continue;
    const xa = Math.floor(sx), ya = Math.floor(sy), fx = sx - xa, fy = sy - ya; let r = 0, g = 0, b = 0, a = 0;
    for (let n = 0; n < 4; n++) { const X = xa + (n & 1), Y = ya + (n >> 1); if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const p = (Y * W + X) * 4, k = (n & 1 ? fx : 1 - fx) * (n >> 1 ? fy : 1 - fy) * src[p + 3]; r += src[p] * k; g += src[p + 1] * k; b += src[p + 2] * k; a += k; }
    if (a <= 0) continue; const q = (j * out.width + i) * 4; D[q] = r / a; D[q + 1] = g / a; D[q + 2] = b / a; D[q + 3] = a;
  }
  o.putImageData(d, 0, 0); c.save(); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.drawImage(out, x0, y0, w, h); c.restore();
}
/* brightness times k with the hue kept (never mixes in white: red stays red) */
const shade = (color, k) => "#" + [1, 3, 5].map(i => Math.max(0, Math.min(255, Math.round(parseInt(color.slice(i, i + 2), 16) * k))).toString(16).padStart(2, "0")).join("");

/* ---------- a word as a flat picture cut tight to its ink (all ascenders and descenders), so the quad IS the word's outline.
   h = final height in px: drawn at 2x that, so edges stay smooth. paint(g,w,h) = one light/gradient over the whole word.
   squareDot: i with a square dot. Outlines get a margin (.pad) so their outer half is not cut off. */
const clampA = v => v < 0 ? 0 : v > 1 ? 1 : v;
function flat(text, {font = "sans-serif", weight = 800, color = "#fff", colors, outline = [], line = 5, track = 0, size = 200, h, paint, squareDot, round = 0} = {}) {
  const chars = [...(squareDot ? text.replace(/i/g, "\u0131") : text)], m = cv(1, 1).getContext("2d");
  const measure = sz => { m.font = `${weight} ${sz}px "${font}"`; const xs = []; let x = 0; for (const ch of chars) { xs.push(x); x += m.measureText(ch).width + track * sz; }
    let left = 1e9, right = -1e9, top = 1e9, bot = -1e9; chars.forEach((ch, i) => { if (ch === " ") return; const t = m.measureText(ch); left = Math.min(left, xs[i] - t.actualBoundingBoxLeft); right = Math.max(right, xs[i] + t.actualBoundingBoxRight); top = Math.min(top, -t.actualBoundingBoxAscent); bot = Math.max(bot, t.actualBoundingBoxDescent); });
    if (squareDot && text.includes("i")) top = Math.min(top, -sz * .76);
    return {xs, left, right, top, bot}; };
  if (h) { const a = measure(200); size = Math.min(700, 200 * 2 * h / (a.bot - a.top)); }
  const {xs, left, right, top, bot} = measure(size), f = m.font, pad = outline.length ? Math.ceil(size * line / 400) + 2 : 2;
  const out = cv(right - left + 2 * pad, bot - top + 2 * pad), c = out.getContext("2d"); out.pad = pad; c.font = f; c.textBaseline = "alphabetic"; c.lineJoin = "round"; c.translate(pad - left, pad - top);
  chars.forEach((ch, i) => { const col = colors ? colors(i, chars.length) : color; if (!col) return;
    if (outline.includes(i)) { c.strokeStyle = col; c.lineWidth = size * line / 200; c.beginPath(); c.strokeText(ch, xs[i], 0); }
    else { c.fillStyle = col; c.fillText(ch, xs[i], 0); if (ch === "\u0131" && squareDot) { const t = m.measureText(ch), sw = (t.actualBoundingBoxRight + t.actualBoundingBoxLeft); c.fillRect(xs[i] - t.actualBoundingBoxLeft, -size * .76, sw, size * .15); } } });
  /* round = share of the size: blur, then cut the soft edge again a little outside. Corners go round, strokes swell */
  if (round) { const b = cv(out.width, out.height), g = b.getContext("2d"); g.filter = `blur(${size * round}px)`; g.drawImage(out, 0, 0); const d = g.getImageData(0, 0, b.width, b.height), n = parseInt(color.slice(1), 16);
    for (let i = 0; i < d.data.length; i += 4) { const a = clampA((d.data[i + 3] / 255 - .42) * 5 + .5); d.data[i] = n >> 16; d.data[i + 1] = n >> 8 & 255; d.data[i + 2] = n & 255; d.data[i + 3] = a * 255; }
    c.setTransform(1, 0, 0, 1, 0, 0); c.putImageData(d, 0, 0); }
  if (paint) { c.setTransform(1, 0, 0, 1, pad, pad); c.globalCompositeOperation = "source-atop"; paint(c, out.width - 2 * pad, out.height - 2 * pad); }
  return out;
}
const tint = (img, color) => { const o = cv(img.width, img.height), c = o.getContext("2d"); c.drawImage(img, 0, 0); c.globalCompositeOperation = "source-in"; c.fillStyle = color; c.fillRect(0, 0, o.width, o.height); o.pad = img.pad; return o; };

/* ---------- a word that stands in 3D: own quad (tilt and size), bend, a solid side [dx, dy, colorNear, colorFar, shrinkRight]
   and a soft shadow [dx, dy, color, blur]. soft = edge blur px (a film letter is never razor sharp).
   Warns in the console when the quad would stretch the letters more than 7 %. */
function word(c, text, quad, o = {}) {
  const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
  const qw = (dist(quad[0], quad[1]) + dist(quad[3], quad[2])) / 2, qh = (dist(quad[0], quad[3]) + dist(quad[1], quad[2])) / 2;
  const face = o.img || flat(text, {h: qh, ...o}), {side, shadow, glow, bend = 0, alpha = 1, blur = 0, soft = .5} = o;
  if (!o.img && o.check !== false) { const k = (qw / qh) / ((face.width - 2 * face.pad) / (face.height - 2 * face.pad)); if (k < .93 || k > 1.07) console.log(`RATIO ${text} ${k.toFixed(2)}`); }
  const layer = cv(c.canvas.width * 2, c.canvas.height * 2), l = layer.getContext("2d"); l.scale(2, 2);
  if (side) { const [sx, sy, c0, c1 = c0, shrink = 1] = side, n = o.steps || Math.ceil(Math.hypot(sx, sy) / .8), xa = quad[0][0], xb = quad[1][0];
    for (let i = n; i >= 1; i--) { const k = i / n; warp(l, tint(face, mix(c0, c1, k)), quad.map(([x, y]) => { const f = lerp(1, shrink, (x - xa) / (xb - xa || 1)); return [x + sx * k * f, y + sy * k * f]; }), {bend, ss: 2}); } }
  warp(l, face, quad, {bend});
  c.save(); c.globalAlpha = alpha; c.imageSmoothingQuality = "high"; c.setTransform(1, 0, 0, 1, 0, 0);
  const m = o.matrix; if (m) c.setTransform(m);
  const put = () => c.drawImage(layer, 0, 0, c.canvas.width, c.canvas.height);
  if (shadow) { c.save(); c.shadowColor = shadow[2]; c.shadowBlur = shadow[3] ?? 10; c.shadowOffsetX = shadow[0] + 4000; c.shadowOffsetY = shadow[1]; c.translate(-4000, 0); if (m) { c.setTransform(m.a, m.b, m.c, m.d, m.e - 4000, m.f); } put(); c.restore(); }
  if (glow) { c.save(); c.shadowColor = glow[0]; c.shadowBlur = glow[1]; put(); c.restore(); }
  const b = Math.hypot(soft, blur); if (b > .05) c.filter = `blur(${b}px)`;
  put(); c.restore();
}
/* drawn inside the current camera: word() above ignores the context transform, this one keeps it */
const word3d = (c, text, quad, o = {}) => word(c, text, quad, {...o, matrix: c.getTransform()});

/* ---------- motion smear: the average of n copies of a layer spread along (dx,dy): a continuous streak, no steps */
function smear(c, layer, dx, dy, n = 28) {
  const o = cv(layer.width, layer.height), g = o.getContext("2d"); g.globalCompositeOperation = "lighter"; g.globalAlpha = 1 / n;
  for (let i = 0; i < n; i++) { const k = i / (n - 1) - .5; g.drawImage(layer, dx * k, dy * k); }
  c.drawImage(o, 0, 0);
}
/* a soft light: an ellipse of colour fading to nothing, added with `op` */
function glowAt(c, x, y, rx, ry, color, a = 1, op = "source-over") { c.save(); c.globalCompositeOperation = op; c.globalAlpha *= a; c.translate(x, y); c.scale(rx, ry); const n = parseInt(color.slice(1), 16), rgb = `${n >> 16},${(n >> 8) & 255},${n & 255}`, g = c.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, `rgba(${rgb},1)`); g.addColorStop(.45, `rgba(${rgb},.55)`); g.addColorStop(1, `rgba(${rgb},0)`); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore(); }
/* filled polygon, optionally soft */
function poly(c, color, pts, blur = 0) { c.save(); if (blur) c.filter = `blur(${blur}px)`; c.fillStyle = color; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.fill(); c.restore(); }

/* ---------- the coloured wave: each letter arrives white-hot, then peach, then red, then settles on its own colour.
   colorAt(i) for flat({colors}). at = second the first letter arrives, step = seconds between letters */
function wave(t, {at = 0, step = .05, life = .3, stops = ["#8fb8ff", "#ff7ac8", "#ff9a8a", "#fff3b8", "#fff6ea"], rest} = {}) {
  return i => { const k = (t - at - i * step) / life; if (k < 0) return null; if (k >= 1) return rest || stops[stops.length - 1]; const q = k * (stops.length - 1), j = Math.floor(q); return mix(stops[j], stops[j + 1], q - j); };
}

/* ---------- pixel sprites: draw on a small grid with rectangles, give it a dark edge, scale up without smoothing */
function grid(w, h, draw, {edge = "#171420", tones = 0} = {}) {
  const g = cv(w, h), c = g.getContext("2d"), r = (col, x, y, ww = 1, hh = 1) => { c.fillStyle = col; c.fillRect(x, y, ww, hh); };
  const oval = (col, cx, cy, rx, ry) => { for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) if (((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1) r(col, x, y); };
  const limb = (col, x0, y0, x1, y1, th) => { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0)) * 2 || 1; for (let i = 0; i <= n; i++) r(col, Math.round(lerp(x0, x1, i / n) - th / 2), Math.round(lerp(y0, y1, i / n) - th / 2), th, th); };
  draw(r, oval, limb);
  /* several tones a surface: lit from the upper left, small uneven patches */
  if (tones) { const d = c.getImageData(0, 0, w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const p = (y * w + x) * 4, k = 1 + tones * ((1 - x / w - y / h) * .9 + (hash(x >> 1, y >> 1) - .5) * 1.1 + (hash(x, y + 7) - .5) * .4); for (let q = 0; q < 3; q++) d.data[p + q] *= k; } c.putImageData(d, 0, 0); }
  if (edge) { const d = c.getImageData(0, 0, w, h), o = c.createImageData(w, h); o.data.set(d.data); const solid = (x, y) => x >= 0 && y >= 0 && x < w && y < h && d.data[(y * w + x) * 4 + 3] > 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (!solid(x, y) && (solid(x - 1, y) || solid(x + 1, y) || solid(x, y - 1) || solid(x, y + 1))) o.data.set([parseInt(edge.slice(1, 3), 16), parseInt(edge.slice(3, 5), 16), parseInt(edge.slice(5), 16), 255], (y * w + x) * 4);
    c.putImageData(o, 0, 0); }
  return g;
}
/* box = [x, y, w, h] on screen; deg turns round its middle */
function sprite(c, img, [x, y, w, h], {deg = 0, flip = false, shadow, bright = 1} = {}) {
  c.save(); c.imageSmoothingEnabled = false; c.translate(x + w / 2, y + h / 2); c.rotate(deg * Math.PI / 180); if (flip) c.scale(-1, 1);
  if (bright !== 1) c.filter = `brightness(${bright})`; if (shadow) { c.shadowColor = shadow; c.shadowBlur = 24; }
  c.drawImage(img, -w / 2, -h / 2, w, h); c.restore();
}


/* ---------- block dissolve. cells: [[col, row, color, size 0..1, born]] ; size grows from born (s) over grow (s). c keeps its picture underneath */
function blocks(c, cells, t, {cell = 80, grow = .1} = {}) {
  for (const [i, j, col, size = 1, born = -1] of cells) { const k = size * Math.min(1, Math.max(0, (t - born) / grow)); if (k <= 0) continue; const s = cell * k; c.fillStyle = col; c.fillRect((i + .5) * cell - s / 2, (j + .5) * cell - s / 2, s, s); }
}
/* a seeded map for blocks(): a front that runs across the picture from the left, p 0..1. Colours red, dark red, white, black */
function sweep(p, {cols = 16, rows = 9, seed = 3, colors = ["#bb0007", "#bb0007", "#640003", "#f4f2f2", "#050505"], soft = 3} = {}) {
  const out = []; for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) { const k = (p * (cols + soft) - i) / soft + (hash(i + seed, j) - .5) * .8; if (k <= 0) continue; out.push([i, j, colors[Math.floor(hash(j + seed * 7, i) * colors.length)], Math.min(1, k)]); } return out;
}
/* words break into squares: the picture is cut into cells, each cell slides, drops out or takes another colour. amount 0..1 */
function crumble(img, amount, {cell = 14, seed = 5, colors = ["#63ffe0", "#e00016", "#ffffff"]} = {}) {
  const o = cv(img.width, img.height), c = o.getContext("2d");
  for (let x = 0; x < img.width; x += cell) for (let y = 0; y < img.height; y += cell) { const h = hash(x + seed, y); if (h < amount * .55) continue;
    const dx = h < amount ? (hash(y, x + seed) - .5) * cell * 3 : 0; c.drawImage(img, x, y, cell, cell, x + Math.round(dx / cell) * cell, y, cell, cell);
    if (h < amount * .9) { c.globalCompositeOperation = "source-atop"; c.fillStyle = colors[Math.floor(hash(x, y + seed) * colors.length)]; c.fillRect(x + Math.round(dx / cell) * cell, y, cell, cell); c.globalCompositeOperation = "source-over"; } }
  return o;
}

/* ---------- a small pixel number font (rows of dots; glyphs may differ in size), for counters ("75%") */
const GLYPH = {"0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110", "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100", "?": "01110 10001 00001 00110 00100 00000 00100", "%": "010001 101001 010010 000100 001000 010010 100101 100010"};
function pixelText(c, text, x, y, px, {color = "#fff", gap = 1, wide = 1} = {}) {
  c.fillStyle = color; for (const ch of text) { (GLYPH[ch] || "").split(" ").forEach((row, j) => { for (let i = 0; i < row.length; i++) if (row[i] === "1") c.fillRect(Math.round(x + i * px * wide), Math.round(y + j * px), Math.ceil(px * wide), Math.ceil(px)); }); x += (((GLYPH[ch] || "00000").split(" ")[0].length) + gap) * px * wide; }
}

/* ---------- a picture made of small bevelled bricks in one colour, then put on four corners (LED wall, block paper) */
function bricks(w, h, color, {s = 12, seed = 1, vary = .14, diag = .08, bevel = true, lit = false, fall = 0} = {}) {
  const o = cv(w, h), c = o.getContext("2d");
  for (let x = 0, i = 0; x < w; x += s, i++) for (let y = 0, j = 0; y < h; y += s, j++) {
    const k = (hash(i + seed * 31, j) - .5) * 2 * vary + (((i + j) % 5 < 2) ? diag : 0); c.fillStyle = shade(color, 1 + k); c.fillRect(x, y, s, s);
    /* each brick its own light: bright upper left, a dark step in the lower right corner */
    if (lit) { const g = c.createLinearGradient(x, y, x + s, y + s); g.addColorStop(0, "rgba(255,255,255,.14)"); g.addColorStop(.55, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(0,0,0,.16)"); c.fillStyle = g; c.fillRect(x, y, s, s); c.fillStyle = "rgba(0,0,0,.13)"; c.fillRect(x + s * .55, y + s * .55, s * .45, s * .45); }
    if (bevel) { c.fillStyle = "rgba(255,255,255,.13)"; c.fillRect(x, y, s - 1, 1); c.fillRect(x, y, 1, s - 1); c.fillStyle = "rgba(0,0,0,.24)"; c.fillRect(x, y + s - 1, s, 1); c.fillRect(x + s - 1, y, 1, s); }
  }
  /* brighter at the top than at the bottom, by brightness only */
  if (fall) { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, `rgba(255,255,255,${fall * .5})`); g.addColorStop(.35, "rgba(128,128,128,0)"); g.addColorStop(1, `rgba(0,0,0,${fall})`); c.fillStyle = g; c.fillRect(0, 0, w, h); }
  return o;
}
function ledWall(c, outer, panels, {frame = "#12a596", glow = "#1de9d0", lit = [], brick = 12} = {}) {
  c.save(); c.shadowColor = glow; c.shadowBlur = 18; c.fillStyle = frame; c.beginPath(); outer.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.fill(); c.restore();
  warp(c, bricks(700, 384, frame, {s: 13, seed: 2, vary: .2}), outer, {nx: 2, ny: 2});
  const P = (u, v) => [lerp(lerp(outer[0][0], outer[1][0], u), lerp(outer[3][0], outer[2][0], u), v), lerp(lerp(outer[0][1], outer[1][1], u), lerp(outer[3][1], outer[2][1], u), v)];
  c.fillStyle = "#06211f"; c.beginPath(); [P(.028, .05), P(.972, .05), P(.972, .95), P(.028, .95)].forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.fill();
  panels.forEach(({quad, color}, i) => warp(c, bricks(168, 342, color, {s: brick, seed: 5 + i, vary: .1, diag: .2, lit: true, fall: .2}), quad, {nx: 2, ny: 4}));
}

/* ---------- moon: seeded noise, dark seas, craters, a thin halo */
const noise = (x, y, s) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = f * f * (3 - 2 * f), b = g * g * (3 - 2 * g); return lerp(lerp(hash(i + s, j), hash(i + s + 1, j), a), lerp(hash(i + s, j + 1), hash(i + s + 1, j + 1), a), b); };
const fbm = (x, y, s) => noise(x, y, s) * .5 + noise(x * 2.1, y * 2.1, s + 7) * .25 + noise(x * 4.3, y * 4.3, s + 13) * .15 + noise(x * 9, y * 9, s + 23) * .1;
/* seas: [dx, dy, radius, depth] in units of the moon radius */
function moon(c, cx, cy, R, {seas = [], craters = 260, halo = .5, seed = 4, level = 1} = {}) {
  const pits = []; for (let i = 0; i < craters; i++) { const a = hash(i, seed + 1) * 6.283, q = Math.sqrt(hash(i, seed + 2)) * .97; pits.push([Math.cos(a) * q, Math.sin(a) * q, .006 + hash(i, seed + 3) ** 4 * .06]); }
  const g = c.createRadialGradient(cx, cy, R * .96, cx, cy, R * 1.14); g.addColorStop(0, `rgba(200,200,200,${halo})`); g.addColorStop(.25, `rgba(170,170,170,${halo * .25})`); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R * 1.14, 0, 7); c.fill();
  const n = Math.ceil(R * 2), o = cv(n, n), q = o.getContext("2d"), d = q.createImageData(n, n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = (x - R) / R, v = (y - R) / R, r = Math.hypot(u, v); if (r > 1) continue; const z = Math.sqrt(1 - r * r);
    let l = 46 + (fbm(u * 5 + 9, v * 5 + 9, seed) - .5) * 80 + (fbm(u * 22, v * 22, seed + 40) - .5) * 55 + (hash(x, y) - .5) * 34;
    for (const [sx, sy, sr, dp] of seas) { const e = Math.hypot(u - sx, v - sy) / sr + (fbm(u * 7, v * 7, seed + 3) - .5) * .9; if (e < 1) l *= 1 - dp * Math.min(1, (1 - e) * 3); }
    for (const [px, py, pr] of pits) { if (Math.abs(u - px) > pr * 1.3 || Math.abs(v - py) > pr * 1.3) continue; const e = Math.hypot(u - px, v - py) / pr; if (e < 1.3) l += (e < .8 ? -3 : 7 * (1 - Math.abs(e - 1.05) / .25)) * (v - py < 0 ? 1.3 : .7); }
    l *= .6 + .4 * Math.min(1, z * 1.8) + Math.max(0, -v * .65 + u * .25) * .75 + Math.max(0, -v - .55) * 1.5; l += Math.pow(r, 12) * (30 - v * 40);
    d.data.set([l * level, l * level, l * level * .99, 255 * Math.min(1, (1 - r) * R / 1.5)], (y * n + x) * 4);
  }
  q.putImageData(d, 0, 0); c.drawImage(o, cx - R, cy - R);
}
/* a disc of halftone dots: a tidy grid at burst 0, at burst 1 the dots have left their places (dissolve) */
function halftone(c, cx, cy, r, {step = 5.6, burst = 0, seed = 9, light = (u, v) => .5, dot = 2.2} = {}) {
  for (let y = -r; y <= r; y += step) for (let x = -r; x <= r; x += step) { if (x * x + y * y > r * r) continue; const i = Math.round(x / step), j = Math.round(y / step), h = hash(i + seed, j), h2 = hash(j, i + seed);
    const far = Math.min(1, burst), px = cx + x + (h - .5) * step * 3 * far + x * .08 * burst, py = cy + y + (h2 - .5) * step * 3 * far + y * .08 * burst;
    const l = light(x / r, y / r) * (far ? .55 + h2 * far * 1.1 : 1); if (far && h < .3 * far) continue;
    c.fillStyle = `rgba(235,235,235,${Math.min(1, l)})`; const s = dot * (far ? .7 + h2 : 1); c.fillRect(px - s / 2, py - s / 2, s, s * (far ? 1.4 : 1)); }
}

/* a moon painted from a map, not from noise: seas = [{pts, tone 0..255, soft px}], craters = [[x,y,rx,ry,tone,rimTone]] (frame px).
   Fine grain lies along the curve; one light from `sun` (unit x,y,z); a thin bright rim on the lit side only. */
function moonMap(c, cx, cy, R, {seas = [], craters = [], base = 78, sun = [.6, -.62, .5], seed = 4, rim = .5, pocks = 0, relief = 0} = {}) {
  const n = R * 2, m = cv(n, n), g = m.getContext("2d"); const gray = v => `rgb(${v},${v},${v})`;
  g.fillStyle = gray(base); g.fillRect(0, 0, n, n); g.translate(R - cx, R - cy);
  for (const {pts, tone, soft = 12, a = 1} of seas) { g.save(); g.filter = `blur(${soft}px)`; g.globalAlpha = a; g.fillStyle = gray(tone); g.beginPath();
    pts.forEach(([x, y], i) => { const [x2, y2] = pts[(i + 1) % pts.length]; if (!i) g.moveTo(x, y); for (let k = 1; k <= 6; k++) { const q = k / 6, j = k < 6 ? 9 : 0; g.lineTo(lerp(x, x2, q) + (hash(i * 7 + k, seed) - .5) * 2 * j, lerp(y, y2, q) + (hash(i * 7 + k, seed + 1) - .5) * 2 * j); } }); g.closePath(); g.fill(); g.restore(); }
  for (const [x, y, rx, ry, tone, edge = 150] of craters) { g.save(); g.filter = "blur(1px)"; g.fillStyle = gray(tone); g.beginPath(); g.ellipse(x, y, rx, ry, .5, 0, 7); g.fill(); g.strokeStyle = gray(edge); g.lineWidth = Math.max(1, rx * .16); g.beginPath(); g.ellipse(x, y, rx, ry, .5, -2.2, 1.2); g.stroke(); g.restore(); }
  /* pocks = many small craters lit from the upper right: shadow on the near inner wall, light on the far one */
  for (let i = 0; i < pocks; i++) { const x = cx - R + hash(i, seed + 31) * n, y = cy - R + hash(i, seed + 32) * n, rr = 1.5 + hash(i, seed + 33) ** 4 * 12, a = .4 + hash(i, seed + 34) * .45;
    const l = g.createLinearGradient(x + rr * .7, y - rr * .7, x - rr * .7, y + rr * .7); l.addColorStop(0, `rgba(0,0,0,${a})`); l.addColorStop(.5, "rgba(60,60,60,0)"); l.addColorStop(1, `rgba(235,235,230,${a * .8})`); g.fillStyle = l; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
  const d = g.getImageData(0, 0, n, n), D = d.data, sl = Math.hypot(...sun), [lx, ly, lz] = sun.map(v => v / sl);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const p = (y * n + x) * 4, u = (x - R) / R, v = (y - R) / R, r = Math.hypot(u, v); if (r > 1) { D[p + 3] = 0; continue; }
    const z = Math.sqrt(1 - r * r), lon = Math.atan2(u, z), lat = Math.asin(v), lam = Math.max(0, u * lx + v * ly + z * lz);
    let a = D[p] * (1 + (fbm(u * 9, v * 9, seed) - .5) * .7 + (fbm(lon * 60, lat * 22 + lon * 14, seed + 9) - .5) * .4 + (fbm(u * 60, v * 60, seed + 21) - .5) * .7) + (hash(x, y) - .5) * 38 + (hash(x >> 1, y >> 1) > .985 ? 45 : 0);
    const light = .2 + .62 * Math.min(1, lam * 1.2) + .22 * Math.max(0, v) + Math.pow(r, 8) * Math.max(0, u * lx + v * ly) * rim * 2.2;
    const bump = relief ? (fbm(u * 38, v * 38, seed + 40) - fbm((u + .012) * 38, (v - .012) * 38, seed + 40)) * relief : 0, val = a * light * (1 + bump); D[p] = val; D[p + 1] = val; D[p + 2] = val * .98; D[p + 3] = 255 * Math.min(1, (1 - r) * R / 2.5); }
  g.putImageData(d, 0, 0); c.save(); c.filter = "blur(.5px)"; c.drawImage(m, cx - R, cy - R); c.restore();
}
/* a disc of round soft glowing dots that flies apart: on the right they get small and pass into the surface, the left border stays crisp */
function dotCloud(c, cx, cy, r, {step = 5.8, seed = 9, size = 3.4, streak = 3} = {}) {
  const o = cv(c.canvas.width, c.canvas.height), g = o.getContext("2d"); g.lineCap = "round";
  for (let y = -r; y <= r; y += step) for (let x = -r; x <= r; x += step) { const i = Math.round(x / step), j = Math.round(y / step), h = hash(i + seed, j), h2 = hash(j, i + seed), px = x + (h - .5) * step * 1.5, py = y + (h2 - .5) * step * 1.5; if (px * px + py * py > r * r) continue;
    const fadeR = Math.max(0, Math.min(1, (px / r - .1) / .8)), l = Math.max(0, .66 - .34 * Math.hypot(px / r + .1, py / r + .55)) * (.45 + hash(i, j + 99) * .75) * (1 - fadeR * .8); if (h < fadeR * .5 || l < .05) continue;
    const s = size * (.6 + h2 * .6) * (1 - fadeR * .55), k = streak * hash(j + 3, i);
    g.strokeStyle = `rgba(232,232,232,${Math.min(1, l * 1.2)})`; g.lineWidth = s; g.beginPath(); g.moveTo(cx + px, cy + py); g.lineTo(cx + px + k * .55, cy + py + k * .8); g.stroke(); }
  c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = .25; c.filter = "blur(4px)"; c.drawImage(o, 0, 0); c.globalAlpha = 1; c.filter = "blur(.7px)"; c.drawImage(o, 0, 0); c.restore();
}

/* a tiled carpet in perspective: tiles of uneven brightness with faint joints, a pale arc, cut to a curved (oval) shape on screen.
   quad = the tile sheet on screen, oval = [cx, cy, rx, ry] */
function carpet(c, quad, oval, {color = "#9a0709", cols = 44, rows = 18, seed = 5, arc = .5, blur = 1.3} = {}) {
  const sheet = cv(cols * 20, rows * 20), g = sheet.getContext("2d"); g.fillStyle = shade(color, .5); g.fillRect(0, 0, sheet.width, sheet.height);
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) { const d = Math.hypot((i - cols / 2) / (cols / 2), (j - rows * .35) / (rows * .65)), patch = hash(i >> 2, (j >> 2) + seed) - .5,
      k = Math.max(.22, 1.12 - d * .7) + arc * Math.exp(-(((d - .6) / .09) ** 2)) + patch * .34 + (hash(i + seed, j) - .5) * .42;
    g.fillStyle = shade(color, k); g.fillRect(i * 20 + .5, j * 20 + .5, 19.3, 19.3); }
  const o = cv(c.canvas.width, c.canvas.height), l = o.getContext("2d"); warp(l, sheet, quad, {ss: 2});
  const m = cv(o.width, o.height), q = m.getContext("2d"); q.filter = "blur(9px)"; q.beginPath(); q.ellipse(...oval, 0, 0, 7); q.fill(); l.globalCompositeOperation = "destination-in"; l.drawImage(m, 0, 0);
  c.save(); c.filter = `blur(${blur}px)`; c.drawImage(o, 0, 0); c.restore();
}

/* ---------- voxel room (three.js r159 as window.THREE). Things are placed in SCREEN pixels: a box's front face at z 0
   lands exactly on the given rectangle; depth runs away towards the horizon line vy, so tops and sides show by themselves. */
function voxel({w = 1280, h = 720, vx = 640, vy = 200, D = 1100, seed = 11, ambient = 1.3, sun = 1.2, lamps = []} = {}) {
  const T = THREE, r = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true}); r.setSize(w, h);
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(2 * Math.atan(h / 2 / D) * 180 / Math.PI, w / h, 10, 6000); cam.position.set(vx, -vy, D); cam.setViewOffset(w, h, w / 2 - vx, h / 2 - vy, w, h);
  scene.add(new T.AmbientLight("#ffffff", ambient)); const s = new T.DirectionalLight("#fff0e0", sun); s.position.set(-.4, 1, .7); scene.add(s);
  for (const [x, y, z, color, power, reach] of lamps) { const p = new T.PointLight(color, power, reach || 900, 0); p.position.set(x, -y, z); scene.add(p); }
  const geo = new T.BoxGeometry(1, 1, 1), M = new T.Matrix4(), col = new T.Color(), mats = {};
  const mat = (glow) => mats[glow] || (mats[glow] = new T.MeshLambertMaterial({color: "#ffffff", emissive: "#ffffff", emissiveIntensity: 0, ...(glow ? {emissive: glow, emissiveIntensity: .55} : {})}));
  let n = 0;
  /* list of [X, Y, Z, sx, sy, sz, color] in three units: one instanced mesh */
  const cubes = (list, {glow, group = scene} = {}) => { const m = new T.InstancedMesh(geo, mat(glow || 0), list.length); list.forEach(([X, Y, Z, a, b, c, k], i) => { M.makeScale(a, b, c); M.setPosition(X, Y, Z); m.setMatrixAt(i, M); m.setColorAt(i, col.set(k)); }); group.add(m); return m; };
  const jit = (color, v) => { const k = (hash(++n, seed) - .5) * 2 * v; return shade(color, 1 + k); };
  /* a solid thing built of voxels of size s (surface only): screen rectangle x0 y0 x1 y1, depth, front at z */
  const block = (x0, y0, x1, y1, depth, color, {s = 10, z = 0, vary = .06, glow, group} = {}) => {
    const nx = Math.max(1, Math.round((x1 - x0) / s)), ny = Math.max(1, Math.round((y1 - y0) / s)), nz = Math.max(1, Math.round(depth / s)), a = (x1 - x0) / nx, b = (y1 - y0) / ny, d = depth / nz, list = [];
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) for (let k = 0; k < nz; k++) if (i === 0 || j === 0 || k === 0 || i === nx - 1 || j === ny - 1 || k === nz - 1) list.push([x0 + (i + .5) * a, -(y0 + (j + .5) * b), z - (k + .5) * d, a * 1.01, b * 1.01, d * 1.01, jit(color, vary)]);
    return cubes(list, {glow, group});
  };
  /* a tiled floor or table top: at screen height yFront when z = z0, running back to z1; x in screen pixels at z 0 */
  const floor = (yFront, z0, z1, xAt, color, {s = 16, thick = 16, vary = .12, group} = {}) => { const list = []; for (let z = z0; z > z1; z -= s) { const [a, b] = xAt((z0 - z) / (z0 - z1)); for (let x = a; x < b; x += s) list.push([x + s / 2, -yFront - thick / 2, z - s / 2, s, thick, s, jit(color, vary)]); } return cubes(list, {group}); };
  return {T, scene, cubes, block, floor, render: (group) => { r.render(group || scene, cam); return r.domElement; }};
}

/* ---------- finish: vignette, grain, soft bloom */
function vignette(c, k = .5, {cx = 640, cy = 360, r0 = 250, r1 = 800, color = "0,0,0"} = {}) { const g = c.createRadialGradient(cx, cy, r0, cx, cy, r1); g.addColorStop(0, `rgba(${color},0)`); g.addColorStop(1, `rgba(${color},${k})`); c.fillStyle = g; c.fillRect(0, 0, c.canvas.width, c.canvas.height); }
function grain(c, k = .018, seed = 1) { const W = c.canvas.width, H = c.canvas.height, n = cv(W, H), q = n.getContext("2d"), d = q.createImageData(W, H), R = rng(seed); for (let i = 0; i < d.data.length; i += 4) { const v = R() * 255; d.data.set([v, v, v, 255], i); } q.putImageData(d, 0, 0); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = k; c.globalCompositeOperation = "overlay"; c.drawImage(n, 0, 0); c.restore(); }
function bloom(c, k = .25, blur = 14) { const o = cv(c.canvas.width, c.canvas.height); o.getContext("2d").drawImage(c.canvas, 0, 0); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = k; c.globalCompositeOperation = "screen"; c.filter = `blur(${blur}px) brightness(.9) contrast(1.5)`; c.drawImage(o, 0, 0); c.restore(); }

return {carpet, rng, hash, cv, mix, lerp, shade, homog, smear, glowAt, poly, camera, warp, flat, tint, word, word3d, wave, grid, sprite, blocks, sweep, crumble, pixelText, bricks, ledWall, moon, moonMap, dotCloud, halftone, voxel, vignette, grain, bloom};
})();

const DOT = (() => {
  const TAU = Math.PI * 2;
  const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, q) => a + (b - a) * q, seg = (t, a, b) => cl((t - a) / (b - a));
  const sm = x => x * x * (3 - 2 * x), out3 = x => 1 - Math.pow(1 - cl(x), 3);
  const rng = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), rgba = (c, a = 1) => { const v = typeof c === "string" ? hex(c) : c; return `rgba(${v.map(Math.round)},${a})`; };
  // value from a table [[x, v], ...] with straight lines between; v may be a number or a "#rrggbb"
  const key = (T, x) => { if (x <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (x <= T[i][0]) { const [a, p] = T[i - 1], [b, q] = T[i], u = (x - a) / (b - a); return typeof p === "number" ? mix(p, q, u) : "#" + hex(p).map((v, j) => Math.round(mix(v, hex(q)[j], u)).toString(16).padStart(2, "0")).join(""); } return T[T.length - 1][1]; };
  const canvas = (w, h) => Object.assign(document.createElement("canvas"), {width: w, height: h});
  async function fonts(list) { for (const [name, url, weight] of list) { const f = new FontFace(name, `url("${url}")`, {weight: weight || "100 900"}); await f.load(); document.fonts.add(f); } }

  /* ---------- light ---------- */
  // soft round light, added on top. stops = [[radius share, colour, alpha]]
  function glow(c, x, y, r, stops, comp = "lighter") {
    c.save(); c.globalCompositeOperation = comp; const g = c.createRadialGradient(x, y, 0, x, y, r);
    for (const [s, col, a] of stops) g.addColorStop(s, rgba(col, a)); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore();
  }
  /* THE light of the film, measured ring by ring round the lone point on black: [radius px, colour]. It is added to what is
     under it. White-yellow core, orange close by, then red-brown far out. Every glow uses this one ramp. */
  const RAMP = [[0, "#fef9f8"], [6, "#fff7e8"], [12, "#ffe988"], [20, "#fcac40"], [30, "#e57c29"], [45, "#a65619"], [60, "#773b10"], [90, "#421c06"], [120, "#260d03"], [160, "#110201"], [200, "#050101"], [260, "#000000"]];
  const flip = h => "#" + h.slice(5, 7) + h.slice(3, 5) + h.slice(1, 3);                    // the same ramp for a blue world
  // colour of the ramp at radius r
  const ramp = (r, blue) => { const c = key(RAMP, r); return blue ? flip(c) : c; };
  /* a light: o.s = size (1 = the point, radius 11), o.a = strength, o.sx, o.sy = stretch, o.from = leave out the white core (px) */
  function light(c, x, y, o = {}) {
    const {s = 1, a = 1, sx = 1, sy = 1, blue = false, from = 0} = o, R = 260 * s;
    c.save(); c.globalCompositeOperation = "lighter"; c.translate(x, y); c.scale(sx, sy); const g = c.createRadialGradient(0, 0, 0, 0, 0, R);
    for (const [r] of RAMP) if (r >= from) g.addColorStop(r / 260, rgba(ramp(r, blue), a));
    g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.fillRect(-R, -R, 2 * R, 2 * R); c.restore();
  }
  /* light spilling round any outline. path(c) builds it. o.bands = [[line width, blur, colour, alpha]], o.dy = shift downward */
  function spill(c, path, o = {}) {
    const {a = 1, blue = false, dy = 0, bands = [[5, 3, "#fcac40", .75], [14, 9, "#e57c29", .55], [30, 18, "#a65619", .55], [56, 30, "#773b10", .5]]} = o;
    c.save(); c.globalCompositeOperation = "lighter";
    bands.forEach(([w, b, col, al], i) => { c.save(); c.translate(0, dy * i / bands.length); c.filter = `blur(${b}px)`; c.strokeStyle = rgba(blue ? flip(col) : col, al * a); c.lineWidth = w; path(c); c.stroke(); c.restore(); });
    c.restore();
  }
  // the leading point itself: the ramp light with a small solid heart
  function dotHead(c, x, y, o = {}) {
    const {r = 11, a = 1, blue = false} = o;   // alone, at a = 1, this is exactly the measured ramp
    light(c, x, y, {s: r / 11, a, blue});   // add no second light on the same spot: it turns yellow
    glow(c, x, y, r * .9, [[0, "#ffffff", a], [.6, blue ? "#eef4ff" : "#fff6e8", .9 * a], [1, blue ? "#88b8ff" : "#ffe988", 0]]);
  }
  // a trail: the last `len` seconds of the path, thin, in the ramp's orange, fading to nothing toward its end
  function trail(c, pos, t, o = {}) {
    const {len = .28, width = 7, color = "#e07c40", hot = "#ffd6b4", far = "#773b10", n = 90, a = 1, from = -1e9, fade = 1.5} = o;
    c.save(); c.globalCompositeOperation = "lighter"; c.lineCap = "butt";
    for (const [mul, blur, al, col] of [[2.8, 6, .4, far], [1, 1.2, .8, color], [.4, .7, .9, hot]]) {
      c.filter = `blur(${blur}px)`;
      for (let i = 0; i < n; i++) {
        const u = i / n, u2 = (i + 1) / n, p = pos(Math.max(from, t - len * (1 - u))), q = pos(Math.max(from, t - len * (1 - u2)));
        c.strokeStyle = rgba(col, al * a * Math.pow(u2, col === hot ? fade + 1 : fade)); c.lineWidth = width * mul * (.3 + .7 * u2);
        c.beginPath(); c.moveTo(p.x, p.y); c.lineTo(q.x, q.y); c.stroke();
      }
    }
    c.restore();
  }
  /* Hops from stop to stop: x runs at one speed, y is a parabola whose top is `height` px above the higher end.
     stops = [{t, x, y}], an optional `height` on a stop overrides the hop that ENDS there. */
  function hopPath(stops, o = {}) {
    const H = o.height ?? 55;
    return t => {
      let i = 1; while (i < stops.length - 1 && t > stops[i].t) i++;
      const a = stops[i - 1], b = stops[i], u = cl((t - a.t) / (b.t - a.t)), h = b.height ?? H;
      return {x: mix(a.x, b.x, u), y: mix(a.y, b.y, u) - (h ? h + Math.max(0, mix(a.y, b.y, .5) - Math.min(a.y, b.y)) : 0) * 4 * u * (1 - u)};
    };
  }
  // ring that opens at a landing and fades: radius r0 -> r1 in d seconds
  function ripple(c, x, y, age, o = {}) {
    const {r0 = 14, r1 = 80, d = .36, color = "#e57c29", width = 3, a = .65} = o;
    if (age <= 0 || age >= d) return; const u = age / d, R = mix(r0, r1, out3(u));
    c.save(); c.globalCompositeOperation = "lighter"; c.filter = "blur(1.2px)"; c.strokeStyle = rgba(color, a * (1 - u * .75)); c.lineWidth = width * (1 - .5 * u);
    c.beginPath(); c.arc(x, y, R, 0, TAU); c.stroke(); c.restore();
  }
  // thick ring of light (a shock wave): soft glow plus a bright inner edge
  function lightRing(c, x, y, r, o = {}) {
    const {width = 14, color = "#c8641e", a = 1, squash = 1, tilt = 0} = o;
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(squash, 1); c.globalCompositeOperation = "lighter";
    for (const [m, b, al] of [[2.6, width, .22], [1, width * .3, .62], [.25, 1.5, .5]]) { c.filter = `blur(${b}px)`; c.strokeStyle = rgba(color, al * a); c.lineWidth = width * m; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke(); }
    c.restore();
  }
  function sparks(c, x, y, o = {}) {
    const {n = 9, r = 46, len = 10, color = "#ffb050", a = 1, seed = 5, spread = TAU, start = 0} = o, R = rng(seed);
    c.save(); c.globalCompositeOperation = "lighter"; c.lineCap = "round";
    for (let i = 0; i < n; i++) { const q = start + (i + R() * .7) / n * spread, d = r * (.6 + .6 * R()); c.strokeStyle = rgba(color, a * (.35 + .5 * R())); c.lineWidth = 2 + 2 * R(); c.beginPath(); c.moveTo(x + Math.cos(q) * d, y + Math.sin(q) * d); c.lineTo(x + Math.cos(q) * (d + len * R()), y + Math.sin(q) * (d + len * R())); c.stroke(); }
    c.restore();
  }
  /* MEASURED from an admired film (1276 x 718, cap height 84 px), use as defaults:
     hop        .255 s from landing to landing, any distance .15-.17 of the width; x at one speed (33-35 px a frame), y a parabola
     height     55 px above the landing point = .65 cap height; the point lands 30 px above the letter tops, on the word's middle
     first      falls in from above the line in .25 s; after the last word it rises for .4 s and drops into the full stop (.33 s)
     trail      the last .2 s of the path (about one hop), 9-11 px wide at the head, tapering to nothing; head radius 11, halo 8-9 r
     landing    ring from 14 to 80 px in .36 s; word dips and lights (wordHit below)
     word dip   +.13 cap at .02 s, +.155 at .055 s, back at .155 s, -.035 cap at .2-.22 s, rest at .33 s
     cooling    grey #918e93 -> yellow at the landing frame, cream at .09-.13 s, white #ece8ec at .3 s */
  const LEAD = {hop: .255, height: .65, clear: .36, trail: .2, dip: .155, cool: .3};
  /* The leader in one call: trail, head, rings where it landed. pos = t => {x, y} (hopPath or your own).
     o.lands = [{t, x, y}]  o.trail = seconds of path kept behind  o.r = head radius */
  function leadDot(c, t, pos, o = {}) {
    for (const L of o.lands || []) ripple(c, L.x, L.y, t - L.t, o.ripple);
    if (o.trail !== 0) trail(c, pos, t, {len: o.trail ?? .28, width: o.width ?? 7, color: o.color, fade: o.fade, from: o.from});
    const p = pos(t); dotHead(c, p.x, p.y, {r: o.r ?? 11, blue: o.blue, a: o.glowA});
    return p;
  }
  /* What a word does when the point lands on it. dt = seconds since the landing, cap = cap height in px.
     dip: px downward. color: warm yellow -> cream -> white. light: 0..1 glow left. */
  const DIP = [[-.02, 0], [.022, .13], [.055, .155], [.088, .105], [.122, .047], [.155, 0], [.19, -.033], [.225, -.035], [.26, -.022], [.33, 0]];
  const COOL = [[-.02, "#9a9296"], [.02, "#ffe872"], [.05, "#ffee9a"], [.09, "#fff0bc"], [.13, "#fdf0dc"], [.2, "#f5ebea"], [.3, "#ece8ec"]];
  function wordHit(dt, cap, o = {}) {
    return {dip: dt < 0 ? 0 : key(DIP, dt) * cap, color: dt < -.015 ? (o.unlit || "#918e93") : key(o.cool || COOL, dt), light: dt < -.015 ? 0 : key([[-.015, 0], [.02, 1], [.1, .75], [.2, .3], [.45, .1]], dt)};
  }
  /* One word whose INK runs from x0 to x1 on baseline y. Never stretched: o.cap = cap height in px sets the size,
     the width is then made with letter spacing (a single letter is only centred). No halo unless o.glowA is given:
     the glow is its own soft copy underneath, the letters on top stay clean. o.turn = radians, o.motion = sideways smear in px. */
  function fitText(c, s, x0, x1, y, o = {}) {
    const {font = "sans-serif", weight = 600, color = "#fff", glowA = 0, glowR = 18, glowColor, blur = 0, a = 1, cap, turn = 0, motion = 0} = o;
    let {size = 100, track = 0} = o;
    c.save(); if (cap) { c.font = `${weight} 200px "${font}"`; size = 200 * cap / c.measureText("H").actualBoundingBoxAscent; }
    c.font = `${weight} ${size}px "${font}"`; c.letterSpacing = "0px"; let m = c.measureText(s), left = m.actualBoundingBoxLeft, w = left + m.actualBoundingBoxRight;
    const n = [...s].length; if (x1 != null && n > 1) { track = (x1 - x0 - w) / (n - 1); w = x1 - x0; } c.letterSpacing = track + "px";
    const x = x1 == null ? x0 : x0 + (x1 - x0 - w) / 2 + left;
    c.translate(x, y); if (turn) { c.translate(w / 2 - left, 0); c.rotate(turn); c.translate(left - w / 2, 0); }
    c.globalAlpha *= a;
    if (glowA) { c.save(); c.globalCompositeOperation = "lighter"; c.filter = `blur(${glowR}px)`; c.fillStyle = rgba(glowColor || color, glowA); c.fillText(s, 0, 0); c.restore(); }
    c.fillStyle = color; if (blur) c.filter = `blur(${blur}px)`;
    if (motion) { const k = Math.max(9, Math.ceil(Math.abs(motion) / 2.5)), t = canvas(c.canvas.width, c.canvas.height), g = t.getContext("2d"); g.setTransform(c.getTransform()); g.font = c.font; g.letterSpacing = c.letterSpacing; g.fillStyle = color; g.globalCompositeOperation = "lighter"; g.globalAlpha = 1 / k;
      for (let i = 0; i < k; i++) g.fillText(s, motion * (i / (k - 1) - .5), 0); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(t, 0, 0); }
    else c.fillText(s, 0, 0);
    c.restore(); return size;
  }

  /* ---------- grounds ---------- */
  // dot grid: bigger and brighter near the leader. focus = {x, y, r}
  function dotGrid(c, w, h, o = {}) {
    const {step = 53.5, ox = 13, oy = 50, color = "#c96a30", base = .2, r = 1.7, swell = 1.5, focus, centre, fade = 1} = o;
    c.save();
    for (let x = ox; x < w + step; x += step) for (let y = oy; y < h + step; y += step) {
      let k = 0, px = x, py = y;
      if (focus) { const d = Math.hypot(x - focus.x, y - focus.y); k = Math.exp(-((d / focus.r) ** 2)); if (focus.push) { const q = focus.push * k / (d || 1); px += (x - focus.x) * q; py += (y - focus.y) * q; } }
      const cen = centre ? cl(1.25 - Math.hypot((x - w / 2) / w, (y - h / 2) / h) * 1.6, .35, 1) : 1;
      c.fillStyle = rgba(k > .25 ? "#f8ac78" : color, cl((base * cen + .75 * k) * fade)); c.beginPath(); c.arc(px, py, r * (1 + swell * k), 0, TAU); c.fill();
    }
    c.restore();
  }
  // round dim specks far away (depth)
  function dust(c, w, h, o = {}) {
    const {n = 90, seed = 11, color = "#c88a60", a = .35, r = 2.2, big = 6} = o, R = rng(seed); c.save();
    for (let i = 0; i < n; i++) { const x = R() * w, y = R() * h, s = R(); c.filter = s > .93 ? "blur(3px)" : "blur(.6px)"; c.fillStyle = rgba(color, a * (.25 + .75 * R())); c.beginPath(); c.arc(x, y, s > .93 ? big : .5 + r * s * s, 0, TAU); c.fill(); }
    c.restore();
  }
  /* Folded silk: bands of light. A band = {e: [x0,y0, c1x,c1y, c2x,c2y, x1,y1], w, color, a, blur}.
     The curve e is the sharp edge of the fold; light falls off from it for w px to the side `side` (+1 right/down, -1). */
  function silk(c, W, H, bands, o = {}) {
    const lay = canvas(W, H), x = lay.getContext("2d");
    for (const b of bands) {
      const [x0, y0, a1, b1, a2, b2, x1, y1] = b.e, dx = (b.side || 1) * b.w, dy = (b.dy || 0);
      x.clearRect(0, 0, W, H); x.save();
      x.beginPath(); x.moveTo(x0, y0); x.bezierCurveTo(a1, b1, a2, b2, x1, y1); x.lineTo(x1 + dx, y1 + dy); x.bezierCurveTo(a2 + dx * 1.15, b2 + dy, a1 + dx * .85, b1 + dy, x0 + dx, y0 + dy); x.closePath(); x.clip();
      for (const [m, bl, al] of [[1.9, .42, .55], [.75, .2, .55], [.22, .07, .35]]) { x.filter = `blur(${b.w * bl * (b.soft || 1)}px)`; x.strokeStyle = rgba(b.color, al); x.lineWidth = b.w * m; x.beginPath(); x.moveTo(x0, y0); x.bezierCurveTo(a1, b1, a2, b2, x1, y1); x.stroke(); }
      x.restore();
      if (b.len) { x.save(); x.globalCompositeOperation = "destination-in"; const g = x.createLinearGradient(x0, y0, x1, y1); b.len.forEach(([s, al]) => g.addColorStop(s, `rgba(0,0,0,${al})`)); x.fillStyle = g; x.fillRect(0, 0, W, H); x.restore(); }
      c.save(); c.globalAlpha = b.a ?? 1; c.globalCompositeOperation = b.comp || "lighter"; c.filter = `blur(${b.blur ?? 2}px)`; c.drawImage(lay, 0, 0); c.restore();
    }
  }
  // sideways motion blur of the whole finished picture: n copies spread over px
  function smear(c, W, H, px = 7, n = 5) {
    const t = canvas(W, H); t.getContext("2d").drawImage(c.canvas, 0, 0); c.save();
    for (let i = 1; i < n; i++) { c.globalAlpha = 1 / (i + 1); c.drawImage(t, px * (i / (n - 1) - .5), 0); } c.restore();
  }
  /* One broad fold of silk: crisp along edge e, falling off softly to edge s (both bezier [x0,y0,c1x,c1y,c2x,c2y,x1,y1],
     same direction). len = [[share along, alpha]] fades its ends to black. */
  function fold(c, W, H, f) {
    const lay = canvas(W, H), x = lay.getContext("2d"), E = f.e, S = f.s;
    const mid = p => bez([[p[0], p[1]], [p[2], p[3]], [p[4], p[5]], [p[6], p[7]]], .5), m = mid(E), q = mid(S);
    // fall off at right angles to the run of the fold
    const tx = E[6] - E[0], ty = E[7] - E[1], L = Math.hypot(tx, ty), nx = -ty / L, ny = tx / L, d = (q[0] - m[0]) * nx + (q[1] - m[1]) * ny;
    const g = x.createLinearGradient(m[0], m[1], m[0] + nx * d, m[1] + ny * d); [[0, 1], [.25, .8], [.6, .38], [1, 0]].forEach(([p, al]) => g.addColorStop(p, rgba(f.color || "#a65619", al)));
    x.fillStyle = g; x.filter = `blur(${f.blur ?? 2}px)`; x.beginPath(); x.moveTo(E[0], E[1]); x.bezierCurveTo(E[2], E[3], E[4], E[5], E[6], E[7]); x.lineTo(S[6], S[7]); x.bezierCurveTo(S[4], S[5], S[2], S[3], S[0], S[1]); x.closePath(); x.fill(); x.filter = "none";
    if (f.len) { x.globalCompositeOperation = "destination-in"; const h = x.createLinearGradient(E[0], E[1], E[6], E[7]); f.len.forEach(([p, al]) => h.addColorStop(p, `rgba(0,0,0,${al})`)); x.fillStyle = h; x.fillRect(0, 0, W, H); }
    c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = f.a ?? 1; c.drawImage(lay, 0, 0); c.restore();
  }
  // many small beads of different size, some out of focus. keep = [x, y, w, h] left empty
  function beadField(c, W, H, o = {}) {
    const {n = 34, seed = 77, tones = ["#c07a30", "#ffb040", "#806040", "#d0481c"], keep, pearl = "#b07848"} = o, R = rng(seed);
    for (let i = 0; i < n; i++) { const x = R() * W, y = R() * H, s = R(), r = 1.8 + 8 * s * s * s, soft = R() > .55 ? 1 + 3 * R() : 0, tone = tones[Math.floor(R() * tones.length)];
      if (keep && x > keep[0] && x < keep[0] + keep[2] && y > keep[1] && y < keep[1] + keep[3]) continue;
      c.save(); c.globalAlpha = soft ? .65 : .95; if (soft) c.filter = `blur(${soft}px)`; bead(c, x, y, r, R() > .7 ? {kind: "pearl", tone: pearl} : {tone}); c.restore(); }
  }

  // fine grain and dark corners over the finished frame
  function finish(c, W, H, o = {}) {
    const {grain = .035, vignette = .3, seed = 3} = o;
    if (vignette) { const g = c.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, W * .66); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, `rgba(0,0,0,${vignette})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
    if (grain) { const n = canvas(256, 256), x = n.getContext("2d"), d = x.createImageData(256, 256), R = rng(seed); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = R() * 255; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); c.save(); c.globalAlpha = grain; c.globalCompositeOperation = "overlay"; c.fillStyle = c.createPattern(n, "repeat"); c.fillRect(0, 0, W, H); c.restore(); }
  }
  // a light bloom over everything bright
  function bloom(c, W, H, amount = .25, radius = 14) {
    const t = canvas(W, H), x = t.getContext("2d"); x.filter = `brightness(.85) contrast(1.6) blur(${radius}px)`; x.drawImage(c.canvas, 0, 0);
    c.save(); c.globalCompositeOperation = "screen"; c.globalAlpha = amount; c.drawImage(t, 0, 0); c.restore();
  }

  /* ---------- glass things ---------- */
  const rrect = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
  /* Pill or card of dark glass with a lit rim. o: fill [[stop, colour, alpha]], angle "x"|"y", rim colour, rimA, width, halo */
  function glass(c, x, y, w, h, r, o = {}) {
    const {fill = [[0, "#3a302c", .8], [1, "#1c1412", .85]], dir = "y", rim = "#ffd9a8", rimA = .85, width = 3, halo = 14, haloColor, haloA = .7, inner = .35, spill: spill_ = 0} = o;
    c.save();
    // spill: light thrown far round the rim, in the ramp's colours (or o.bands)
    if (spill_) spill(c, x2 => rrect(x2, x, y, w, h, r), {a: spill_, blue: o.blue, dy: o.drop || 0, bands: o.bands});
    if (halo) { c.shadowColor = rgba(haloColor || rim, haloA); c.shadowBlur = halo * 2; c.strokeStyle = rgba(rim, .5); c.lineWidth = width; rrect(c, x, y, w, h, r); c.stroke(); c.shadowBlur = 0; }
    const g = dir === "y" ? c.createLinearGradient(0, y, 0, y + h) : c.createLinearGradient(x, y, x + w, y + h); for (const [s, col, a] of fill) g.addColorStop(s, rgba(col, a));
    c.fillStyle = g; rrect(c, x, y, w, h, r); c.fill();
    if (inner) { c.save(); rrect(c, x, y, w, h, r); c.clip(); c.filter = `blur(${width * 3}px)`; c.strokeStyle = rgba(rim, inner); c.lineWidth = width * 4; rrect(c, x, y, w, h, r); c.stroke(); c.restore(); }
    c.shadowColor = rgba(haloColor || rim, .9); c.shadowBlur = halo * .5; c.strokeStyle = rgba(rim, rimA); c.lineWidth = width; rrect(c, x, y, w, h, r); c.stroke();
    c.restore();
  }
  // a short hot streak running along a rim
  function rimStreak(c, x0, y0, x1, y1, x2, y2, o = {}) {
    const {color = "#ffb060", width = 5, a = 1} = o; c.save(); c.globalCompositeOperation = "lighter"; c.lineCap = "round";
    const g = c.createLinearGradient(x0, y0, x2, y2); g.addColorStop(0, rgba(color, 0)); g.addColorStop(.6, rgba("#fff6e0", a)); g.addColorStop(1, rgba(color, 0));
    for (const [m, b, al] of [[5, 9, .5], [2, 3, .7], [.8, .5, 1]]) { c.globalAlpha = al; c.filter = `blur(${b}px)`; c.strokeStyle = g; c.lineWidth = width * m; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(x1, y1, x2, y2); c.stroke(); }
    c.restore();
  }

  /* matt trail: one colour, soft, the same along its length, only its tail fades (no bright wire inside) */
  function band(c, pos, t, o = {}) {
    const {len = .28, width = 9, color = "#c9794f", blur = 1.2, tail = .35, a = 1, n = 60, from = -1e9} = o, p = [];
    for (let i = 0; i <= n; i++) p.push(pos(Math.max(from, t - len * (1 - i / n))));
    const g = c.createLinearGradient(p[0].x, p[0].y, p[n].x, p[n].y); g.addColorStop(0, rgba(color, 0)); g.addColorStop(tail, rgba(color, a * .85)); g.addColorStop(1, rgba(color, a));
    c.save(); c.filter = `blur(${blur}px)`; c.strokeStyle = g; c.lineWidth = width; c.lineCap = "round"; c.lineJoin = "round"; c.beginPath(); p.forEach((q, i) => c[i ? "lineTo" : "moveTo"](q.x, q.y)); c.stroke(); c.restore();
  }
  /* a dot grid seen at a slant: yl/yr = row start and step at the left and right edge, col = column x list.
     Near the light (focus {x, y, r}) a dot grows and is drawn out toward it. skip = [x, y, w, h] kept clear for words */
  function tiltGrid(c, W, o) {
    const {cols, yl, yr, rows = 14, r = 2.1, near = "#b87860", farColor = "#77727a", focus, skip = [], a = .75} = o;
    c.save();
    for (let j = 0; j < rows; j++) for (const x of cols) {
      const u = x / W, y = mix(yl[0] + j * yl[1], yr[0] + j * yr[1], u);
      if (skip.some(([sx, sy, sw, sh]) => x > sx && x < sx + sw && y > sy && y < sy + sh)) continue;
      let k = 0, ang = 0; if (focus) { const d = Math.hypot(x - focus.x, y - focus.y); k = Math.exp(-((d / focus.r) ** 2)); ang = Math.atan2(y - focus.y, x - focus.x); }
      const col = key([[0, near], [1, farColor]], u);
      c.fillStyle = k > .2 ? key([[.2, col], [.8, "#ffc890"]], k) : rgba(col, a * (1 - .45 * u)); c.beginPath(); c.ellipse(x, y, r * (1 - .25 * u) * (1 + 1.3 * k), r * (1 - .25 * u) * (1 + .4 * k), ang, 0, TAU); c.fill();
    }
    c.restore();
  }

  /* ---------- flat glass pane (S5) and the hot streak on its own rim (S6) ---------- */
  /* path(g) builds the outline. box = [x, y, w, h]. What is already on the canvas is seen blurred, a little enlarged and darkened;
     the rim is one hairline whose strength falls off from the lamp o.lamp = [x, y, reach]. */
  function pane(c, path, box, o = {}) {
    const {blur = 12, zoom = 1.04, shift = [0, 0], smoke = "#1a1210", a = .58, fill, band = .14, bandColor = "#d8c8c0", rim = "#c8b8ac", rimA = .5, width = 1.3, lamp} = o, [x, y, w, h] = box, cv = c.canvas;
    const bg = canvas(cv.width, cv.height), g = bg.getContext("2d"); g.filter = `blur(${blur}px)`; g.drawImage(cv, 0, 0);
    c.save(); c.save(); path(c); c.clip(); const cx = x + w / 2 + shift[0], cy = y + h / 2 + shift[1];
    c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-(x + w / 2), -(y + h / 2)); c.drawImage(bg, 0, 0); c.restore();
    c.save(); path(c); c.clip();
    if (fill) { const q = c.createLinearGradient(x, y, x + (o.across ? w : 0), y + h); for (const [s2, col, al] of fill) q.addColorStop(s2, rgba(col, al)); c.fillStyle = q; } else c.fillStyle = rgba(smoke, a);
    c.fillRect(x - 20, y - 20, w + 40, h + 40);
    c.filter = "blur(7px)"; c.strokeStyle = rgba(bandColor, band); c.lineWidth = 20; path(c); c.stroke(); c.restore();
    if (rimA) { let col = rgba(rim, rimA); if (lamp) { const q = c.createRadialGradient(lamp[0], lamp[1], 0, lamp[0], lamp[1], lamp[2]); q.addColorStop(0, rgba(rim, rimA)); q.addColorStop(1, rgba(rim, rimA * .18)); col = q; }
      c.filter = "blur(.5px)"; c.strokeStyle = col; c.lineWidth = width; path(c); c.stroke(); }
    c.restore();
  }
  /* hot light lying ON a rim: the same path is stroked and masked round (x, y), so it can never leave the glass; thick in the middle,
     tapering to nothing at both ends. o.reach = half length in px, o.width = core thickness */
  function streak(c, path, x, y, o = {}) {
    const {reach = 180, width = 7, core = "#fff8e2", mid = "#f0a880", far = "#a05838", a = 1} = o, W = c.canvas.width, H = c.canvas.height;
    c.save(); c.globalCompositeOperation = "lighter";
    for (const [wd, bl, col, al, rr] of [[width * 4, width * 1.6, far, .55, 1.15], [width * 1.8, width * .5, mid, .65, 1], [1.4, .4, mid, .9, 1.25], [width, 1.6, core, .9, .55], [width * .55, .6, core, 1, .38]]) {
      const t = canvas(W, H), g = t.getContext("2d"); g.filter = `blur(${bl}px)`; g.strokeStyle = col; g.lineWidth = wd; path(g); g.stroke(); g.filter = "none"; g.globalCompositeOperation = "destination-in";
      const q = g.createRadialGradient(x, y, 0, x, y, reach * rr); [[0, 1], [.3, .75], [.65, .28], [1, 0]].forEach(([s2, v]) => q.addColorStop(s2, `rgba(0,0,0,${v})`)); g.fillStyle = q; g.fillRect(0, 0, W, H);
      c.globalAlpha = al * a; c.drawImage(t, 0, 0); }
    c.restore();
  }
  /* oval light with a long soft tail to nothing (S7): no edge to be seen */
  function lamp(c, x, y, rx, ry, color = "#8a4010", a = 1) {
    c.save(); c.globalCompositeOperation = "lighter"; c.translate(x, y); c.scale(rx, ry); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
    for (let i = 0; i <= 10; i++) { const r = i / 10; g.addColorStop(r, rgba(color, a * Math.max(0, Math.exp(-4.2 * r * r) - .015 * r))); }
    g.addColorStop(1, rgba(color, 0)); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore();
  }
  /* one silk fold (S10): razor edge along the bezier e, black at once outside it, a long soft side toward bezier s.
     f = {e, s, a, color, soft (px blur of the edge), len: [[share, alpha]]} */
  function crease(c, W, H, f) {
    const lay = canvas(W, H), x = lay.getContext("2d"), E = f.e, S = f.s, col = f.color || "#a8500c";
    const curve = k => E.map((v, i) => mix(v, S[i], k));
    const shape = () => { const F = curve(1.25); x.beginPath(); x.moveTo(E[0], E[1]); x.bezierCurveTo(E[2], E[3], E[4], E[5], E[6], E[7]); x.lineTo(F[6], F[7]); x.bezierCurveTo(F[4], F[5], F[2], F[3], F[0], F[1]); x.closePath(); };
    const d = Math.hypot(S[0] + S[6] - E[0] - E[6], S[1] + S[7] - E[1] - E[7]) / 2 || 100;
    x.save(); shape(); x.clip();
    for (const [m, bl, al] of [[2.2, .3, .42], [1.1, .2, .4], [.45, .1, .34], [.12, .035, .5]]) { x.filter = `blur(${d * bl}px)`; x.strokeStyle = rgba(col, al); x.lineWidth = d * m; x.beginPath(); x.moveTo(E[0], E[1]); x.bezierCurveTo(E[2], E[3], E[4], E[5], E[6], E[7]); x.stroke(); }
    x.restore();
    if (f.len) { x.globalCompositeOperation = "destination-in"; const h = x.createLinearGradient(E[0], E[1], E[6], E[7]); f.len.forEach(([p, al]) => h.addColorStop(p, `rgba(0,0,0,${al})`)); x.fillStyle = h; x.fillRect(0, 0, W, H); }
    c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = f.a ?? 1; c.filter = `blur(${f.soft ?? 1.5}px)`; c.drawImage(lay, 0, 0); c.restore();
  }

  /* A hanging cloth in the dark: broad folds, each ending in one crisp edge and falling off softly behind it.
     edges = where the crisp edges cross the top line (px; soft side is left of them), lean = px to the left per px down,
     wave = how much they swing, width = px until a fold is dark, crisp = px of the edge, lamps = [[x, y, rx, ry, strength], ...]: cloth is seen only where light falls. */
  function cloth(c, W, H, o = {}) {
    const {edges = [W * .36, W * .81, W * 1.25], lean = .57, wave = 38, width = 330, crisp = 5, color = "#b8641a", base = .14, lamps = [[W * .5, H * .5, W * .4, H * .7, 1]], phase = 0, a = 1} = o;
    const k = 2, w = Math.ceil(W / k), h = Math.ceil(H / k), lay = canvas(w, h), x = lay.getContext("2d"), im = x.createImageData(w, h), D = im.data, v = parseInt(color.slice(1), 16), C = [v >> 16, v >> 8 & 255, v & 255], E = [...edges].sort((p, q) => p - q);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const X = i * k, Y = j * k, u = X + lean * Y + wave * Math.sin(Y / H * 5.2 + X / W * 1.6 + phase) + wave * .4 * Math.sin(Y / H * 9.7 - X / W * 3 + phase * 1.7); let b = 0;
      for (let n = 0; n < E.length; n++) { const d = E[n] - u, wd = width * (.75 + .5 * ((n * .618 + .3) % 1)); if (d > -crisp && d < wd) { const f = 1 - Math.max(0, d) / wd; b = Math.max(b, Math.min(1, (d + crisp) / (2 * crisp)) * f * f * (3 - 2 * f)); } }
      let L = base; for (const [lx, ly, rx, ry, s] of lamps) L += s * Math.exp(-(((X - lx) / rx) ** 2 + ((Y - ly) / ry) ** 2)); const q = (j * w + i) * 4, m = b * L * a;
      D[q] = C[0] * m; D[q + 1] = C[1] * m; D[q + 2] = C[2] * m; D[q + 3] = 255;
    }
    x.putImageData(im, 0, 0); c.save(); c.globalCompositeOperation = "lighter"; c.imageSmoothingQuality = "high"; c.drawImage(lay, 0, 0, W, H); c.restore();
  }
  /* diagonal silk bands: f = {e: [bezier] = the crisp edge, w: width (+ to the right of it, - to the left), color, a}.
     One side is crisp, the other fades a long way; what lies between two bands stays dark. */
  function folds(c, W, H, list, o = {}) {
    const {color = "#8a4210", a = 1, blur = 3} = o, lay = canvas(W, H), x = lay.getContext("2d");
    const curve = (E, dx) => { x.beginPath(); x.moveTo(E[0] + dx, E[1]); x.bezierCurveTo(E[2] + dx, E[3], E[4] + dx, E[5], E[6] + dx, E[7]); };
    for (const f of list) {
      x.clearRect(0, 0, W, H); x.lineCap = "butt"; const N = 26;
      for (let i = 0; i < N; i++) { const q = i / (N - 1), al = Math.min(1, .45 + q * 5) * Math.pow(1 - q, 1.6); x.strokeStyle = rgba(f.color || color, al * .34); x.lineWidth = Math.abs(f.w) / N * 4; curve(f.e, f.w * q); x.stroke(); }
      c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = cl((f.a ?? 1) * a); c.filter = `blur(${f.blur ?? blur}px)`; c.drawImage(lay, 0, 0); c.restore();
    }
  }
  /* lamp light on a ground: weak and uneven, one wide oval plus a few off-centre ones */
  function mottle(c, x, y, rx, ry, color, a = 1, seed = 5) {
    const R = rng(seed); lamp(c, x, y, rx, ry, color, a * .65);
    for (let i = 0; i < 6; i++) lamp(c, x + (R() - .5) * rx * 1.1, y + (R() - .5) * ry * 1.1, rx * (.25 + .3 * R()), ry * (.18 + .25 * R()), color, a * (.2 + .25 * R()));
  }

  /* ---------- glossy solids, drawn flat ---------- */
  function ball(c, x, y, r, o = {}) {
    const {base = "#f0521c", dark = "#8c1d06", light = "#ff8a48", gloss = 1, rim = "#ff9a40"} = o; c.save();
    const g = c.createRadialGradient(x - r * .3, y - r * .35, r * .1, x, y, r * 1.05); g.addColorStop(0, light); g.addColorStop(.45, base); g.addColorStop(1, dark);
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.clip();
    glow(c, x + r * .1, y + r * .95, r, [[0, rim, .55], [1, rim, 0]]);
    if (gloss) {
      c.globalCompositeOperation = "screen"; c.filter = `blur(${r * .02}px)`; c.fillStyle = `rgba(255,255,255,${.95 * gloss})`; c.beginPath(); c.ellipse(x - r * .34, y - r * .42, r * .17, r * .08, -.55, 0, TAU); c.fill();
      c.strokeStyle = `rgba(255,235,215,${.7 * gloss})`; c.lineCap = "round"; c.lineWidth = r * .06; c.beginPath(); c.arc(x, y, r * .74, 2.7, 3.55); c.stroke(); c.beginPath(); c.arc(x, y, r * .72, -.45, .05); c.stroke();
      c.filter = `blur(${r * .06}px)`; c.lineWidth = r * .1; c.strokeStyle = `rgba(255,190,140,${.35 * gloss})`; c.beginPath(); c.arc(x, y - r * .1, r * .66, .9, 1.9); c.stroke();
    }
    c.restore();
  }
  const poly = (c, p) => { c.beginPath(); p.forEach(([x, y], i) => c[i ? "lineTo" : "moveTo"](x, y)); c.closePath(); };
  // rounded cube from its three visible faces: faces = [{p: [[x,y]...], color, color2}], edges = [[x0,y0,x1,y1]] that catch light
  function cube(c, faces, edges, o = {}) {
    const {round = 14, shine = "#ffb060"} = o; c.save(); c.lineJoin = "round";
    for (const f of faces) { const [a, b] = [f.p[0], f.p[2]], g = c.createLinearGradient(a[0], a[1], b[0], b[1]); g.addColorStop(0, f.color); g.addColorStop(1, f.color2 || f.color); c.fillStyle = c.strokeStyle = g; c.lineWidth = round; poly(c, f.p); c.stroke(); c.fill(); }
    c.globalCompositeOperation = "lighter"; c.lineCap = "round";
    for (const [x0, y0, x1, y1, a = .7, w = 4] of edges) { const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, rgba(shine, a * .3)); g.addColorStop(.5, rgba("#ffe6c4", a)); g.addColorStop(1, rgba(shine, a * .2)); c.filter = "blur(1.2px)"; c.strokeStyle = g; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); }
    c.restore();
  }
  // cone seen from the tip side or from the side: tip point, base ellipse
  function cone(c, tip, centre, rx, ry, rot, o = {}) {
    const {base = "#e8cdb8", dark = "#8d6248", light = "#fff1e4"} = o, [tx, ty] = tip, [bx, by] = centre; c.save();
    const nx = -Math.sin(rot), ny = Math.cos(rot), g = c.createLinearGradient(bx - nx * ry, by - ny * ry, bx + nx * ry, by + ny * ry);
    g.addColorStop(0, light); g.addColorStop(.5, base); g.addColorStop(1, dark); c.fillStyle = g;
    c.beginPath(); c.ellipse(bx, by, rx, ry, rot, 0, TAU); c.fill();
    const L = Math.hypot(tx - bx, ty - by), ux = (tx - bx) / L, uy = (ty - by) / L, px = -uy, py = ux, W = Math.max(rx, ry) * .96;
    c.beginPath(); c.moveTo(bx + px * W, by + py * W); c.quadraticCurveTo(tx + px * 8, ty + py * 8, tx, ty); c.quadraticCurveTo(tx - px * 8, ty - py * 8, bx - px * W, by - py * W); c.closePath();
    const h = c.createLinearGradient(bx - px * W, by - py * W, bx + px * W, by + py * W); h.addColorStop(0, dark); h.addColorStop(.4, base); h.addColorStop(.68, light); h.addColorStop(1, base); c.fillStyle = h; c.fill();
    glow(c, tx, ty, 14, [[0, "#ffffff", .7], [1, "#ffffff", 0]]);
    c.restore();
  }
  // polished ring: thin dark tube, sharp hot highlights with darkness between them
  function torus(c, x, y, rx, ry, rot, tube, o = {}) {
    const {dark = "#1c0a02", mid = "#8a4a0c", light: hi = "#ffc860", core = "#fffbe8", seed = 4} = o; c.save(); c.translate(x, y); c.rotate(rot); c.lineCap = "round";
    const ring = (dx, dy, a0, a1, w, col, b = 0) => { c.filter = b ? `blur(${b}px)` : "none"; c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.ellipse(0, 0, rx + dx, ry + dy, 0, a0, a1); c.stroke(); };
    const g = c.createLinearGradient(-rx, -ry, rx, ry); [[0, dark], [.35, mid], [.55, dark], [.8, mid], [1, dark]].forEach(s => g.addColorStop(...s));
    ring(0, 0, 0, TAU, tube, g); ring(0, 0, 0, TAU, tube * .26, rgba(dark, .8), 1.5); ring(tube * .22, tube * .22, -.9, .8, tube * .22, rgba(hi, .55), 3); ring(-tube * .2, -tube * .2, 2.0, 3.6, tube * .18, rgba(hi, .45), 3);
    c.globalCompositeOperation = "lighter"; const T = tube / 2;
    for (const [off, a0, a1, w] of [[T - 2, -1.2, .9, 3], [T - 2, 2.2, 3.5, 2.2], [-T + 3, 1.6, 3.9, 2.6], [-T + 3, -.5, .5, 2], [T * .25, -.55, .25, 5], [-T * .3, 2.4, 2.9, 4], [T * .15, 1.1, 1.5, 3]]) { ring(off, off, a0, a1, w * 3, rgba(hi, .45), 3); ring(off, off, a0, a1, w, rgba(hi, .95), .5); ring(off, off, a0 + (a1 - a0) * .3, a1 - (a1 - a0) * .3, w * .55, core); }
    // two hot spots where the lamp is mirrored
    c.filter = "none"; for (const [ang, r] of [[-.45, tube * .42], [2.55, tube * .3]]) glow(c, rx * Math.cos(ang), ry * Math.sin(ang), r, [[0, core, 1], [.35, hi, .8], [1, hi, 0]]);
    c.restore();
  }
  // small mirror bead or matte pearl
  function bead(c, x, y, r, o = {}) {
    const {tone = "#c07a30", kind = "mirror"} = o; c.save();
    const g = c.createRadialGradient(x - r * .3, y - r * .3, 0, x, y, r);
    if (kind === "pearl") { g.addColorStop(0, "#fff0e0"); g.addColorStop(1, tone); } else { g.addColorStop(0, "#050302"); g.addColorStop(.55, "#1a0e06"); g.addColorStop(1, tone); }
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    if (kind !== "pearl") { glow(c, x - r * .3, y - r * .35, r * .45, [[0, "#ffffff", 1], [1, "#ffffff", 0]]); c.globalCompositeOperation = "lighter"; c.strokeStyle = rgba(tone, .9); c.lineWidth = Math.max(1, r * .14); c.beginPath(); c.arc(x, y, r * .7, .4, 2.3); c.stroke(); }
    c.restore();
  }

  /* ---------- real glossy solids (S9): three.js (window.THREE) with ONE painted room for every reflection ----------
     o.room = {base, boxes: [[u, v, w, h, colour, blur]]} as shares of an all-round picture: u .75 = behind the camera, u 1 = left, .5 = right, v 0 = up.
     list = [{g: 'ball'|'torus'|'cube'|'cone', x, y (frame px), z, r, ... , rot: [x, y, z], mat: {color, metal, rough, env, coat}}]
     -> a canvas of the frame size with only the solids. One unit = one frame pixel at depth 0. */
  function solids(W, H, list, o = {}) {
    const T = window.THREE, R = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
    R.setPixelRatio(2); R.setSize(W, H); R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = o.exposure ?? 1.15;
    const scene = new T.Scene(), fov = 20, D = H / 2 / Math.tan(fov * Math.PI / 360), cam = new T.PerspectiveCamera(fov, W / H, 10, D * 3); cam.position.z = D;
    const room = o.room || {}, e = canvas(1024, 512), g = e.getContext("2d"); g.fillStyle = room.base || "#140a06"; g.fillRect(0, 0, 1024, 512);
    for (const [u, v, w, h, col, bl = 6] of room.boxes || []) { g.save(); g.filter = `blur(${bl}px)`; g.fillStyle = col; for (const du of [-1, 0, 1]) g.fillRect((u - w / 2 + du) * 1024, (v - h / 2) * 512, w * 1024, h * 512); g.restore(); }
    const tex = new T.CanvasTexture(e); tex.mapping = T.EquirectangularReflectionMapping; tex.colorSpace = T.SRGBColorSpace; scene.environment = new T.PMREMGenerator(R).fromEquirectangular(tex).texture;
    for (const [col, k, dir] of o.lights || [["#ffffff", .6, [-1, 1, 1]]]) { const l = new T.DirectionalLight(col, k); l.position.set(...dir); scene.add(l); }
    for (const s of list) {
      let geo; const r = s.r;
      if (s.g === "ball") geo = new T.SphereGeometry(r, 64, 48);
      else if (s.g === "torus") geo = new T.TorusGeometry(r, s.tube, 48, 128);
      else if (s.g === "cube") { const a = r, b = s.round || r * .12, sh = new T.Shape(), q = a - b; sh.moveTo(-q, -a); sh.lineTo(q, -a); sh.quadraticCurveTo(a, -a, a, -q); sh.lineTo(a, q); sh.quadraticCurveTo(a, a, q, a); sh.lineTo(-q, a); sh.quadraticCurveTo(-a, a, -a, q); sh.lineTo(-a, -q); sh.quadraticCurveTo(-a, -a, -q, -a);
        geo = new T.ExtrudeGeometry(sh, {depth: (s.deep || 2 * a) - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 8, curveSegments: 12}); geo.translate(0, 0, -((s.deep || 2 * a) - 2 * b) / 2); }
      else if (s.g === "cone") { const h = s.h, p = s.dome ? [[.001, -h * .15], [r * .34, -h * .14], [r * .6, -h * .112], [r * .8, -h * .07], [r * .93, -h * .015], [r, h * .055], [r * .96, h * .12]] : [[0, -h * .06], [r * .82, -h * .05], [r * .95, -h * .02], [r, h * .05], [r * .96, h * .1]]; for (let i = 1; i <= 8; i++) p.push([r * .96 * (1 - i / 9), h * .1 + (h * .9) * i / 9]); if (s.blunt) p.push([r * .1, h * .92], [r * .085, h * .955], [r * .055, h * .975], [.001, h * .985]); else p.push([r * .07, h * .96], [r * .035, h * .995], [.001, h]); geo = new T.LatheGeometry(p.map(q => new T.Vector2(q[0] || .001, q[1])), 72); geo.computeVertexNormals(); }
      const m = s.mat || {}, mat = new T.MeshPhysicalMaterial({color: m.color || "#ffffff", metalness: m.metal ?? 1, roughness: m.rough ?? .08, envMapIntensity: m.env ?? 1, clearcoat: m.coat || 0, clearcoatRoughness: .05});
      const mesh = new T.Mesh(geo, mat), k = (D - (s.z || 0)) / D; mesh.scale.setScalar(k); mesh.position.set((s.x - W / 2) * k, (H / 2 - s.y) * k, s.z || 0); mesh.rotation.set(...(s.rot || [0, 0, 0])); scene.add(mesh);
      // o face: a painted panel set into the front of a cube
      if (s.face) { const q = r - (s.round || r * .12) * 1.25, sh = new T.Shape(); sh.moveTo(-q, -q); sh.lineTo(q, -q); sh.lineTo(q, q); sh.lineTo(-q, q); const f = new T.Mesh(new T.ShapeGeometry(sh), new T.MeshBasicMaterial({color: s.face, toneMapped: false})); f.position.z = (s.deep || 2 * r) / 2 + .6; mesh.add(f); }
    }
    R.render(scene, cam); const out = canvas(W, H), x = out.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(R.domElement, 0, 0, W, H); R.dispose(); R.forceContextLoss(); return out;
  }
  /* a solid's soft coloured halo of its own, under it */
  function halo(c, img, color, blur, a = 1) { c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = a; c.shadowColor = color; c.shadowBlur = blur; c.drawImage(img, 0, 0); c.restore(); }

  /* ---------- flat things on a tilted plane ---------- */
  // projective map of the unit square to four corners [tl, tr, br, bl]
  function quadMap(q) {
    const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3, den = dx1 * dy2 - dx2 * dy1;
    const g = (sx * dy2 - dx2 * sy) / den, h = (dx1 * sy - sx * dy1) / den;
    return (u, v) => { const w = g * u + h * v + 1; return [((x1 - x0 + g * x1) * u + (x3 - x0 + h * x3) * v + x0) / w, ((y1 - y0 + g * y1) * u + (y3 - y0 + h * y3) * v + y0) / w]; };
  }
  // draw a picture through any map (u, v in 0..1) as small triangles
  function warp(c, img, map, nx = 24, ny = 10) {
    const W = img.width, H = img.height;
    const tri = (s, d) => {
      const [[u0, v0], [u1, v1], [u2, v2]] = s, [[x0, y0], [x1, y1], [x2, y2]] = d, det = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0);
      const a = ((x1 - x0) * (v2 - v0) - (x2 - x0) * (v1 - v0)) / det, b = ((y1 - y0) * (v2 - v0) - (y2 - y0) * (v1 - v0)) / det, cc = ((x2 - x0) * (u1 - u0) - (x1 - x0) * (u2 - u0)) / det, dd = ((y2 - y0) * (u1 - u0) - (y1 - y0) * (u2 - u0)) / det;
      const mx = (x0 + x1 + x2) / 3, my = (y0 + y1 + y2) / 3, g = d.map(([x, y]) => { const l = Math.hypot(x - mx, y - my) || 1; return [x + (x - mx) / l * .7, y + (y - my) / l * .7]; });
      c.save(); poly(c, g); c.clip(); c.transform(a, b, cc, dd, x0 - a * u0 - cc * v0, y0 - b * u0 - dd * v0); c.drawImage(img, 0, 0); c.restore();
    };
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      const U = [i / nx, (i + 1) / nx], V = [j / ny, (j + 1) / ny], s = [[U[0] * W, V[0] * H], [U[1] * W, V[0] * H], [U[1] * W, V[1] * H], [U[0] * W, V[1] * H]], d = [map(U[0], V[0]), map(U[1], V[0]), map(U[1], V[1]), map(U[0], V[1])];
      tri([s[0], s[1], s[2]], [d[0], d[1], d[2]]); tri([s[0], s[2], s[3]], [d[0], d[2], d[3]]);
    }
  }
  // grid on a plane: map(u,v) -> screen; nu x nv lines
  function planeGrid(c, map, o = {}) {
    const {nu = 20, nv = 10, color = "#8a6450", a = .45, width = 1.2, u0 = 0, u1 = 1, v0 = 0, v1 = 1, steps = 24} = o;
    c.save(); c.strokeStyle = rgba(color, a); c.lineWidth = width;
    const line = f => { c.beginPath(); for (let i = 0; i <= steps; i++) c[i ? "lineTo" : "moveTo"](...f(i / steps)); c.stroke(); };
    for (let i = 0; i <= nu; i++) line(s => map(mix(u0, u1, i / nu), mix(v0, v1, s)));
    for (let j = 0; j <= nv; j++) line(s => map(mix(u0, u1, s), mix(v0, v1, j / nv)));
    c.restore();
  }
  /* ---------- easing curve drawn as a picture ---------- */
  const bez = (p, u) => { const v = 1 - u, f = [v * v * v, 3 * v * v * u, 3 * v * u * u, u * u * u]; return [0, 1].map(k => f[0] * p[0][k] + f[1] * p[1][k] + f[2] * p[2][k] + f[3] * p[3][k]); };
  // p = 4 points. Beads stand at equal TIME steps (so they crowd where it is slow); a glow cluster sits at time `now`
  function easeCurve(c, p, o = {}) {
    const {frames = 24, now = .55, color = "#ff9a3c", bead: br = 6} = o; c.save();
    const path = () => { c.beginPath(); c.moveTo(...p[0]); c.bezierCurveTo(...p[1], ...p[2], ...p[3]); };
    c.globalCompositeOperation = "lighter";
    for (const [w, b, al, col] of [[10, 8, .35, color], [3.5, .8, .95, color], [1.2, 0, .8, "#fff2cc"]]) { c.filter = b ? `blur(${b}px)` : "none"; c.strokeStyle = rgba(col, al); c.lineWidth = w; path(); c.stroke(); }
    c.filter = "none";
    for (let i = 1; i < frames; i++) { const u = i / frames, [x, y] = bez(p, u), k = Math.exp(-(((u - now) / .11) ** 2)); if (k > .15) glow(c, x, y, br * (2 + 2 * k), [[0, "#ffd050", .6 * k], [1, color, 0]]); c.fillStyle = k > .15 ? rgba("#ffd84c", cl(.4 + k)) : "rgba(215,170,140,.6)"; c.beginPath(); c.arc(x, y, br * (.65 + .95 * k), 0, TAU); c.fill(); }
    c.restore();
    for (const [a, b] of [[p[0], p[1]], [p[3], p[2]]]) { c.save(); c.strokeStyle = "rgba(235,228,224,.75)"; c.lineWidth = 1.6; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); c.fillStyle = "#140c08"; c.lineWidth = 2.6; c.beginPath(); c.arc(...b, 4.5, 0, TAU); c.fill(); c.stroke(); c.fillStyle = "#ffdf8a"; c.shadowColor = "#ffa030"; c.shadowBlur = 10; c.translate(...a); c.rotate(Math.PI / 4); c.fillRect(-7, -7, 14, 14); c.restore(); }
  }

  return {cloth, folds, mottle, solids, halo, band, tiltGrid, pane, streak, lamp, crease, RAMP, ramp, light, spill, smear, fold, beadField, LEAD, cl, mix, seg, sm, out3, rng, key, rgba, canvas, fonts, glow, dotHead, trail, hopPath, ripple, lightRing, sparks, leadDot, wordHit, fitText, dotGrid, dust, silk, finish, bloom, glass, rimStreak, ball, cube, cone, torus, bead, quadMap, warp, planeGrid, bez, easeCurve};
})();

const M = (() => {
  /* font = "'Inter Tight'" or with its weight in front: "700 'Inter Tight'", "italic 400 'Instrument Serif'" */
  const face = (s, f) => { const m = /^((?:italic )?\d+) (.+)$/.exec(f); return m ? `${m[1]} ${s}px ${m[2]}` : `${s}px ${f}`; };
  const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, q) => a + (b - a) * q, seg = (t, a, b) => clamp((t - a) / (b - a));
  const out = x => 1 - Math.pow(1 - x, 3), smooth = x => x * x * (3 - 2 * x);
  // value from measured keys [[t,v],...]; v is a number or an array; straight lines between keys (keys are one per frame where it matters)
  const kf = (keys, t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [a, u] = keys[i - 1], [b, v] = keys[i], q = (t - a) / (b - a); return Array.isArray(u) ? u.map((x, j) => mix(x, v[j], q)) : mix(u, v, q); }
    return keys[keys.length - 1][1];
  };
  const rnd = (i, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const noise = (x, y, s) => { const xi = Math.floor(x), yi = Math.floor(y), u = smooth(x - xi), v = smooth(y - yi), h = (a, b) => rnd(a + b * 57, s); return mix(mix(h(xi, yi), h(xi + 1, yi), u), mix(h(xi, yi + 1), h(xi + 1, yi + 1), u), v); };
  const fbm = (x, y, s, oct = 4) => { let v = 0, a = .5; for (let i = 0; i < oct; i++) { v += a * noise(x, y, s + i); x *= 2.03; y *= 2.03; a *= .5; } return v / (1 - Math.pow(.5, oct)); };
  const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const rrect = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };

  /* Living pale ground: a small grid of colours, upscaled smoothly; the knots wander slowly.
     grid = rows of '#rrggbb' sampled from the reference. drift = px of wander, speed = turns per second. */
  function meshGround(c, W, H, grid, t, {drift = .12, speed = .08, seed = 3} = {}) {
    const ny = grid.length, nx = grid[0].length, w = 160, h = 90, k = canvas(w, h), g = k.getContext('2d'), im = g.createImageData(w, h), G = grid.map(r => r.map(rgb));
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const wx = (noise(x / 40, y / 40 + t * speed, seed) - .5) * drift, wy = (noise(x / 40 + t * speed, y / 40, seed + 9) - .5) * drift;
      const fx = clamp(x / (w - 1) + wx) * (nx - 1), fy = clamp(y / (h - 1) + wy) * (ny - 1), i = Math.min(nx - 2, fx | 0), j = Math.min(ny - 2, fy | 0), u = smooth(fx - i), v = smooth(fy - j), p = (y * w + x) * 4;
      for (let q = 0; q < 3; q++) im.data[p + q] = mix(mix(G[j][i][q], G[j][i + 1][q], u), mix(G[j + 1][i][q], G[j + 1][i + 1][q], u), v) + (rnd(p + q, 5) - .5) * 1.2;
      im.data[p + 3] = 255;
    }
    g.putImageData(im, 0, 0); c.save(); c.imageSmoothingQuality = 'high'; c.drawImage(k, 0, 0, W, H); c.restore();
  }

  /* Letter positions with tracking (part of the size). Returns [[char, x, width]], total width. */
  function layout(c, text, size, track) {
    let x = 0; const L = [...text].map((ch, i) => { const w = c.measureText(ch).width; const kern = i ? c.measureText(text[i - 1] + ch).width - c.measureText(text[i - 1]).width - w : 0; x += kern; const r = [ch, x, w]; x += w + track * size; return r; });
    return [L, x - track * size];
  }

  /* One line of words.  x = left edge (or centre with align:'center'), y = baseline.
     soft: constant edge blur in px (a film word is never razor sharp).
     sweep: {p: letter index under the light, width: in letters, color} - the light runs letter by letter; move p with time.
     letter(i) -> {alpha, blur, dy, scale, color} lets each letter arrive on its own. */
  function word(c, text, o) {
    const {x, y, size, font = "700 'Bricolage Grotesque'", track = 0, color = '#000', align = 'left', soft = 0, sweep, letter, alpha = 1} = o;
    c.save(); c.font = face(size, font); c.textBaseline = 'alphabetic';
    const [L, W] = layout(c, text, size, track), X = align === 'center' ? x - W / 2 : x;
    L.forEach(([ch, lx, lw], i) => {
      const s = letter ? letter(i) : {}; let col = s.color || color;
      const b = Math.hypot(soft, s.blur || 0), sc = s.scale || 1;
      c.save(); c.globalAlpha *= alpha * (s.alpha ?? 1); c.filter = b > .05 ? `blur(${b}px)` : 'none';
      c.translate(X + lx + lw / 2, y + (s.dy || 0)); c.scale(sc, sc);
      /* the light is one soft band across the word, so it slides THROUGH a letter and does not switch letters on and off */
      let fill = col;
      if (sweep) {
        const at = n => { const j = clamp(Math.floor(n), 0, L.length - 1), q = n - j, a = L[j][1] + L[j][2] / 2, b = j + 1 < L.length ? L[j + 1][1] + L[j + 1][2] / 2 : a + L[j][2]; return mix(a, b, q); };
        const x0 = at(sweep.p) - (lx + lw / 2), half = (sweep.width || .8) * size * .55, A = rgb(col), B = rgb(sweep.color || '#dfe6fb');
        fill = c.createLinearGradient(x0 - half, 0, x0 + half, 0);
        for (let n = 0; n <= 10; n++) { const k = smooth(clamp(1 - Math.abs(n - 5) / 5)) * (sweep.k ?? .9); fill.addColorStop(n / 10, `rgb(${A.map((v, j) => Math.round(mix(v, B[j], k)))})`); }
      }
      c.fillStyle = fill; c.fillText(ch, -lw / 2, 0); c.restore();
    });
    c.restore(); return W;
  }

  /* A list wheel: the lit row in the middle, neighbours fade and blur with distance; a small arrow points at the lit one.
     pos = index in the middle (fractional while rolling). */
  function wheelList(c, items, pos, o) {
    const {x, y, pitch, size, font = "600 'Bricolage Grotesque'", track = -.005, color = '#484b58', dim = '#c5c9d6', arrow = '#5b86e5', arrowX, soft = .5, far = {alpha: .14, blur: 4.7}} = o;
    items.forEach((s, i) => {
      const d = i - pos, a = Math.abs(d); if (a > 2.6) return;
      const lit = clamp(1 - a), col = `rgb(${rgb(dim).map((v, j) => Math.round(mix(v, rgb(color)[j], lit)))})`;
      word(c, s, {x, y: y + d * pitch, size: size * (1 - .153 * Math.min(a, 2)), font, track, color: col, soft: soft + Math.max(0, a - .2) * 2.3 + Math.max(0, a - 1) * (far.blur - 2.3), alpha: a <= 1 ? mix(1, .62, a) : mix(.62, far.alpha, clamp(a - 1))});
    });
    /* a blunt arrow as one filled shape: thin shaft, two thick curved wings cut off upright */
    if (arrowX != null) { const x = arrowX, y0 = y - size * .3; c.save(); c.fillStyle = arrow; c.filter = 'blur(.6px)'; c.beginPath(); c.moveTo(x, y0 - 2.8); c.lineTo(x + 24, y0 - 2.8); c.quadraticCurveTo(x + 20, y0 - 6, x + 18, y0 - 13); c.lineTo(x + 24.5, y0 - 13.5); c.quadraticCurveTo(x + 26, y0 - 5, x + 34, y0 - 1.6); c.lineTo(x + 34, y0 + 1.6); c.quadraticCurveTo(x + 26, y0 + 5, x + 24.5, y0 + 13.5); c.lineTo(x + 18, y0 + 13); c.quadraticCurveTo(x + 20, y0 + 6, x + 24, y0 + 2.8); c.lineTo(x, y0 + 2.8); c.closePath(); c.fill(); c.restore(); }
  }

  /* Perspective: homography that maps the unit square-ish w x h to four screen corners [tl,tr,br,bl]. */
  function homography(w, h, q) {
    const S = [[0, 0], [w, 0], [w, h], [0, h]], A = [];
    S.forEach(([u, v], i) => { const [x, y] = q[i]; A.push([u, v, 1, 0, 0, 0, -x * u, -x * v, x]); A.push([0, 0, 0, u, v, 1, -y * u, -y * v, y]); });
    for (let col = 0; col < 8; col++) { let p = col; for (let r = col + 1; r < 8; r++) if (Math.abs(A[r][col]) > Math.abs(A[p][col])) p = r; [A[col], A[p]] = [A[p], A[col]]; for (let r = 0; r < 8; r++) if (r !== col) { const f = A[r][col] / A[col][col]; for (let k = col; k < 9; k++) A[r][k] -= f * A[col][k]; } }
    const h8 = A.map((r, i) => r[8] / r[i]);
    return (u, v) => { const d = h8[6] * u + h8[7] * v + 1; return [(h8[0] * u + h8[1] * v + h8[2]) / d, (h8[3] * u + h8[4] * v + h8[5]) / d]; };
  }

  /* Draw a flat picture onto four screen corners (tl,tr,br,bl): a page, a card, a screen, in perspective. */
  function quad(c, img, q, {n = 14, alpha = 1, blur = 0, shadow} = {}) {
    const W = img.width, H = img.height, P = homography(W, H, q), tmp = canvas(c.canvas.width, c.canvas.height), g = tmp.getContext('2d'); g.imageSmoothingQuality = 'high';
    const tri = (s, d) => {
      const [[u0, v0], [u1, v1], [u2, v2]] = s, [[x0, y0], [x1, y1], [x2, y2]] = d, den = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0);
      const a = ((x1 - x0) * (v2 - v0) - (x2 - x0) * (v1 - v0)) / den, b = ((y1 - y0) * (v2 - v0) - (y2 - y0) * (v1 - v0)) / den, cc = ((x2 - x0) * (u1 - u0) - (x1 - x0) * (u2 - u0)) / den, dd = ((y2 - y0) * (u1 - u0) - (y1 - y0) * (u2 - u0)) / den;
      const cx = (x0 + x1 + x2) / 3, cy = (y0 + y1 + y2) / 3, grow = (p) => { const dx = p[0] - cx, dy = p[1] - cy, l = Math.hypot(dx, dy) || 1; return [p[0] + dx / l * .9, p[1] + dy / l * .9]; };
      g.save(); g.beginPath(); d.map(grow).forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.clip(); g.transform(a, b, cc, dd, x0 - a * u0 - cc * v0, y0 - b * u0 - dd * v0); g.drawImage(img, 0, 0); g.restore();
    };
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const s = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([a, b]) => [a / n * W, b / n * H]), d = s.map(p => P(...p));
      tri([s[0], s[1], s[2]], [d[0], d[1], d[2]]); tri([s[0], s[2], s[3]], [d[0], d[2], d[3]]);
    }
    c.save(); c.globalAlpha *= alpha; if (blur) c.filter = `blur(${blur}px)`; if (shadow) { c.shadowColor = shadow.color; c.shadowBlur = shadow.blur; c.shadowOffsetY = shadow.y || 0; } c.drawImage(tmp, 0, 0); c.restore();
  }

  /* The blue selection box of a design tool: thin line, eight square handles, a name tag. */
  function selection(c, x, y, w, h, {color = '#4a7be8', label, labelDy = -27, handle = 6.5, font = 'Consolas', size = 14} = {}) {
    c.save(); c.strokeStyle = color; c.lineWidth = 1.4; c.strokeRect(x, y, w, h); c.fillStyle = '#fff';
    for (const [a, b] of [[0, 0], [.5, 0], [1, 0], [0, .5], [1, .5], [0, 1], [.5, 1], [1, 1]]) { c.beginPath(); c.rect(x + w * a - handle / 2, y + h * b - handle / 2, handle, handle); c.fill(); c.stroke(); }
    if (label) { c.font = `700 ${size}px ${font}`; const tw = c.measureText(label).width; c.fillStyle = color; rrect(c, x + 2, y + labelDy, tw + 14, 19, 3); c.fill(); c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.fillText(label, x + 9, y + labelDy + 10); }
    c.restore();
  }

  /* Mouse pointer (arrow), tip at x,y. */
  function pointer(c, x, y, s = 1, {fill = '#2b2d35', line = '#fff'} = {}) {
    c.save(); c.translate(x, y); c.scale(s, s); c.beginPath(); [[0, 0], [0, 25], [6, 19.5], [10.5, 29], [15.5, 26.5], [11, 18], [19, 17.5]].forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath();
    c.shadowColor = 'rgba(0,0,0,.3)'; c.shadowBlur = 4; c.shadowOffsetY = 2; c.fillStyle = fill; c.fill(); c.shadowColor = 'transparent'; c.strokeStyle = line; c.lineWidth = 1.6; c.stroke(); c.restore();
  }

  /* Cumulus without a photo. An outline is filled with balls ("puffs") into a height map (at half size), the map is roughened
     with noise and then LIT from the upper left like a solid: that gives the folds and shadows of real cloud, no rings.
     outline = [[x,y],...] closed; bump = typical puff radius in px; deep = height over which the whole cloud darkens. */
  function cloud(c, outline, {seed = 1, bump = 30, light = '#fbfbfb', shade = '#b4c2d8', deep = 300, drift = [0, 0], alpha = 1, soft = 2.4} = {}) {
    const k = .5, W = c.canvas.width * k, Hh = c.canvas.height * k, P = outline.map(([x, y]) => [x * k, y * k]), B = bump * k, ys = P.map(p => p[1]), xs = P.map(p => p[0]);
    const top = Math.min(...ys), x0 = Math.max(-30, Math.min(...xs)) | 0, x1 = Math.min(W + 30, Math.max(...xs)) | 0, y0 = (Math.max(-30, top) | 0), y1 = Math.min(Hh + 30, Math.max(...ys)) | 0, w = x1 - x0, h = y1 - y0;
    const Z = new Float32Array(w * h), cover = new Float32Array(w * h);
    const puff = (px, py, r) => { for (let y = Math.max(y0, py - r | 0); y < Math.min(y1, py + r + 1); y++) for (let x = Math.max(x0, px - r | 0); x < Math.min(x1, px + r + 1); x++) { const q = 1 - ((x - px) ** 2 + (y - py) ** 2) / (r * r); if (q <= 0) continue; const i = (y - y0) * w + x - x0, z = Math.sqrt(q) * r; const m = Math.max(Z[i], z), n = Math.min(Z[i], z); Z[i] = m + n * .18; cover[i] = Math.max(cover[i], clamp(q * r / 5)); } };
    for (let i = 0; i < 700; i++) { const x = mix(Math.min(...xs), Math.max(...xs), rnd(i, seed)), y = mix(top, Math.min(Math.max(...ys), Hh + 30), rnd(i, seed + 1)); if (!inside(P, x, y)) continue; const r = B * (.55 + rnd(i, seed + 2) * .9); if (edge(P, x, y) < r * .8) continue; puff(x, y, r); }
    for (let i = 0; i < P.length; i++) { const [ax, ay] = P[i], [bx, by] = P[(i + 1) % P.length], len = Math.hypot(bx - ax, by - ay);
      for (let d = 0, j = 0; d < len; j++) { const r = B * (.25 + Math.pow(rnd(i * 71 + j, seed + 5), 2) * .8), q = d / len, x = mix(ax, bx, q), y = mix(ay, by, q); let nx = (by - ay) / len, ny = -(bx - ax) / len; if (inside(P, x + nx * 2, y + ny * 2)) { nx = -nx; ny = -ny; } puff(x - nx * r * .9, y - ny * r * .9, r); d += r * .6; } }
    const img = canvas(W, Hh), g = img.getContext('2d'), im = g.createImageData(W, Hh), L = rgb(light), S = rgb(shade), ox = drift[0] * k, oy = drift[1] * k;
    const hgt = (x, y) => Z[clamp(y, 0, h - 1) * w + clamp(x, 0, w - 1)] + (fbm((x + x0) / (B * .45), (y + y0) / (B * .45), seed + 4, 4) - .5) * B * .6;
    for (let y = Math.max(0, y0); y < Math.min(Hh, y1); y++) for (let x = Math.max(0, x0); x < Math.min(W, x1); x++) {
      const u = x - x0, v = y - y0, warp = fbm(x / 9, y / 9, seed + 8, 3) - .5, warp2 = fbm(x / 9, y / 9, seed + 9, 3) - .5;
      const su = clamp(u + warp * 12 | 0, 0, w - 1), sv = clamp(v + warp2 * 12 | 0, 0, h - 1), a = cover[sv * w + su]; if (a <= 0) continue;
      const nx = (hgt(su - 3, sv) - hgt(su + 3, sv)) / 6, ny = (hgt(su, sv - 3) - hgt(su, sv + 3)) / 6, lit = (-nx * .45 - ny * .75 + .5) / Math.hypot(nx, ny, 1);
      const q = clamp((y - top) / (deep * k) * .5 + (.62 - lit) * .75 + (fbm(x / (B * 2.2), y / (B * 2.2), seed + 12, 4) - .5) * .9), p = (y * W + x) * 4;
      for (let z = 0; z < 3; z++) im.data[p + z] = mix(L[z], S[z], q);
      im.data[p + 3] = 255 * alpha * smooth(a) * (.93 + .07 * clamp(Z[sv * w + su] / B));
    }
    g.putImageData(im, 0, 0); c.save(); c.imageSmoothingQuality = 'high'; c.filter = `blur(${soft}px)`; c.drawImage(img, ox / k, oy / k, c.canvas.width, c.canvas.height); c.restore();
  }
  /* Cumulus as round towers: crisp small knobs on the outline, calm white-grey inside, blue only in the depths and at the
     bottom. Every puff is lit from above by its own soft gradient; noise touches the edge only. Drawn at full size.
     depth = how far down the cloud turns to shade; soft = edge blur px; knob = typical radius of the outline knobs. */
  function puffCloud(c, outline, {seed = 1, knob = 20, puff = 75, light = '#fbfbfa', shade = '#a9bcd8', depth = 420, soft = .6, drift = [0, 0], alpha = 1, wobble = 5, calm = .55} = {}) {
    const W = c.canvas.width, H = c.canvas.height, P = outline, xs = P.map(p => p[0]), ys = P.map(p => p[1]), x0 = Math.max(-80, Math.min(...xs)), x1 = Math.min(W + 80, Math.max(...xs)), y0 = Math.min(...ys), y1 = Math.min(H + 80, Math.max(...ys));
    const A = rgb(shade), col = (a) => `rgba(${A},${a})`, B = rgb(light), lit = (a) => `rgba(${B},${a})`;
    const mask = canvas(W, H), m = mask.getContext('2d'); m.fillStyle = '#fff'; m.beginPath(); P.forEach((p, i) => i ? m.lineTo(...p) : m.moveTo(...p)); m.fill();
    const knobs = [];
    for (let i = 0; i < P.length; i++) { const [ax, ay] = P[i], [bx, by] = P[(i + 1) % P.length], len = Math.hypot(bx - ax, by - ay);
      for (let d = 0, j = 0; d < len && j < 200; j++) { const k = rnd(i * 71 + j, seed + 5), r = knob * (k < .5 ? .45 : k < .85 ? .8 : 1.45), q = d / len, x = mix(ax, bx, q), y = mix(ay, by, q); let nx = (by - ay) / len, ny = -(bx - ax) / len; if (inside(P, x + nx * 2, y + ny * 2)) { nx = -nx; ny = -ny; } const px = x - nx * r * .62, py = y - ny * r * .62; if (x > -60 && x < W + 60 && y < H + 60) { knobs.push([px, py, r]); m.beginPath(); m.arc(px, py, r, 0, 7); m.fill(); } d += r * .95; } }
    const body = canvas(W, H), g = body.getContext('2d');
    const base = g.createLinearGradient(0, y0, 0, y0 + depth); base.addColorStop(0, light); base.addColorStop(.45, '#eef0f4'); base.addColorStop(1, shade); g.fillStyle = base; g.fillRect(0, 0, W, H);
    /* puffs from the top down: a soft shade behind each one's crown, then its own lit dome */
    const list = [];
    for (let i = 0; i < 900 && list.length < 130; i++) { const x = mix(x0, x1, rnd(i, seed)), y = mix(y0, y1, rnd(i, seed + 1)); if (!inside(P, x, y)) continue; const r = puff * (.4 + rnd(i, seed + 2) * .9); if (list.some(([u, v, s]) => Math.hypot(u - x, v - y) < (s + r) * .42)) continue; list.push([x, y, r]); }
    for (const k of knobs) if (rnd(k[0] + k[1], seed + 7) > .62) list.push([k[0], k[1], k[2] * 1.15]);
    list.sort((a, b) => a[1] - b[1]);
    for (const [x, y, r] of list) {
      const far = clamp((y - y0) / depth), sh = g.createRadialGradient(x, y - r * .25, r * .6, x, y - r * .25, r * 1.3); sh.addColorStop(0, col(.17 + .2 * far)); sh.addColorStop(1, col(0)); g.fillStyle = sh; g.beginPath(); g.arc(x, y - r * .25, r * 1.3, 0, 7); g.fill();
      const d = g.createLinearGradient(x, y - r, x, y + r * .8); d.addColorStop(0, lit(.98)); d.addColorStop(.45, lit(.75 - .45 * far)); d.addColorStop(1, lit(0)); g.filter = `blur(${r > knob * 1.6 ? 4 : 1.1}px)`; g.fillStyle = d; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.filter = 'none';
    }
    /* calm: the big white areas run together, the outline stays crisp */
    if (calm) { const copy = canvas(W, H); copy.getContext('2d').drawImage(body, 0, 0); g.save(); g.globalAlpha = calm; g.filter = 'blur(13px)'; g.drawImage(copy, 0, 0); g.restore(); }
    g.globalCompositeOperation = 'destination-in'; g.drawImage(mask, 0, 0);
    /* a ragged edge: move pixels by a little noise */
    if (wobble) { const src = g.getImageData(0, 0, W, H), out = g.createImageData(W, H), S = src.data, D = out.data;
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const sx = clamp(Math.round(x + (fbm(x / 11, y / 11, seed + 8, 3) - .5) * wobble * 2), 0, W - 1), sy = clamp(Math.round(y + (fbm(x / 11, y / 11, seed + 9, 3) - .5) * wobble * 2), 0, H - 1), a = (sy * W + sx) * 4, b = (y * W + x) * 4; D[b] = S[a]; D[b + 1] = S[a + 1]; D[b + 2] = S[a + 2]; D[b + 3] = S[a + 3]; }
      g.globalCompositeOperation = 'source-over'; g.putImageData(out, 0, 0); }
    c.save(); c.globalAlpha *= alpha; c.filter = `blur(${soft}px)`; c.drawImage(body, drift[0], drift[1]); c.restore();
  }
  const inside = (P, x, y) => { let r = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [ax, ay] = P[i], [bx, by] = P[j]; if ((ay > y) !== (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax) r = !r; } return r; };
  const edge = (P, x, y) => { let d = 1e9; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [ax, ay] = P[i], [bx, by] = P[j], ex = bx - ax, ey = by - ay, q = clamp(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1)); d = Math.min(d, Math.hypot(x - ax - ex * q, y - ay - ey * q)); } return d; };

  /* A label of frosted glass with white words. */
  function glassPill(c, x, y, w, h, text, {font = "700 'Bricolage Grotesque'", size = 36, track = -.005, tint = 'rgba(20,70,150,.34)', soft = .5, alpha = 1} = {}) {
    const M_ = 24, k = 2, back = canvas(w + M_ * 2, h + M_ * 2); back.getContext('2d').drawImage(c.canvas, x - M_, y - M_, w + M_ * 2, h + M_ * 2, 0, 0, w + M_ * 2, h + M_ * 2);
    const p = canvas(w * k, h * k), g = p.getContext('2d'); g.scale(k, k); g.imageSmoothingQuality = 'high';
    const lay = (scale) => { g.save(); g.filter = `blur(${10 * k}px)`; g.translate(w / 2, h / 2); g.scale(scale, scale); g.drawImage(back, -w / 2 - M_, -h / 2 - M_); g.restore(); };
    g.save(); rrect(g, 0, 0, w, h, h / 2); g.clip(); lay(1.07); rrect(g, 10, 10, w - 20, h - 20, h / 2 - 10); g.clip(); lay(1); g.restore();
    g.save(); rrect(g, 0, 0, w, h, h / 2); g.clip(); g.fillStyle = tint; g.fillRect(0, 0, w, h);
    g.filter = `blur(${7 * k}px)`; g.lineWidth = 12; g.strokeStyle = 'rgba(255,255,255,.14)'; rrect(g, 0, 0, w, h, h / 2); g.stroke(); g.restore();
    const r = g.createLinearGradient(0, 0, 0, h); r.addColorStop(0, 'rgba(255,255,255,.6)'); r.addColorStop(.3, 'rgba(255,255,255,.14)'); r.addColorStop(.7, 'rgba(255,255,255,.14)'); r.addColorStop(1, 'rgba(255,255,255,.52)');
    g.strokeStyle = r; g.lineWidth = 1.3; rrect(g, .8, .8, w - 1.6, h - 1.6, h / 2 - .8); g.stroke();
    c.save(); c.globalAlpha = alpha; c.imageSmoothingQuality = 'high'; c.drawImage(p, x, y, w, h); word(c, text, {x: x + w / 2, y: y + h / 2 + size * .34, size, font, track, color: '#fff', align: 'center', soft}); c.restore();
  }

  /* A thin open laptop from measured corners. lid/screen/inner = [tl,tr,br,bl]; base = [backLeft, backRight, frontRight, frontLeft].
     keys = [tl,tr,br,bl] of the keyboard; content(g,w,h) paints the screen. */
  function laptop(c, {lid, screen, inner, base, keys, content, paper = '#f7f7f2', lip = 14, keyRows = 3, keyCols = 14}) {
    const poly = (q, fill) => { c.beginPath(); q.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.fillStyle = fill; c.fill(); };
    c.save(); c.lineJoin = 'round';
    poly(lid, '#3b414c'); c.strokeStyle = '#2a3242'; c.lineWidth = 3; c.stroke();
    poly(screen, paper);
    const s = canvas(820, 460), g = s.getContext('2d'); content(g, 820, 460); quad(c, s, inner);
    const [bl, br, fr, fl] = base, grd = c.createLinearGradient(0, bl[1], 0, fl[1]); grd.addColorStop(0, '#77797f'); grd.addColorStop(.25, '#909298'); grd.addColorStop(1, '#a6a8af');
    c.beginPath(); c.moveTo(...bl); c.lineTo(...br); c.lineTo(...fr); c.lineTo(...fl); c.closePath(); c.fillStyle = grd; c.fill();
    c.beginPath(); c.moveTo(fl[0], fl[1]); c.lineTo(fr[0], fr[1]); c.quadraticCurveTo(fr[0] + 2, fr[1] + lip * .7, fr[0] - 9, fr[1] + lip); c.lineTo(fl[0] + 9, fl[1] + lip); c.quadraticCurveTo(fl[0] - 2, fl[1] + lip * .7, fl[0], fl[1]); c.fillStyle = '#4b4d53'; c.fill();
    c.fillStyle = 'rgba(200,205,215,.8)'; c.fillRect(fl[0] + 4, fl[1] + 1, fr[0] - fl[0] - 8, 1.6);
    const K = homography(keyCols, keyRows, keys);
    for (let i = 0; i < keyCols; i++) for (let j = 0; j < keyRows; j++) { c.beginPath(); [[i + .06, j + .08], [i + .94, j + .08], [i + .94, j + .92], [i + .06, j + .92]].forEach((p, n) => n ? c.lineTo(...K(...p)) : c.moveTo(...K(...p))); c.closePath(); c.fillStyle = '#66686f'; c.fill(); }
    c.restore();
  }

  /* Mark and word building out of pixels.  cells = [[x,y,size,color,alpha,outline?, born]] ; born = second the cell appears.
     A new cell is only a thin outline, then fills: that is what makes it read as "being built", not as mosaic blur. */
  function pixelCells(c, cells, t, {fill = .1, line = 'rgba(92,110,170,.55)', lineW = 1.2, glass = 1, blur = 0} = {}) {
    for (const [x, y, s, col, a = 1, open = 0, born = -1e9] of cells) {
      if (t < born) continue; const k = seg(t, born, born + fill), sz = s * mix(.3, 1, out(seg(t, born, born + fill * .8))), px = x + (s - sz) / 2, py = y + (s - sz) / 2;
      c.save(); /* clear layers: a little see-through, with a faint gradient, so overlaps read darker */
      if (!open) { c.globalAlpha = a * k * glass; c.fillStyle = col; c.fillRect(px, py, sz, sz); const g = c.createLinearGradient(px, py, px + sz, py + sz); g.addColorStop(0, 'rgba(255,255,255,.1)'); g.addColorStop(1, 'rgba(40,48,90,.07)'); c.globalAlpha = a * k; c.fillStyle = g; c.fillRect(px, py, sz, sz); }
      c.filter = blur ? `blur(${blur}px)` : 'none'; c.globalAlpha = open ? .95 : (1 - k) * .8 + .14; c.strokeStyle = line; c.lineWidth = lineW; c.strokeRect(px + .5, py + .5, sz - 1, sz - 1); c.restore();
    }
  }
  /* Cells sampled from any flat drawing (for your own mark): grid of `cell` px; born times spread over `spread` seconds from `at`. */
  function cellsFrom(src, {cell = 27, at = 0, spread = .25, seed = 2} = {}) {
    const d = src.getContext('2d').getImageData(0, 0, src.width, src.height).data, L = [];
    for (let y = 0; y < src.height; y += cell) for (let x = 0; x < src.width; x += cell) { let n = 0, r = 0, g = 0, b = 0; for (let j = 0; j < cell; j += 3) for (let i = 0; i < cell; i += 3) { const p = ((y + j) * src.width + x + i) * 4; if (d[p + 3] > 128) { n++; r += d[p]; g += d[p + 1]; b += d[p + 2]; } } const cover = n / Math.ceil(cell / 3) ** 2; if (cover > .05) L.push([x, y, cell, `rgb(${r / n | 0},${g / n | 0},${b / n | 0})`, clamp(cover * 1.6), 0, at + rnd(x + y * 7, seed) * spread]); }
    return L;
  }

  /* The rim of a planet at night: wide dark-blue air, a bright band, one hair-thin white line. */
  function planetRim(c, cx, cy, R, {hair = '#dcecff', shift = 0} = {}) {
    c.save();
    const g = c.createRadialGradient(cx, cy, R - 130, cx, cy, R + 70);
    [[0, 'rgba(12,28,110,0)'], [.2, 'rgba(10,22,80,.5)'], [.38, 'rgba(22,42,155,.9)'], [.5, 'rgba(40,74,206,1)'], [.6, 'rgba(60,108,224,1)'], [.655, 'rgba(92,142,238,1)'], [.7, 'rgba(62,100,212,1)'], [.76, 'rgba(36,58,170,.85)'], [.83, 'rgba(18,30,110,.4)'], [.92, 'rgba(6,12,50,.08)'], [1, 'rgba(3,7,30,0)']].map(([p, col]) => !shift ? [p, col] : [p >= .2 && p <= .5 ? p + .08 : p > .5 && p < .76 ? Math.min(.74, p + .035) : p >= .76 ? Math.min(1, p + .02) : p, col.replace('92,142,238', '69,107,224')]).sort((a, b) => a[0] - b[0]).forEach(s => g.addColorStop(...s));
    c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R + 70, 0, Math.PI * 2); c.arc(cx, cy, R - 130, 0, Math.PI * 2, true); c.fill();
    c.beginPath(); c.arc(cx, cy, R, 0, Math.PI * 2); c.strokeStyle = hair; c.lineWidth = 1.5; c.filter = 'blur(.4px)'; c.stroke(); c.restore();
  }


  /* A picture built of small letters: `inside(x,y)` says where the dark shape is; letters fill the rest and thin out into it. */
  function asciiField(g, x, y, w, h, inside, {cell = 8.6, chars = 'AEHKMNRX', color = '#8d97ad', seed = 4} = {}) {
    g.save(); g.font = `700 ${cell * .95}px Consolas`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let j = 0; j < h / cell; j++) for (let i = 0; i < w / cell; i++) { const px = x + i * cell + cell / 2, py = y + j * cell + cell / 2; const k = inside(px, py); if (k >= 1) continue; const n = fbm(i / 9, j / 9, seed); g.globalAlpha = (1 - k) * clamp(.25 + n * .9); g.fillStyle = color; g.fillText(chars[(noise(i / 3, j / 3, seed + 2) * chars.length * 2 | 0) % chars.length], px, py); }
    g.restore();
  }
  /* ---------- painted stand-ins for page pictures: each paints into nominal W x H (draw them on a 2x canvas) */
  const blob = (g, x, y, rx, ry, col, a = 1) => { g.save(); g.globalAlpha *= a; g.translate(x, y); g.scale(rx, ry); const n = parseInt(col.slice(1), 16), v = `${n >> 16},${n >> 8 & 255},${n & 255}`, q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, `rgba(${v},1)`); q.addColorStop(1, `rgba(${v},0)`); g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); };
  const shape = (g, pts, fill, blur = 0) => { g.save(); if (blur) g.filter = `blur(${blur}px)`; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fillStyle = fill; g.fill(); g.restore(); };
  const lin = (g, x0, y0, x1, y1, cols) => { const l = g.createLinearGradient(x0, y0, x1, y1); cols.forEach((k, i) => l.addColorStop(i / (cols.length - 1), k)); return l; };
  const tx = (g, s, x, y, size, font, col, w) => { g.font = face(size, font); g.fillStyle = col; const m = g.measureText(s).width; g.save(); g.translate(x, y); g.scale(w ? w / m : 1, 1); g.fillText(s, 0, 0); g.restore(); };

  /* the letter-field horse page, 773 x 483: a field of letters lit like a lamp behind a dark stepped head, mane strands on the same grid */

  /* the other pages of the arc */
  const tx_c = (g, s, x, y, size, font, col) => { g.save(); g.textAlign = 'center'; g.font = face(size, font); g.fillStyle = col; g.fillText(s, x, y); g.restore(); };
  /* a page on a 2x canvas, round corners */
  function page(W, H, paint, haze = 0) { const s = canvas(W * 2, H * 2), g = s.getContext('2d'); g.scale(2, 2); rrect(g, 0, 0, W, H, 8); g.clip(); paint(g, W, H); if (haze) { g.fillStyle = `rgba(240,240,248,${haze})`; g.fillRect(0, 0, W, H); } return s; }

  /* a cloud from fractal noise. Round cell noise in 4 sizes makes the cauliflower; density = the outline (softened over `edge` px) + that noise;
     light = the slope of the same height toward the sun (top, a little left), big billows softened first so the white areas stay calm */
  function noiseCloud(c, outline, {seed = 1, drift = [0, 0], edge = 34, size = 150, rough = 1.25, white = [251, 252, 254], shade = [158, 180, 214], alpha = 1, sun = [-7, -15]} = {}) {
    const W = c.canvas.width, H = c.canvas.height, mask = canvas(W, H), m = mask.getContext('2d');
    m.filter = `blur(${edge}px)`; m.fillStyle = '#000'; m.beginPath(); outline.forEach(([x, y], i) => i ? m.lineTo(x + drift[0], y + drift[1]) : m.moveTo(x + drift[0], y + drift[1])); m.closePath(); m.fill();
    const M = m.getImageData(0, 0, W, H).data;
    const lattice = (x, y, k) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(k, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
    const vn = (x, y, k) => { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), a = lattice(xi, yi, k), b = lattice(xi + 1, yi, k), d = lattice(xi, yi + 1, k), e = lattice(xi + 1, yi + 1, k); return a + (b - a) * u + (d - a) * v + (a - b - d + e) * u * v; };
    /* a dome on a random point in every cell: 1 on the point, 0 at .9 of a cell away */
    const bump = (x, y, k) => { const xi = Math.floor(x), yi = Math.floor(y); let best = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const dx = xi + i + lattice(xi + i, yi + j, k) - x, dy = yi + j + lattice(xi + i, yi + j, k + 1) - y, q = 1 - (dx * dx + dy * dy) / .9; if (q > best) best = q; } return Math.sqrt(best); };
    const BIG = canvas(W, H), bg = BIG.getContext('2d'), bi = bg.createImageData(W, H), ALL = new Float32Array(W * H), FINE = new Float32Array(W * H), D = new Float32Array(W * H).fill(-2);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; bi.data[i * 4 + 3] = 255; if (!M[i * 4 + 3]) continue;
      const px = (x - drift[0]) / size, py = (y - drift[1]) / size, qx = px + (vn(px * 4, py * 4, seed + 50) - .5) * .3, qy = py + (vn(px * 4, py * 4, seed + 51) - .5) * .3;
      const big = bump(qx, qy, seed) * .65 + bump(qx * 2.2, qy * 2.2, seed + 3) * .35, fine = bump(qx * 5, qy * 5, seed + 6) * .65 + bump(qx * 11, qy * 11, seed + 9) * .35;
      bi.data[i * 4] = big * 255; FINE[i] = fine; D[i] = (M[i * 4 + 3] / 255 - .5) * 2.3 + (big - .62) * rough * .55 + (fine - .6) * rough * .4 + (vn(px * 30, py * 30, seed + 60) - .5) * .12; }
    bg.putImageData(bi, 0, 0); const soft = canvas(W, H), sg = soft.getContext('2d'); sg.filter = 'blur(7px)'; sg.drawImage(BIG, 0, 0); const S = sg.getImageData(0, 0, W, H).data;
    const out = canvas(W, H), g = out.getContext('2d'), img = g.createImageData(W, H), P = img.data, ci = (x, y) => Math.max(0, Math.min(H - 1, y)) * W + Math.max(0, Math.min(W - 1, x));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, d = D[i]; if (d < -.4) continue;
      const wisp = .03 + .32 * Math.max(0, vn(x / 80, y / 80, seed + 70) - .52), a = smooth(clamp((d + wisp) / (wisp * 2.2))); if (a <= 0) continue;
      const j = ci(x + sun[0], y + sun[1]), slope = (S[i * 4] - S[j * 4]) / 255, fs = FINE[i] - FINE[ci(x - 3, y - 6)], deep = vn(x / 210, y / 210, seed + 80);
      const light = clamp(.74 + slope * 1.85 + fs * .24 + (deep - .5) * .55 + (1 - clamp(d * 1.4)) * .12);
      for (let k = 0; k < 3; k++) P[i * 4 + k] = mix(shade[k], white[k], light); P[i * 4 + 3] = 255 * a * alpha; }
    g.putImageData(img, 0, 0); c.save(); c.filter = 'blur(.7px)'; c.drawImage(out, 0, 0); c.restore();
  }
  const inPoly = inside;

  /* Page boot: load fonts, read ?t= (offset from t0), draw once. */
  async function boot(fonts, t0, draw, W = 1280, H = 720) {
    await Promise.all(Object.entries(fonts).map(async ([n, u]) => { const f = Array.isArray(u) ? new FontFace(n, `url("${u[0]}")`, {variationSettings: u[1]}) : new FontFace(n, `url("${u}")`); await f.load(); document.fonts.add(f); }));
    const c = document.querySelector('canvas'); c.width = W; c.height = H;
    draw(c.getContext('2d'), t0 + (+new URLSearchParams(location.search).get('t') || 0));
  }
  /* plain grotesques beside the Bricolage cuts; BG = Bricolage at the optical size that fits small text */
  return {noiseCloud, puffCloud, page, clamp, mix, seg, out, smooth, kf, rnd, noise, fbm, canvas, rrect, meshGround, layout, word, wheelList, homography, quad, selection, pointer, cloud, glassPill, laptop, pixelCells, cellsFrom, planetRim, asciiField, inPoly, boot};
})();

const A = (() => {
  /* font = "'Inter Tight'" or with its weight in front: "700 'Inter Tight'", "italic 400 'Instrument Serif'" */
  const face = (s, f) => { const m = /^((?:italic )?\d+) (.+)$/.exec(f); return m ? `${m[1]} ${s}px ${m[2]}` : `${s}px ${f}`; };
  const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, q) => a + (b - a) * q, seg = (t, a, b) => clamp((t - a) / (b - a));
  const smooth = x => x * x * (3 - 2 * x), expoOut = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
  const kf = (keys, t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [a, u] = keys[i - 1], [b, v] = keys[i], q = (t - a) / (b - a); return Array.isArray(u) ? u.map((x, j) => mix(x, v[j], q)) : mix(u, v, q); }
    return keys[keys.length - 1][1];
  };
  const rnd = (i, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const rrect = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
  const box = (c, x, y, w, h, r, fill) => { rrect(c, x, y, w, h, r); c.fillStyle = fill; c.fill(); };
  const gradient = (c, x0, y0, x1, y1, stops) => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach((s, i) => g.addColorStop(i / (stops.length - 1), s)); return g; };

  /* A word set to an exact width (what measuring a reference gives). align: left | center. */
  function say(c, text, x, y, width, font, color, {track = 0, align = 'left', blur = 0, alpha = 1, cap} = {}) {
    c.save(); c.font = face(100, font); c.letterSpacing = `${track * 100}px`; let size = 100 * width / (c.measureText(text).width - track * 100);
    if (cap) { c.letterSpacing = '0px'; size = 100 * cap / c.measureText('H').actualBoundingBoxAscent; c.font = face(size, font); track = (width - c.measureText(text).width) / Math.max(1, [...text].length - 1) / size; }
    c.font = face(size, font); c.letterSpacing = `${track * size}px`; c.fillStyle = color; c.globalAlpha *= alpha; if (blur) c.filter = `blur(${blur}px)`;
    c.fillText(text, align === 'center' ? x - width / 2 : x, y); c.restore(); return size;
  }

  /* Letters that are still "searching": each letter shows random signs in an accent glow until its own settle time.
     settle(i) = second at which letter i is right. New sign every frame, the same on every replay. */
  function scramble(c, text, t, {x, y, width, font, color = '#000', accent = '#c8102e', track = -.02, settle, signs = 'abdefhiklnoprtuyz~]@', fps = 30, cap, fit = true}) {
    c.save(); c.font = face(100, font); c.letterSpacing = `${track * 100}px`; let size = 100 * width / (c.measureText(text).width - track * 100);
    c.font = face(size, font); c.letterSpacing = '0px'; let lx = x - width / 2;
    /* cap = cap height in px: the size comes from it and the width from the spacing */
    if (cap) { size = 100 * cap / (c.font = face(100, font), c.measureText('H').actualBoundingBoxAscent); c.font = face(size, font); track = (width - [...text].reduce((a, q) => a + c.measureText(q).width, 0)) / ([...text].length - 1) / size; }
    [...text].forEach((ch, i) => {
      const w = c.measureText(ch).width, open = t < settle(i) && ch !== ' ';
      const near = open && fit ? [...signs].filter(q => c.measureText(q).width < w * 1.3) : [], pool = near.length > 2 ? near : signs; /* fit: only signs about as wide as the letter, so they never collide */
      const s = open ? pool[Math.floor(rnd(i * 17 + Math.round(t * fps), 3) * pool.length)] : ch;
      c.fillStyle = open ? accent : color; c.shadowColor = open ? accent : 'transparent'; c.shadowBlur = open ? 16 : 0;
      c.fillText(s, lx + (w - c.measureText(s).width) / 2, y); lx += w + track * size;
    });
    c.restore();
  }

  /* THE CARRIER. One rounded bar that is a line, a dot and a text caret: keys = [[t, cx, cy, w, h], ...] one per measured frame. */
  function carrier(c, t, keys, color = '#141414') {
    const [cx, cy, w, h] = kf(keys.map(k => [k[0], k.slice(1)]), t);
    box(c, cx - w / 2, cy - h / 2, w, h, Math.min(w, h) / 2, color);
  }

  /* Picture cards that stand in a fan behind a line and sink into it (or rise out of it).
     cards = [{cx, cy, side, h (if taller than wide), turn (degrees), paint(g, side)}] in resting place; dy = how far below rest; floor = y that cuts them. */
  function fan(c, cards, {dy = 0, floor, spread = 1, pivot = [640, 420]}) {
    c.save(); c.beginPath(); c.rect(0, 0, c.canvas.width, floor); c.clip();
    for (const k of cards) {
      const H = k.h || k.side, s = canvas(k.side * 2, H * 2), g = s.getContext('2d'); g.scale(2, 2); rrect(g, 0, 0, k.side, H, k.r ?? 14); g.clip(); k.paint(g, k.side, H);
      c.save(); c.translate(mix(pivot[0], k.cx, spread), k.cy + dy); c.rotate(k.turn * spread * Math.PI / 180); c.drawImage(s, -k.side / 2, -k.side / 2, k.side, H); c.restore();
    }
    c.restore();
  }


  /* The search pill: soft grey, a crisp white rim on top (and along the bottom, fading out at `bottom` = share of the width),
     and a coloured light that runs along it (sweep = {x, a}). */
  function field(c, x, y, w, h, {fill = '#ececec', sweep, color = '230,70,80', rim = 3, bottom = .73} = {}) {
    c.save(); box(c, x, y, w, h, h / 2, fill); rrect(c, x, y, w, h, h / 2); c.clip();
    if (sweep && sweep.a > 0) { const g = c.createRadialGradient(sweep.x - h * .2, y + h / 2, 0, sweep.x - h * .2, y + h / 2, h * .45); g.addColorStop(0, `rgba(${color},${.62 * sweep.a})`); g.addColorStop(.6, `rgba(${color},${.36 * sweep.a})`); g.addColorStop(1, `rgba(${color},0)`); c.fillStyle = g; c.fillRect(x, y, w, h); }
    c.restore();
    for (const [top, stops] of [[true, [[0, .2], [.08, 1], [.93, 1], [.99, .25], [1, 0]]], [false, [[0, .1], [.08, 1], [bottom - .12, 1], [bottom + .04, 0], [1, 0]]]]) {
      c.save(); c.beginPath(); c.rect(x - 8, top ? y - 8 : y + h / 2, w + 16, h / 2 + 8); c.clip(); const g = c.createLinearGradient(x, 0, x + w, 0); for (const [p, a] of stops) g.addColorStop(p, `rgba(255,255,255,${a})`);
      c.strokeStyle = g; c.lineWidth = rim; c.filter = 'blur(.4px)'; rrect(c, x, y, w, h, h / 2); c.stroke(); c.restore();
    }
  }


  /* One neutral app tile in a wall: rounded block, caption and three dots. body(g,x,y,w,h) paints inside. */
  function tile(c, x, y, w, h, fill, body, caption, {r = 20} = {}) {
    c.save(); rrect(c, x, y, w, h, r); c.fillStyle = fill; c.fill(); c.clip(); if (body) body(c, x, y, w, h); c.restore();
    if (caption) { c.fillStyle = '#4c4c52'; c.font = "500 13.8px 'Inter Tight'"; c.fillText(caption, x + 1, y + h + 25); c.fillText('\u00b7\u00b7\u00b7', x + w - 17, y + h + 27); }
  }

  /* Ground of out-of-focus empty tiles behind the phone. cols = [[x, w, [[y, h], ...]], ...] */
  function ghostWall(c, cols, {fill = '#eef0f4', blur = 3, dy = 0} = {}) {
    c.save(); c.filter = `blur(${blur}px)`; for (const [x, w, rows] of cols) for (const [y, h] of rows) box(c, x, y + dy, w, h, 20, fill); c.restore();
  }

  /* A phone seen from its top: white body, island, coloured halo. */
  function phoneTop(c, x, y, w, {halo = 'rgba(240,120,140,.5)', h = 700, r = 105} = {}) {
    /* one even, wide, soft halo: no second tight shadow, it makes a line */
    c.save(); c.shadowColor = halo; c.shadowBlur = 68; box(c, x, y, w, h, r, '#fff'); c.fill(); c.restore(); box(c, x, y, w, h, r, '#fff');
    box(c, x + w / 2 - 60, y + 38, 120, 29, 14.5, '#e5e5e5');
  }

  /* anything drawn, moving fast from x0 to x1: a true average of n places. draw(g) paints it standing at x = 0 */
  function sweepBlur(c, draw, x0, x1, n = 14) {
    const o = canvas(c.canvas.width, c.canvas.height), g = o.getContext('2d'); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) { const q = canvas(o.width, o.height), k = q.getContext('2d'); k.translate(mix(x0, x1, i / (n - 1)), 0); draw(k); g.globalAlpha = 1 / n; g.drawImage(q, 0, 0); }
    c.drawImage(o, 0, 0);
  }

  async function boot(fonts, t0, draw, W = 1280, H = 720) {
    await Promise.all(Object.entries(fonts).map(async ([n, u]) => { const f = new FontFace(n, `url("${u}")`); await f.load(); document.fonts.add(f); }));
    const c = document.querySelector('canvas'); c.width = W; c.height = H;
    draw(c.getContext('2d'), t0 + (+new URLSearchParams(location.search).get('t') || 0));
  }
  return {clamp, mix, seg, smooth, expoOut, kf, rnd, canvas, rrect, box, gradient, say, scramble, carrier, fan, field, tile, ghostWall, phoneTop, sweepBlur, boot};
})();

const BLK = (() => {
  const {cl, mix, sm, out3, rng, rgba, glow, canvas} = DOT, TAU = Math.PI * 2;

  /* Text whose ink runs from x0 to x1 on baseline y. Never stretched: the width is made with letter spacing.
     o: font, weight, color, shade [left .. right], down [top .. bottom] (brushed metal per letter), blur, a, motion (sideways smear px), tilt */
  function word(c, s, x0, x1, y, size, o = {}) {
    const {font = "IT", weight = 700, color = "#fff", shade, down, blur = 0, a = 1, glowA = 0, glowColor, glowR, tilt = 0, motion = 0} = o;
    c.save(); c.globalAlpha *= a; c.font = `${weight} ${size}px "${font}"`; c.letterSpacing = "0px";
    let m = c.measureText(s), L = m.actualBoundingBoxLeft, W = L + m.actualBoundingBoxRight; const n = [...s].length; let track = 0;
    if (x1 != null && n > 1) { track = (x1 - x0 - W) / (n - 1); W = x1 - x0; } c.letterSpacing = track + "px";
    c.translate((x1 == null || n > 1 ? x0 : x0 + (x1 - x0 - W) / 2), y); if (tilt) { c.translate(W / 2, 0); c.rotate(tilt); c.translate(-W / 2, 0); } c.translate(L, 0);
    let col = color;
    if (shade) { col = c.createLinearGradient(-L, 0, W - L, 0); shade.forEach((q, i) => col.addColorStop(i / (shade.length - 1), q)); }
    if (down) { col = c.createLinearGradient(0, -size * .72, 0, size * .05); down.forEach((q, i) => col.addColorStop(i / (down.length - 1), q)); }
    if (glowA) { c.save(); c.globalCompositeOperation = "lighter"; c.filter = `blur(${glowR ?? size * .16}px)`; c.fillStyle = rgba(glowColor || "#ffffff", glowA); c.fillText(s, 0, 0); c.restore(); }
    if (blur) c.filter = `blur(${blur}px)`; c.fillStyle = col;
    if (motion) { const k = 7; c.globalAlpha *= 1.6 / k; for (let i = 0; i < k; i++) c.fillText(s, motion * (i / (k - 1) - .5), 0); } else c.fillText(s, 0, 0);
    c.restore();
  }

  /* The word arrives out of square blocks. draw(x) paints the finished word on a full-size context.
     p 0..1: share of the word's cells that are there; stray solid blocks stand round it and thin out as p grows. */
  function blockWord(c, box, p, draw, o = {}) {
    const {cell = 9, color = "#e8f060", seed = 4, stray = 14} = o, [bx, by, bw, bh] = box, t = canvas(c.canvas.width, c.canvas.height), x = t.getContext("2d"), R = rng(seed);
    draw(x);
    for (let i = 0; i * cell < bw; i++) for (let j = 0; j * cell < bh; j++) { const r = R() * .7 + .3 * (i * cell / bw); if (r > p) x.clearRect(bx + i * cell, by + j * cell, cell, cell); }
    c.drawImage(t, 0, 0);
    c.save(); c.fillStyle = color;
    for (let i = 0; i < stray; i++) { const u = R(), v = R(), born = R(), s = cell * (R() > .7 ? 2 : 1); if (p >= .999 || born < p * .5 || born > p + .35) continue; c.globalAlpha = .5 + .5 * R(); c.fillRect(bx + Math.round(u * bw / cell) * cell, by + Math.round((v * 1.3 - .15) * bh / cell) * cell, s, s); }
    c.restore();
  }

  /* two (or more) round-capped arcs that swing round a word. arcs = [[from, to] in degrees], turn = added angle */
  function swingArcs(c, cx, cy, rx, ry, arcs, o = {}) {
    const {width = 6, color = "#fff", turn = 0, a = 1} = o;
    c.save(); c.globalAlpha *= a; c.strokeStyle = color; c.lineWidth = width; c.lineCap = "round";
    for (const [f, t] of arcs) { c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, (f + turn) * Math.PI / 180, (t + turn) * Math.PI / 180); c.stroke(); }
    c.restore();
  }

  function rr(c, x, y, w, h, r, fill, stroke, lw = 2) { c.beginPath(); c.roundRect(x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } }
  const lin = (c, x0, y0, x1, y1, stops) => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach(([s, col]) => g.addColorStop(s, col)); return g; };

  /* a phone-shaped pane behind the figure: body, rim, the pill at the top */
  function phonePane(c, x, y, w, h, o = {}) {
    const {fill = [[0, "rgba(60,60,62,.55)"], [1, "rgba(30,30,32,.45)"]], rim = "rgba(190,190,195,.22)", r = 40, notch = "#fff", halo} = o;
    /* soft: no line at all, only a lighter edge, brightest at the top under the lamp */
    if (o.soft) { c.save(); rr(c, x, y, w, h, r, lin(c, 0, y, 0, y + h, [[0, "rgba(58,58,62,.42)"], [1, "rgba(34,34,36,.32)"]])); c.beginPath(); c.roundRect(x, y, w, h, r); c.clip(); c.filter = "blur(1.2px)"; rr(c, x, y, w, h, r, null, lin(c, 0, y, 0, y + h, [[0, "rgba(200,200,210,.2)"], [.4, "rgba(150,150,158,.07)"], [1, "rgba(150,150,158,.03)"]]), 4); c.filter = "none"; rr(c, x + w / 2 - 23, y + 13, 46, 12, 6, "#fff"); c.restore(); return; }
    c.save(); if (halo) { c.shadowColor = halo; c.shadowBlur = 16; }
    rr(c, x, y, w, h, r, lin(c, 0, y, 0, y + h, fill)); c.shadowBlur = 0; rr(c, x, y, w, h, r, null, lin(c, 0, y, 0, y + h, [[0, rim], [.6, rim], [1, "rgba(255,255,255,.03)"]]), 2);
    if (notch) { c.shadowColor = notch; c.shadowBlur = 8; rr(c, x + w / 2 - 23, y + 13, 46, 12, 6, notch); }
    c.restore();
  }

  /* a lamp over the dark look: beam from above and a pool on the floor */
  function lamp(c, cx, top, floorY, o = {}) {
    const {w = 360, color = "235,235,240", a = .5} = o;
    c.save(); c.globalCompositeOperation = "lighter"; c.filter = "blur(14px)";
    c.fillStyle = lin(c, 0, top, 0, top + 230, [[0, `rgba(${color},${a})`], [1, `rgba(${color},0)`]]);
    c.beginPath(); c.moveTo(cx - 8, top - 20); c.lineTo(cx + 8, top - 20); c.lineTo(cx + 40, top + 180); c.lineTo(cx - 40, top + 180); c.fill();
    c.translate(cx, floorY); c.scale(1, .24);
    const g = c.createRadialGradient(0, 0, 10, 0, 0, w * .55); g.addColorStop(0, `rgba(${color},${a * .95})`); g.addColorStop(.6, `rgba(${color},${a * .5})`); g.addColorStop(1, `rgba(${color},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, w * .55, 0, TAU); c.fill(); c.restore();
  }

  function floorShadow(c, x, y, rx, ry, a = .5) { c.save(); c.filter = "blur(8px)"; c.fillStyle = `rgba(0,0,0,${a})`; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, TAU); c.fill(); c.restore(); }

  /* a picture card with a white or lit rim; its "picture" is neutral blocks in the given colours */
  function card(c, x, y, w, h, turn, colors, o = {}) {
    const {r = 10, rim = "#fff", lw = 1.8, a = 1, blur = 0, seed = 2, halo} = o, R = rng(seed);
    c.save(); c.globalAlpha *= a; if (blur) c.filter = `blur(${blur}px)`; c.translate(x + w / 2, y + h / 2); c.rotate(turn);
    if (halo) { c.shadowColor = halo; c.shadowBlur = 12; }
    rr(c, -w / 2, -h / 2, w, h, r, colors[0]); c.shadowBlur = 0; c.save(); c.clip();
    c.filter = `blur(${Math.max(2.5, blur)}px)`; for (let i = 0; i < 6; i++) { c.fillStyle = colors[1 + i % (colors.length - 1)]; c.fillRect(-w / 2 + R() * w * .7, -h / 2 + R() * h * .7, w * (.15 + .3 * R()), h * (.15 + .3 * R())); }
    c.restore(); if (o.scene) { c.save(); c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, r); c.clip(); c.filter = blur ? `blur(${blur}px)` : "none"; o.scene(c, w, h); c.restore(); }
    if (rim) rr(c, -w / 2, -h / 2, w, h, r, null, rim, lw); c.restore();
  }
  function cross(c, x, y, r, w, color, turn = 0) { c.save(); c.translate(x, y); c.rotate(turn); c.strokeStyle = color; c.lineWidth = w * 1.4; c.lineCap = "round"; c.filter = "blur(.6px)"; c.beginPath(); c.moveTo(-r, -r); c.lineTo(r, r); c.moveTo(r, -r); c.lineTo(-r, r); c.stroke(); c.restore(); }
  function tick(c, x, y, r, color = "#fff", mark = "#444") { c.save(); c.fillStyle = color; c.beginPath(); c.arc(x, y, r * .8, 0, TAU); c.fill(); for (let i = 0; i < 8; i++) { const q = i / 8 * TAU; c.beginPath(); c.arc(x + Math.cos(q) * r * .7, y + Math.sin(q) * r * .7, r * .3, 0, TAU); c.fill(); } c.strokeStyle = mark; c.lineWidth = r * .17; c.lineCap = c.lineJoin = "round"; c.beginPath(); c.moveTo(x - r * .4, y); c.lineTo(x - r * .08, y + r * .3); c.lineTo(x + r * .42, y - r * .28); c.stroke(); c.restore(); }

  const mix3 = (a, b, d, q) => (q < .55 ? a.map((v, i) => v + (b[i] - v) * q / .55) : b.map((v, i) => v + (d[i] - v) * (q - .55) / .45));

  /* handwriting drawn as strokes that swell and thin. paths = [[x, y]...] through points; w = widest width. dry > 0 adds bristle lines */
  function brush(c, paths, w, o = {}) {
    const {color = "#fff", dry = 1, seed = 5} = o, R = rng(seed); c.save(); c.fillStyle = color;
    const cr = (p0, p1, p2, p3, u) => .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u * u * u);
    for (const P of paths) { const pts = []; for (let i = 0; i < P.length - 1; i++) for (let k = 0; k < 14; k++) pts.push([0, 1].map(d => cr((P[i - 1] || P[i])[d], P[i][d], P[i + 1][d], (P[i + 2] || P[i + 1])[d], k / 14)));
      pts.push(P[P.length - 1]); const n = pts.length;
      pts.forEach(([x, y], i) => { const [ax, ay] = pts[Math.max(0, i - 1)], [bx, by] = pts[Math.min(n - 1, i + 1)], dx = bx - ax, dy = by - ay, down = Math.abs(dy) / (Math.hypot(dx, dy) || 1), q = i / n, rad = w / 2 * (.35 + .65 * down) * Math.min(1, .45 + q * 5, (1 - q) * 3.5 + .2); c.beginPath(); c.arc(x, y, rad, 0, TAU); c.fill(); if (dry && R() < .25) { c.globalAlpha = .55; c.beginPath(); c.arc(x + (R() - .5) * w * 1.3, y + (R() - .5) * w * 1.3, .5, 0, TAU); c.fill(); c.globalAlpha = 1; } }); }
    c.restore();
  }

  /* a chrome bar stool: three.js, one painted room for every reflection. seat and foot in picture px; needs window.THREE */
  function stool(c, x, seatY, footY, o = {}) {
    const T = window.THREE; if (!T) return; const {seat = 34, foot = 33} = o, W = 120, H = footY - seatY + 40, k = 3;
    const env = canvas(512, 256), e = env.getContext("2d"); e.fillStyle = "#4c4a30"; e.fillRect(0, 0, 512, 256); e.fillStyle = "#1c1c12"; e.fillRect(0, 0, 512, 60); e.fillStyle = "#8a8258"; e.fillRect(0, 170, 512, 86);
    e.filter = "blur(3px)"; e.fillStyle = "#fffbe8"; e.fillRect(40, 30, 34, 150); e.fillRect(250, 60, 14, 120); e.fillStyle = "#141408"; e.fillRect(130, 40, 50, 170); e.fillRect(330, 30, 70, 180); e.fillStyle = "#e8e0b0"; e.fillRect(440, 90, 30, 90);
    const R = new T.WebGLRenderer({alpha: true, antialias: true, preserveDrawingBuffer: true}); R.setSize(W * k, H * k, false); const S = new T.Scene(), cam = new T.OrthographicCamera(-W / 2, W / 2, H / 2, -H / 2, 1, 2000); cam.position.set(0, 110, 500); cam.lookAt(0, 0, 0);
    const tex = new T.CanvasTexture(env); tex.mapping = T.EquirectangularReflectionMapping; tex.colorSpace = T.SRGBColorSpace; S.environment = new T.PMREMGenerator(R).fromEquirectangular(tex).texture;
    const chrome = new T.MeshStandardMaterial({color: 0xf4f4f0, metalness: 1, roughness: .08, envMapIntensity: 2.4}), dark = new T.MeshStandardMaterial({color: 0x16160f, roughness: .45});
    const top = H / 2 - 16, bot = top - (footY - seatY), put = (geo, mat, y, rx = 0) => { const m = new T.Mesh(geo, mat); m.position.y = y; m.rotation.x = rx; S.add(m); };
    put(new T.CylinderGeometry(seat, seat * .86, 11, 40), dark, top); put(new T.CylinderGeometry(seat * .8, seat * .5, 6, 40), chrome, top - 9);
    put(new T.CylinderGeometry(6.5, 6.5, footY - seatY, 30), chrome, (top + bot) / 2); put(new T.CylinderGeometry(10, 10, 30, 30), chrome, top - 30);
    put(new T.TorusGeometry(seat * .72, 2.6, 14, 50), chrome, bot + 42, Math.PI / 2); put(new T.CylinderGeometry(1.8, 1.8, seat * 1.44, 8).rotateZ(Math.PI / 2), chrome, bot + 42);
    put(new T.CylinderGeometry(foot * .55, foot, 9, 48), chrome, bot + 3); put(new T.CylinderGeometry(9, foot * .55, 9, 48), chrome, bot + 11);
    R.render(S, cam); c.drawImage(R.domElement, x - W / 2, seatY - 16 * .98, W, H);
  }

  return {brush, stool, word, blockWord, swingArcs, rr, lin, phonePane, lamp, floorShadow, card, cross, tick};
})();

const K = {W: 1280, H: 720};
K.size = (w, h) => { K.W = w; K.H = h; return K; };
K.rng = (s = 1) => () => (s = (s * 16807) % 2147483647) / 2147483647;
K.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
K.out = x => 1 - Math.pow(1 - K.clamp(x), 3);
K.lerp = (a, b, k) => a + (b - a) * k;
K.layer = (w = K.W, h = K.H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
/* draw fn on its own layer, then lay it down blurred / faded */
K.blurred = (c, px, fn, o = {}) => { const [l, g] = K.layer(); fn(g); c.save(); c.filter = px > .2 ? `blur(${px}px)` : 'none'; c.globalAlpha = o.alpha ?? 1; if (o.mode) c.globalCompositeOperation = o.mode; c.drawImage(l, 0, 0); c.restore(); };
K.lin = (c, x0, y0, x1, y1, stops) => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach((s, i) => g.addColorStop(...(Array.isArray(s) ? s : [i / (stops.length - 1), s]))); return g; };
/* soft light or shade: ellipse of colour fading to nothing */
K.pool = (c, x, y, rx, ry, col, a = 1, mode = 'source-over') => { c.save(); c.globalCompositeOperation = mode; c.globalAlpha = a; c.translate(x, y); c.scale(rx, ry); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, col); g.addColorStop(1, col + '00'); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore(); };
K.poly = (c, pts, fill, o = {}) => { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); if (o.blur) c.filter = `blur(${o.blur}px)`; c.fillStyle = fill; c.fill(); if (o.stroke) { c.strokeStyle = o.stroke; c.lineWidth = o.width || 1; c.stroke(); } c.filter = 'none'; };
/* rounded blob through points (closed Catmull-Rom) */
K.blob = (c, p, fill) => { c.beginPath(); const n = p.length; c.moveTo(...p[0]); for (let i = 0; i < n; i++) { const a = p[(i + n - 1) % n], b = p[i], d = p[(i + 1) % n], e = p[(i + 2) % n]; c.bezierCurveTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, d[0], d[1]); } c.fillStyle = fill; c.fill(); };
/* polygon with rounded corners */
K.round = (c, p, fill, r = 24) => { const n = p.length; c.beginPath(); c.moveTo((p[n - 1][0] + p[0][0]) / 2, (p[n - 1][1] + p[0][1]) / 2); for (let i = 0; i < n; i++) c.arcTo(...p[i], (p[i][0] + p[(i + 1) % n][0]) / 2, (p[i][1] + p[(i + 1) % n][1]) / 2, r); c.closePath(); c.fillStyle = fill; c.fill(); };

/* wooden floor seen from the front: boards running to a vanishing point */
K.floor = (c, hy, o = {}) => {
  const r = K.rng(o.seed || 5); c.fillStyle = K.lin(c, 0, hy, 0, K.H, o.cols || ['#1c1212', '#2a1c1c', '#0b0708']); c.fillRect(0, hy, K.W, K.H - hy);
  c.strokeStyle = '#000a'; c.lineWidth = 2; for (let i = -14; i < 24; i++) { const x = i * (o.board || 62); c.beginPath(); c.moveTo(360 + (x - 360) * .25, hy); c.lineTo(360 + (x - 360) * 2.1, K.H); c.stroke(); }
  for (let i = 0; i < 260; i++) { const y = hy + r() * (K.H - hy), x = r() * K.W; c.fillStyle = r() > .5 ? '#ffffff06' : '#00000018'; c.fillRect(x, y, 30 + r() * 90, 2 + r() * 5); }
};
K.vignette = (c, a = .7, o = {}) => { const g = c.createRadialGradient(360, o.y ?? 600, o.r0 ?? 250, 360, o.y ?? 600, o.r1 ?? 800); g.addColorStop(0, '#0000'); g.addColorStop(1, `rgba(0,0,0,${a})`); c.fillStyle = g; c.fillRect(0, 0, K.W, K.H); };
K.grain = (c, a = .05, seed = 3) => { const [l, g] = K.layer(K.W / 2, K.H / 2), d = g.createImageData(K.W / 2, K.H / 2), r = K.rng(seed); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); c.save(); c.globalCompositeOperation = 'overlay'; c.globalAlpha = a; c.drawImage(l, 0, 0, K.W, K.H); c.restore(); };

/* ---------- letters ---------- */
/* one glyph or word forced into the box x,y,w,h (ink box, not advance) */
K.fit = (g, s, x, y, w, h, font, weight = 400, op = 'fill') => { g.font = `${weight} 200px ${font}`; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; const m = g.measureText(s), bw = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, bh = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent; g.save(); g.translate(x, y); g.scale(w / bw, h / bh); if (op === 'stroke') g.lineWidth /= Math.min(w / bw, h / bh); g[op + 'Text'](s, m.actualBoundingBoxLeft, m.actualBoundingBoxAscent); g.restore(); };
/* solid letters standing in a room. boxes: [[char,x,y,w,h]].
   o: depth, dx,dy (side direction per step), face [top,bottom] or grad [x0,y0,x1,y1,colours] (one light over the WHOLE word, picture coordinates),
   side, edge (light bevel on upper edges, bevelW px), fat (px added round each glyph: closes counters to slits), grow (stretch upwards 0..).
   The face is painted on a mask: a gradient set before a scaled fillText would be scaled with the glyph and show as one flat colour. */
K.solid = (c, boxes, o = {}) => {
  const font = o.font || 'Anton', n = o.depth ?? 12, dx = o.dx ?? .5, dy = o.dy ?? .8, grow = o.grow || 0, weight = o.weight || 400, fat = o.fat || 0;
  const ink = (g, ox = 0, oy = 0) => boxes.forEach(([s, x, y, w, h]) => { const yy = y - h * grow + oy, hh = h * (1 + grow); K.fit(g, s, x + ox, yy, w, hh, font, weight); if (fat) { g.lineWidth = fat; g.lineJoin = 'round'; K.fit(g, s, x + ox, yy, w, hh, font, weight, 'stroke'); } });
  c.save(); if (o.shadow !== false) { c.shadowColor = '#000a'; c.shadowBlur = 22; c.shadowOffsetY = 10; }
  c.fillStyle = c.strokeStyle = o.side || '#4d0506'; ink(c, dx * n, dy * n); c.restore();
  c.save(); c.fillStyle = c.strokeStyle = o.side || '#5e0809'; for (let i = n - 1; i > 0; i--) ink(c, dx * i, dy * i); c.restore();
  const y0 = Math.min(...boxes.map(b => b[2] - b[4] * grow)), y1 = Math.max(...boxes.map(b => b[2] + b[4]));
  const WW = c.canvas.width, HH = c.canvas.height, [f, fg] = K.layer(WW, HH); fg.fillStyle = fg.strokeStyle = '#fff'; ink(fg); fg.globalCompositeOperation = 'source-in'; fg.fillStyle = o.grad ? K.lin(fg, ...o.grad.slice(0, 4), o.grad[4]) : K.lin(fg, 0, y0, 0, y1, o.face || ['#c01a17', '#8d0b0d']); fg.fillRect(0, 0, WW, HH);
  if (o.edge) { const [m, mg] = K.layer(WW, HH); mg.fillStyle = mg.strokeStyle = o.edge; ink(mg); mg.globalCompositeOperation = 'source-atop'; mg.drawImage(f, 0, o.bevelW ?? 2); c.drawImage(m, 0, 0); } else c.drawImage(f, 0, 0);
};
/* broken glass: cut box [x0,y0,x1,y1] by straight lines [[x,y,angle]] and let every shard of img slip by up to shift px */
K.shatter = (c, img, box, lines, o = {}) => {
  const r = K.rng(o.seed || 6), [x0, y0, x1, y1] = box, gap = o.gap ?? 1.6, shift = (o.shift ?? 4) * (o.k ?? 1);
  let polys = [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]];
  for (const [hx, hy, a] of lines) polys = polys.flatMap(p => { const side = q => (q[1] - hy) * Math.cos(a) - (q[0] - hx) * Math.sin(a), A = [], B = []; p.forEach((P, i) => { const Q = p[(i + 1) % p.length], s = side(P), t = side(Q); if (s >= 0) A.push(P); if (s <= 0) B.push(P); if (s * t < 0) { const k = s / (s - t), X = [K.lerp(P[0], Q[0], k), K.lerp(P[1], Q[1], k)]; A.push(X); B.push(X); } }); return [A, B].filter(q => q.length > 2); });
  const [e, eg] = K.layer(); eg.drawImage(img, 0, 0); eg.globalCompositeOperation = 'source-atop'; eg.strokeStyle = o.glint || '#ff6a5a70'; eg.lineWidth = gap * 2 + 1.8; for (const p of polys) { eg.beginPath(); p.forEach((q, i) => i ? eg.lineTo(...q) : eg.moveTo(...q)); eg.closePath(); eg.stroke(); }
  for (const p of polys) { const mx = p.reduce((a, q) => a + q[0], 0) / p.length, my = p.reduce((a, q) => a + q[1], 0) / p.length; c.save(); c.translate((r() - .5) * 2 * shift, (r() - .5) * 2 * shift); c.beginPath(); p.forEach((q, i) => { const l = Math.hypot(q[0] - mx, q[1] - my) || 1, s = Math.max(0, 1 - gap * 1.4 / l), v = [mx + (q[0] - mx) * s, my + (q[1] - my) * s]; i ? c.lineTo(...v) : c.moveTo(...v); }); c.closePath(); c.clip(); c.drawImage(e, 0, 0); c.restore(); }
};
/* a word as a lit 3D ribbon along a path: joined script stays joined. size = letter height px, face [top,bottom], side, depth */
K.ribbon = (c, str, path, o = {}) => {
  const font = o.font || 'Yellowtail', weight = o.weight || 400, [, m] = K.layer(10, 10); m.font = `${weight} 200px ${font}`; const tm = m.measureText(str), asc = tm.actualBoundingBoxAscent, desc = tm.actualBoundingBoxDescent, pad = 30, W = Math.ceil(tm.width) + pad * 2, H = Math.ceil(asc + desc) + pad * 2;
  const word = col => { const [l, g] = K.layer(W, H); g.font = `${weight} 200px ${font}`; g.fillStyle = g.strokeStyle = col(g); g.lineWidth = o.fat ?? 6; g.lineJoin = 'round'; g.strokeText(str, pad, pad + asc); g.fillText(str, pad, pad + asc); return l; };
  const [img, g] = K.layer(W, H), side = word(() => o.side || '#5a0604'), depth = o.depth ?? 16; for (let d = depth; d > 0; d--) g.drawImage(side, d * .35, d * .9);
  g.drawImage(word(() => o.edge || '#ff8a7c'), 0, -3); g.drawImage(word(q => K.lin(q, 0, pad, 0, H - pad, o.face || ['#f5281c', '#b50f09'])), 0, 0);
  const L = [[0, 0]]; let len = 0, prev = path(0); for (let i = 1; i <= 200; i++) { const p = path(i / 200); len += Math.hypot(p[0] - prev[0], p[1] - prev[1]); L.push([len, i / 200]); prev = p; }
  const at = s => { const i = L.findIndex(v => v[0] >= s); if (i <= 0) return i ? 1 : 0; const [a, b] = [L[i - 1], L[i]]; return K.lerp(a[1], b[1], (s - a[0]) / (b[0] - a[0])); };
  const k = (o.size || 110) / (H - pad * 2);
  c.save(); c.shadowColor = '#000b'; c.shadowBlur = 16; K.mesh(c, img, (u, v) => { const t = at(u * len), p = path(t), a = path(Math.max(0, t - .004)), b = path(Math.min(1, t + .004)), an = Math.atan2(b[1] - a[1], b[0] - a[0]), d = (v - .5) * H * k; return [p[0] - Math.sin(an) * d, p[1] + Math.cos(an) * d]; }, o.nu || 36, 2); c.restore();
};
/* word laid out in n equal slots from x0 to x1: returns boxes for K.solid */
K.row = (word, x0, x1, y, h, o = {}) => { const [l, g] = K.layer(10, 10); g.font = `200px ${o.font || 'Anton'}`; const ws = [...word].map(ch => g.measureText(ch).width), gap = o.gap ?? 4, sum = ws.reduce((a, b) => a + b, 0), k = (x1 - x0 - gap * (word.length - 1)) / sum; let x = x0; return [...word].map((ch, i) => { const r = [ch, x, y, ws[i] * k, h]; x += ws[i] * k + gap; return r; }); };
/* glass-break: long gaps cut across the letters. Draw on a layer that holds ONLY the letters; k = how far they have spread 0..1 */
K.cracks = (g, x0, y0, x1, y1, o = {}) => { const r = K.rng(o.seed || 11), k = K.clamp(o.k ?? 1), hubs = o.hubs || [[K.lerp(x0, x1, .3), K.lerp(y0, y1, .55)], [K.lerp(x0, x1, .75), K.lerp(y0, y1, .5)]]; g.save(); g.globalCompositeOperation = 'source-atop';
  for (const [hx, hy] of hubs) for (let i = 0; i < (o.n || 9); i++) { let a = i / (o.n || 9) * 6.283 + r() * .5, x = hx, y = hy; const pts = [[x, y]]; for (let s = 0; s < 8; s++) { x += Math.cos(a) * 44 * k; y += Math.sin(a) * 44 * k; a += (r() - .5) * .25; pts.push([x, y]); } for (const [w, col, d] of [[1.6, '#ff8f80', 2.6], [3.6, '#1c0102', 0]]) { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); pts.forEach((p, j) => j ? g.lineTo(p[0] + d, p[1] + d * .4) : g.moveTo(p[0] + d, p[1])); g.stroke(); } } g.restore(); };

/* words along a curve. path(u)->[x,y], u 0..1 ; o: size(u), font, weight, color, blur(u,i), shown (letters visible, may be fractional), depth (3D side), side, glow */
K.along = (c, str, path, u0, u1, o = {}) => {
  const font = o.font || "'Inter Tight'", weight = o.weight || 600, size = typeof o.size === 'function' ? o.size : () => o.size || 40;
  const [, m] = K.layer(10, 10); const chars = [...str]; const w = chars.map((ch, i) => { m.font = `${weight} 100px ${font}`; return m.measureText(ch).width / 100 + (o.track || 0); });   // o.blur(u,i) is depth of field
  const L = []; let len = 0, prev = path(u0); for (let i = 1; i <= 200; i++) { const u = K.lerp(u0, u1, i / 200), p = path(u); len += Math.hypot(p[0] - prev[0], p[1] - prev[1]); L.push([len, u]); prev = p; }
  const at = s => { const i = L.findIndex(v => v[0] >= s); return i < 0 ? u1 : L[i][1]; };
  let tot = 0; chars.forEach((ch, i) => tot += w[i] * size(i / chars.length)); const k = o.fill ? len / tot : 1;
  let s = 0; const shown = o.shown ?? 99;
  chars.forEach((ch, i) => {
    const fs = size(i / chars.length) * k, adv = w[i] * fs, u = at(s + adv / 2), p = path(u), q = path(u + .002), p0 = path(u - .002), a = Math.atan2(q[1] - p0[1], q[0] - p0[0]); s += adv;
    const vis = K.clamp(shown - i); if (!vis) return;
    c.save(); c.translate(p[0], p[1] + (1 - vis) * 8); c.rotate(a); c.scale(o.squeeze || 1, 1); c.globalAlpha = vis * (o.alpha ?? 1); const b = (o.blur ? o.blur(i / chars.length, i) : 0) + (1 - vis) * 8; if (b > .3) c.filter = `blur(${b}px)`;
    c.font = `${weight} ${fs}px ${font}`; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let d = o.depth || 0; d > 0; d--) { c.fillStyle = o.side || '#555'; c.fillText(ch, d * .5, d * .8); }
    c.shadowColor = o.glow || '#0009'; c.shadowBlur = o.glowSize ?? 8; c.fillStyle = typeof o.color === 'function' ? o.color(i) : o.color || '#f4efec'; c.fillText(ch, 0, 0); c.restore();
  });
};
/* words down a curve with the stems staying nearly upright at the start: each letter's baseline follows the path, its stems lean by turn*angle
   (turn: number or fn(u)). o: size(u), weight, sx, shown; 'a' is drawn one-storey (bowl plus stem) */
K.shearWords = (g, str, path, o = {}) => {
  const size = typeof o.size === 'function' ? o.size : () => o.size || 40, weight = o.weight || 400, sx = o.sx ?? .84, turn = typeof o.turn === 'function' ? o.turn : () => o.turn ?? .5;
  const L = [[0, 0]]; let len = 0, prev = path(0); for (let i = 1; i <= 200; i++) { const p = path(i / 200); len += Math.hypot(p[0] - prev[0], p[1] - prev[1]); L.push([len, i / 200]); prev = p; }
  const chars = [...str], W = chars.map((ch, i) => { g.font = `${weight} 100px fig`; return g.measureText(ch === 'a' ? 'o' : ch).width / 100 * sx; }), tot = chars.reduce((a, _, i) => a + W[i] * size(i / chars.length), 0), k = o.fill ? len / tot : 1; let s = 0;
  g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  chars.forEach((ch, i) => { const fs = size(i / chars.length) * k, adv = W[i] * fs, j = L.findIndex(v => v[0] >= s + adv / 2), u = j < 0 ? 1 : L[j][1], p = path(u), q = path(Math.min(1, u + .004)), r = path(Math.max(0, u - .004)), a = Math.atan2(q[1] - r[1], q[0] - r[0]), b = a * turn(u); s += adv; const vis = K.clamp((o.shown ?? 99) - i); if (!vis) return;
    g.save(); g.globalAlpha = vis; g.translate(...p); g.transform(Math.cos(a), Math.sin(a), -Math.sin(b), Math.cos(b), 0, 0); g.scale(sx, 1); g.font = `${weight} ${fs}px fig`;
    if (ch === 'a') { g.fillText('o', 0, 0); const m = g.measureText('o'), lm = g.measureText('l'), stem = lm.actualBoundingBoxLeft + lm.actualBoundingBoxRight, xh = g.measureText('x').actualBoundingBoxAscent; g.fillRect(m.actualBoundingBoxRight - stem, -xh, stem, xh); } else g.fillText(ch, 0, 0); g.restore(); });
};
K.bez = (p0, p1, p2, p3) => u => { const v = 1 - u; return [0, 1].map(k => v * v * v * p0[k] + 3 * v * v * u * p1[k] + 3 * v * u * u * p2[k] + u * u * u * p3[k]); };

/* ---------- the square slit alphabet ---------- */
/* USAGE: K.block(g, 'S', x, y, w, h, slit, r) fills one letter in the box with g.fillStyle (gradients stay in picture coordinates); K.blockRow(g, 'SAME', x0, x1, y, h, {gap, slit, r, widths}) sets a word and returns its boxes [[ch,x,y,w,h]]. A-Z, lower i (dotted), e, apostrophe, space. */
K.BLOCK = {
  // s: slits as polylines in 0..1 of the box (run past the edge = open); c: rectangles cut away [x0,y0,x1,y1]
  A: {s: [[[.5, .18], [.5, .46]], [[.5, .66], [.5, 1.2]]]}, B: {s: [[[.5, .16], [.5, .42]], [[.5, .58], [.5, .84]], [[1.2, .5], [.8, .5]]]},
  C: {s: [[[.5, .17], [.5, .83]], [[1.2, .5], [.5, .5]]]}, D: {s: [[[.5, .17], [.5, .83]]]},
  E: {s: [[[.5, .16], [.5, .43], [1.2, .43]], [[1.2, .63], [.5, .63], [.5, .84]]]}, F: {s: [[[.5, .16], [.5, .43], [1.2, .43]], [[1.2, .63], [.56, .63], [.56, 1.2]]]},
  G: {s: [[[.5, .83], [.5, .17]], [[1.2, .42], [.5, .42]]]}, H: {s: [[[.5, -.2], [.5, .43]], [[.5, .57], [.5, 1.2]]]}, I: {},
  J: {s: [[[.55, .62], [.55, .83]]], c: [[-.2, -.2, .46, .6]]}, K: {s: [[[.5, -.2], [.5, .39]], [[.5, .61], [.5, 1.2]], [[1.2, .5], [.66, .5]]]},
  L: {c: [[.54, -.2, 1.2, .74]]}, M: {s: [[[.33, .2], [.33, 1.2]], [[.67, .2], [.67, 1.2]]]}, N: {s: [[[.36, .2], [.36, 1.2]], [[.64, -.2], [.64, .8]]]},
  O: {s: [[[.5, .17], [.5, .83]]]}, P: {s: [[[.5, .16], [.5, .42]], [[1.2, .62], [.55, .62], [.55, 1.2]]]}, Q: {s: [[[.5, .17], [.5, .8]], [[.5, .8], [.95, 1.1]]]},
  R: {s: [[[.5, .16], [.5, .42]], [[1.2, .52], [.8, .52]], [[.5, .62], [.5, 1.2]]]}, S: {s: [[[.5, .16], [.5, .43], [1.2, .43]], [[-.2, .63], [.5, .63], [.5, .84]]]},
  T: {c: [[-.2, .25, .22, 1.2], [.78, .25, 1.2, 1.2]]}, U: {s: [[[.5, -.2], [.5, .83]]]}, V: {s: [[[.5, -.2], [.5, .72]]]},
  W: {s: [[[.33, -.2], [.33, .8]], [[.67, -.2], [.67, .8]]]}, X: {s: [[[.5, -.2], [.5, .38]], [[.5, .62], [.5, 1.2]]]},
  Y: {s: [[[.5, -.2], [.5, .42]]], c: [[-.2, .62, .2, 1.2], [.8, .62, 1.2, 1.2]]}, Z: {s: [[[-.2, .35], [.62, .35]], [[1.2, .65], [.38, .65]]]}
};
K.BLOCKW = {I: .56, i: .56, J: .85, L: .9, M: 1.35, W: 1.35, "'": .4, '\u2019': .4, ' ': .5};
K.block = (g, ch, x, y, w, h, slit, r) => {
  if (ch === ' ') return; const sl = slit ?? Math.max(2, w * .12), R = Math.min(r ?? w * .24, w / 2, h / 2);
  if (ch === "'" || ch === '\u2019') { g.beginPath(); g.roundRect(x, y, w, h * .22, R * .6); g.fill(); return; }
  if (ch === 'i') { g.beginPath(); g.roundRect(x, y, w, h * .19, Math.min(R, w * .3)); g.roundRect(x, y + h * .19 + sl, w, h * .81 - sl, Math.min(R, w * .3)); g.fill(); return; }
  const d = K.BLOCK[ch === 'e' ? 'E' : ch.toUpperCase()]; if (!d) return;
  g.save(); g.beginPath(); g.roundRect(x, y, w, h, ch === 'L' || ch === 'T' ? R * .5 : R); g.clip();
  const hole = pts => { g.beginPath(); g.rect(x - w, y - h, w * 3, h * 3); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.clip('evenodd'); };
  for (const [a, b, c2, e] of d.c || []) hole([[x + a * w, y + b * h], [x + c2 * w, y + b * h], [x + c2 * w, y + e * h], [x + a * w, y + e * h]]);
  for (const line of d.s || []) for (let i = 0; i < line.length - 1; i++) { const a = [x + line[i][0] * w, y + line[i][1] * h], b = [x + line[i + 1][0] * w, y + line[i + 1][1] * h], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / L * sl / 2, (b[1] - a[1]) / L * sl / 2], n = [-u[1], u[0]], e0 = i ? 1 : 0, e1 = i < line.length - 2 ? 1 : 0;
    hole([[a[0] - u[0] * e0 + n[0], a[1] - u[1] * e0 + n[1]], [b[0] + u[0] * e1 + n[0], b[1] + u[1] * e1 + n[1]], [b[0] + u[0] * e1 - n[0], b[1] + u[1] * e1 - n[1]], [a[0] - u[0] * e0 - n[0], a[1] - u[1] * e0 - n[1]]]); }
  g.fillRect(x, y, w, h); g.restore();
};
K.blockRow = (g, word, x0, x1, y, h, o = {}) => { const gap = o.gap ?? 4, ws = [...word].map((ch, i) => o.widths?.[i] ?? K.BLOCKW[ch] ?? 1), k = (x1 - x0 - gap * (word.length - 1)) / ws.reduce((a, b) => a + b, 0); let x = x0; return [...word].map((ch, i) => { const b = [ch, x, y, ws[i] * k, h]; K.block(g, ...b, o.slit, o.r); x += ws[i] * k + gap; return b; }); };

/* ---------- light on flat shapes ---------- */
/* inner bevel made from the shape's own alpha, so it follows every cut edge. layer: canvas holding only the shapes (changed in place).
   o: lit [colour, width, alpha] light inside the left/top edges, dark [..] inside the right/bottom, rim [colour, width, alpha] all round; lx,ly: light direction */
K.bevel = (layer, o = {}) => {
  const W = layer.width, H = layer.height, g = layer.getContext('2d');
  const band = (col, dx, dy) => { const [inv, ig] = K.layer(W, H); ig.fillStyle = col; ig.fillRect(0, 0, W, H); ig.globalCompositeOperation = 'destination-out'; ig.drawImage(layer, dx, dy); return inv; };
  const lay = (inv, blur, a) => { g.save(); g.globalCompositeOperation = 'source-atop'; g.globalAlpha = a; g.filter = `blur(${blur}px)`; g.drawImage(inv, 0, 0); g.restore(); };
  const lx = o.lx ?? 1, ly = o.ly ?? .25, make = [];
  if (o.rim) { const [col, w, a] = o.rim, [inv, ig] = K.layer(W, H); ig.fillStyle = col; ig.fillRect(0, 0, W, H); ig.globalCompositeOperation = 'destination-out'; ig.drawImage(layer, 0, 0); make.push([inv, w * .8, a, w]); }
  if (o.lit) { const [col, w, a] = o.lit; make.push([band(col, lx * w, ly * w), w * .35, a]); }
  if (o.dark) { const [col, w, a] = o.dark; make.push([band(col, -lx * w, -ly * w), w * .4, a]); }
  for (const [inv, blur, a, w] of make) { if (w) { for (let i = 0; i < 2; i++) lay(inv, blur, a); } else lay(inv, blur, a); }
  return layer;
};
/* broken glass with clean cuts: cuts = [[x0,y0,x1,y1,width]] taken out of the layer, each with a fine light line on its lower edge (o.glint) */
K.cuts = (layer, cuts, o = {}) => { const g = layer.getContext('2d'), line = (x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }; g.save(); g.lineCap = 'butt';
  g.globalCompositeOperation = 'source-atop'; g.strokeStyle = o.glint || '#ffb4a4b0'; for (const [a, b, c, d, w = 3] of cuts) { g.lineWidth = 1.6; line(a, b + w / 2 + .9, c, d + w / 2 + .9); }
  g.globalCompositeOperation = 'destination-out'; g.strokeStyle = '#000'; for (const [a, b, c, d, w = 3] of cuts) { g.lineWidth = w; line(a, b, c, d); } g.restore(); return layer; };

/* draw a flat picture onto any surface: fn(u,v)->[x,y]. Perspective cards, bent cards, walls, bulging words. */
K.mesh = (c, img, fn, nu = 12, nv = 12) => {
  const W = img.width, H = img.height;
  const tri = (s, d) => { const [[x0, y0], [x1, y1], [x2, y2]] = s, [[u0, v0], [u1, v1], [u2, v2]] = d, den = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (!den) return; const a = ((u1 - u0) * (y2 - y0) - (u2 - u0) * (y1 - y0)) / den, b = ((v1 - v0) * (y2 - y0) - (v2 - v0) * (y1 - y0)) / den, cc = ((u2 - u0) * (x1 - x0) - (u1 - u0) * (x2 - x0)) / den, dd = ((v2 - v0) * (x1 - x0) - (v1 - v0) * (x2 - x0)) / den; const mx = (u0 + u1 + u2) / 3, my = (v0 + v1 + v2) / 3, big = p => { const l = Math.hypot(p[0] - mx, p[1] - my) || 1; return [p[0] + (p[0] - mx) / l * .7, p[1] + (p[1] - my) / l * .7]; };
    c.save(); c.beginPath(); c.moveTo(...big(d[0])); c.lineTo(...big(d[1])); c.lineTo(...big(d[2])); c.closePath(); c.clip(); c.transform(a, b, cc, dd, u0 - a * x0 - cc * y0, v0 - b * x0 - dd * y0); c.drawImage(img, 0, 0); c.restore(); };
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const A = [i / nu, j / nv], B = [(i + 1) / nu, j / nv], C = [(i + 1) / nu, (j + 1) / nv], D = [i / nu, (j + 1) / nv], S = p => [p[0] * W, p[1] * H], P = p => fn(...p); tri([S(A), S(B), S(C)], [P(A), P(B), P(C)]); tri([S(A), S(C), S(D)], [P(A), P(C), P(D)]); }
};
/* four corners (tl,tr,br,bl) as a true perspective map for K.mesh */
K.quad = ([p0, p1, p2, p3]) => { const dx1 = p1[0] - p2[0], dx2 = p3[0] - p2[0], sx = p0[0] - p1[0] + p2[0] - p3[0], dy1 = p1[1] - p2[1], dy2 = p3[1] - p2[1], sy = p0[1] - p1[1] + p2[1] - p3[1], den = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / den, h = (dx1 * sy - sx * dy1) / den; return (u, v) => { const w = g * u + h * v + 1; return [((p1[0] - p0[0] + g * p1[0]) * u + (p3[0] - p0[0] + h * p3[0]) * v + p0[0]) / w, ((p1[1] - p0[1] + g * p1[1]) * u + (p3[1] - p0[1] + h * p3[1]) * v + p0[1]) / w]; }; };

/* ---------- joins (measured at 24 fps) ---------- */
/* light leak, one call per frame. blades 0..1 = thin slanted streaks, wash 0..1 = white-out. Measured order (6 frames, 24 fps):
   K.LEAK below. Change the scene ON the wash-peak frame; the next word starts 1-2 frames after it. */
K.LEAK = [[.8, .03], [.75, .02], [1, .3], [1, .9], [.85, .45], [.65, 0]];
K.leak = (c, blades, wash = 0, o = {}) => { const r = K.rng(o.seed || 9), col = o.color || '#ffffff'; if (blades > 0) K.blurred(c, 7, g => { g.translate(K.W / 2, K.H / 2); g.rotate(o.angle ?? -.62); for (let i = 0; i < 7; i++) { const x = -430 + r() * 860, w = 5 + r() * 60 * blades, y = -900 + r() * 700, h = 700 + r() * 1100; g.globalAlpha = blades * (.55 + r() * .45); g.fillStyle = K.lin(g, 0, y, 0, y + h, [col + '00', col, col + '00']); g.fillRect(x, y, w, h); } }, {mode: 'screen'}); if (wash > 0) { c.save(); c.globalAlpha = wash; c.fillStyle = o.wash || '#eeeeee'; c.fillRect(0, 0, K.W, K.H); c.restore(); } };
/* newsprint dots over the incoming picture, which is first lifted towards white and kept in colour. Per frame [dot strength, lift 0..1]: 3 frames */
K.HALF = [[1, .8], [.85, .58], [.65, .36]];
K.halftone = (c, cell = 9, k = 1, lift = 0) => { if (k <= 0) return; const [p, g] = K.layer(); g.filter = `brightness(${1 + lift})`; g.drawImage(c.canvas, 0, 0); c.drawImage(p, 0, 0); c.save(); c.globalCompositeOperation = 'screen'; c.globalAlpha = lift * .55; c.fillStyle = '#fff'; c.fillRect(0, 0, K.W, K.H); c.restore(); const d = c.getImageData(0, 0, K.W, K.H).data; c.save(); c.globalAlpha = k * .9; c.fillStyle = '#120a0c'; for (let y = 0, row = 0; y < K.H; y += cell / 2, row++) for (let x = (row % 2) * cell / 2; x < K.W; x += cell) { const i = ((y | 0) * K.W + (x | 0)) * 4, lum = (d[i] * .3 + d[i + 1] * .6 + d[i + 2] * .1) / 255, rad = cell * .56 * Math.pow(1 - K.clamp(lum), 1.1); if (rad > .6) { c.beginPath(); c.arc(x, y, rad, 0, 7); c.fill(); } } c.restore(); };
/* colour negative of the whole frame or of one rectangle (2 frames each) */
K.negative = (c, box = [0, 0, K.W, K.H], k = 1) => { c.save(); c.globalCompositeOperation = 'difference'; c.globalAlpha = k; c.fillStyle = '#fff'; c.fillRect(...box); c.restore(); };
/* white flashes on a change of pose: 4 frames, alternate K.whiteGround (subject on flat white) and K.whiteCut (subject solid white). draw(g) paints only the subject */
K.whiteGround = (c, draw) => { c.fillStyle = '#f1f0f0'; c.fillRect(0, 0, K.W, K.H); draw(c); };
K.whiteCut = (c, draw, k = 1) => { const [l, g] = K.layer(); draw(g); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#fff'; g.fillRect(0, 0, K.W, K.H); c.save(); c.globalAlpha = .55 * k; c.fillStyle = '#eeeeee'; c.fillRect(0, 0, K.W, K.H); c.globalAlpha = k; c.filter = 'blur(90px)'; for (let i = 0; i < 4; i++) c.drawImage(l, 0, 0); c.filter = 'blur(40px)'; for (let i = 0; i < 3; i++) c.drawImage(l, 0, 0); c.filter = 'blur(7px)'; c.drawImage(l, 0, 0); c.restore(); };
/* letters try other fonts for 3 frames before they settle. i: letter, frame: since the word appeared. returns [font, weight, colour, lowerCase] */
K.flicker = (i, frame, final = ["'Inter Tight'", 800, '#fff']) => {
  if (frame === 0) return [['Yellowtail', 400, '#d8501a', 1], ["'Inter Tight'", 800, '#fff'], ['Yellowtail', 400, '#d8501a', 1], ["'Inter Tight'", 800, '#fff'], ["'Instrument Serif'", 400, '#fff', 1]][i % 5];
  if (frame === 1) return i === 3 ? ["'Inter Tight'", 800, '#e02a10'] : final;
  if (frame === 2) return ['Yellowtail', 400, '#fff', 1];
  return final;
};



/* long soft shadow of a layer, thrown to one side on a pale wall */
K.cast = (c, paint, dx, dy, o = {}) => { const [l, g] = K.layer(); paint(g); g.globalCompositeOperation = 'source-in'; g.fillStyle = o.color || '#000'; g.fillRect(0, 0, K.W, K.H); c.save(); c.globalAlpha = o.alpha ?? .17; c.filter = `blur(${o.blur ?? 16}px)`; c.drawImage(l, dx, dy); c.restore(); };

/* ---------- soft, lit things ---------- */
/* chrome ball lamp head: dark ball, two small glints, soft; lit = glowing mouth. No pool behind it. */
K.chromeLamp = (c, x, y, r, lit, o = {}) => { c.save(); c.filter = `blur(${o.blur ?? 1.6}px)`;
  const g = c.createRadialGradient(x - r * .3, y - r * .45, 0, x, y, r * 1.1); g.addColorStop(0, '#8d8578'); g.addColorStop(.35, '#2e2a27'); g.addColorStop(1, '#0d0b0b'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
  c.strokeStyle = '#8c857a'; c.lineWidth = r * .16; c.beginPath(); c.ellipse(x, y, r * .3, r * .9, 0, -1.9, 1.9); c.stroke(); c.fillStyle = '#e8e0d2'; c.beginPath(); c.ellipse(x - r * .12, y - r * .62, r * .2, r * .3, .3, 0, 7); c.fill();
  c.lineCap = 'round'; c.strokeStyle = '#d9cfc0'; c.lineWidth = r * .2; c.beginPath(); c.arc(x, y, r * .76, Math.PI * 1.12, Math.PI * 1.38); c.stroke(); c.lineWidth = r * .12; c.globalAlpha = .7; c.beginPath(); c.arc(x, y, r * .8, -.45, .2); c.stroke(); c.globalAlpha = 1;
  if (lit) { c.shadowColor = '#fff0d0'; c.shadowBlur = r * (o.glare ?? 1); c.fillStyle = '#fffaf0'; for (let i = 0; i < (o.times ?? 3); i++) { c.beginPath(); c.ellipse(x - r * .08, y + r * .5, r * .98, r * .66, -.08, 0, 7); c.fill(); } } c.restore(); };
/* draw shapes on an own layer, give them form shading (K.bevel options) and lay them down, optionally blurred */
K.formed = (c, draw, o = {}) => { const [l, g] = K.layer(); draw(g); K.bevel(l, o); c.save(); if (o.blur) c.filter = `blur(${o.blur}px)`; if (o.shadow) [c.shadowColor, c.shadowBlur, c.shadowOffsetX, c.shadowOffsetY] = o.shadow; c.drawImage(l, 0, 0); c.restore(); };

/* ---------- soft words in the air ---------- */
/* a word along a path, each letter turned with the path, drawn flat into g with g.fillStyle (so one gradient runs over the whole word).
   o: size (px), sx (letter width scale), weight, font, gap (px added between letters), fill (spread exactly over the path by scaling sx) */
K.arcWord = (g, str, path, o = {}) => {
  const font = o.font || "'Inter Tight'", weight = o.weight || 800, size = o.size || 60; g.font = `${weight} ${size}px ${font}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const L = [[0, 0]]; let len = 0, prev = path(0); for (let i = 1; i <= 200; i++) { const p = path(i / 200); len += Math.hypot(p[0] - prev[0], p[1] - prev[1]); L.push([len, i / 200]); prev = p; }
  const chars = [...str], gap = o.gap ?? 3, ws = chars.map(ch => g.measureText(ch).width), sum = ws.reduce((a, b) => a + b, 0), sx = o.fill ? (len - gap * (chars.length - 1)) / sum : o.sx ?? 1; let s = 0;
  chars.forEach((ch, i) => { const adv = ws[i] * sx, i2 = L.findIndex(v => v[0] >= s + adv / 2), u = i2 < 0 ? 1 : L[i2][1], p = path(u), q = path(u + .004), r = path(u - .004), a = Math.atan2(q[1] - r[1], q[0] - r[0]); s += adv + gap; g.save(); g.translate(p[0], p[1]); g.rotate(a); g.scale(sx, o.sy ?? 1); g.fillText(ch, 0, 0); g.restore(); });
};
/* draw a layer smeared along (dx,dy) pixels: movement blur */
K.smear = (c, layer, dx, dy, n = 9) => { c.save(); for (let i = 0; i < n; i++) { const k = i / (n - 1) - .5; c.globalAlpha = 1 / (i + 1); c.drawImage(layer, k * dx, k * dy); } c.restore(); };

/* a thin glowing line running inside a shape, inset from every edge (cut edges too). o: inset, width, color, blur, alpha, mode */
K.innerLine = (layer, o = {}) => {
  const W = layer.width, H = layer.height, erode = d => { const [l, g] = K.layer(W, H); g.drawImage(layer, 0, 0); g.globalCompositeOperation = 'destination-in'; for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1], [.7, .7], [-.7, -.7], [.7, -.7], [-.7, .7]]) g.drawImage(layer, x * d, y * d); return l; };
  const a = erode(o.inset ?? 2), b = erode((o.inset ?? 2) + (o.width ?? 1.6)), g = a.getContext('2d'); g.globalCompositeOperation = 'destination-out'; g.drawImage(b, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = o.color || '#ff2a1c'; g.fillRect(0, 0, W, H);
  const t = layer.getContext('2d'); t.save(); t.globalCompositeOperation = 'source-atop'; t.globalAlpha = o.alpha ?? 1; t.filter = `blur(${o.blur ?? .8}px)`; t.drawImage(a, 0, 0); t.restore(); return layer;
};
/* one card bent round a ring: corners tl,tr,br,bl plus how far the top and bottom edges bulge */
K.bent = (c, img, [tl, tr, br, bl], bulge = 10, o = {}) => { c.save(); c.shadowColor = '#000b'; c.shadowBlur = 18; c.shadowOffsetY = 12; const fn = (u, v) => [0, 1].map(k => K.lerp(K.lerp(tl[k], tr[k], u), K.lerp(bl[k], br[k], u), v) + (k ? Math.sin(Math.PI * u) * bulge : 0)); K.mesh(c, img, fn, 14, 4); c.restore(); };
/* a piece cut out of paper with a white edge */
K.cut = (c, pts, paint, o = {}) => { const path = () => { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); }; c.save(); c.shadowColor = '#0006'; c.shadowBlur = 20; c.shadowOffsetX = 8; c.shadowOffsetY = 14; path(); c.fillStyle = o.base || '#b9745c'; c.fill(); c.restore(); c.save(); path(); c.clip(); paint(c); c.restore(); path(); c.strokeStyle = '#fbf3ee'; c.lineWidth = o.edge || 5; c.lineJoin = 'round'; c.stroke(); };
/* a sheet of frosted glass of any outline: the canvas behind it is blurred, lifted and washed out inside the path, light falls from the top,
   the rim is bright only where the light catches it. path(c) builds the outline; o: x0,y0,x1,y1 (its box, local), blur, bright, contrast, top, bot (milk alpha), rim, shift */
K.glassSheet = (c, path, o) => { const cv = c.canvas, [bg, b] = K.layer(cv.width, cv.height); b.filter = `blur(${o.blur ?? 5}px) brightness(${o.bright ?? 1.22}) contrast(${o.contrast ?? .78})`; b.drawImage(cv, 0, 0);
  c.save(); path(c); c.clip(); c.save(); const sh = o.shift ?? 6; c.setTransform(1, 0, 0, 1, sh, -sh); c.drawImage(bg, 0, 0); c.restore();
  c.fillStyle = K.lin(c, o.x0, o.y0, o.x0 + (o.x1 - o.x0) * .35, o.y1, [[0, `rgba(236,232,234,${o.top ?? .5})`], [.5, `rgba(225,222,224,${((o.top ?? .5) + (o.bot ?? .08)) / 2})`], [1, `rgba(210,206,210,${o.bot ?? .08})`]]); c.fillRect(o.x0 - 40, o.y0 - 40, o.x1 - o.x0 + 80, o.y1 - o.y0 + 80);
  c.filter = 'blur(5px)'; c.lineWidth = 12; c.strokeStyle = K.lin(c, o.x0, o.y0, o.x1, o.y1, ['rgba(255,255,255,.55)', 'rgba(255,255,255,0)', 'rgba(255,255,255,.18)']); path(c); c.stroke(); c.restore();
  c.save(); c.lineWidth = o.rim ?? 2.2; c.strokeStyle = K.lin(c, o.x0, o.y0, o.x1, o.y1, [[0, '#ffffffe0'], [.35, '#ffffff70'], [.65, '#ffffff18'], [.85, '#ffffff90'], [1, '#ffffff30']]); path(c); c.stroke(); c.restore(); };
/* a script word made a hairline: the font is fitted to the box, then its outline is cut away again (thin = px taken off the stroke in total). Returns a layer */
K.hairline = (str, x, y, w, h, font, col, thin = 2) => { const [l, g] = K.layer(); g.fillStyle = col; K.fit(g, str, x, y, w, h, font); g.globalCompositeOperation = 'destination-out'; g.lineWidth = thin; g.lineJoin = 'round'; K.fit(g, str, x, y, w, h, font, 400, 'stroke'); return l; };
/* K.block at caption size (about 6 x 15 px a letter): N and D get simpler slits there so they still read */
K.tinyRow = (g, s, x0, x1, y, h, o = {}) => { const gap = o.gap ?? 1.1, sl = o.slit ?? 1.6, ws = [...s].map(ch => ch === ' ' || ch === '.' ? .45 : ch === 'I' ? .45 : ch === 'M' || ch === 'W' ? 1.35 : 1), k = (x1 - x0 - gap * (s.length - 1)) / ws.reduce((a, b) => a + b, 0); let x = x0;
  [...s].forEach((ch, i) => { const w = ws[i] * k; if (ch === '.') g.fillRect(x, y + h - 3, 2.4, 3); else if (ch === 'N') { g.save(); g.translate(0, 2 * y + h); g.scale(1, -1); K.block(g, 'U', x, y, w, h, sl, 2); g.restore(); } else { K.block(g, ch, x, y, w, h, sl, 1.8); if (ch === 'D') { g.fillRect(x, y, w * .3, h * .12); g.fillRect(x, y + h * .88, w * .3, h * .12); } } x += w + gap; }); };
/* letters made thinner: a layer cut down to what it shares with copies of itself moved by e px each way. Returns a new layer */
K.erode = (layer, e = 2) => { const [l, g] = K.layer(layer.width, layer.height); g.drawImage(layer, 0, 0); g.globalCompositeOperation = 'destination-in'; for (const [x, y] of [[e, 0], [-e, 0], [0, e], [0, -e]]) g.drawImage(layer, x, y); return l; };

/* a word on its own picture, for mapping onto walls and bulges. sx: ink box fills the picture */
K.word = (s, w, h, col, font = 'Anton', weight = 400) => { const [l, g] = K.layer(w, h); g.fillStyle = col; K.fit(g, s, 0, 0, w, h, font, weight); return l; };
/* wall of the room made of a few very tall thin letters standing upright: corners [tl,tr,br,bl].
   fat closes counters to slits; a green and a red copy peep out between the letters (colour fringe) */
K.wall = (c, s, q, o = {}) => {
  const n = [...s].length, [img, g] = K.layer(n * 220, 600);
  [...s].forEach((ch, i) => { for (const [col, dx] of [['#13a04a99', -11], ['#c0140f99', 11], [o.color || '#f3f1f0', 0]]) { g.fillStyle = g.strokeStyle = col; g.lineWidth = o.fat ?? 8; g.lineJoin = 'round'; const x = i * 220 + 40 + dx, w = ch === 'I' ? 80 : 164, xx = x - 12 + (164 - w) / 2; K.fit(g, ch, xx, 16, w, 568, o.font || 'Anton'); K.fit(g, ch, xx, 16, w, 568, o.font || 'Anton', 400, 'stroke'); } });
  c.save(); c.shadowColor = o.glow || '#ffffff55'; c.shadowBlur = 8; K.mesh(c, img, K.quad(q), o.nu || 40, o.nv || 8); c.restore();
};
/* a word whose top and bottom edges swell or pinch: top(u), bot(u) are offsets from the centre line */
K.bulge = (c, s, x0, x1, mid, half, o = {}) => { const img = K.word(s, 1000, 300, o.color || '#fbf9f7', o.font || "'Inter Tight'", o.weight || 900), top = o.top || (u => -half), bot = o.bot || (u => half); K.mesh(c, img, (u, v) => [K.lerp(x0, x1, u), mid + K.lerp(top(u), bot(u), v)], 40, 2); };
/* ---------- repair round ---------- */
/* one wall letter seen in perspective, in picture px: a tall bar from x0 to x1, its top and bottom edges given at x0 and x1 [y0,y1],
   rounded corners, then black cut out of it: o.slits [[[x,y],...]] drawn as strokes of o.sw, o.gaps [[[x,y],...]] filled. o.r corner radius */
K.wallBar = (g, x0, x1, top, bot, o = {}) => {
  const [l, h] = K.layer(), R = o.r ?? (x1 - x0) * .3, P = [[x0, top[0]], [x1, top[1]], [x1, bot[1]], [x0, bot[0]]];
  h.fillStyle = o.color || '#fdfcfd'; h.beginPath(); h.moveTo(x0, (top[0] + bot[0]) / 2); P.forEach((p, i) => h.arcTo(...p, ...P[(i + 1) % 4], o.rr ? o.rr[i] : R)); h.closePath(); h.fill();
  h.globalCompositeOperation = 'destination-out'; h.strokeStyle = h.fillStyle = '#000'; h.lineWidth = o.sw ?? 6; h.lineJoin = 'miter';
  for (const s of o.slits || []) { h.beginPath(); s.forEach((p, i) => i ? h.lineTo(...p) : h.moveTo(...p)); h.stroke(); }
  for (const q of o.gaps || []) K.poly(h, q, '#000');
  g.drawImage(l, 0, 0);
};
/* a joined word drawn as one pen line made of a tube: dark edge, coloured body, thin highlight. d: SVG path data in picture px, o: widths [edge, body, shine], cols */
K.pipe = (c, d, o = {}) => { const p = new Path2D(d), [w0, w1, w2] = o.widths || [8, 4, 1.1], [c0, c1, c2] = o.cols || ['#2a0809', '#b23a35', '#f29a86'];
  c.save(); c.lineCap = 'round'; c.lineJoin = 'round'; c.filter = 'blur(.5px)'; c.shadowColor = '#0006'; c.shadowBlur = 4; c.shadowOffsetX = 1; c.shadowOffsetY = 2; c.strokeStyle = c0; c.lineWidth = w0; c.stroke(p); c.shadowColor = '#0000'; c.strokeStyle = c1; c.lineWidth = w1; c.stroke(p); c.translate(-.8, -1); c.strokeStyle = c2; c.lineWidth = w2; c.stroke(p); c.restore(); };
/* a video-card picture (300x480) with thin dark red edge: paint(g) draws the scene. o.radius, o.edge, o.soft */
K.vcard = (paint, o = {}) => { const [l, g] = K.layer(300, 480), R = o.radius ?? 20; g.save(); g.beginPath(); g.roundRect(0, 0, 300, 480, R); g.clip(); g.filter = `blur(${o.soft ?? .9}px)`; paint(g); g.restore(); g.strokeStyle = o.edge || '#7c0d0c'; g.lineWidth = 5; g.beginPath(); g.roundRect(2.5, 2.5, 295, 475, R - 2); g.stroke(); return l; };
/* cards on four measured corners, back one first, each with a red glow once. o: glow colour, blur */
K.cardFan = (c, list, o = {}) => list.forEach(([img, q]) => { const [l, g] = K.layer(); K.mesh(g, img, K.quad(q), 8, 12); c.save(); c.shadowColor = o.glow || '#e01414'; c.shadowBlur = o.blur ?? 22; c.filter = 'blur(.5px)'; c.drawImage(l, 0, 0); c.restore(); });

/* a brush-pen script: each stroke is a list of traced points, smoothed; wide going down, thin going across. o: thin, thick, nib (radians), color, dx, dy, scale */
K.brush = (g, strokes, o = {}) => { const thin = o.thin ?? 4, thick = o.thick ?? 10, nib = o.nib ?? .45, s = o.scale ?? 1; g.save(); g.translate(o.dx || 0, o.dy || 0); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = o.color || '#d9150f';
  for (const P of strokes) { let prev = P[0], w = null; for (let i = 0; i < P.length - 1; i++) { const a = P[i - 1] || P[i], b = P[i], c = P[i + 1], d = P[i + 2] || c;
        for (let k = 1; k <= 10; k++) { const u = k / 10, p = [0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u));
          const want = (thin + (thick - thin) * Math.abs(Math.sin(Math.atan2(p[1] - prev[1], p[0] - prev[0]) - nib)) ** 1.5) * s; w = w === null ? want : w + (want - w) * .25; g.lineWidth = w; g.beginPath(); g.moveTo(...prev); g.lineTo(...p); g.stroke(); prev = p; } } }
  g.restore(); };

/* a script word set on a straight line (letter sizes per letter, joins kept) then bent along a path; returns a 720x1280 layer.
   o: font, size, sizes [factor per letter], weight (extra stroke px), lean (shear), color */
K.bentWord = (str, path, o = {}) => { const font = o.font || 'Yellowtail', size = o.size || 100, W = 1400, H = 400, base = 260; const [img, g] = K.layer(W, H); g.fillStyle = g.strokeStyle = o.color || '#dc1a13'; g.lineWidth = o.weight ?? 3; g.lineJoin = g.lineCap = 'round'; g.textBaseline = 'alphabetic';
  let x = 40; [...str].forEach((ch, i) => { g.font = `${size * (o.sizes?.[i] ?? 1)}px ${font}`; g.save(); g.translate(x, base); g.transform(1, 0, -(o.lean || 0), 1, 0, 0); g.fillText(ch, 0, 0); g.strokeText(ch, 0, 0); g.restore(); x += g.measureText(ch).width; });
  const end = x, L = [[0, 0]]; let len = 0, prev = path(0); for (let i = 1; i <= 300; i++) { const p = path(i / 300); len += Math.hypot(p[0] - prev[0], p[1] - prev[1]); L.push([len, i / 300]); prev = p; }
  const at = s => { const j = L.findIndex(v => v[0] >= s); return j < 0 ? 1 : L[j][1]; }, k = len / (end - 40);
  const [out, h] = K.layer(), [tex, t] = K.layer(Math.ceil(end + 40 - 0), H); t.drawImage(img, 0, 0);
  K.mesh(h, tex, (u, v) => { const s = (u * tex.width - 40) * k, q = K.clamp(s / len), e = at(q * len), p = path(e), a = path(Math.min(1, e + .004)), b = path(Math.max(0, e - .004)), an = Math.atan2(a[1] - b[1], a[0] - b[0]), over = s - q * len, d = (v * H - base) * (o.tall ?? 1); return [p[0] + Math.cos(an) * over - Math.sin(an) * d, p[1] + Math.sin(an) * over + Math.cos(an) * d]; }, 90, 10);
  return out; };
return {stand: PIX, dot: DOT, pale: M, turn: A, blocks: BLK, wall: K, fonts: DOT.fonts};
})();
