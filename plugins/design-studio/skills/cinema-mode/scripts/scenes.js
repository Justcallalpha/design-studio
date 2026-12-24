/* Full-screen 3D story scenes made only of code. Runs after three.min.js (r159, window.THREE) and things.js, as a plain script.
   window.scene(canvas, name, {accent, light, dark, mono, dur, views: [{at, cam}]}) -> draw(t); t = seconds since the scene began.
   A scene is  SCENES.name = (k, o) => ({scene, camera, tick(t, u)})  and may live in another file. k = the kit (below), world units are metres, floor at y = 0.
   Everything is a pure function of t: no random numbers, clocks or timers. Writing a new scene: see SCENES.writer at the end, and SCENE_KIT.help. */
(() => {
const T = THREE, K = window.THING_KIT, {put, lathe, paint, smin, smax, ell, stick, clamp, smooth} = K;
const V = (x, y, z) => new T.Vector3(x, y, z), V3 = a => a && a.isVector3 ? a.clone() : V(...a), mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => smooth((x - a) / (b - a)), Y = V(0, 1, 0);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = x => { const i = Math.floor(x), f = x - i; return mix(hash(i), hash(i + 1), f * f * (3 - 2 * f)) * 2 - 1; };
const noise3 = (x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = smooth(x - i), g = smooth(y - j), h = smooth(z - k), v = (a, b, c) => hash((i + a) * 17.31 + (j + b) * 59.7 + (k + c) * 113.9); return mix(mix(mix(v(0, 0, 0), v(1, 0, 0), f), mix(v(0, 1, 0), v(1, 1, 0), f), g), mix(mix(v(0, 0, 1), v(1, 0, 1), f), mix(v(0, 1, 1), v(1, 1, 1), f), g), h) * 2 - 1; };

/* soft solids (things.js `net`), several times quicker: the formula is only worked out in full near the skin */
const net = (f, lo, hi, h) => { const s = h * 4, n = [0, 1, 2].map(i => Math.ceil((hi[i] - lo[i]) / s) + 3), cache = new Float32Array(n[0] * n[1] * n[2]).fill(NaN);
  return K.net((x, y, z) => { const i = Math.floor((x - lo[0]) / s) + 1, j = Math.floor((y - lo[1]) / s) + 1, k = Math.floor((z - lo[2]) / s) + 1, at = i + n[0] * (j + n[1] * k); let c = cache[at]; if (c !== c) c = cache[at] = f(lo[0] + (i - .5) * s, lo[1] + (j - .5) * s, lo[2] + (k - .5) * s); return Math.abs(c) > s * 1.3 ? c : f(x, y, z); }, lo, hi, h); };

/* ---------- joints ---------- */
const ik = (root, target, a, b, pole) => {   // two bones from root to target, bending towards pole (a direction) -> {mid, end}
  const d = target.clone().sub(root), L = clamp(d.length() / (a + b)) * (a + b) * .9995, l = Math.max(Math.abs(a - b) + .001, L); d.normalize(); const c = (a * a - b * b + l * l) / (2 * l), h = Math.sqrt(Math.max(0, a * a - c * c)), p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize();
  return {mid: root.clone().addScaledVector(d, c).addScaledVector(p, h), end: root.clone().addScaledVector(d, l)};
};

/* ---------- geometry ---------- */
const rbox = (w, h, d, r = .006, uv = 1, seg = 3) => {   // box with rounded edges; uv: one texture per 1/uv metres, grain along the longest side
  r = Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4); const n = 2 * seg + 2, g = new T.BoxGeometry(2, 2, 2, n, n, n), p = g.attributes.position, m = g.attributes.normal, u = g.attributes.uv, S = [w / 2, h / 2, d / 2], long = [w, h, d].indexOf(Math.max(w, h, d)), q = [0, 0, 0], c = [0, 0, 0];
  const map = (x, half) => { const i = Math.round((x + 1) * n / 2); return i <= seg ? -half + r * i / seg - r * 0 : i >= n - seg ? half - r * (n - i) / seg : (i - seg - 1) * (half - r); };
  for (let i = 0; i < p.count; i++) {
    const v = [p.getX(i), p.getY(i), p.getZ(i)], nn = [m.getX(i), m.getY(i), m.getZ(i)];
    for (let a = 0; a < 3; a++) { q[a] = map(v[a], S[a]); c[a] = Math.max(-S[a] + r, Math.min(S[a] - r, q[a])); }
    const dx = q[0] - c[0], dy = q[1] - c[1], dz = q[2] - c[2], l = Math.hypot(dx, dy, dz) || 1; p.setXYZ(i, c[0] + dx / l * r, c[1] + dy / l * r, c[2] + dz / l * r); m.setXYZ(i, dx / l, dy / l, dz / l);
    const axis = nn.findIndex(x => Math.abs(x) > .5), rest = [0, 1, 2].filter(a => a !== axis); if (rest[1] === long) rest.reverse(); u.setXY(i, q[rest[0]] * uv + .37 * axis, q[rest[1]] * uv);
  }
  return g;
};
const planar = (g, s = 1) => { const p = g.attributes.position, n = g.attributes.normal, u = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)); u[i * 2] = (ax > ay && ax > az ? p.getZ(i) : p.getX(i)) * s; u[i * 2 + 1] = (ay > ax && ay > az ? p.getZ(i) : p.getY(i)) * s; } g.setAttribute('uv', new T.BufferAttribute(u, 2)); return g; };
const merge = list => {   // [[geometry, colour, matrix]] -> one geometry with vertex colours (many small things, one draw)
  const P = [], N = [], U = [], C = [], I = []; let base = 0;
  for (const [g, col, M] of list) { const q = g.clone(); if (M) q.applyMatrix4(M); const p = q.attributes.position, n = q.attributes.normal, u = q.attributes.uv, c = new T.Color(col); for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); U.push(u ? u.getX(i) : 0, u ? u.getY(i) : 0); C.push(c.r, c.g, c.b); } if (q.index) for (const i of q.index.array) I.push(i + base); else for (let i = 0; i < p.count; i++) I.push(i + base); base += p.count; }
  const g = new T.BufferGeometry(); for (const [n, a, s] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['color', C, 3]]) g.setAttribute(n, new T.Float32BufferAttribute(a, s)); g.setIndex(I); return g;
};
const at = (x, y, z, rx = 0, ry = 0, rz = 0) => new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), V(1, 1, 1));
const flip = g => { const q = g.clone(); for (const a of [q.attributes.position, q.attributes.normal]) for (let i = 0; i < a.count; i++) a.setZ(i, -a.getZ(i)); if (q.index) { const k = q.index.array; for (let i = 0; i < k.length; i += 3) [k[i], k[i + 1]] = [k[i + 1], k[i]]; } return q; };   // mirrored in z
const tube = (mat, rad, n = 56, m = 24) => {   // a soft limb through three points; rad(u, metres from the middle joint) = radius. set(a, b, c, side) each frame.
  const g = new T.BufferGeometry(), P = new Float32Array((n + 1) * (m + 1) * 3), U = new Float32Array((n + 1) * (m + 1) * 2), I = [];
  for (let k = 0; k <= n; k++) for (let i = 0; i <= m; i++) { U.set([i / m, k / n * 3], (k * (m + 1) + i) * 2); if (k < n && i < m) { const a = k * (m + 1) + i, b = a + 1, c = a + m + 1; I.push(a, b, c, c, b, c + 1); } }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setIndex(I);
  const q = new T.Mesh(g, mat); q.castShadow = q.receiveShadow = true; q.frustumCulled = false;
  q.userData.set = (a, b, c, side) => {
    const l1 = a.distanceTo(b), l2 = b.distanceTo(c), L = l1 + l2, f = Math.min(.075, l1 * .4, l2 * .4), d1 = b.clone().sub(a).normalize(), d2 = c.clone().sub(b).normalize(), B0 = b.clone().addScaledVector(d1, -f), B2 = b.clone().addScaledVector(d2, f);
    const path = s => { if (s < l1 - f) return [a.clone().addScaledVector(d1, s), d1.clone()]; if (s > l1 + f) return [b.clone().addScaledVector(d2, s - l1), d2.clone()]; const v = (s - l1 + f) / (2 * f), w = 1 - v; return [B0.clone().multiplyScalar(w * w).addScaledVector(b, 2 * w * v).addScaledVector(B2, v * v), d1.clone().multiplyScalar(w).addScaledVector(d2, v).normalize()]; };
    const r0 = rad(0, -l1), r1 = rad(1, l2), e0 = r0 * .9, e1 = r1 * .55;
    for (let k = 0; k <= n; k++) {
      const s = k / n * (L + e0 + e1) - e0, sc = Math.max(0, Math.min(L, s)), [p, t] = path(sc); let r = rad(sc / L, sc - l1); if (s < 0) { r = r0 * Math.sqrt(Math.max(.0004, 1 - (s / e0) ** 2)); p.addScaledVector(t, s); } else if (s > L) { r = r1 * Math.sqrt(Math.max(.0004, 1 - ((s - L) / e1) ** 2)); p.addScaledVector(t, s - L); }
      const x = side.clone().addScaledVector(t, -side.dot(t)).normalize(), y = t.clone().cross(x);
      for (let i = 0; i <= m; i++) { const w = i / m * Math.PI * 2, cs = Math.cos(w) * r, sn = Math.sin(w) * r; P.set([p.x + x.x * cs + y.x * sn, p.y + x.y * cs + y.y * sn, p.z + x.z * cs + y.z * sn], (k * (m + 1) + i) * 3); }
    }
    g.attributes.position.needsUpdate = true; g.computeVertexNormals(); const N = g.attributes.normal.array; for (let k = 0; k <= n; k++) { const a0 = k * (m + 1) * 3, b0 = a0 + m * 3; for (let j = 0; j < 3; j++) N[a0 + j] = N[b0 + j] = (N[a0 + j] + N[b0 + j]) / 2; }
  };
  return q;
};

/* ---------- hands: contact point at the origin, fingers towards +x, up +y, thumb towards -z (a right hand) ---------- */
const PEN = V(-.62, .72, .32).normalize();
const HANDS = {   // w: wrist; f: fingers as chains of joints (the last is the thumb)
  pen: {w: [-.152, .040, .050], f: [[[-.076, .060, .033], [-.042, .061, .022], [-.022, .047, .013], [-.0095, .032, .006]], [[-.074, .054, .051], [-.043, .043, .047], [-.023, .023, .034], [-.009, .0125, .020]], [[-.079, .047, .067], [-.047, .031, .068], [-.029, .014, .062], [-.029, .0085, .048]], [[-.084, .037, .080], [-.057, .022, .083], [-.041, .0105, .078], [-.042, .0080, .066]], [[-.118, .036, .026], [-.074, .036, -.004], [-.047, .031, -.011], [-.024, .024, -.0055]]]},
  rest: {w: [-.125, .030, .002], f: [[[-.038, .030, -.028], [-.002, .024, -.031], [.022, .014, -.033], [.040, .0095, -.034]], [[-.032, .031, -.007], [.010, .026, -.007], [.035, .014, -.007], [.054, .0095, -.007]], [[-.037, .029, .014], [.000, .023, .016], [.024, .013, .018], [.042, .0095, .019]], [[-.048, .026, .033], [-.018, .019, .040], [.002, .011, .044], [.018, .0085, .046]], [[-.096, .022, -.018], [-.064, .019, -.048], [-.037, .012, -.058], [-.016, .0105, -.061]]]},
  grab: {w: [-.104, .060, .002], f: [[[-.036, .056, -.026], [.004, .052, -.030], [.032, .030, -.030], [.038, .000, -.026]], [[-.030, .059, -.004], [.012, .055, -.004], [.042, .031, -.004], [.045, -.001, -.003]], [[-.035, .055, .018], [.005, .051, .022], [.033, .029, .022], [.038, .000, .019]], [[-.045, .048, .037], [-.012, .044, .046], [.014, .026, .046], [.022, .002, .040]], [[-.080, .036, -.024], [-.050, .016, -.048], [-.020, -.004, -.050], [.006, -.014, -.036]]]},
  point: {w: [-.175, .010, .012], f: [[[-.085, .012, -.020], [-.048, .008, -.020], [-.022, .003, -.018], [-.004, 0, -.017]], [[-.080, .010, .002], [-.050, .004, .002], [-.058, -.022, .002], [-.078, -.024, .002]], [[-.084, .006, .022], [-.058, -.002, .023], [-.064, -.026, .022], [-.082, -.028, .021]], [[-.092, 0, .040], [-.072, -.008, .042], [-.076, -.028, .040], [-.090, -.030, .038]], [[-.140, -.008, -.022], [-.108, -.016, -.040], [-.082, -.022, -.030], [-.064, -.024, -.016]]]}};
const BACK = {pen: V(.12, .78, .61).normalize()};   // which way the back of the hand looks
const FINGER = i => i === 4 ? [.0158, .0122, .0108, .0090] : [.0111, .0099, .0088, .0074].map(q => q * [1, 1.01, .95, .86][i]);
const HG = {}, handGeo = kind => HG[kind] || (HG[kind] = (() => {
  const d = HANDS[kind], w = d.w, cap = (a, b, r, s, k) => ({a, b, r, s, k}), off = (p, x, z) => [p[0] + x, p[1], p[2] + z];
  const palm = [], fingers = [];
  d.f.forEach((c, i) => { const r = FINGER(i);
    if (i < 4) palm.push(cap(off(w, 0, (i - 1.5) * .009), c[0], .0185, r[0] * 1.08, .016));
    fingers.push([0, 1, 2].map(j => cap(c[j], c[j + 1], r[j], r[j + 1]))); });
  palm.push(cap(off(w, .004, -.008), d.f[4][1], .021, .0145, .016), cap(off(w, .01, .014), off(d.f[3][0], -.008, -.002), .019, .0135, .016));   // the ball of the thumb and the heel
  palm.push(cap(d.f[4][1], d.f[0][0], .0090, .0095, .012), cap(d.f[0][0], d.f[3][0], .0105, .0095, .012));
  for (const z of [-.008, .008]) palm.push(cap(off(w, .012, z), off(w, -.034, z), .0205, .0205, .012));   // wrist, about 6/10 of the palm, flowing into the cuff
  const all = [w, [w[0] - .04, w[1], w[2]], ...d.f.flat()], lo = [0, 1, 2].map(i => Math.min(...all.map(p => p[i])) - .032), hi = [0, 1, 2].map(i => Math.max(...all.map(p => p[i])) + .032);
  const one = (x, y, z, c) => stick(x, y, z, c.a, c.b, c.r, c.s);
  return planar(net((x, y, z) => { let base = 9; for (const c of palm) base = smin(base, one(x, y, z, c), c.k); let out = base; for (const g of fingers) { let q = 9; for (const c of g) q = smin(q, one(x, y, z, c), .0028); out = smin(out, smin(base, q, .011), .0016); } return out; }, lo, hi, .0023), 8);
})());

const nails = kind => HANDS[kind].f.map((c, i) => { const a = V(...c[2]), b = V(...c[3]), t = b.clone().sub(a).normalize(), out = i === 4 ? V(0, .6, -.8) : V(.25, 1, 0); out.addScaledVector(t, -out.dot(t)).normalize(); const R = FINGER(i), rr = (R[2] + R[3]) / 2, r = rr * .78; return {p: a.clone().lerp(b, .66).addScaledVector(out, rr * .80), t, out, r}; });

/* ---------- the kit ---------- */
const make = o => {
  const mono = !!o.mono, acc0 = o.accent || '#b4503a', light = o.light || '#efe7d6', dark = o.dark || '#14161d';
  const col = c => { const q = new T.Color(c); if (mono) { const l = q.clone().convertLinearToSRGB(), g = .2126 * l.r + .7152 * l.g + .0722 * l.b; q.setRGB(g, g, g, T.SRGBColorSpace); } return q; }, hex = c => '#' + col(c).getHexString();
  const warm = mono ? new T.Color('#ffffff') : new T.Color('#ffba7c').lerp(new T.Color(acc0), .12), fire = mono && o.accent ? new T.Color(o.accent).lerp(new T.Color('#ffffff'), .3) : warm;
  const mats = new Map(), tick = [];
  const mat = (c, p = {}) => { const key = c + '|' + JSON.stringify(p, (k, v) => v && v.isTexture ? v.uuid : v); if (!mats.has(key)) { const m = new T.MeshStandardMaterial({color: col(c), roughness: .7, ...p}); mats.set(key, m); } return mats.get(key); };
  const data = (w, h, draw, rep) => { const [t] = paint(w, h, draw); t.colorSpace = T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; if (rep) t.repeat.set(rep, rep); return t; };
  const layer = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); draw && draw(x, w, h); return [c, x]; };
  const colour = (w, h, draw) => { const [t, re] = paint(w, h, (x, ...a) => { x.save(); draw(x, ...a); x.restore(); }); t.wrapS = t.wrapT = T.RepeatWrapping; return [t, re]; };
  const speckle = (x, w, h, n, seed, a, r0, r1) => { for (let i = 0; i < n; i++) { const v = hash(seed + i * 3.1) < .5 ? 0 : 255; x.fillStyle = `rgba(${v},${v},${v},${a * hash(seed + i * 7.7)})`; x.beginPath(); x.arc(hash(seed + i) * w, hash(seed + i * 1.7) * h, mix(r0, r1, hash(i * 2.3 + seed)), 0, 7); x.fill(); } };
  const grain = (seed, base, planks) => (x, w, h) => {
    x.fillStyle = base; x.fillRect(0, 0, w, h);
    const P = planks || 1; for (let p = 0; p < P; p++) { const y0 = p * h / P, v = hash(seed + p * 5) - .5; x.fillStyle = v > 0 ? `rgba(255,240,220,${v * .14})` : `rgba(0,0,0,${-v * .4})`; x.fillRect(0, y0, w, h / P); }
    for (let i = 0; i < 520; i++) { const y = hash(seed + i) * h, a = .05 + .22 * hash(seed + i * 9), dk = hash(seed + i * 4) < .72; x.strokeStyle = dk ? `rgba(25,12,4,${a})` : `rgba(255,225,190,${a * .5})`; x.lineWidth = .6 + 2.6 * hash(seed + i * 2) ** 3; x.beginPath(); for (let k = 0; k <= 24; k++) { const X = k / 24 * w, yy = y + noise(k * .35 + i * 7) * 7 + noise(k * .12 + Math.floor(y / 90) * 13 + seed) * 16; k ? x.lineTo(X, yy) : x.moveTo(X, yy); } x.stroke(); }
    for (let i = 0; i < 5; i++) { const cx = hash(seed + i * 31) * w, cy = hash(seed + i * 37) * h; for (let r = 3; r < 26; r += 4) { x.strokeStyle = `rgba(20,9,3,${.4 - r * .012})`; x.lineWidth = 2; x.beginPath(); x.ellipse(cx, cy, r * 2.6, r * .7, 0, 0, 7); x.stroke(); } }
    for (let i = 1; i < P; i++) { x.fillStyle = 'rgba(0,0,0,.72)'; x.fillRect(0, i * h / P - 2, w, 4); x.fillStyle = 'rgba(255,230,200,.16)'; x.fillRect(0, i * h / P + 2, w, 1.5); }
    speckle(x, w, h, 900, seed + 50, .14, .5, 1.8);
  };
  const wood = (base = '#6b4429', {seed = 3, planks = 0, rough = .48, bump = 1.2} = {}) => { const key = 'wood' + base + seed + planks + rough; if (!mats.has(key)) { const [map] = colour(768, 768, (x, w, h) => { x.scale(w / 1024, h / 1024); grain(seed, hex(base), planks)(x, 1024, 1024); }), b = new T.CanvasTexture(map.image); b.wrapS = b.wrapT = T.RepeatWrapping; b.anisotropy = 8; mats.set(key, new T.MeshStandardMaterial({map, bumpMap: b, bumpScale: bump * 2.2, roughness: rough})); } return mats.get(key); };
  const cloth = (c, {knit = 0, rep = 22, rough = .95} = {}) => { const key = 'cloth' + c + knit + rep; if (!mats.has(key)) { const b = data(256, 256, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); if (knit) for (let i = 0; i < 16; i++) for (let j = 0; j < 24; j++) for (const s of [-1, 1]) { x.strokeStyle = '#d8d8d8'; x.lineWidth = 4.5; x.lineCap = 'round'; x.beginPath(); x.moveTo(i * 16 + 8 + s * 2, j * 11 + 9); x.lineTo(i * 16 + 8 + s * 6, j * 11 + 1); x.stroke(); } else for (let i = 0; i < 128; i++) { x.fillStyle = `rgba(${i % 2 ? 255 : 0},${i % 2 ? 255 : 0},${i % 2 ? 255 : 0},.16)`; x.fillRect(i * 2, 0, 1, h); x.fillRect(0, i * 2, w, 1); } speckle(x, w, h, 500, 4, .2, .5, 2); }, rep), m = new T.MeshStandardMaterial({color: col(c), roughness: rough, bumpMap: b, bumpScale: knit ? 3 : 1.2}); mats.set(key, m); } return mats.get(key); };
  const paperTex = (seed, tone) => (x, w, h) => { x.fillStyle = tone; x.fillRect(0, 0, w, h); speckle(x, w, h, 2600, seed, .07, .5, 1.6); for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(90,70,40,${.05 * hash(i + seed)})`; x.lineWidth = 1; x.beginPath(); const a = hash(i * 3 + seed) * w, b = hash(i * 5 + seed) * h; x.moveTo(a, b); x.lineTo(a + noise(i) * 30, b + noise(i + 9) * 30); x.stroke(); } };
  const paper = () => { if (!mats.has('paper')) { const [map] = colour(512, 512, paperTex(8, hex(light))); mats.set('paper', new T.MeshStandardMaterial({map, roughness: .92})); } return mats.get('paper'); };
  const brass = () => mat('#b08b4a', {metalness: .85, roughness: .34});
  const iron = () => mat('#2a2a2e', {metalness: .7, roughness: .45});

  const group = (parent, x = 0, y = 0, z = 0, ry = 0) => { const g = new T.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent && parent.add(g); return g; };
  const box = (g, w, h, d, m, x = 0, y = 0, z = 0, r = .006, uv = 1) => put(g, rbox(w, h, d, r, uv), m, x, y, z);
  let shade; const contact = (g, x, y, z, w, d, a = .6, ry = 0) => {   // a soft shadow where something touches what it stands on
    shade = shade || data(128, 128, (c, W) => { const q = c.createRadialGradient(W / 2, W / 2, 0, W / 2, W / 2, W / 2); q.addColorStop(0, '#fff'); q.addColorStop(.45, '#aaa'); q.addColorStop(1, '#000'); c.fillStyle = q; c.fillRect(0, 0, W, W); });
    const q = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({color: 0, alphaMap: shade, transparent: true, opacity: a, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2})); q.rotation.set(-Math.PI / 2, 0, ry); q.position.set(x, y + .0012, z); q.renderOrder = 1; g.add(q); return q; };
  let gt; const glow = (g, c, size, opacity, x, y, z) => { gt = gt || colour(256, 256, (q, w) => { const r = q.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.2, 'rgba(255,255,255,.45)'); r.addColorStop(.55, 'rgba(255,255,255,.09)'); r.addColorStop(1, 'rgba(255,255,255,0)'); q.fillStyle = r; q.fillRect(0, 0, w, w); })[0]; const s = new T.Sprite(new T.SpriteMaterial({map: gt, color: c, transparent: true, depthWrite: false, opacity, blending: T.AdditiveBlending, fog: false})); s.scale.setScalar(size); s.position.set(x, y, z); g.add(s); return s; };

  const world = ({fog = .055, sky = '#07090e', ambient = 1.0} = {}) => {
    const scene = new T.Scene(); scene.background = col(sky); scene.fog = new T.FogExp2(col(sky), fog);
    const camera = new T.PerspectiveCamera(33, 9 / 16, .03, 60); scene.add(camera);
    scene.add(new T.HemisphereLight(col('#8b9cc4'), col('#2a1d14'), ambient));
    return {scene, camera};
  };
  const room = (g, {x0 = -2.25, x1 = 2.4, z0 = -1.3, z1 = 3.2, h = 3.6, win = null, right = null, wall = '#66717d', floor = '#4a2f1e'} = {}) => {   // back wall (with a window hole), left wall, plank floor, skirting
    const paperWall = (x, w, H) => { x.fillStyle = hex(wall); x.fillRect(0, 0, w, H); for (let i = 0; i < 8; i++) { x.fillStyle = 'rgba(255,255,255,.035)'; x.fillRect(i * w / 8, 0, w / 24, H); x.fillStyle = 'rgba(0,0,0,.14)'; x.fillRect(i * w / 8 + w / 24 + 6, 0, 3, H); for (let j = 0; j < 9; j++) { const cx = i * w / 8 + w / 11, cy = j * H / 8 + (i % 2) * H / 16; x.fillStyle = 'rgba(230,220,200,.075)'; for (let a = 0; a < 4; a++) { x.beginPath(); x.ellipse(cx + Math.cos(a * Math.PI / 2) * 9, cy + Math.sin(a * Math.PI / 2) * 9, a % 2 ? 4 : 9, a % 2 ? 9 : 4, 0, 0, 7); x.fill(); } } } for (let i = 0; i < 70; i++) { const cx = hash(i) * w, cy = hash(i + 91) * H, r = 30 + 110 * hash(i + 7), q = x.createRadialGradient(cx, cy, 0, cx, cy, r); q.addColorStop(0, `rgba(0,0,0,${.08 * hash(i + 3)})`); q.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = q; x.fillRect(cx - r, cy - r, r * 2, r * 2); } speckle(x, w, H, 5000, 12, .09, .5, 2); };
    const [wm] = colour(1024, 1024, paperWall); wm.repeat.set(.9, .9); const wb = data(512, 512, (x, w, H) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, H); speckle(x, w, H, 7000, 3, .4, .6, 2.4); }, 2);
    const W = new T.MeshStandardMaterial({map: wm, bumpMap: wb, bumpScale: 1.4, roughness: .93}), wain = wood('#3a2619', {seed: 11, rough: .55}), thick = .14;
    const slabw = (ax, bx, ay, by) => box(g, bx - ax, by - ay, thick, W, (ax + bx) / 2, (ay + by) / 2, z0 - thick / 2, .004);
    if (win) { const a = win.x - win.w / 2, b = win.x + win.w / 2, c = win.y - win.h / 2, d = win.y + win.h / 2; slabw(x0, a, 0, h); slabw(b, x1, 0, h); slabw(a, b, 0, c); slabw(a, b, d, h); } else slabw(x0, x1, 0, h);
    for (const m of g.children) if (m.material === W) { const p = m.geometry.attributes.position, u = m.geometry.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) + m.position.x, p.getY(i) + m.position.y); }
    const side = box(g, thick, h, z1 - z0 + thick, W, x0 - thick / 2, h / 2, (z0 + z1) / 2 - thick / 2, .004); { const p = side.geometry.attributes.position, u = side.geometry.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getZ(i), p.getY(i)); }
    if (right) {   // {x, z1, win: {z, y, w, h}}: a wall on the writer's far side, for looking past them at a second window
      const rv = right.win, ze = right.z1 ?? .8, part = (za, zb, ya, yb) => { const m = box(g, thick, yb - ya, zb - za, W, right.x + thick / 2, (ya + yb) / 2, (za + zb) / 2, .004), p = m.geometry.attributes.position, u = m.geometry.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getZ(i) + m.position.z, p.getY(i) + m.position.y); };
      if (rv) { part(z0, rv.z - rv.w / 2, 0, h); part(rv.z + rv.w / 2, ze, 0, h); part(rv.z - rv.w / 2, rv.z + rv.w / 2, 0, rv.y - rv.h / 2); part(rv.z - rv.w / 2, rv.z + rv.w / 2, rv.y + rv.h / 2, h); } else part(z0, ze, 0, h);
      box(g, .028, .12, ze - z0, wain, right.x - .014, .06, (z0 + ze) / 2, .006);
    }
    box(g, x1 - x0, .12, .028, wain, (x0 + x1) / 2, .06, z0 + .014, .006); box(g, .028, .12, z1 - z0, wain, x0 + .014, .06, (z0 + z1) / 2, .006);
    const fm = wood(floor, {seed: 5, planks: 6, rough: .55, bump: 2}); const fl = box(g, x1 - x0 + .5, .1, z1 - z0 + .2, fm, (x0 + x1) / 2, -.05, (z0 + z1) / 2, .002, .9); fl.castShadow = false;
    contact(g, (x0 + x1) / 2, 0, z0, (x1 - x0) * 1.3, .45, .55); contact(g, x0, 0, (z0 + z1) / 2, .45, (z1 - z0) * 1.3, .55);
    return g;
  };

  const windowNight = (g, {x = 0, y = 1.45, w = 1, h = 1.1, z = -1.3, weather = 'rain', moon = [-1.42, 1.86, -4], street = [-1.27, 1.3, -2.7]} = {}) => {   // frame, sill, wet glass, and the night outside with moon, roofs and a street lamp
    const fm = wood('#4b3526', {seed: 21, rough: .45}), q = group(g, x, y, z - .07), bar = (bw, bh, bx, by, d = .06) => box(q, bw, bh, d, fm, bx, by, 0, .008);
    for (const s of [-1, 1]) { bar(.065, h + .02, s * (w / 2 - .022), 0, .09); bar(w + .02, .065, 0, s * (h / 2 - .022), .09); }
    bar(.038, h - .05, 0, 0, .05); bar(w - .05, .032, 0, h * .16, .045);
    for (const s of [-1, 1]) { box(q, .075, h + .16, .03, fm, s * (w / 2 + .035), 0, .084, .008); } box(q, .09, .018, .016, brass(), .02, -h * .1, .033, .006);
    box(q, w + .2, .09, .034, fm, 0, h / 2 + .075, .088, .01); box(q, w + .24, .045, .2, fm, 0, -h / 2 - .02, .1, .012); box(q, w + .1, .07, .028, fm, 0, -h / 2 - .075, .082, .008);
    // the glass: drops that stay and drops that run
    const GW = 512, GH = Math.round(512 * h / w), drops = (c, W, H, t) => {
      const drop = (px, py, r, a) => { c.fillStyle = `rgba(8,12,20,${.5 * a})`; c.beginPath(); c.ellipse(px, py, r, r * 1.18, 0, 0, 7); c.fill(); c.fillStyle = `rgba(215,228,250,${.75 * a})`; c.beginPath(); c.ellipse(px, py + r * .48, r * .66, r * .44, 0, 0, 7); c.fill(); c.fillStyle = `rgba(255,255,255,${a})`; c.fillRect(px - r * .45, py - r * .55, Math.max(1, r * .35), Math.max(1, r * .35)); };
      if (weather !== 'rain') { if (weather === 'snow') for (let i = 0; i < 900; i++) { const px = hash(i) * W, py = H - 26 - 30 * hash(i + 5) ** 3 + 22 * Math.abs(px / W - .5) * -1; c.fillStyle = 'rgba(235,240,250,.35)'; c.beginPath(); c.arc(px, Math.min(H, py + 18 * hash(i + 2)), 2 + 3 * hash(i + 3), 0, 7); c.fill(); } return; }
      if (t === null) { for (let i = 0; i < 520; i++) drop(hash(i + 1) * W, hash(i + 2.5) * H, .8 + 3.4 * hash(i + 4) ** 3, .35 + .5 * hash(i + 6)); return; }
      for (let i = 0; i < 26; i++) { const sp = .03 + .1 * hash(i + 60), u = (hash(i + 80) + t * sp) % 1, stick2 = u + Math.sin(u * 38 + i) * .018, px = hash(i + 70) * W, py = stick2 * (H + 120) - 40, r = 3.5 + 3.5 * hash(i + 90); c.strokeStyle = 'rgba(200,215,240,.13)'; c.lineWidth = r * .5; c.lineCap = 'round'; c.beginPath(); for (let k = 0; k <= 7; k++) { const yy = py - k * 8 * (1 + 2 * sp * 4); c[k ? 'lineTo' : 'moveTo'](px + noise(yy / 40 + i) * 7, yy); } c.stroke(); drop(px + noise(py / 40 + i) * 7, py, r, .95); }
    };
    const [still] = layer(GW, GH, (c, W, H) => drops(c, W, H, null)), [gt2, redraw] = colour(GW, GH, (c, W, H, t = 0) => { c.drawImage(still, 0, 0); if (weather === 'rain') drops(c, W, H, t); });
    gt2.wrapS = gt2.wrapT = T.ClampToEdgeWrapping;
    const glass = put(q, new T.PlaneGeometry(w - .06, h - .06), new T.MeshBasicMaterial({map: gt2, transparent: true, depthWrite: false, opacity: .8, color: col('#c4d2ee')}), 0, 0, -.004); glass.castShadow = glass.receiveShadow = false;
    // the night outside
    const [sky] = colour(1024, 1024, (c, W, H) => { const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, hex('#05070f')); gr.addColorStop(.42, hex('#131c34')); gr.addColorStop(.62, hex('#3a4868')); gr.addColorStop(.72, hex('#5c6078')); gr.addColorStop(1, hex('#10131d')); c.fillStyle = gr; c.fillRect(0, 0, W, H); for (let i = 0; i < 70; i++) { const cx = hash(i + 200) * W, cy = H * (.1 + .42 * hash(i + 300)), r = 40 + 130 * hash(i + 400), v = c.createRadialGradient(cx, cy, 0, cx, cy, r), a = .03 + .09 * hash(i + 500), k = hash(i + 600) < .5 ? '10,14,26' : '130,145,180'; v.addColorStop(0, `rgba(${k},${a * (mono ? .8 : 1)})`); v.addColorStop(1, `rgba(${k},0)`); c.save(); c.translate(cx, cy); c.scale(2.2, .55); c.translate(-cx, -cy); c.fillStyle = v; c.fillRect(cx - r, cy - r, 2 * r, 2 * r); c.restore(); } speckle(c, W, H * .45, 240, 77, .5, .4, 1.3); });
    const flat = (m, p = {}) => new T.MeshBasicMaterial({fog: false, ...m, ...p});
    const back = new T.Mesh(new T.PlaneGeometry(9, 7), flat({map: sky})); back.position.set(x - .8, 1.55, -4.6); g.add(back);
    const roofs = (zz, base, tall, seed, tone, lit) => { const [tx] = colour(1024, 512, (c, W, H) => { let px = -20, i = 0; while (px < W) { const bw = 60 + 110 * hash(seed + i), top = H - (tall * (.45 + .55 * hash(seed + i + 40))) * H; c.fillStyle = hex(tone); c.fillRect(px, top, bw, H - top); if (hash(seed + i + 3) < .55) { c.beginPath(); c.moveTo(px, top); c.lineTo(px + bw / 2, top - bw * .34); c.lineTo(px + bw, top); c.fill(); } for (let k = 0; k < 2; k++) c.fillRect(px + bw * (.18 + .5 * k), top - 34 - 14 * hash(i + k + seed), 12, 40); c.fillStyle = 'rgba(170,190,230,.22)'; c.fillRect(px, top, bw, 2.5); for (let fy = top + 22; fy < H - 20; fy += 38) for (let fx = px + 14; fx < px + bw - 18; fx += 28) { const r = hash(fx * 3.7 + fy + seed); c.fillStyle = r < lit ? hex(r < lit * .6 ? '#ffd79a' : '#c9b184') : 'rgba(0,0,0,.35)'; c.fillRect(fx, fy, 12, 19); if (r < lit) { c.fillStyle = 'rgba(30,20,10,.7)'; c.fillRect(fx + 5, fy, 2, 19); c.fillRect(fx, fy + 8, 12, 2); } } px += bw + 3; i++; } }); const m = new T.Mesh(new T.PlaneGeometry(5.6, 2.8), flat({map: tx, transparent: true})); m.position.set(x - .9, base + 1.4, zz); g.add(m); };
    roofs(-4.3, -.75, .83, 5, '#1b2338', .1); roofs(-3.5, -1.15, .76, 45, '#0b0f1a', .07);
    const mo = new T.Mesh(new T.CircleGeometry(.11, 64), flat({map: colour(256, 256, (c, W) => { c.fillStyle = hex('#e9eef8'); c.fillRect(0, 0, W, W); for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(90,100,130,${.07 + .16 * hash(i + 8)})`; c.beginPath(); c.arc(hash(i + 1) * W, hash(i + 2) * W, 4 + 30 * hash(i + 3) ** 3, 0, 7); c.fill(); } })[0], color: new T.Color(1.5, 1.5, 1.55)})); mo.position.set(...moon); g.add(mo); glow(g, col('#8ea4d8'), 1.15, .42, moon[0], moon[1], moon[2] + .02);
    const [sx, sy, sz] = street, lm = group(g, sx, sy, sz), black = new T.MeshBasicMaterial({color: col('#07090f'), fog: false}), rim = (geo, px, py, pz, m = black) => { const k = new T.Mesh(geo, m); k.position.set(px, py, pz); lm.add(k); return k; };
    rim(new T.CylinderGeometry(.022, .032, 2.4, 14), 0, -1.32, 0); rim(new T.CylinderGeometry(.05, .03, .06, 14), 0, -.13, 0); rim(new T.ConeGeometry(.12, .09, 6), 0, .13, 0); rim(new T.SphereGeometry(.018, 10, 8), 0, .19, 0);
    const lampCol = warm.clone(); rim(new T.CylinderGeometry(.075, .048, .17, 6), 0, 0, 0, new T.MeshBasicMaterial({color: lampCol.clone().multiplyScalar(2.6), fog: false})); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3, b = rim(new T.BoxGeometry(.008, .18, .008), Math.cos(a) * .063, 0, Math.sin(a) * .063); b.rotation.set(Math.sin(a) * .15, 0, -Math.cos(a) * .15); }
    glow(lm, lampCol, .95, .55, 0, 0, .05); glow(lm, lampCol, .34, .8, 0, 0, .09);
    // falling rain or snow between the window and the roofs, brightest near the lamp
    const n = weather === 'snow' ? 500 : 420, inst = new T.InstancedMesh(weather === 'snow' ? new T.CircleGeometry(.008, 8) : new T.PlaneGeometry(.0032, .12), new T.MeshBasicMaterial({color: '#ffffff', transparent: true, opacity: weather === 'snow' ? .8 : .42, depthWrite: false, fog: false, blending: T.AdditiveBlending}), n), M = new T.Matrix4(), R = new T.Quaternion().setFromEuler(new T.Euler(0, 0, weather === 'snow' ? 0 : -.09)), one = V(1, 1, 1), tint = new T.Color(); inst.frustumCulled = false; if (weather !== 'none') g.add(inst);
    const P = []; for (let i = 0; i < n; i++) { const d = hash(i + 11), pz = mix(z - .35, -3.4, d); P.push([x + (hash(i + 12) - .72) * 3.6, hash(i + 13), pz, weather === 'snow' ? .06 + .08 * hash(i + 14) : .9 + .5 * hash(i + 14)]); tint.copy(col('#8fa0c4')).lerp(lampCol, clamp(1 - Math.hypot(P[i][0] - sx, pz - sz) * 1.6)).multiplyScalar(.35 + .65 * hash(i + 15)); inst.setColorAt(i, tint); }
    const fall = t => { P.forEach(([px, u, pz, sp], i) => { const yy = 3 - ((u * 3 + t * sp) % 3) - .2, sway = weather === 'snow' ? Math.sin(t * .9 + i) * .05 : (yy - 1.4) * .09; M.compose(V(px + sway, yy, pz), R, one); inst.setMatrixAt(i, M); }); inst.instanceMatrix.needsUpdate = true; };
    let last = null; tick.push(t => { fall(t); const key = weather === 'rain' ? Math.round(t * 60) : 0; if (key !== last) { last = key; redraw(key / 60); } });
    return {g: q, x, y, w, h, z};
  };

  const curtain = (g, {x = 0, top = 2.1, bottom = .25, w = .3, z = -1.2, side = 1, color = acc0, tie = .42} = {}) => {   // folded cloth on a rod, gathered by a tie-back; side = which way the tie pulls it
    const rows = 90, cols = 80, R = [], H = top - bottom; for (let j = 0; j <= rows; j++) { const v = j / rows, y = top - v * H, pinch = Math.exp(-(((v - (1 - tie)) / .16) ** 2)), wid = w * (1 - .5 * pinch) * (1 + .1 * v), shift = side * w * .28 * pinch, ring = []; for (let i = 0; i <= cols; i++) { const u = i / cols; ring.push(V(x + (u - .5) * wid + shift + noise(v * 6 + i * .06) * .008, y + (j === rows ? Math.sin(u * 37) * .012 : 0), z + Math.sin(u * Math.PI * 2 * 4.5 + noise(v * 2.3) * 1.2) * .033 * (.55 + .7 * v) * (1 - .4 * pinch))); } R.push(ring); }
    const P = [], U = [], I = []; R.forEach((r, j) => r.forEach((p, i) => { P.push(p.x, p.y, p.z); U.push(i / cols, j / rows * 4); if (j < rows && i < cols) { const a = j * (cols + 1) + i, c = a + cols + 1; I.push(a, c, a + 1, a + 1, c, c + 1); } }));
    const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(P, 3)); geo.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); geo.setIndex(I); geo.computeVertexNormals();
    const m = cloth(color, {rep: 3}).clone(); m.side = T.DoubleSide; m.color.multiplyScalar(.6); put(g, geo, m);
    const band = put(g, new T.TorusGeometry(1, .2, 10, 40), cloth('#8b7656', {rep: 2}), x + side * w * .28, top - (1 - tie) * H, z); band.rotation.x = Math.PI / 2; band.scale.set(w * .265, .046, .1);
  };
  const rod = (g, x, y, z, len) => { const r = put(g, new T.CylinderGeometry(.012, .012, len, 14), brass(), x, y, z); r.rotation.z = Math.PI / 2; for (const s of [-1, 1]) put(g, new T.SphereGeometry(.026, 18, 14), brass(), x + s * len / 2, y, z); for (const s of [-1, 1]) { const b = put(g, new T.CylinderGeometry(.007, .007, .09, 10), brass(), x + s * len * .42, y, z - .045); b.rotation.x = Math.PI / 2; } };

  const desk = (g, {x0 = -.18, x1 = .62, z0 = -.8, z1 = .45, h = .75, color = '#74482a'} = {}) => {   // an old writing desk; h = top surface. The open side (knees) is x0.
    const top = wood(color, {seed: 2, planks: 4, rough: .42}), side = wood(color, {seed: 9, rough: .5}), W = x1 - x0, D = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const t = box(g, W, .042, D, top, cx, h - .021, cz, .012, 1.2); { const p = t.geometry.attributes.position, u = t.geometry.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, (p.getZ(i) / D + .5) * .96 + .02, (p.getX(i) / W + .5) * .96 + .02); }
    for (const z of [z0 + .06, z1 - .06]) box(g, W - .14, .1, .028, side, cx, h - .092, z, .006);
    box(g, .028, .1, D - .14, side, x1 - .06, h - .092, cz, .006);
    box(g, .018, .07, .36, side, x1 - .04, h - .092, cz, .005); put(g, new T.SphereGeometry(.015, 16, 12), brass(), x1 - .022, h - .092, cz);
    for (const x of [x0 + .075, x1 - .06]) for (const z of [z0 + .06, z1 - .06]) { const l = put(g, lathe([[0, 0], [.02, 0], [.028, .03], [.02, .05], [.027, .09], [.022, .2], [.033, .5], [.03, .56], [.036, .58], [0, .58]], 28), side, x, 0, z); l.scale.y = (h - .14) / .58; box(g, .062, .1, .062, side, x, h - .092, z, .008); contact(g, x, 0, z, .16, .16, .75); }
    contact(g, cx, 0, cz, W * 1.5, D * 1.3, .45);
    return {h, x0, x1, z0, z1};
  };
  const chair = (g, {x = 0, z = 0, yaw = 0, seat = .47, color = '#4d311f', cushion = null} = {}) => {   // faces +z turned by yaw
    const q = group(g, x, 0, z, yaw), m = wood(color, {seed: 14, rough: .42});
    box(q, .44, .035, .42, m, 0, seat - .03, 0, .012); box(q, .36, .03, .34, cushion || cloth(acc0, {rep: 9}), 0, seat - .004, .012, .014);
    for (const s of [-1, 1]) { for (const f of [1, -1]) { const l = put(q, new T.CylinderGeometry(.022, .015, seat - .04, 14), m, s * .185, (seat - .04) / 2, f * .17); l.rotation.set(f * .045, 0, -s * .035); contact(q, s * .2, 0, f * .185, .11, .11, .75); }
      const post = put(q, new T.TubeGeometry(new T.CatmullRomCurve3([V(s * .185, seat - .04, -.17), V(s * .185, seat + .14, -.195), V(s * .182, seat + .32, -.225), V(s * .178, seat + .48, -.255)]), 24, .019, 10), m); put(q, new T.SphereGeometry(.023, 14, 10), m, s * .178, seat + .48, -.255);
      box(q, .02, .02, .34, m, s * .19, .17, 0, .006); }
    box(q, .36, .02, .02, m, 0, .2, 0, .006);
    for (const [y, hh, zz] of [[seat + .43, .095, -.247], [seat + .25, .045, -.213]]) { const P = []; for (let i = 0; i <= 10; i++) { const u = i / 10 - .5; P.push(V(u * .37, 0, -Math.cos(u * Math.PI) * .03)); } const c = new T.CatmullRomCurve3(P), rings = []; for (let i = 0; i <= 30; i++) { const p = c.getPointAt(i / 30); rings.push([[-.5, -.008], [-.42, -.011], [.42, -.011], [.5, -.008], [.5, .008], [.42, .011], [-.42, .011], [-.5, .008]].map(([a, b]) => V(p.x, y + a * hh, zz + p.z + b))); } put(q, planar(K.loft(rings), 3), m); }
    contact(q, 0, 0, 0, .7, .65, .45);
    return q;
  };

  const bookGeo = (list, x, y, z, w, hh, d, c, seed, rx = 0, ry = 0, rz = 0) => {   // one bound book standing: thickness w (x), height, depth d (z), spine towards +z
    const M = at(x, y, z, rx, ry, rz), add = (g, color, px, py, pz) => list.push([g, color, M.clone().multiply(at(px, py, pz))]), cv = Math.min(.004, w * .16), gold = hex(mono ? '#b9b9b9' : '#b08f52');
    for (const s of [-1, 1]) add(rbox(cv, hh, d, .0016, 2, 1), c, s * (w / 2 - cv / 2), 0, 0);
    add(rbox(w - cv, hh - .002, .006, .0026, 2, 2), c, 0, 0, d / 2 - .004); add(rbox(w - 2 * cv, hh - .012, d - .012, .001, 2, 1), hex('#cfc3a6'), 0, -.001, -.002);
    const n = 1 + Math.floor(hash(seed) * 3); for (let i = 0; i < n; i++) { const py = hh * (.34 - i * (.1 + .12 * hash(seed + 1))); add(rbox(w + .0006, .0035 + .004 * hash(seed + i), .004, .001, 1, 1), gold, 0, py, d / 2 - .0012); } if (hash(seed + 5) < .6) add(rbox(w * .72, hh * .13, .003, .001, 1, 1), hex(hash(seed + 6) < .5 ? '#d9cda9' : '#1d1612'), 0, -hh * .06, d / 2 - .0008);
  };
  const BOOKS = () => ['#6d2a22', '#24443c', '#1f3150', '#7a5a2e', '#3d2a22', '#8b7a5c', '#4a1f2c', '#2e2e33', acc0, '#56613a', '#a2623a', '#c3b494'];
  const bookRow = (list, x0, x1, y, z, seed, {max = .34, lean = true} = {}) => { let x = x0, i = 0; const C = BOOKS(); while (x < x1 - .02) { const s = seed + i * 13.7, w = .022 + .036 * hash(s), hh = max * (.62 + .36 * hash(s + 1)), d = .16 + .05 * hash(s + 2), c = hex(C[Math.floor(hash(s + 3) * C.length)]); i++; if (x + w > x1) break; const r = hash(s + 4); if (lean && r < .07 && x + hh * .5 < x1) { const a = .3; bookGeo(list, x + hh / 2 * Math.sin(a) + w / 2 * Math.cos(a) + .002, y + hh / 2 * Math.cos(a) + w / 2 * Math.sin(a), z, w, hh, d, c, s, 0, 0, a); x += w / Math.cos(a) + .006; x += .02; continue; } if (lean && r > .93 && x + .2 < x1) { let yy = y; for (let k = 0; k < 3; k++) { const tk = .025 + .02 * hash(s + k), len = .17 - k * .018; bookGeo(list, x + .1 + noise(s + k) * .012, yy + tk / 2, z, tk, len, .14, hex(C[Math.floor(hash(s + k * 3 + 9) * C.length)]), s + k, 0, 0, Math.PI / 2); yy += tk; } x += .21; continue; } bookGeo(list, x + w / 2, y + hh / 2, z + noise(s) * .012, w, hh, d, c, s); x += w + .0015; } };
  const bookMat = () => { if (!mats.has('books')) { const b = data(256, 256, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); speckle(x, w, h, 2500, 31, .5, .5, 2); }, 8); mats.set('books', new T.MeshStandardMaterial({vertexColors: true, roughness: .62, bumpMap: b, bumpScale: 1})); } return mats.get('books'); };
  const bookcase = (g, {x = 0, z = -1.14, w = .8, h = 1.9, d = .26, yaw = 0, seed = 4} = {}) => {   // filled with varied books; back of the case at -d/2
    const q = group(g, x, 0, z, yaw), m = wood('#3f291b', {seed: 17, rough: .5}), list = [], n = 5, gap = (h - .1) / n;
    for (const s of [-1, 1]) box(q, .032, h, d, m, s * (w / 2 - .016), h / 2, 0, .008); box(q, w, h, .012, m, 0, h / 2, -d / 2 + .006, .003); box(q, w + .06, .045, d + .03, m, 0, h + .02, .005, .012);
    for (let i = 0; i < n; i++) { const y = .07 + i * gap; box(q, w - .05, .024, d - .01, m, 0, y, 0, .004); bookRow(list, -w / 2 + .034, w / 2 - .034, y + .012, .015, seed + i * 101, {max: Math.min(.34, gap - .045)}); }
    put(q, merge(list), bookMat()); contact(q, 0, 0, .03, w * 1.35, d * 2, .7); return q;
  };
  const books = (g, {x = 0, y = 0, z = 0, n = 3, seed = 7, yaw = 0, w = .16, d = .21} = {}) => {   // a small pile lying flat
    const q = group(g, x, y, z, yaw), list = [], C = BOOKS(); let yy = 0; for (let i = 0; i < n; i++) { const t = .024 + .022 * hash(seed + i), k = 1 - i * .09; bookGeo(list, noise(seed + i) * .012, yy + t / 2, noise(seed + i + 4) * .012, t, w * k, d * k, hex(C[Math.floor(hash(seed + i * 5) * C.length)]), seed + i, Math.PI / 2 * 0, noise(seed + i + 9) * .25, Math.PI / 2); yy += t + .0005; }
    put(q, merge(list), bookMat()); contact(q, 0, 0, 0, w * 1.6, d * 1.5, .7); return q;
  };
  const shelf = (g, {x = 0, y = 1.6, z = -1.3, w = .7, seed = 40} = {}) => { const m = wood('#3f291b', {seed: 18}), list = []; box(g, w, .028, .2, m, x, y, z + .1, .007); for (const s of [-1, 1]) { box(g, .022, .12, .022, m, x + s * w * .4, y - .074, z + .012, .005); box(g, .018, .018, .15, m, x + s * w * .4, y - .025, z + .08, .005); } bookRow(list, x - w / 2 + .02, x + w / 2 - .02, y + .014, z + .09, seed, {max: .26}); put(g, merge(list), bookMat()); };

  const flame = (g, x, y, z, s = 1) => {   // returns tick(t): the flame's shape and brightness
    const q = group(g, x, y, z), core = put(q, lathe([[0, 0], [.008, .004], [.0115, .013], [.0095, .025], [.0045, .040], [0, .056]], 24), new T.MeshBasicMaterial({color: fire.clone().lerp(new T.Color('#ffffff'), mono ? .2 : .55).multiplyScalar(3.2), fog: false, transparent: true, opacity: .96})), halo = glow(q, fire, .15, .5, 0, .022, 0), wide = glow(q, fire, .55, .1, 0, .022, 0); core.castShadow = core.receiveShadow = false; q.scale.setScalar(s);
    return t => { const f = noise(t * 7.3 + x * 9) * .6 + noise(t * 17 + 3) * .4; core.scale.set(1 - f * .05, 1 + f * .13, 1 - f * .05); core.rotation.z = noise(t * 3.1 + 5) * .07; halo.material.opacity = .5 + f * .09; wide.material.opacity = .1 + f * .02; return 1 + f * .075 + noise(t * 2.1) * .03; };
  };
  const glassMat = () => { if (!mats.has('glass')) { const m = new T.MeshStandardMaterial({color: '#ffffff', transparent: true, opacity: .1, roughness: .06, depthWrite: false}); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `float rim = pow(1. - abs(dot(normalize(normal), normalize(vViewPosition))), 2.2); diffuseColor.a = clamp(.13 + rim * .6 + dot(reflectedLight.directSpecular, vec3(.3)) * .12, 0., .75); outgoingLight = outgoingLight * mix(.3, .7, rim) + vec3(.05 + .3 * rim);\n#include <opaque_fragment>`); }; mats.set('glass', m); } return mats.get('glass'); };
  const lamp = (g, {x = 0, y = .75, z = 0, power = 1.35, shadow = true} = {}) => {   // oil lamp: brass, glass chimney, flickering flame and the one warm light
    const q = group(g, x, y, z), br = brass(), add = (pts, m, n = 56) => put(q, lathe(pts, n), m);
    add([[0, 0], [.082, 0], [.086, .008], [.078, .016], [.05, .022], [.02, .04], [.015, .07], [.022, .085], [.014, .095], [.02, .105], [0, .105]], br);
    add([[0, .1], [.03, .102], [.062, .12], [.068, .142], [.06, .165], [.034, .18], [.02, .183], [0, .183]], br);
    add([[0, .18], [.026, .182], [.028, .196], [.038, .2], [.040, .214], [.026, .218], [.014, .232], [0, .232]], br);
    const knob = put(q, new T.CylinderGeometry(.013, .013, .006, 20), br, 0, .2, .055); knob.rotation.x = Math.PI / 2; put(q, new T.CylinderGeometry(.003, .003, .03, 8), br, 0, .2, .042).rotation.x = Math.PI / 2;
    const chim = add([[.033, .214], [.047, .235], [.05, .258], [.041, .29], [.027, .325], [.024, .39], [.027, .41]], glassMat(), 48); chim.renderOrder = 5;
    add([[.026, .405], [.0285, .41], [.026, .413], [.0255, .408]], br, 40);
    for (const c of q.children) c.castShadow = false;
    const fl = flame(q, 0, .232, 0, 1.15), l = new T.PointLight(warm, power, 0, 2); l.position.set(0, .272, 0); q.add(l);
    if (shadow) { l.castShadow = true; l.shadow.mapSize.set(768, 768); l.shadow.radius = 4; l.shadow.bias = -.0015; l.shadow.normalBias = .006; l.shadow.camera.near = .09; l.shadow.camera.far = 8; }
    contact(q, 0, 0, 0, .26, .26, .7); tick.push(t => { l.intensity = power * fl(t); });
    return {g: q, light: l, flame: V(x, y + .26, z)};
  };
  const candle = (g, {x = 0, y = .75, z = 0, h = .11, lit = true, power = .12} = {}) => {
    const q = group(g, x, y, z), br = brass(); put(q, lathe([[0, 0], [.048, 0], [.055, .006], [.056, .014], [.05, .012], [.02, .01], [.016, .022], [.022, .03], [0, .03]], 40), br); const ring = put(q, new T.TorusGeometry(.018, .0035, 8, 24), br, .062, .016, 0); ring.rotation.x = Math.PI / 2;
    const wax = mat('#d9cfb4', {roughness: .55, emissive: col('#d9a860'), emissiveIntensity: lit ? .06 : 0}); put(q, lathe([[0, .02], [.0155, .02], [.0155, h - .006], [.0175, h], [.013, h + .004], [.004, h - .002], [0, h - .002]], 32), wax); for (let i = 0; i < 4; i++) { const a = hash(i + x) * 6.3, len = .012 + .03 * hash(i + 3); const d = put(q, new T.CapsuleGeometry(.0035, len, 4, 8), wax, Math.cos(a) * .0152, h - len / 2 - .002, Math.sin(a) * .0152); d.castShadow = false; }
    put(q, new T.CylinderGeometry(.0012, .0012, .012, 6), iron(), 0, h + .004, 0); contact(q, 0, 0, 0, .18, .18, .7);
    if (lit) { const fl = flame(q, 0, h + .007, 0, .75), l = new T.PointLight(warm, power, 3, 2); l.position.set(0, h + .03, 0); q.add(l); tick.push(t => { l.intensity = power * fl(t + 4.7); }); }
    return q;
  };
  const inkwell = (g, {x = 0, y = .75, z = 0} = {}) => { const q = group(g, x, y, z); put(q, rbox(.058, .042, .058, .012), mat('#12141c', {roughness: .08, metalness: .25}), 0, .021, 0); put(q, lathe([[.012, .04], [.022, .042], [.024, .048], [.019, .058], [.02, .062], [.014, .063], [.012, .056]], 32), brass()); put(q, new T.CircleGeometry(.0135, 24), mat('#030305', {roughness: .05}), 0, .058, 0).rotation.x = -Math.PI / 2; contact(q, 0, 0, 0, .12, .12, .75); return q; };
  const papers = (g, {x = 0, y = .75, z = 0, n = 9, w = .21, d = .28, yaw = 0, seed = 2} = {}) => { const q = group(g, x, y, z, yaw), list = []; for (let i = 0; i < n; i++) list.push([rbox(w, .0016, d, .0006, 3, 1), hex(i % 3 ? '#e6dcc4' : '#d8ccb0'), at(noise(seed + i) * .008, .0009 + i * .0018, noise(seed + i + 30) * .008, 0, noise(seed + i + 60) * .07, 0)]); if (!mats.has('sheets')) mats.set('sheets', new T.MeshStandardMaterial({vertexColors: true, roughness: .9})); put(q, merge(list), mats.get('sheets')); contact(q, 0, 0, 0, w * 1.35, d * 1.3, .55); return q; };
  // fold a sheet round a small centre: whatever lies beyond a random plane is bent back over it, again and again. Flat faces, sharp creases, loose corners.
  const fold = (P, seed, R, depth) => {   // P: xyz of a half open sheet, changed in place; depth: how deep each vertex ends up, 0 (outside) .. 1
    const n = P.length / 3, mid = [0, 0, 0]; for (let i = 0; i < n * 3; i++) mid[i % 3] += P[i] / n;
    for (let i = 0; i < n * 3; i++) P[i] -= mid[i % 3];
    const N = 34;
    for (let f = 0; f < N; f++) {
      const u = hash(seed * 13.1 + f * 1.7) * 2 - 1, a = hash(seed * 7.3 + f * 4.9) * 2 * Math.PI, q = Math.sqrt(1 - u * u), nx = q * Math.cos(a), ny = u, nz = q * Math.sin(a);
      const k = f / (N - 1), dist = R * (2.6 * Math.pow(1 - k, 1.6) + .78 + .2 * hash(seed + f * 9.1)), back = 1.55 + .4 * hash(seed + f * 3.3);
      for (let i = 0; i < n; i++) { const d = P[i * 3] * nx + P[i * 3 + 1] * ny + P[i * 3 + 2] * nz - dist; if (d > 0) { P[i * 3] -= back * d * nx; P[i * 3 + 1] -= back * d * ny; P[i * 3 + 2] -= back * d * nz; } }
    }
    const rad = new Float32Array(n); for (let i = 0; i < n; i++) rad[i] = Math.hypot(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]);
    const big = [...rad].sort((a, b) => a - b)[Math.floor(n * .82)] || R, sc = R * 1.02 / big;
    for (let i = 0; i < n * 3; i++) P[i] *= sc;
    if (depth) for (let i = 0; i < n; i++) depth[i] = 1 - smooth((rad[i] * sc / R - .45) / .55);
    return P;
  };
  const BALLS = new Map(), ballGeometry = seed => {   // radius about 1
    if (!BALLS.has(seed)) {
      const g = new T.PlaneGeometry(1, 1, 84, 112), p = g.attributes.position, u = g.attributes.uv, n = p.count, P = p.array, depth = new Float32Array(n);
      const flat = (a, b, s) => { const x = a * 4, y = b * 5, i = Math.min(3, Math.floor(x)), j = Math.min(4, Math.floor(y)), f = x - i, g = y - j, h = (p, q) => hash(p * 17.3 + q * 31.7 + s) - .5; return f > g ? h(i, j) * (1 - f) + h(i + 1, j) * (f - g) + h(i + 1, j + 1) * g : h(i, j) * (1 - g) + h(i, j + 1) * (g - f) + h(i + 1, j + 1) * f; };   // a half open sheet: flat faces at many tilts
      for (let i = 0; i < n; i++) { const a = u.getX(i), b = u.getY(i), F = flat(a, b, seed * 3), G = flat(b, a, seed * 5 + 9), edge = Math.max(Math.abs(a - .5), Math.abs(b - .5)) * 2; P.set([(a - .5) * 3.1 + G * .5, Math.abs(F) * 2.4 + .7 * edge ** 3 + .5 * (G + .5), (b - .5) * 3.5 + F * .5], i * 3); }
      fold(P, seed, 1, depth);
      const C = new Float32Array(n * 3); for (let i = 0; i < n; i++) C.fill(1 - .38 * depth[i], i * 3, i * 3 + 3);
      g.setAttribute('color', new T.BufferAttribute(C, 3)); g.center(); g.computeVertexNormals(); g.computeBoundingBox(); g.userData.low = g.boundingBox.min.y; g.computeBoundingSphere(); BALLS.set(seed, g);
    }
    return BALLS.get(seed);
  };
  let ballM; const ballMaterial = () => ballM || (ballM = new T.MeshStandardMaterial({color: col(light).lerp(new T.Color('#ffffff'), .35), roughness: .9, side: T.DoubleSide, flatShading: true, vertexColors: true, emissive: col(light), emissiveIntensity: .09}));
  const paperBall = (g, x, y, z, r = .042, seed = 1) => {   // one ball resting at height y; returns a group to show or hide
    const q = group(g, x, y, z), geo = ballGeometry(1 + seed % 5), m = put(q, geo, ballMaterial(), 0, -geo.userData.low * r * .95, 0); m.scale.setScalar(r); const core = put(q, geo, ballMaterial(), 0, -geo.userData.low * r * .95, 0); core.scale.setScalar(r * .74); core.rotation.set(1.9, hash(seed * 5.1) * 6.3, 1.2); core.receiveShadow = false; m.rotation.y = hash(seed * 3.7) * 6.3; m.receiveShadow = false; contact(q, 0, 0, 0, r * 3.2, r * 3.2, .8); return q;   // the core is a second fold inside, to close the hollows
  };
  const balls = (g, list, y = 0) => list.map(([x, z, r = .042], k) => paperBall(g, x, y, z, r, k + Math.round(Math.abs(x + z) * 100)));
  const picture = (g, {x = 0, y = 1.6, z = -1.3, w = .36, h = .46, seed = 6, tilt = 0} = {}) => {
    const q = group(g, x, y, z + .018); q.rotation.z = tilt; const fr = wood('#2c1c12', {seed: 23, rough: .35}), gold = brass();
    for (const s of [-1, 1]) { box(q, .042, h + .07, .03, fr, s * (w / 2 + .014), 0, 0, .012); box(q, w + .07, .042, .03, fr, 0, s * (h / 2 + .014), 0, .012); box(q, .008, h - .006, .012, gold, s * (w / 2 - .007), 0, .012, .003); box(q, w - .006, .008, .012, gold, 0, s * (h / 2 - .007), .012, .003); }
    const [tx] = colour(512, 640, (c, W, H) => { const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, hex('#33465c')); gr.addColorStop(.6, hex('#b9a887')); gr.addColorStop(1, hex('#4b4132')); c.fillStyle = gr; c.fillRect(0, 0, W, H); c.fillStyle = hex('#e8dcc0'); c.beginPath(); c.arc(W * .68, H * .24, 40, 0, 7); c.fill(); ['#4a5250', '#2f3a34', '#1d251f'].forEach((t, k) => { c.fillStyle = hex(t); c.beginPath(); c.moveTo(0, H); for (let i = 0; i <= 20; i++) c.lineTo(i / 20 * W, H * (.55 + k * .13) + noise(i * .3 + k * 9 + seed) * 46); c.lineTo(W, H); c.fill(); }); c.fillStyle = hex('#12160f'); for (let i = 0; i < 3; i++) { c.beginPath(); c.ellipse(W * (.2 + i * .06), H * (.62 + i * .012), 12, 62 - i * 9, 0, 0, 7); c.fill(); } speckle(c, W, H, 1800, seed, .12, .6, 2.4); });
    put(q, new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({map: tx, roughness: .5}), 0, 0, .004); return q;
  };
  const dust = (g, {x = 0, y = 1, z = 0, rx = .7, ry = .5, rz = .6, n = 140, opacity = .55} = {}) => {   // motes drifting where the light is
    const geo = new T.BufferGeometry(), P = new Float32Array(n * 3), C = new Float32Array(n * 3); geo.setAttribute('position', new T.BufferAttribute(P, 3)); geo.setAttribute('color', new T.BufferAttribute(C, 3));
    const sp = data(64, 64, (c, W) => { const q = c.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(1, '#000'); c.fillStyle = q; c.fillRect(0, 0, W, W); }), pts = new T.Points(geo, new T.PointsMaterial({size: .0075, alphaMap: sp, vertexColors: true, transparent: true, opacity, depthWrite: false, blending: T.AdditiveBlending})); pts.frustumCulled = false; g.add(pts);
    tick.push(t => { for (let i = 0; i < n; i++) { const a = hash(i + 1) * 2 - 1, b = hash(i + 2), c = hash(i + 3) * 2 - 1, px = a * rx + .05 * Math.sin(t * .23 + i), py = ((b * 2 + t * (.006 + .012 * hash(i + 4))) % 2 - 1) * ry + .02 * Math.sin(t * .41 + i * 2), pz = c * rz + .05 * Math.cos(t * .19 + i * 3); P.set([x + px, y + py, z + pz], i * 3); const f = Math.max(0, 1 - Math.hypot(px / rx, py / ry, pz / rz) / 1.25) ** 1.5 * (.55 + .45 * Math.sin(t * (1 + hash(i + 5)) + i)); C.set([warm.r * f, warm.g * f, warm.b * f], i * 3); } geo.attributes.position.needsUpdate = geo.attributes.color.needsUpdate = true; });
  };
  const rug = (g, {x = 0, z = 0, w = 1.5, d = 1.1, yaw = 0} = {}) => { const [tx] = colour(768, 576, (c, W, H) => { c.fillStyle = hex('#3c2b2a'); c.fillRect(0, 0, W, H); [[24, '#8b7656', 8], [52, '#1f2a36', 22], [84, '#8b7656', 4]].forEach(([m, t, l]) => { c.strokeStyle = hex(t); c.lineWidth = l; c.strokeRect(m, m, W - 2 * m, H - 2 * m); }); for (let i = 0; i < 9; i++) for (let j = 0; j < 6; j++) { c.save(); c.translate(130 + i * 64, 130 + j * 64); c.rotate(Math.PI / 4); c.fillStyle = hex((i + j) % 2 ? '#6c5944' : '#26313f'); c.fillRect(-15, -15, 30, 30); c.restore(); } speckle(c, W, H, 14000, 9, .22, .6, 2); }); const bm = data(256, 256, (c, W, H) => { c.fillStyle = '#808080'; c.fillRect(0, 0, W, H); speckle(c, W, H, 5000, 2, .7, .5, 1.6); }, 3); const q = group(g, x, 0, z, yaw), m = new T.MeshStandardMaterial({map: tx, bumpMap: bm, bumpScale: 2.5, roughness: 1}); const r = box(q, w, .012, d, m, 0, .006, 0, .005); r.castShadow = false; const u = r.geometry.attributes.uv, p = r.geometry.attributes.position; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / w + .5, p.getZ(i) / d + .5); for (const s of [-1, 1]) for (let i = 0; i < 40; i++) box(q, .05, .004, .006, mat('#8b7656'), s * (w / 2 + .022), .002, (i / 39 - .5) * (d - .02), .0015).castShadow = false; return q; };
  const moonlight = (g, {from = [-1.7, 3.1, -3.6], to = [-.3, .5, .1], power = 1.5} = {}) => { const l = new T.DirectionalLight(col('#7f9ad0'), power); l.position.set(...from); l.target.position.set(...to); g.add(l, l.target); l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.radius = 3; l.shadow.bias = -.0004; l.shadow.normalBias = .012; Object.assign(l.shadow.camera, {left: -2.6, right: 2.6, top: 2.6, bottom: -2.6, near: .5, far: 10}); return l; };
  const fill = (g, color, power, x, y, z, far = 2.5) => { const l = new T.PointLight(color === 'warm' ? warm : col(color), power, far, 2); l.position.set(x, y, z); g.add(l); return l; };   // bounced light, no shadow

  /* ---------- the figure: plain and designed, never a likeness of anyone ---------- */
  const figure = (g, {hair = 'bun', top = 'sweater', color = null, trousers = '#2b2d36', hairColor = '#2a1c14', skin = '#d4b0a0', shoes = '#1d1713', glasses = false} = {}) => {
    const root = group(g), tc = color || acc0, coat = top === 'coat', knit = top === 'sweater', body = cloth(tc, {knit: knit ? 1 : 0, rep: knit ? 9 : 18}), legs = cloth(trousers, {rep: 14}), sk = mat(skin, {roughness: .58}), hm = mat(hairColor, {roughness: .5}), shoe = mat(shoes, {roughness: .35});
    const limbBody = body.clone(); limbBody.bumpMap = body.bumpMap.clone(); limbBody.bumpMap.repeat.set(knit ? 2.6 : 5, knit ? 2.2 : 4); limbBody.bumpMap.needsUpdate = true;
    const torsoG = group(root), headG = group(root);
    const fat = coat ? 1.1 : top === 'shirt' ? .95 : 1;
    const torsoF = (x, y, z) => { const a = Math.abs(x); let d = smin(ell(x, y - .325, z, .160 * fat, .16, .108 * fat), ell(x, y - .16, z + .004, .124 * fat, .165, .09 * fat), .09); d = smin(d, ell(x, y - .02, z, .148 * fat, .11, .108), .08); d = smin(d, stick(a, y, z, [0, .45, -.012], [.158, .415, -.012], .062, .058), .07); d = smin(d, stick(x, y, z, [0, .40, -.008], [0, .50, -.004], .06, .048), .035); const fold = .0022 * Math.sin((y + .35 * a + .012 * Math.sin(x * 30)) * 150) * Math.exp(-(((y - .15) / .07) ** 2)) + .0016 * Math.sin((a * 1.3 - y) * 130) * Math.exp(-(((y - .37) / .06) ** 2) - (((a - .12) / .05) ** 2)); return smax(d + fold, -.045 - y, .03); };
    put(torsoG, planar(net(torsoF, [-.25, -.07, -.15], [.25, .56, .15], .0072), 1), body);
    const collar = put(torsoG, new T.TorusGeometry(.053, knit ? .015 : .009, 12, 48), top === 'shirt' || coat ? mat('#d8d2c4') : body, 0, .496, -.004); collar.rotation.x = Math.PI / 2 + .12;
    if (top === 'shirt' || coat) for (let i = 0; i < 4; i++) put(torsoG, new T.SphereGeometry(.007, 10, 8), mat('#1a1613'), 0, .40 - i * .085, (i === 0 ? .103 : i === 1 ? .1 : .088) * fat);
    if (knit) { const band = put(torsoG, new T.TorusGeometry(1, .09, 8, 64), body, 0, -.02, .0); band.rotation.x = Math.PI / 2; band.scale.set(.14, .103, .14); }
    const HS = .93, skull = (x, y, z) => smin(ell(x, y, z, .086, .104, .100), ell(x, y + .05, z - .02, .064, .062, .070), .045);
    const faceF = (x, y, z) => { const a = Math.abs(x); let d = skull(x, y, z); d = smax(d, -(Math.hypot(a - .033, y - .004, z - .108) - .019), .016); d = smin(d, stick(x, y, z, [0, .004, .093], [0, -.022, .109], .0075, .0115), .012); d = smin(d, ell(a - .086, y + .008, z + .004, .012, .026, .018), .006); d = smax(d, -ell(a - .097, y + .008, z + .0, .006, .013, .008), .004); return smin(d, ell(x, y + .077, z - .066, .022, .018, .022), .02); };
    put(headG, planar(net(faceF, [-.115, -.125, -.115], [.115, .12, .13], .004), 8), sk);
    const skinZ = (x, y) => { let a = .04, b = .13; for (let i = 0; i < 16; i++) { const c = (a + b) / 2; faceF(x, y, c) < 0 ? a = c : b = c; } return a; }, line = (pts, r, m, lift = .0005) => { const q = put(headG, new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(([x, y]) => V(x, y, skinZ(x, y) + lift))), 20, r, 8), m); q.castShadow = false; for (const [x, y] of [pts[0], pts[pts.length - 1]]) put(headG, new T.SphereGeometry(r, 10, 8), m, x, y, skinZ(x, y) + lift).castShadow = false; return q; };
    const eyes = [-1, 1].map(s => { const e = group(headG, s * .0325, .004, .0875), ball = put(e, new T.SphereGeometry(.0078, 24, 18), mat('#14100e', {roughness: .12})); ball.scale.set(1, 1.18, .62); const c = put(e, new T.SphereGeometry(.0021, 8, 6), new T.MeshBasicMaterial({color: '#ffffff'}), .0028, .0035, .0052); ball.castShadow = c.castShadow = false; return e; });
    for (const s of [-1, 1]) { line([[s * .016, .0365], [s * .034, .0395], [s * .052, .0345]], .002, hm); line([[s * .022, .0105], [s * .033, .0165], [s * .045, .0105]], .0012, hm, .0028); }
    line([[-.018, -.0455], [-.006, -.047], [.006, -.047], [.018, -.0455]], .0022, mat('#8a4b40', {roughness: .45}));
    if (glasses) { const gm = iron(); for (const s of [-1, 1]) { put(headG, new T.TorusGeometry(.022, .0017, 8, 40), gm, s * .033, .004, .108); put(headG, new T.TubeGeometry(new T.CatmullRomCurve3([V(s * .055, .007, .106), V(s * .087, .012, .07), V(s * .095, .008, .002), V(s * .092, -.012, -.02)]), 20, .0015, 6), gm); } put(headG, new T.TubeGeometry(new T.CatmullRomCurve3([V(-.012, .008, .11), V(0, .014, .114), V(.012, .008, .11)]), 10, .0015, 6), gm); }
    if (hair !== 'bald') {
      const long = hair === 'long', low = long ? -.2 : -.115;
      const hf = (x, y, z) => { const a = Math.abs(x); let shell = ell(x, y - .007, z + .008, .0975, .113, .112); if (long) shell = smin(shell, smax(ell(x, y + .075, z + .045, .096, .14, .062), z - .004, .02), .04); const line = .067 + .005 * Math.sin(x * 60 + 1) - 8 * x * x + .35 * Math.max(0, x) * .4, front = z - .052, edge = y - (front > 0 ? line : mix(long ? -.115 : -.06, line, clamp((z + .03) / .082)) - (z < -.03 ? .012 : 0)); let d = smax(shell, -edge, .008); d = smax(d, -(ell(a - .094, y + .008, z + .004, .022, .033, .026)), .01); d = smax(d, -skull(x, y, z) - .002, .004); if (hair === 'bun') { d = smin(d, ell(x, y - .025, z + .128, .047, .045, .04), .016); } d += .0009 * Math.sin((x * 1.1 + .25 * y) * 330 + Math.sin(y * 55) * 2) + (hair === 'bun' && z < -.1 ? .0016 * Math.sin(Math.atan2(y - .025, x) * 9 + z * 190) : 0); return d; };
      put(headG, planar(net(hf, [-.125, low - .02, -.19], [.125, .135, .125], .0044), 8), hm);
    }
    headG.scale.setScalar(HS);
    const neck = tube(sk, () => .041, 12, 20); root.add(neck);
    const skh = sk.clone(), creases = (c, w, h) => { c.fillStyle = '#808080'; c.fillRect(0, 0, w, h); speckle(c, w, h, 1800, 41, .25, .6, 2.2); for (let i = 0; i < 90; i++) { c.strokeStyle = `rgba(0,0,0,${.05 + .08 * hash(i + 2)})`; c.lineWidth = 1 + hash(i + 3); c.beginPath(); const a = hash(i + 4) * w, b = hash(i + 5) * h, l = 6 + 16 * hash(i + 6); c.moveTo(a, b); c.quadraticCurveTo(a + l * .2, b + l / 2, a + noise(i) * 4, b + l); c.stroke(); } };
    skh.bumpMap = data(256, 256, creases, 2); skh.bumpScale = .35; skh.roughness = .78; skh.roughnessMap = null;
    skh.map = colour(256, 256, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); for (let i = 0; i < 120; i++) { c.fillStyle = `rgba(${mono ? '120,120,120' : '185,95,75'},${.015 + .022 * hash(i + 9)})`; c.beginPath(); c.arc(hash(i) * w, hash(i + 50) * h, 4 + 16 * hash(i + 70), 0, 7); c.fill(); } })[0]; skh.map.repeat.set(2, 2);
    skh.color.multiplyScalar(.74); const nailM = mat('#b98478', {roughness: .55});
    const arms = [-1, 1].map(s => {   // -1 right, 1 left (local x)
      const sleeve = tube(limbBody, (u, m) => (mix(.059, .0355, clamp(u * 1.05)) + .004 * Math.exp(-(((u - .93) / .06) ** 2)) * (knit ? 1.6 : 1) + .0038 * Math.sin(m * 190 + 1) * Math.exp(-((m / .045) ** 2)) + .0025 * Math.sin(u * 47 + s) * Math.exp(-(((u - .25) / .2) ** 2))) * fat, 80, 28); root.add(sleeve);
      const cuff = put(root, new T.TorusGeometry(.031, knit ? .009 : .0055, 10, 36), limbBody);
      const hands = {}, make1 = kind => { const h = group(root), geo = s > 0 ? flip(handGeo(kind)) : handGeo(kind); put(h, geo, skh); for (const n of nails(kind)) { const q = put(h, new T.SphereGeometry(1, 14, 10), nailM), mz = v => V(v.x, v.y, v.z * (s > 0 ? -1 : 1)), t = mz(n.t), u = mz(n.out); q.position.copy(mz(n.p)); q.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(t, u, t.clone().cross(u))); q.scale.set(n.r * 1.12, n.r * .34, n.r * .82); q.castShadow = false; } h.visible = false; return hands[kind] = h; };
      return {s, sleeve, cuff, hands, make1};
    });
    // the pen, its nib exactly at the grip's contact point
    const addPen = a => { const pen = a.pen = group(a.hands.pen), u = V(PEN.x, PEN.y, a.s > 0 ? -PEN.z : PEN.z); pen.quaternion.setFromUnitVectors(Y, u); a.grip = u.clone().multiplyScalar(.036); put(pen, lathe([[0, 0], [.0011, .004], [.0032, .015], [.0036, .022], [0, .022]], 16), mat('#c9a860', {metalness: .9, roughness: .25})); put(pen, lathe([[0, .020], [.0048, .021], [.0052, .044], [.0045, .046], [0, .046]], 20), brass()); put(pen, lathe([[0, .045], [.0046, .046], [.0056, .08], [.0046, .185], [.0028, .2], [0, .201]], 20), mat('#8e3a2a', {roughness: .2})); put(pen, lathe([[0, .158], [.0057, .159], [.0057, .168], [0, .169]], 20), brass()); put(pen, lathe([[0, .199], [.0044, .203], [.0044, .209], [0, .214]], 20), brass()); };
    const shoeGeo = net((x, y, z) => smax(smin(ell(x, y - .032, z - .055, .05, .038, .092), ell(x, y - .05, z - .0, .046, .052, .056), .03), -y + .006, .008), [-.07, -.01, -.07], [.07, .12, .16], .006);
    const legsG = [-1, 1].map(s => { const leg = tube(legs, (u, m) => mix(.078, .043, u) + .006 * Math.exp(-((m / .07) ** 2)) * .4 + .0035 * Math.sin(m * 120) * Math.exp(-(((m - .04) / .05) ** 2)) + .003 * Math.sin(u * 90) * Math.exp(-(((u - .94) / .06) ** 2)), 60, 24); root.add(leg); const f = group(root); put(f, shoeGeo, shoe); put(f, rbox(.096, .016, .2, .007), mat('#0e0b09'), 0, .008, .042); contact(f, 0, 0, .045, .2, .3, .7); return {s, leg, f}; });
    let seat = null;
    const set = (t, p = {}) => {
      const {at: a0 = [0, .56, 0], yaw = 0, sit = true, lean = .12, twist = 0, side = 0, head = {}, right = null, left = null, feet = null, breath = 1, blink = 1} = p;
      const hip = V3(a0), Q = new T.Quaternion().setFromAxisAngle(Y, yaw), R = v => v.applyQuaternion(Q), br = Math.sin(t * 1.5) * breath;
      torsoG.position.copy(hip); torsoG.rotation.set(lean, yaw + twist, side, 'YXZ'); torsoG.scale.set(1 + .006 * br, 1 + .003 * br, 1 + .012 * br); torsoG.updateMatrix(); const onT = (x, y, z) => V(x, y, z).applyMatrix4(torsoG.matrix);
      headG.position.copy(onT(0, .502, .008)).add(V(0, .098, .018).applyEuler(new T.Euler((head.pitch || 0) * .55, yaw + (head.yaw || 0) * .5, 0, 'YXZ'))); headG.rotation.set(head.pitch || 0, yaw + (head.yaw || 0), head.roll || 0, 'YXZ');
      neck.userData.set(onT(0, .47, -.004), onT(0, .515, 0), headG.position.clone().add(V(0, -.052, -.014).applyQuaternion(headG.quaternion)), R(V(1, 0, 0)));
      const cyc = (t + 1.3) % 3.7, lid = blink * (cyc < .16 ? Math.sin(cyc / .16 * Math.PI) : 0) + blink * ((t % 11.3) > 7 && (t % 11.3) < 7.14 ? Math.sin(((t % 11.3) - 7) / .14 * Math.PI) : 0);
      eyes.forEach(e => { e.scale.y = 1 - .9 * clamp(lid); e.position.x = Math.sign(e.position.x) * .0325 + (head.eyes || 0) * .0015; });
      for (const arm of arms) {
        const h = arm.s < 0 ? right : left, sh = onT(arm.s * .17, .418 + .004 * br, -.014);
        const spec = h || (sit ? {grip: 'rest', to: onT(arm.s * .21, -.06, .13)} : {grip: 'rest', to: onT(arm.s * .215, -.235, .02), pitch: -1.5, roll: -arm.s * 1.5, elbow: [arm.s * .4, 0, -1]}), kind = spec.grip || 'rest', fresh = !arm.hands[kind], hand = arm.hands[kind] || arm.make1(kind), d = HANDS[kind], w = V(d.w[0], d.w[1], d.w[2] * (arm.s > 0 ? -1 : 1));
        if (fresh && kind === 'pen') addPen(arm);
        for (const k in arm.hands) arm.hands[k].visible = k === kind;
        const hq = spec.quat ? spec.quat : new T.Quaternion().setFromEuler(new T.Euler(spec.roll || 0, yaw - Math.PI / 2 + (spec.yaw || 0), spec.pitch || 0, 'YZX'));
        const to = V3(spec.to), wrist = w.clone().applyQuaternion(hq).add(to), pole = R(V(...(spec.elbow || [arm.s * .85, -.45, -.35]))), J = ik(sh, wrist, .285, .262, pole);
        hand.quaternion.copy(hq); hand.position.copy(to).add(J.end.clone().sub(wrist));
        if (kind === 'pen') { const tip = spec.nib ? V3(spec.nib).sub(hand.position).applyQuaternion(hq.clone().invert()) : V(0, 0, 0); arm.pen.position.copy(tip); arm.pen.quaternion.setFromUnitVectors(Y, arm.grip.clone().sub(tip).normalize()); }
        const sideV = J.mid.clone().sub(sh).cross(J.end.clone().sub(J.mid)); if (sideV.lengthSq() < 1e-6) sideV.copy(R(V(1, 0, 0))); const dir = J.end.clone().sub(J.mid).normalize();
        const stop = J.end.clone().addScaledVector(dir, -.028); arm.sleeve.userData.set(sh, J.mid, stop, sideV.normalize());
        arm.cuff.position.copy(J.end).addScaledVector(dir, -.034); arm.cuff.quaternion.setFromUnitVectors(V(0, 0, 1), dir);
        arm.elbow = J.mid; arm.wrist = J.end; arm.shoulder = sh;
      }
      for (const L of legsG) {
        const h0 = hip.clone().add(R(V(L.s * .085, 0, -.01))), foot = feet ? V3(feet[L.s < 0 ? 0 : 1]) : V(hip.x, 0, hip.z).add(R(V(L.s * .12, 0, sit ? .46 : .0))), ankle = foot.clone().add(V(0, .075, 0)), J = ik(h0, ankle, sit ? .43 : .432, sit ? .46 : .432, R(V(L.s * .12, sit ? 1 : 0, sit ? .35 : 1)));
        L.leg.userData.set(h0, J.mid, J.end, R(V(1, 0, 0))); L.f.position.set(foot.x, foot.y, foot.z); L.f.rotation.y = yaw + L.s * .13;
      }
      if (!seat) { seat = put(root, net((x, y, z) => smin(ell(x, y, z, .15, .085, .125), stick(Math.abs(x), y, z, [.085, -.01, 0], [.09, -.015, .08], .075, .072), .05), [-.2, -.11, -.15], [.2, .11, .18], .008), legs); }
      seat.position.copy(hip).add(R(V(0, -.005, sit ? 0 : -.008))); seat.rotation.y = yaw; seat.scale.set(sit ? 1 : .93, 1, sit ? 1 : .62);
      return {head: headG.position.clone(), arms};
    };
    return {g: root, set, head: headG, torso: torsoG, ready(kind, left = false) { const arm = arms[left ? 1 : 0]; (arm.hands[kind] || arm.make1(kind)).visible = false; }};
  };

  /* ---------- a page that is being written ---------- */
  // a single-stroke alphabet: x along, y up in x-heights; | lifts the pen. Small letters join; capitals and marks stand alone.
  const SMALL = {a: '0,.25 .4,.82 .86,.92 .55,1 .2,.66 .18,.2 .42,0 .7,.3 .88,1 .83,.3 .96,0 1.22,.25', b: '0,.25 .38,1.1 .6,1.95 .45,2.2 .3,1.85 .27,.8 .3,.1 .55,0 .82,.3 .8,.72 .55,.74 .65,.55 1.12,.55', c: '0,.25 .42,.88 .8,1 .8,.8 .6,.97 .3,.75 .18,.28 .45,0 .76,.06 1.02,.3',
    d: '0,.25 .4,.82 .86,.9 .55,1 .2,.66 .18,.2 .42,0 .7,.3 .88,1.1 .98,2.2 .9,1.2 .84,.3 .97,0 1.22,.25', e: '0,.25 .4,.42 .68,.72 .6,.98 .38,.93 .22,.55 .28,.12 .55,0 .82,.08 1.02,.3', f: '0,.25 .35,1 .66,1.95 .52,2.25 .36,1.95 .36,.7 .36,-.6 .52,-1.15 .68,-.8 .55,-.15 .36,.15 .62,.14 .95,.3',
    g: '0,.25 .4,.82 .86,.92 .55,1 .2,.66 .18,.2 .42,0 .7,.3 .88,1 .86,0 .76,-.8 .42,-1.2 .2,-.98 .42,-.62 .9,-.12 1.22,.25', h: '0,.25 .34,1 .6,1.95 .45,2.2 .3,1.85 .26,.9 .26,0 .34,.6 .58,.96 .8,.84 .8,.28 .92,0 1.16,.25', i: '0,.25 .34,1 .33,.3 .45,0 .76,.25|.38,1.42 .43,1.52',
    j: '0,.25 .4,1 .4,-.45 .22,-1.15 .02,-.95 .22,-.55 .8,.25|.44,1.42 .49,1.52', k: '0,.25 .34,1 .6,1.95 .45,2.2 .3,1.85 .25,0 .3,.5 .62,.98 .82,.82 .62,.58 .34,.52 .64,.36 .76,.06 .92,0 1.12,.25', l: '0,.25 .4,1.1 .64,1.98 .5,2.24 .32,1.9 .28,.55 .4,.03 .65,.04 .9,.3',
    m: '0,.25 .2,.9 .32,.96 .3,0 .36,.56 .6,.98 .72,.8 .7,0 .76,.56 1,.98 1.12,.8 1.1,.2 1.22,0 1.46,.25', n: '0,.25 .2,.9 .32,.96 .3,0 .37,.56 .65,.98 .8,.84 .77,.2 .89,0 1.14,.25', o: '0,.25 .3,.8 .6,1 .3,.86 .18,.4 .36,0 .66,.1 .82,.55 .72,.94 .52,.96 .58,.68 1.04,.66',
    p: '0,.25 .3,1 .3,.2 .3,-1.15 .3,.5 .56,.96 .86,.84 .86,.34 .6,0 .32,.14 .7,.06 1.06,.3', q: '0,.25 .4,.82 .86,.92 .55,1 .2,.66 .18,.2 .42,0 .7,.3 .88,1 .85,-.2 .86,-1.15 1.02,-.7 1.25,.25', r: '0,.25 .24,.8 .3,1.14 .46,.9 .72,.92 .68,.32 .8,0 1.04,.25',
    s: '0,.25 .34,.66 .52,1.1 .6,.8 .8,.45 .72,.08 .46,0 .22,.14 .52,.09 1,.3', t: '0,.25 .34,1 .52,1.8 .44,1 .4,.3 .52,0 .74,.06 .96,.3|.16,1.3 .76,1.36', u: '0,.25 .25,.98 .25,.35 .38,0 .65,.14 .85,.98 .83,.3 .95,0 1.18,.25', v: '0,.25 .2,.9 .33,.95 .35,.3 .52,0 .76,.25 .86,.92 .9,.68 1.14,.66',
    w: '0,.25 .25,.98 .22,.3 .4,0 .62,.3 .7,.9 .7,.25 .9,0 1.15,.3 1.2,.92 1.26,.68 1.5,.66', x: '0,.25 .2,.9 .4,.94 .56,.5 .72,.04 .9,0 1.12,.25|.94,.98 .2,.02', y: '0,.25 .25,.98 .25,.35 .4,0 .65,.2 .88,1 .86,0 .76,-.8 .42,-1.2 .22,-.98 .45,-.6 .9,-.08 1.22,.25', z: '0,.25 .26,.95 .56,1 .8,.84 .56,.46 .36,.12 .66,.04 .78,-.5 .54,-1.15 .32,-.9 .7,-.12 1.1,.25'};
  const TALL = {A: '0,0 .55,1.9 1.1,0|.24,.7 .86,.7', B: '0,0 0,1.9 .6,1.85 .8,1.45 .55,1.05 0,1|.55,1.05 .9,.55 .65,0 0,0', C: '~1,1.55 .65,1.9 .25,1.66 0,.95 .2,.24 .65,0 1,.3', D: '0,0 0,1.9 .55,1.76 .95,1.24 .95,.62 .55,.1 0,0', E: '1,1.9 0,1.9 0,0 1,0|0,1 .72,1', F: '1,1.9 0,1.9 0,0|0,1 .72,1',
    G: '~1,1.55 .65,1.9 .2,1.62 0,.95 .2,.24 .65,0 1,.34 1,.86 .56,.86', H: '0,1.9 0,0|1,1.9 1,0|0,1 1,1', I: '0,1.9 .6,1.9|.3,1.9 .3,0|0,0 .6,0', J: '~.9,1.9 .9,.5 .6,0 .25,0 0,.42', K: '0,1.9 0,0|.9,1.9 0,.8|.3,1.1 1,0', L: '0,1.9 0,0 .9,0', M: '0,0 .12,1.9 .65,.66 1.18,1.9 1.3,0', N: '0,0 0,1.9 1,0 1,1.9',
    O: '~.55,1.9 .14,1.56 0,.95 .14,.33 .55,0 .96,.33 1.1,.95 .96,1.56 .55,1.9', P: '0,0 0,1.9 .65,1.85 .9,1.46 .65,1.05 0,.96', Q: '~.55,1.9 .14,1.56 0,.95 .14,.33 .55,0 .96,.33 1.1,.95 .96,1.56 .55,1.9|.65,.46 1.14,-.1', R: '0,0 0,1.9 .65,1.85 .9,1.46 .65,1.05 0,.96|.4,1 .95,0', S: '~.95,1.6 .6,1.9 .2,1.76 .14,1.28 .5,1.04 .86,.8 .9,.33 .55,0 .08,.24',
    T: '0,1.9 1.1,1.9|.55,1.9 .55,0', U: '~0,1.9 0,.55 .24,.06 .55,0 .86,.1 1,.55 1,1.9', V: '0,1.9 .55,0 1.1,1.9', W: '0,1.9 .35,0 .75,1.3 1.15,0 1.5,1.9', X: '0,1.9 1,0|1,1.9 0,0', Y: '0,1.9 .5,1 1,1.9|.5,1 .5,0', Z: '0,1.9 1,1.9 0,0 1,0',
    '0': '~.45,1.9 .08,1.4 .08,.5 .45,0 .82,.5 .82,1.4 .45,1.9', '1': '.1,1.5 .5,1.9 .5,0', '2': '~.04,1.5 .4,1.9 .84,1.7 .86,1.3 .5,.7 0,0|0,0 .9,0', '3': '~.04,1.74 .46,1.9 .82,1.6 .4,1.02 .86,.66 .78,.15 .4,0 0,.2', '4': '.66,0 .66,1.9 0,.6 .94,.6', '5': '.82,1.9 .1,1.9 .08,1.08|~.08,1.08 .52,1.22 .86,.76 .76,.16 .34,0 0,.2',
    '6': '~.76,1.8 .34,1.5 .05,.76 .2,.06 .58,0 .86,.38 .72,.9 .38,.94 .08,.62', '7': '0,1.9 .86,1.9 .28,0', '8': '~.45,1.02 .1,1.45 .45,1.9 .8,1.45 .45,1.02 .06,.52 .45,0 .84,.52 .45,1.02', '9': '~.8,1.28 .48,.96 .1,1.2 .14,1.7 .52,1.9 .8,1.66 .8,.86 .56,.2 .18,0',
    '.': '.14,.1 .2,.02 .12,0 .14,.1', ',': '~.2,.14 .22,0 .06,-.34', "'": '.26,2 .16,1.45', '?': '~0,1.5 .34,1.9 .78,1.66 .74,1.22 .4,.86 .38,.5|.37,.08 .4,0', '!': '.2,1.9 .18,.5|.17,.1 .18,0', '-': '.05,.6 .6,.6', ':': '.14,.8 .18,.72|.14,.1 .18,.02'};
  const catmull = (C, n = 6) => { const out = [C[0]]; for (let i = 0; i < C.length - 1; i++) { const a = C[Math.max(0, i - 1)], b = C[i], c = C[i + 1], d = C[Math.min(C.length - 1, i + 2)]; for (let k = 1; k <= n; k++) { const u = k / n, f = j => .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u); out.push([f(0), f(1)]); } } return out; };
  const straight = C => { const out = [C[0]]; for (let i = 1; i < C.length; i++) for (let k = 1; k <= 8; k++) out.push([0, 1].map(j => C[i - 1][j] + (C[i][j] - C[i - 1][j]) * k / 8)); return out; };
  const pts = str => str.split(' ').map(q => q.split(',').map(Number));
  const wordStrokes = word => {   // one word as strokes [[x, y]...] in x-height units, and its width
    const strokes = [], later = []; let x = 0, run = null; const end = () => { if (run) strokes.push(catmull(run, 5)); run = null; };
    for (const ch of word) {
      if (SMALL[ch]) { const [main, ...rest] = SMALL[ch].split('|'), P = pts(main); run = run || []; for (const [a, b] of P) { const q = [x + a, b], l = run[run.length - 1]; if (!l || Math.hypot(q[0] - l[0], q[1] - l[1]) > .12) run.push(q); } for (const m of rest) later.push(straight(pts(m).map(([a, b]) => [x + a, b]))); x += P[P.length - 1][0] - .04; }
      else { const g = TALL[ch]; if (!g) { x += .5; continue; } end(); let w = 0; for (let part of g.split('|')) { const round = part[0] === '~'; if (round) part = part.slice(1); const P = pts(part); w = Math.max(w, ...P.map(q => q[0])); strokes.push((round ? catmull : straight)(P.map(([a, b]) => [x + a, b]))); } x += w + .34; }
    }
    end(); return {strokes: [...strokes, ...later], width: x};
  };
  const FILLER = ['The rain has not stopped since evening.', 'I keep the window shut and the lamp low.', 'There is a thing I meant to say for years.', 'It was never the right day to say it,', 'so I am putting it on paper instead,', 'one line after another, without hurry.', 'The street is empty. The clock is slow.', 'Nobody will read this before morning.'];
  const page = (g, {x = .07, y = .75, z = .03, w = .215, d = .3, text = 'Tonight I am writing it all down.', before = FILLER, seed = 5, gap = .0122, size = .0034} = {}) => {   // for a writer facing +x: lines run towards +z, one below the other towards -x
    const zL = z - w / 2, xT = x + d / 2, Wp = 1280, Hp = Math.round(1280 * d / w), S = Wp / w, surf = y + .0022, x1 = xT - .034, room = (w - .036) / size;
    const wrap = str => { const lines = [[]]; let used = 0; for (const word of String(str).split(/\s+/).filter(Boolean)) { const q = wordStrokes(word); if (used + q.width > room && used) { lines.push([]); used = 0; } lines[lines.length - 1].push({q, at: used, k: Math.min(1, room / q.width)}); used += q.width + .85; } return lines; };
    const old = before.flatMap(wrap), now = wrap(text), all = [...old, ...now].slice(-Math.floor((d - .05) / gap)), firstNew = all.length - now.length;
    const P = []; let clock = 0, stroke = 0, startN = 0;   // [x, z, time (metres of travel), stroke]
    all.forEach((line, l) => { const base = x1 - l * gap; if (l === firstNew) startN = P.length; for (const {q, at, k} of line) for (const st of q.strokes) { stroke++; st.forEach(([a, b], i) => { const up = b * size * k * (.94 + .12 * hash(seed + stroke)), px = base + up + .00022 * noise((at + a) * .7 + l * 9), pz = zL + .018 + (at + a) * size * k + up * .24, last = P[P.length - 1]; if (l >= firstNew && last && P.length > startN) clock += Math.hypot(px - last[0], pz - last[1]) * (i ? 1 : .55) + (i ? 0 : .0022); P.push([px, pz, clock, stroke]); }); } });
    const total = clock || 1; startN = Math.min(Math.max(0, startN), P.length - 2);
    const [base] = layer(Wp, Hp, (c, W, H) => {
      paperTex(seed, hex(light))(c, W, H); const q = c.createRadialGradient(W / 2, H / 2, W * .3, W / 2, H / 2, H * .7); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(60,40,10,.14)'); c.fillStyle = q; c.fillRect(0, 0, W, H);
      c.strokeStyle = 'rgba(80,90,120,.14)'; c.lineWidth = 1.5; for (let i = 0; i < Math.floor((d - .04) / gap); i++) { const py = (xT - (x1 - i * gap)) * S + 2; c.beginPath(); c.moveTo(20, py); c.lineTo(W - 20, py); c.stroke(); }
    });
    const [ink, pen] = layer(Wp, Hp); let inked = 0, last = -1;   // ink is only ever added in the same order, so going back means starting again
    const [tex, re] = colour(Wp, Hp, (c, W, H, n = startN) => {
      if (n < inked) { pen.clearRect(0, 0, W, H); inked = 0; } pen.strokeStyle = hex('#14111c'); pen.lineCap = pen.lineJoin = 'round';
      for (let i = inked + 1; i <= n && i < P.length; i++) { const a = P[i - 1], b = P[i]; if (a[3] !== b[3]) continue; const dx = b[0] - a[0], dz = b[1] - a[1]; pen.lineWidth = .00057 * S * (1 + .65 * clamp(-dx / (Math.hypot(dx, dz) || 1))); pen.beginPath(); pen.moveTo((a[1] - zL) * S, (xT - a[0]) * S); pen.lineTo((b[1] - zL) * S, (xT - b[0]) * S); pen.stroke(); }
      inked = Math.max(0, n); c.drawImage(base, 0, 0); c.drawImage(ink, 0, 0);
    });
    tex.wrapS = tex.wrapT = T.ClampToEdgeWrapping;
    const geo = new T.PlaneGeometry(w, d, 44, 60); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position, u = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) { const px = p.getX(i), pz = p.getZ(i), a = px / w * 2, b = pz / d * 2; const wz = z + px, wx = x - pz; p.setXYZ(i, wx, surf - y + .007 * Math.max(0, a * b) ** 5 + .003 * Math.max(0, -a * -b) ** 8, wz); u.setXY(i, (wz - zL) / w, 1 - (xT - wx) / d); }
    geo.computeVertexNormals(); if (geo.attributes.normal.getY(0) < 0) { const k = geo.index.array; for (let i = 0; i < k.length; i += 3) [k[i], k[i + 1]] = [k[i + 1], k[i]]; geo.computeVertexNormals(); }
    const sheet = put(g, geo, new T.MeshStandardMaterial({map: tex, roughness: .86, side: T.DoubleSide}), 0, y, 0); sheet.castShadow = false;
    const shadow = contact(g, x, y - .0006, z, d * 1.12, w * 1.16, .35);
    const find = v => { if (v <= 0) return {i: startN, f: 0}; const time = v * total; let lo = startN, hi = P.length - 1; if (time >= P[hi][2]) return {i: hi, f: 0}; while (hi - lo > 1) { const m = (lo + hi) >> 1; P[m][2] <= time ? lo = m : hi = m; } return {i: lo, f: clamp((time - P[lo][2]) / Math.max(1e-9, P[lo + 1][2] - P[lo][2]))}; };
    const point = ({i, f}) => { const a = P[i], b = P[Math.min(P.length - 1, i + 1)], jump = a[3] !== b[3], k = jump ? smooth(f) : f; return V(mix(a[0], b[0], k), surf + .0004 + (jump ? Math.sin(Math.PI * f) * Math.min(.007, .0012 + Math.hypot(b[0] - a[0], b[1] - a[1]) * .25) : 0), mix(a[1], b[1], k)); };
    return {
      surface: surf, center: V(x, surf, z), mesh: sheet, shadow, lines: now.length,
      at: v => point(find(v)),   // where the nib is when v (0..1) of the text is written; draws nothing
      write(v) { const q = find(v); if (q.i !== last) { last = q.i; re(q.i); } return point(q); }};   // the same, and the ink up to there
  };

  /* ---------- camera: one continuous eased move through the views ---------- */
  const path = (camera, poses, views, {avoid = [], minZ = -1.1, speed = .057, dip = []} = {}) => {   // poses: {name: {aim, pos, fov, ap, focus} or t => the same}. views: [{at, cam}]. speed: most metres a frame (30 fps) while travelling
    const own = views && views.length, D = o.dur || 8;
    let list = (own ? [...views] : [{at: 0, cam: Object.keys(poses)[0]}, {at: D * .55, cam: 'close' in poses ? 'close' : Object.keys(poses)[1]}]).filter(v => poses[v.cam]).sort((a, b) => a.at - b.at); if (!list.length) list = [{at: 0, cam: Object.keys(poses)[0]}];
    const spans = list.map(v => [v.at, v.at]), dips = [];
    const local = (i, t) => { const v = list[i], p = typeof poses[v.cam] === 'function' ? poses[v.cam](t) : poses[v.cam], aim = V3(p.aim), off = V3(p.pos).sub(aim), age = Math.max(0, t - (i ? spans[i][0] : 0)), r = off.length(), k = 1 - Math.exp(-age / 7); return {aim, roll: p.roll || 0, sharp: p.focus ? V3(p.focus) : aim.clone(), r: r * (1 - (p.push ?? .085) * k - .0016 * age), az: Math.atan2(off.x, off.z) + (i % 2 ? -1 : 1) * ((p.swing ?? .075) * k + .002 * age) + .006 * noise(t * .31 + i), el: Math.asin(off.y / r) + .004 * noise(t * .27 + 9 + i), fov: p.fov, ap: p.ap ?? 6}; };
    const turn = (a, b) => { const d = b - a; return d - Math.round(d / (2 * Math.PI)) * 2 * Math.PI; };
    const blend = (s, n, k) => { const arc = Math.sin(Math.PI * k), far = s.aim.distanceTo(n.aim); return {aim: s.aim.clone().lerp(n.aim, k), sharp: s.sharp.clone().lerp(n.sharp, k), r: Math.exp(mix(Math.log(s.r), Math.log(n.r), k)) * (1 + far * .35 * arc), az: s.az + turn(s.az, n.az) * k, el: mix(s.el, n.el, k) + .06 * arc, roll: mix(s.roll, n.roll, k), fov: mix(s.fov, n.fov, k), ap: mix(s.ap, n.ap, k)}; };
    const where = s => { const c = Math.cos(s.el); return V(s.aim.x + Math.sin(s.az) * c * s.r, s.aim.y + Math.sin(s.el) * s.r, s.aim.z + Math.cos(s.az) * c * s.r); };
    for (let i = 1; i < list.length; i++) {   // fly if it can be done slowly enough in the time there is, else go through dark
      const at = list[i].at, gapA = at - list[i - 1].at, gapB = i + 1 < list.length ? list[i + 1].at - at : 99, a = local(i - 1, at), b = local(i, at); let prev = where(a), rate = 0; for (let k = 1; k <= 40; k++) { const q = where(blend(a, b, k / 40)); rate = Math.max(rate, q.distanceTo(prev) * 40); prev = q; }
      const need = rate * 1.875 / (speed * 30), room = own ? 2 * Math.min(gapA * .48, gapB * .48) : Math.max(0, D - .8), T2 = own ? Math.max(1.8, need) : room;
      if (!dip.some(x => Math.abs(x - at) < .6) && need <= (own ? Math.min(room, 3.6) : room) && Math.abs(turn(a.az, b.az)) < 1.9) spans[i] = own ? [at - Math.min(T2, room) / 2, at + Math.min(T2, room) / 2] : [.6, D - .2];
      else dips[i] = Math.max(.2, Math.min(.45, gapA * .45, gapB * .45));
    }
    const shot = t => { let s = local(0, t); const w = [1, ...list.slice(1).map(() => 0)]; let dim = 1;
      for (let i = 1; i < list.length; i++) { let k; if (dips[i]) { const u = (t - list[i].at) / dips[i]; if (Math.abs(u) < 1) dim = Math.min(dim, smooth(Math.abs(u))); if (u < 0) { if (u > -1) s.r *= 1 - .06 * smooth(1 + u); continue; } const n = local(i, t); n.r *= 1 + .07 * (1 - smooth(Math.min(1, u))); s = n; k = 1; } else { k = clamp((t - spans[i][0]) / (spans[i][1] - spans[i][0])); k = k * k * k * (k * (k * 6 - 15) + 10); if (!k) continue; s = blend(s, local(i, t), k); } for (let j = 0; j < i; j++) w[j] *= 1 - k; w[i] += k; }
      return {s, w, dim}; };
    const apply = t => { const {s, w, dim} = shot(t), p = where(s);
      for (const [center, radius] of avoid) { const d = p.clone().sub(center), l = d.length(), soft = radius * 1.35; if (l < soft) { const k = 1 - l / soft, nl = l + (radius - l * radius / soft) * k; p.copy(center).addScaledVector(d.normalize(), Math.max(nl, l)); p.y += (radius * .35) * k * k; } }
      if (p.z < minZ) p.z = minZ; camera.position.copy(p); camera.lookAt(s.aim); if (s.roll) camera.rotateZ(s.roll); camera.fov = s.fov; camera.updateProjectionMatrix(); camera.userData.focus = p.distanceTo(s.sharp); camera.userData.aperture = s.ap; camera.userData.dim = dim;
      const by = {}; list.forEach((v, i) => by[v.cam] = (by[v.cam] || 0) + w[i]); return by; };
    apply.views = list; apply.spans = spans; apply.dips = dips; return apply;
  };

  return {T, o, mono, col, hex, warm, accent: acc0, light, dark, mat, wood, cloth, paper, brass, iron, colour, data, group, box, contact, glow, put, rbox, merge, tube, planar, at, net, lathe, smin, smax, ell, stick, ik, noise, hash, smooth, clamp, ss, mix, V,
    world, room, windowNight, curtain, rod, desk, chair, bookcase, books, shelf, lamp, candle, flame, inkwell, papers, balls, paperBall, ballGeometry, ballMaterial, fold, picture, rug, dust, moonlight, fill, figure, page, path, tick, wordStrokes, paperTex, V3, run: t => tick.forEach(f => f(t))};
};

/* ---------- renderer and the film look ---------- */
const VERT = 'varying vec2 v; void main(){v=uv; gl_Position=vec4(position.xy,0.,1.);}';
const LOOK = {};
const studio = (W, H) => {
  const gl = document.createElement('canvas'), R = new T.WebGLRenderer({canvas: gl, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.NoToneMapping;
  const main = new T.WebGLRenderTarget(W, H, {type: T.HalfFloatType, samples: 2}); main.depthTexture = new T.DepthTexture(W, H); main.depthTexture.type = T.UnsignedIntType;
  const small = () => new T.WebGLRenderTarget(W >> 2, H >> 2, {type: T.HalfFloatType, depthBuffer: false}), a = small(), b = small();
  const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), sc = new T.Scene(), quad = new T.Mesh(new T.PlaneGeometry(2, 2)); sc.add(quad);
  const sh = (frag, uniforms) => new T.ShaderMaterial({vertexShader: VERT, fragmentShader: 'precision highp float; varying vec2 v;\n' + frag, uniforms, depthTest: false, depthWrite: false});
  const bright = sh('uniform sampler2D s; uniform vec2 px; void main(){vec3 c=vec3(0.); for(int i=-1;i<=2;i++)for(int j=-1;j<=2;j++) c+=texture2D(s,v+vec2(float(i)-.5,float(j)-.5)*px).rgb; c/=16.; float l=max(max(c.r,c.g),c.b); gl_FragColor=vec4(min(c*smoothstep(.85,2.2,l),vec3(5.)),1.);}', {s: {value: main.texture}, px: {value: new T.Vector2(1 / W, 1 / H)}});
  const blur = sh('uniform sampler2D s; uniform vec2 d; void main(){vec3 c=vec3(0.); float t=0.; for(int i=-8;i<=8;i++){float w=exp(-float(i*i)/24.); c+=texture2D(s,v+d*float(i)).rgb*w; t+=w;} gl_FragColor=vec4(c/t,1.);}', {s: {value: null}, d: {value: new T.Vector2()}});
  const fin = sh(`uniform sampler2D s, z, bloom; uniform vec2 px; uniform float focus, aperture, near, far, seed, expo, mono; uniform vec3 tint;
    float dist(vec2 u){float d=texture2D(z,u).x; return near*far/(far-d*(far-near));}
    float coc(float d){return clamp(abs(1.-focus/d)*aperture*px.y*1920., 0., 26.*px.y*1920.);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    vec3 aces(vec3 c){c*=.6; c=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*c; c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.432951)+.238081); return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*c,0.,1.);}
    void main(){
      float d=dist(v), r=coc(d); vec3 c=texture2D(s,v).rgb; float tot=1.;
      float reach=r; for(int i=0;i<8;i++){float a=float(i)*.785; vec2 q=v+vec2(cos(a),sin(a))*px*14.; float dq=dist(q); if(dq<d) reach=max(reach,min(coc(dq),14.));}
      if(reach>.8){ float rot=h(v*1000.)*6.283; for(int i=1;i<32;i++){ float rr=sqrt(float(i)/32.)*reach, a=float(i)*2.39996+rot; vec2 q=v+vec2(cos(a),sin(a))*rr*px; float dq=dist(q), cq=coc(dq); if(dq>d) cq=min(cq,r*1.5); float w=smoothstep(rr-1.5,rr+1.,cq); c+=mix(c/tot, min(texture2D(s,q).rgb,vec3(12.)), w); tot+=1.; } c/=tot; }
      c+=texture2D(bloom,v).rgb*.34*tint;
      vec2 q=(v-.5)*vec2(1.,1.15); float vg=1.-.62*smoothstep(.28,.86,length(q)); c*=vg*expo; c*=1.-.22*smoothstep(.72,1.,v.y);
      c=aces(c); c=pow(c, vec3(1./2.2));
      c=mix(c, c*c*(3.-2.*c), .18); float l=dot(c,vec3(.2126,.7152,.0722));
      if(mono<.5){ c=mix(c, c*vec3(.93,.98,1.1), (1.-smoothstep(0.,.5,l))*.6); }
      c+= (h(gl_FragCoord.xy+seed*137.)-.5)*.034*(1.-l*.6);
      c=max(c,0.)*.985+.008;
      gl_FragColor=vec4(c,1.);
    }`, {s: {value: main.texture}, z: {value: main.depthTexture}, bloom: {value: a.texture}, px: {value: new T.Vector2(1 / W, 1 / H)}, focus: {value: 3}, aperture: {value: 6}, near: {value: .03}, far: {value: 60}, seed: {value: 0}, expo: {value: 1.3}, mono: {value: 0}, tint: {value: new T.Color(1, 1, 1)}});
  const pass = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(sc, cam); };
  return {gl, R, warm(scene, camera) { R.setRenderTarget(main); R.compile(scene, camera); }, render(scene, camera, t, o) {
    R.setRenderTarget(main); R.render(scene, camera);
    pass(bright, a); blur.uniforms.s.value = a.texture; blur.uniforms.d.value.set(5 / W, 0); pass(blur, b); blur.uniforms.s.value = b.texture; blur.uniforms.d.value.set(0, 5 / H); pass(blur, a);
    const u = fin.uniforms; u.focus.value = camera.userData.focus || 3; u.aperture.value = camera.userData.aperture ?? 6; u.near.value = camera.near; u.far.value = camera.far; u.seed.value = (Math.round(t * 30) % 97) / 97; u.expo.value = (scene.userData.exposure || 1.3) * (camera.userData.dim ?? 1); u.mono.value = o.mono ? 1 : 0; pass(fin, null);
  }};
};
window.scene = (canvas, name, o = {}) => {
  const W = canvas.width, H = canvas.height, st = LOOK[W + 'x' + H] = LOOK[W + 'x' + H] || studio(W, H), pic = canvas.getContext('2d'), maker = window.SCENES[name];
  if (!maker) throw new Error('no scene called ' + name);
  const k = make(o), w = maker(k, o), dur = o.dur || 10; w.camera.aspect = W / H; w.camera.updateProjectionMatrix();
  st.R.debug.checkShaderErrors = !!o.debug; k.run(0); w.tick(0, 0); st.warm(w.scene, w.camera);
  const draw = t => { t = Math.max(0, t || 0); k.run(t); w.tick(t, clamp(t / dur)); w.scene.updateMatrixWorld(); st.render(w.scene, w.camera, t, o); pic.drawImage(st.gl, 0, 0, W, H); };
  draw.world = w; draw.renderer = st.R; return draw;
};

window.SCENE_KIT = {make, ik, noise, hash, smooth, clamp, rbox, merge, tube, planar, HANDS,
  help: 'SCENES.name = (k, o) => { const {scene, camera} = k.world(); k.room(scene, {win}); k.windowNight(scene, win); k.moonlight(scene); k.put(scene, geometry, material, x, y, z); const view = k.path(camera, {wide: {aim, pos, fov, ap}}, o.views); return {scene, camera, tick(t) { view(t); }}; }; Also: ' + 'curtain, chair, bookcase, books, lamp, candle, papers, balls, picture, rug, dust, fill, page. A look from the library comes before any scene built with this kit; k.figure is a doll and the last resort.'};

/* ---------- the writer at a desk, at night ---------- */
window.SCENES = window.SCENES || {};
window.SCENES.writer = (k, o) => {
  const {T, V, smooth, mix, clamp, noise, ss} = k, {scene, camera} = k.world();
  const weather = o.weather || 'rain', win = {x: -.56, y: 1.30, w: 1.02, h: .96, z: -1.3, weather}, side = {z: -.02, y: 1.30, w: .98, h: .96};
  k.room(scene, {win, x0: -2.15, right: {x: 1.25, z1: .72, win: side}}); k.windowNight(scene, {...win, moon: [-1.40, 1.62, -4], street: [-1.27, 1.12, -2.7]}); k.moonlight(scene);
  const turned = k.group(scene, 0, 0, 0, -Math.PI / 2); k.windowNight(turned, {x: side.z, y: side.y, w: side.w, h: side.h, z: -1.25, weather, moon: [side.z - .42, 1.66, -4], street: [side.z + .24, 1.16, -2.6]});
  k.rod(scene, -.56, 1.91, -1.18, 1.62); k.curtain(scene, {x: -1.19, top: 1.9, bottom: .2, w: .34, z: -1.19, side: -1}); k.curtain(scene, {x: .09, top: 1.9, bottom: .2, w: .32, z: -1.19, side: 1});
  k.bookcase(scene, {x: -1.74, z: -1.14, w: .72, h: 1.62}); k.shelf(scene, {x: .72, y: 1.18, w: .62}); k.picture(scene, {x: .66, y: 1.62, w: .26, h: .33, tilt: -.015});
  k.rug(scene, {x: -.22, z: .08, w: 1.55, d: 1.25, yaw: .06});
  const d = k.desk(scene, {x0: -.17, x1: .66, z0: -.82, z1: .42});
  k.chair(scene, {x: -.56, z: .03, yaw: Math.PI / 2, seat: .475, color: '#6a4630'});
  const lamp = k.lamp(scene, {x: .30, y: d.h, z: -.27, power: 1.25}), flameG = lamp.g.children.find(c => c.isGroup);
  k.books(scene, {x: .5, y: d.h, z: -.6, n: 4, yaw: .35, seed: 3}); k.candle(scene, {x: .5, y: d.h + .136, z: -.6, h: .09, lit: false});
  k.inkwell(scene, {x: .24, y: d.h, z: .24}); k.papers(scene, {x: .43, y: d.h, z: .17, n: 11, w: .2, d: .25, yaw: .25}); k.books(scene, {x: .06, y: d.h, z: -.55, n: 2, yaw: -.3, seed: 11});
  // the places where balls lie, in the order they appear: [x, y, z, size]
  const PLACES = [[.53, d.h, -.06, .032], [.14, d.h, -.37, .03], [-.2, 0, -.62, .042], [.45, d.h, -.15, .028], [-.08, d.h, -.27, .028], [.40, d.h, -.05, .029], [-.78, 0, -.30, .046], [.62, d.h, -.30, .032], [.61, d.h, .31, .029], [.42, 0, .02, .045], [.06, 0, .55, .047], [-.30, 0, .46, .05]];
  const heap = PLACES.map((q, i) => k.paperBall(scene, q[0], q[1], q[2], q[3], i + 1));
  const ballsAt = [...(o.ballsAt || [])].sort((a, b) => a.at - b.at), nBalls = t => Math.max(0, Math.min(12, ballsAt.reduce((n, e) => (t >= e.at ? e.n : n), o.balls ?? (ballsAt.length ? ballsAt[0].n : 8))));
  k.dust(scene, {x: .1, y: 1.08, z: -.1, rx: .65, ry: .42, rz: .5});
  const fills = [
    k.fill(scene, 'warm', .085, .07, .93, .09, 1.6),     // lamp light coming back up off the page
    k.fill(scene, 'warm', 2.6, .15, .5, .85, 2.6),      // the lamp's pool on the floor and its bounce under the desk
    k.fill(scene, 'warm', 1.0, .3, 1.45, -.9, 2.8)];     // and on the wall: the writer stands out against it
  k.fill(scene, '#8fa6d8', 1.1, -1.05, 1.6, -.7, 2.6); k.fill(scene, 'warm', .3, .22, .3, .12, 1.3); k.fill(scene, 'warm', .2, .84, 1.02, .2, .9);   // the night on the writer's back
  const rim = new T.DirectionalLight(k.col('#8fa6d8'), 2.6); rim.position.set(-2.4, 1.25, -.7); rim.target.position.set(-.3, .5, .1); scene.add(rim, rim.target);   // a thin cool edge on chair, legs and back
  const fig = k.figure(scene, {hair: o.hair || 'bun', top: o.top || 'sweater', color: o.cloth || (k.mono ? '#5e5e63' : '#3d5a64'), trousers: '#444857'});

  // what happens, and when
  const dur = o.dur || 12, views = [...(o.views || [])].sort((a, b) => a.at - b.at), moments = [...(o.moment || [])].filter(m => ['crumple', 'stop', 'lean', 'lampdim'].includes(m.do)).sort((a, b) => a.at - b.at);
  const first = names => { const m = moments.find(q => names.includes(q.do)); return m ? m.at : 1e9; }, halt = first(['stop', 'lean', 'crumple']), leanAt = first(['lean']), crumpleAt = first(['crumple']), dimAt = first(['lampdim']);
  const from = o.write?.from ?? 0, to = Math.max(from + .5, o.write?.to ?? dur);
  const onPage = t => views.some((v, i) => (v.cam === 'close' || v.cam === 'over') && t > v.at - 1 && t < (i + 1 < views.length ? views[i + 1].at + .4 : 1e9));
  const thinks = []; { const L = 3.1; let t = views.length ? 2.2 : Math.min(3.2, dur * .25); while (t < dur + 20 && thinks.length < 12) { let free = !(o.write && t + L > from - .3 && t < to) && t + L < halt; for (let u = t; u <= t + L; u += .2) if (onPage(u)) free = false; if (free) { thinks.push([t, t + L]); t += L + 5.5; } else t += .4; } }
  const writing = t => { let w = t; for (const [a, b] of thinks) w -= Math.max(0, Math.min(t, b) - a); return w; };
  const done = t => clamp((writing(Math.min(t, to, halt)) - writing(from)) / Math.max(.3, writing(to) - writing(from)));
  const think = t => { for (const [a, b] of thinks) if (t > a - .1 && t < b + .1) return {lift: smooth((t - a) / .35) * smooth((b - t) / .4), look: smooth((t - a - .2) / .8) * smooth((b - .15 - t) / .75), age: t - a}; return {lift: 0, look: 0, age: 0}; };
  const page = k.page(scene, {x: .075, y: d.h, z: .025, text: o.text || undefined, before: o.before || undefined});
  const around = (t, half, n) => { const v = V(0, 0, 0); for (let i = -n; i <= n; i++) { const q = page.at(done(Math.max(0, t + i * half / n))); v.add(q); } return v.multiplyScalar(1 / (2 * n + 1)); };

  // the sheet the writer may crumple: the same mesh folds up into a ball, is thrown, and lands on the floor
  const flatP = page.mesh.geometry.attributes.position.array.slice(), uv = page.mesh.geometry.attributes.uv, R0 = .034;
  const ball = k.put(scene, k.ballGeometry(3), k.ballMaterial()); ball.scale.setScalar(R0); ball.visible = false;
  const floorAt = V(-.1, .032, .56), restAt = V(.27, .032, -.24), ballShadow = k.contact(scene, floorAt.x, 0, floorAt.z, .15, .15, .8);
  if (crumpleAt < 1e9) fig.ready('grab', true);
  const GRAB = V(.085, d.h + .05, .0), LIFT = V(.0, 1.02, -.01);
  const crumple = a => {   // a = seconds since the moment began; moves the sheet and the ball, returns where the left hand is
    const k2 = smooth((a - .55) / .85), p = page.mesh.geometry.attributes.position, c = V(.085, d.h + .034 - d.h, .0);
    const carried = a < 1.45 ? GRAB : GRAB.clone().lerp(LIFT, smooth((a - 1.45) / .45));
    if (k2 > 0 && k2 < 1) for (let i = 0; i < p.count; i++) { const u = uv.getX(i), v = uv.getY(i), th = u * Math.PI * 1.9 + v * 2.3, ph = (v * .9 + .05) * Math.PI, wr = 1 + .45 * noise(u * 9 + v * 4) + .25 * noise(u * 21 - v * 17), e = smooth(clamp(k2 * 1.5 - .5 * Math.max(Math.abs(u - .5), Math.abs(v - .5)) * 2)); const tx = c.x + Math.sin(ph) * Math.cos(th) * R0 * wr, ty = c.y + Math.cos(ph) * R0 * wr * .8, tz = c.z + Math.sin(ph) * Math.sin(th) * R0 * wr, crease = Math.sin(Math.PI * e) * .016 * noise(u * 13 + v * 11); p.setXYZ(i, mix(flatP[i * 3], tx, e), Math.max(flatP[i * 3 + 1], mix(flatP[i * 3 + 1], ty, e) + Math.abs(crease)), mix(flatP[i * 3 + 2], tz, e)); }
    else p.array.set(flatP);
    p.needsUpdate = true; page.mesh.geometry.computeVertexNormals(); page.mesh.visible = a < 1.4; page.shadow.visible = a < .9; ball.visible = a >= 1.4;
    const rel = 2.05, fly = clamp((a - rel) / .62);
    if (a < rel) ball.position.copy(carried); else if (fly < 1) ball.position.set(mix(LIFT.x, floorAt.x, fly), LIFT.y + .42 * fly - 1.408 * fly * fly, mix(LIFT.z, floorAt.z, Math.pow(fly, .6))); else { const b = a - rel - .62, roll = 1 - Math.exp(-b * 2.1); ball.position.set(mix(floorAt.x, restAt.x, roll), floorAt.y + .06 * Math.abs(Math.sin(b * 10)) * Math.exp(-b * 4.5), mix(floorAt.z, restAt.z, roll)); }   // it bounces and rolls back under the desk
    const gone = ball.position.distanceTo(floorAt); ball.rotation.set(Math.min(1, Math.max(0, a - rel)) * 7 - gone * 24, .5, gone * 14); ballShadow.visible = a > rel + .55; ballShadow.position.set(ball.position.x, ballShadow.position.y, ball.position.z);
    return carried;
  };

  const HEAD = V(-.34, 1.2, .0);
  const poses = {
    wide: {aim: [-.19, 1.14, -.1], pos: [1.62, 1.72, 5.12], fov: 24.6, ap: 4, push: .05, swing: .045},
    over: t => { const n = around(t, 1.6, 8); return {roll: .3, aim: [.085, .775, mix(.01, n.z, .25)], pos: [-.36, 1.60, -.22], fov: 29, ap: 6, push: .05, swing: -.04}; },
    close: t => { const n = around(t, 1.2, 8); return {roll: 1.18, aim: [n.x - .01, n.y + .02, n.z - .046], pos: [n.x + .06, n.y + .56, n.z - .37], fov: 34, ap: 9, push: .07, swing: .09}; },
    back: {aim: [.38, 1.10, -.09], pos: [-1.44, 1.53, -.10], fov: 40, ap: 5, focus: [-.34, 1.15, 0], push: .1, swing: .045},
    desk: {aim: [.10, .86, -.16], pos: [.98, .98, .30], fov: 34, ap: 22, focus: [.12, .78, 0], push: .09, swing: .07},
    face: {aim: [-.29, 1.165, .02], pos: [.78, 1.17, .52], fov: 26, ap: 13, push: .08, swing: .09},
    window: {aim: [-.62, 1.30, -1.3], pos: [-.30, 1.50, .42], fov: 40, ap: 3, push: .12, swing: .06}
  };
  const view = k.path(camera, poses, o.views, {dip: ballsAt.map(e => e.at), avoid: [[HEAD, .29], [V(.30, 1.02, -.27), .2], [V(-.42, .95, .05), .3]]});

  if (o.empty) fig.g.visible = false;   // the room, the lamp and the pages without the doll-like figure
  const probe = {fig, page, done, thinks, view, HEAD, ball};   // for tests
  return {scene, camera, probe, tick(t) {
    const count = nBalls(t); heap.forEach((q, i) => { q.visible = i < count; });
    const on = view(t), th = think(t), nib = page.write(done(t)), easy = around(t, .2, 3);
    const still = smooth((t - halt) / .55), lean = smooth((t - leanAt) / 1.3), dim = smooth((t - dimAt) / 1.8), ca = t - crumpleAt;
    const writingOn = (1 - th.lift) * (1 - still);
    const pen = nib.clone(), hold = easy.clone().setY(page.surface + .0004);   // the hand travels smoothly, the nib moves inside the fingers
    const restP = V(nib.x - .004, nib.y + .032 + .004 * Math.sin(t * 2.2), nib.z + .012), tap = th.age > 1.2 && th.age < 2 ? .006 * Math.abs(Math.sin((th.age - 1.2) * 11)) : 0;
    let to = hold.lerp(restP, th.lift); to.y += tap * th.lift; let tip = pen.lerp(restP, th.lift); tip.y += tap * th.lift;
    const up = V(.035, d.h + .06, .085); to.lerp(up, still); tip.lerp(up, still);
    let left = V(.07, d.h + .0035, -.25 - .1 * (on.close || 0)), grip = 'rest', leftYaw = -.42, leftElbow = [.95, -.22, -.1];
    if (lean > 0) { const a = V(-.27, .675, .15), over = .13 * Math.sin(Math.PI * lean); to.lerp(a, lean).y += over; tip.lerp(a, lean).y += over; left.lerp(V(-.27, .672, -.09), lean).y += over; }   // hands come back into the lap, over the desk edge
    if (ca >= 0) {
      const aside = V(-.02, d.h + .075, .2), go = smooth(ca / .5); to.lerp(aside, go); tip.copy(to);
      const carried = crumple(ca), reach = smooth(ca / .55), back = smooth((ca - 2.2) / .8), lift = smooth((ca - 2.05) / .12);
      const hold2 = carried.clone(); if (ca > 2.05) hold2.lerp(V(.04, 1.0, .12), lift);
      left.lerp(hold2, reach).lerp(V(.05, d.h + .0035, -.2), back); if (ca > .35 && ca < 2.35) { grip = 'grab'; leftYaw = -.2; leftElbow = [.9, -.5, -.1]; }
    } else { page.mesh.visible = page.shadow.visible = true; ball.visible = ballShadow.visible = false; if (page.folded) { page.mesh.geometry.attributes.position.array.set(flatP); page.mesh.geometry.attributes.position.needsUpdate = true; page.mesh.geometry.computeVertexNormals(); } }
    page.folded = ca >= 0;
    const away = clamp((on.face || 0) + (on.back || 0) + (on.desk || 0));
    const toWin = 1 - away;
    const headUp = still * (1 - (ca >= 0 ? 1 : 0));
    const hy = th.look * mix(-.12, 1.22, toWin) + (ca >= 0 ? .1 * Math.sin(Math.min(Math.PI, ca)) : 0), hp = mix(mix(.50 - .14 * (on.face || 0) + (nib.x - .07) * -.6 + .012 * noise(t * .8) * (1 - still), mix(-.2, -.1, toWin), th.look), lean ? -.02 : .02, headUp);
    probe.last = fig.set(t, {at: [-.54, .565, .025], yaw: Math.PI / 2, lean: mix(mix(.25 - .08 * th.look, .13, headUp), -.22, lean), twist: (.02 + .16 * th.look * toWin - (nib.z - .03) * .25) * (1 - still), breath: 1 - .7 * headUp,
      head: {yaw: (hy + (1 - th.look) * -(nib.z - .02) * .7 * writingOn), pitch: hp, roll: (.05 * (1 - th.look) - .07 * th.look) * (1 - still), eyes: -(nib.z - .02) * 8 * writingOn},
      right: {grip: 'pen', to, nib: tip, elbow: [-.8, -.2, -.45]}, left: {grip, to: left, yaw: leftYaw, elbow: leftElbow}, feet: [[-.07, .012, .15], [-.1, .012, -.11]]});
    const low = 1 - .72 * dim; lamp.light.intensity *= low; flameG.scale.setScalar(1.15 * (1 - .45 * dim)); fills[0].intensity = .085 * low; fills[1].intensity = 2.6 * low; fills[2].intensity = 1.0 * low;
    scene.userData.exposure = 1.55 + .3 * (on.wide || 0) + .15 * (on.face || 0) + .18 * (on.window || 0) + .2 * (on.back || 0) - .1 * (on.desk || 0) - .55 * (on.close || 0) - .34 * (on.over || 0);
  }};
};

/* ---------- a crumpled letter that opens on the same desk ---------- */
window.SCENES.letter = (k, o) => {
  const {T, V, smooth, mix, clamp, noise, hash, V3} = k, {scene, camera} = k.world();
  const win = {x: -.56, y: 1.30, w: 1.02, h: .96, z: -1.3, weather: o.weather || 'rain'};
  k.room(scene, {win, x0: -2.15}); k.windowNight(scene, {...win, moon: [-1.40, 1.62, -4], street: [-1.27, 1.12, -2.7]}); k.moonlight(scene);
  k.curtain(scene, {x: -1.19, top: 1.9, bottom: .2, w: .34, z: -1.19, side: -1}); k.curtain(scene, {x: .09, top: 1.9, bottom: .2, w: .32, z: -1.19, side: 1});
  const d = k.desk(scene, {x0: -.17, x1: .66, z0: -.82, z1: .42});
  k.chair(scene, {x: -.52, z: .42, yaw: Math.PI / 2 - .35, seat: .475, color: '#6a4630'});
  const lamp = k.lamp(scene, {x: .235, y: d.h, z: -.20, power: 1.15}), flameG = lamp.g.children.find(c => c.isGroup);
  k.books(scene, {x: -.06, y: d.h, z: -.34, n: 2, yaw: -.3, seed: 11}); k.inkwell(scene, {x: -.065, y: d.h, z: -.12});
  k.paperBall(scene, .27, d.h, .17, .027, 2);
  k.balls(scene, [[-.20, .80, .05], [-.52, .86, .046], [-.16, .34, .044], [-.60, .22, .045], [.22, .52, .042], [-.80, .66, .04], [.02, .08, .05]]);
  k.dust(scene, {x: .1, y: 1.0, z: -.05, rx: .4, ry: .28, rz: .35});
  k.fill(scene, 'warm', .5, -.02, .5, 1.02, 2.0); k.fill(scene, 'warm', .25, .45, .28, .75, 1.8); k.fill(scene, '#8fa6d8', .5, -.9, 1.3, -.4, 2.4);
  const rim = new T.DirectionalLight(k.col('#8fa6d8'), 1.2); rim.position.set(-2.0, 1.0, -1.0); rim.target.position.set(-.3, .1, .7); scene.add(rim, rim.target);

  // the sheet: a ball, then half open, then flat with the creases still in it
  const W = .20, D = .29, C = V(.085, d.h, .085), R0 = .044, NX = 132, NY = 190;
  const text = String(o.text || 'Some words are worth keeping.');
  const size = .0076, room = (W - .034) / size, words = text.split(/\s+/).filter(Boolean).map(word => k.wordStrokes(word)), raw = text.split(/\s+/).filter(Boolean), GAP = .85;
  const span = (a, b) => words.slice(a, b).reduce((w, q) => w + q.width + GAP, -GAP), total = span(0, words.length);
  const split = L => {   // the L lines of most nearly equal length; a comma or stop near a break is worth taking, a word alone is not
    const memo = new Map(), go = (a, left) => { const key = a + ':' + left; if (memo.has(key)) return memo.get(key); let best = null;
      for (let b = left === 1 ? words.length : a + 1; b <= words.length - left + 1; b++) { const len = span(a, b), rest = left === 1 ? {c: 0, cut: []} : go(b, left - 1); if (!rest) continue; let c = rest.c + (len - total / L) ** 2; if (len > room) c += 1e4 + len; if (b - a < 2 && words.length >= 2 * L) c += 500; if (b < words.length) c -= /[,;:.?!]$/.test(raw[b - 1]) ? 30 : 0; if (!best || c < best.c) best = {c, cut: [b, ...rest.cut]}; }
      memo.set(key, best); return best; };
    let a = 0; return (go(0, L) || {cut: [words.length]}).cut.map(b => { let used = 0; const line = words.slice(a, b).map(q => { const w = {q, at: used}; used += q.width + GAP; return w; }); a = b; return line; });
  };
  const comma = raw.findIndex((w, i) => i > 0 && i < raw.length - 2 && /[,;:]$/.test(w) && Math.abs(span(0, i + 1) / total - .5) < .22);
  const L = Math.max(1, Math.min(Math.ceil(total / room), Math.floor(words.length / 2) || 1), comma > 0 && total > room * .6 ? 2 : 1), lines = split(L);
  const widest = Math.max(1, ...lines.map(l => l.length ? l[l.length - 1].at + l[l.length - 1].q.width : 1)), fit = Math.min(1, room / widest), S = 1280 / W;
  const [tex] = k.colour(1280, Math.round(1280 * D / W), (c, cw, ch) => {
    k.paperTex(21, k.hex(k.light))(c, cw, ch); c.strokeStyle = k.hex('#14111c'); c.lineCap = c.lineJoin = 'round'; c.lineWidth = .00085 * S * Math.max(.6, fit);
    const sz = size * fit * S, step = sz * 3.7, top = ch * .25 - (lines.length - 1) * step / 2 + sz * .6;
    lines.forEach((line, l) => { const last = line[line.length - 1]; if (!last) return; const x0 = cw / 2 - (last.at + last.q.width) * sz / 2; for (const {q, at} of line) for (const st of q.strokes) { c.beginPath(); st.forEach(([a, b], i) => { const x = x0 + (at + a) * sz + b * sz * .22, y = top + l * step - b * sz + noise((at + a) * .7 + l * 9) * sz * .07; i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); } });
  });
  // creases: flat facets between random heights on a jittered grid
  const GX = 4, GY = 5, knot = (i, j, s) => hash(i * 17.3 + j * 31.7 + s) - .5;
  const facet = (u, v, s) => { const x = u * GX, y = v * GY, i = Math.min(GX - 1, Math.floor(x)), j = Math.min(GY - 1, Math.floor(y)), a = x - i, b = y - j, h = (p, q) => knot(p, q, s), dg = (i + j) % 2;
    if (dg) return a + b < 1 ? h(i, j) * (1 - a - b) + h(i + 1, j) * a + h(i, j + 1) * b : h(i + 1, j + 1) * (a + b - 1) + h(i, j + 1) * (1 - a) + h(i + 1, j) * (1 - b);
    return a > b ? h(i, j) * (1 - a) + h(i + 1, j) * (a - b) + h(i + 1, j + 1) * b : h(i, j) * (1 - b) + h(i, j + 1) * (b - a) + h(i + 1, j + 1) * a; };
  const geo = new T.PlaneGeometry(W, D, NX, NY), P = geo.attributes.position, U = geo.attributes.uv, n = P.count;
  const ballP = new Float32Array(n * 3), halfP = new Float32Array(n * 3), edge = new Float32Array(n), F1 = new Float32Array(n), F2 = new Float32Array(n), depth = new Float32Array(n), shade = new Float32Array(n * 3).fill(1);
  for (let i = 0; i < n; i++) {
    const u = U.getX(i), v = U.getY(i), x = (u - .5) * W, z = (.5 - v) * D;
    edge[i] = Math.max(Math.abs(u - .5), Math.abs(v - .5)) * 2; const uu = clamp(u + .09 * noise(v * 6 + u * 2)), vv = clamp(v + .07 * noise(u * 5 - v * 3 + 7)); F1[i] = facet(uu, vv, 2); F2[i] = facet(vv, uu, 9);
    halfP.set([x * .74 + F2[i] * .016, .004 + Math.abs(F1[i]) * .05 + .03 * edge[i] ** 3 + .012 * (F2[i] + .5), z * .70 + F1[i] * .018], i * 3);
  }
  ballP.set(halfP); k.fold(ballP, 4, R0, depth);
  let low = 9; for (let i = 0; i < n; i++) low = Math.min(low, ballP[i * 3 + 1]); for (let i = 0; i < n; i++) ballP[i * 3 + 1] -= low - .001;
  geo.setAttribute('color', new T.BufferAttribute(shade, 3));
  const mesh = k.put(scene, geo, new T.MeshStandardMaterial({map: tex, roughness: .84, side: T.DoubleSide, vertexColors: true, color: new T.Color(.84, .84, .84), emissive: new T.Color(.05, .05, .05), emissiveMap: tex}), C.x, C.y, C.z); mesh.frustumCulled = false; mesh.receiveShadow = false; mesh.rotation.y = -.035;
  const shadow = k.contact(scene, C.x, C.y - .0004, C.z, .28, .46, .55);
  k.fill(scene, 'warm', .045, .02, C.y + .4, .28, 1);
  const from = o.open?.from ?? 1, to = Math.max(from + .5, o.open?.to ?? 4);
  let was = -1;
  const open = t => {
    const q = clamp((t - from) / (to - from)); if (q === was) return q; was = q;
    for (let i = 0; i < n; i++) {
      const u = U.getX(i), v = U.getY(i), e = clamp(q * 1.3 - .3 * (1 - edge[i])), a = smooth(e / .55), b = smooth((e - .45) / .55);
      const sweep = smooth((q - .62 - .25 * u) / .25), amp = 1 - .28 * sweep;   // smoothed flat from the left, as if by a hand out of frame
      const calm = mix(.06, 1, smooth((v - .42) / .2)), fx = (u - .5) * W, fz = (.5 - v) * D, fy = .0022 + ((F1[i] * .015 + F2[i] * .007) * amp + .0085 * amp) * calm + .012 * Math.max(0, (u - .5) * (v - .5) * 4) ** 4 + .007 * Math.max(0, -(u - .5) * (v - .5) * 4) ** 5;
      for (let c = 0; c < 3; c++) { const f = c === 0 ? fx : c === 1 ? fy : fz, h = mix(ballP[i * 3 + c], halfP[i * 3 + c], a); P.array[i * 3 + c] = mix(h, f, b); }
      if (P.array[i * 3 + 1] < .001) P.array[i * 3 + 1] = .001;
      shade.fill(1 - .5 * depth[i] * (1 - a), i * 3, i * 3 + 3);
    }
    P.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals(); shadow.scale.set(mix(.4, 1, smooth(q)), mix(.35, 1, smooth(q)), 1);
    return q;
  };

  const c = [C.x, C.y + .012, C.z - .036];
  const poses = {
    high: {aim: c, pos: [C.x + .015, C.y + .575, C.z + .335], fov: 36, ap: 5, push: .05, swing: .05},
    near: {aim: c, pos: [C.x + .004, C.y + .47, C.z + .185], fov: 39, ap: 6, push: .1, swing: .03},
    floor: {aim: [-.24, .10, .72], pos: [.30, .30, 1.42], fov: 36, ap: 24, focus: [-.20, .05, .80], push: .08, swing: .06}
  };
  const view = k.path(camera, poses, o.views, {});
  const probe = {view, open, mesh};
  return {scene, camera, probe, tick(t) {
    const on = view(t); open(t);
    scene.userData.exposure = 1.08 + .9 * (on.floor || 0) - .06 * (on.near || 0);
  }};
};
/* ---------- nothing but a wall with soft light: the ground for words between two finished clips ---------- */
window.SCENES.plain = (k, o) => {
  const {T} = k, {scene, camera} = k.world({sky: o.dark || '#101014', fog: 0, ambient: .55});
  k.put(scene, new T.PlaneGeometry(9, 9), new T.MeshStandardMaterial({color: k.col(o.dark || '#101014').lerp(k.col(o.light || '#f0ece4'), .22), roughness: .95}), 0, 0, -.6);
  const glow = new T.PointLight(k.col(o.light || '#f0ece4').lerp(k.col(o.accent || '#f0ece4'), k.mono ? 0 : .3), 9, 0, 1.6); scene.add(glow);
  camera.position.set(0, 0, 4); camera.lookAt(0, 0, 0); camera.userData.focus = 4.6; camera.userData.aperture = 0;
  return {scene, camera, tick(t) { glow.position.set(-.7 + .5 * Math.sin(t * .35), .9 + .25 * Math.cos(t * .27), 1.7); scene.userData.exposure = 1.3; }};
};
window.SCENE_NAMES = ['writer', 'letter', 'plain'];
})();
