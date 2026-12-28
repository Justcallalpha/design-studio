/* A small 3D stage with a real lens (parts3d.js, needs three.js r159 loaded first): one sharp thing, the rest softly out of focus, soft coloured shadows.
   PARTS3D.stage(W, H, {fov: 30}).aim(35)   things are placed by the pixels where you want to SEE them: S.onPlane(x, y), PARTS3D.traced(S, corners, ...)
   S.rig(shadow colour, light direction) keeps painted colours as painted; S.render({n: 48, focus: distance, aperture: .12, soft: 1.5}) = many samples: blur near and far, soft shadow, smooth edges
   Props: card, curlSheet (paper), cursor, cup, marker, clip, umbrella, plastic(colour, env) = clear coloured plastic. Flat finish on top: halftone corners, specks, bars (letterbox for one action), softSpots, sky
   Slow: one frame takes seconds. For a few hero shots, not for a whole film. The blur by movement (shutter) is untested. */
(() => {
const T = window.THREE, A = window.PARTS3D = {};
const V = A.V = (x, y, z) => new T.Vector3(x, y, z);
A.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
A.lerp = (a, b, k) => a + (b - a) * k;
A.ease = x => { x = A.clamp(x); return x * x * (3 - 2 * x); };
A.rng = (s = 1) => () => (s = (s * 16807) % 2147483647) / 2147483647;
A.t = () => +(new URLSearchParams(location.search).get('t') || 0);
A.layer = (w, h) => { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return [c, c.getContext('2d')]; };
A.lin = (c, x0, y0, x1, y1, stops) => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach((s, i) => g.addColorStop(...(Array.isArray(s) ? s : [i / (stops.length - 1), s]))); return g; };
/* soft ellipse of light or shade; col is #rrggbb */
A.pool = (c, x, y, rx, ry, col, a = 1, mode = 'source-over') => { c.save(); c.globalCompositeOperation = mode; c.globalAlpha = a; c.translate(x, y); c.scale(rx, ry); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, col); g.addColorStop(1, col + '00'); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore(); };
A.poly = (c, p, fill, blur = 0) => { c.save(); if (blur) c.filter = `blur(${blur}px)`; c.beginPath(); p.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.closePath(); c.fillStyle = fill; c.fill(); c.restore(); };
A.rrect = (c, x, y, w, h, r, fill) => { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = fill; c.fill(); };
A.fonts = async list => { for (const [n, url] of Object.entries(list)) { const f = new FontFace(n, `url("${url}")`, {weight: '100 900'}); await f.load(); document.fonts.add(f); } };

/* ---------- stage: camera + sampled rendering ---------- */
A.stage = (W, H, o = {}) => {
  const R = new T.WebGLRenderer({antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true});
  R.setSize(W, H); R.useLegacyLights = false; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.setClearColor(0, 0);
  const S = {W, H, R, scene: new T.Scene()};
  const fov = o.fov || 30, cam = S.cam = new T.PerspectiveCamera(fov, W / H, .5, 200);
  S.fpx = (H / 2) / Math.tan(fov * Math.PI / 360);          // focal length in pixels
  /* pitch: degrees below the horizon; dist: distance to the point that sits in the middle of the frame */
  S.aim = (pitch, dist = S.fpx / 100, at = V(0, 0, 0)) => { const p = pitch * Math.PI / 180; cam.position.set(at.x, at.y + Math.sin(p) * dist, at.z + Math.cos(p) * dist); cam.lookAt(at); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); return S; };
  const ray = (px, py) => V(px / W * 2 - 1, 1 - py / H * 2, .5).unproject(cam).sub(cam.position).normalize();
  S.onPlane = (px, py, y = 0) => { const d = ray(px, py); return cam.position.clone().addScaledVector(d, (y - cam.position.y) / d.y); };
  S.atDist = (px, py, dist) => { const d = ray(px, py), f = cam.getWorldDirection(V(0, 0, 0)); return cam.position.clone().addScaledVector(d, dist / d.dot(f)); };   // dist = depth along the view
  S.depth = p => p.clone().sub(cam.position).dot(cam.getWorldDirection(V(0, 0, 0)));
  S.px = p => { const q = p.clone().project(cam); return [(q.x + 1) / 2 * W, (1 - q.y) / 2 * H]; };
  /* a group that faces the camera at a depth: inside it, 1 unit = 1 finished pixel, x right, y UP */
  S.facing = (px, py, dist) => { const g = new T.Group(); g.position.copy(S.atDist(px, py, dist)); g.quaternion.copy(cam.quaternion); g.scale.setScalar(dist / S.fpx); S.scene.add(g); return g; };
  /* give a geometry UVs from where its points fall in the frame: then textures are painted in frame pixels.
     pad = border of the paint canvas outside the frame. Call with the mesh matrix if the geometry is not in world units. */
  S.screenUV = (geo, mat4, pad = 0) => { const p = geo.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); if (mat4) v.applyMatrix4(mat4); const [x, y] = S.px(v); uv[i * 2] = (x + pad) / (W + 2 * pad); uv[i * 2 + 1] = 1 - (y + pad) / (H + 2 * pad); } geo.setAttribute('uv', new T.BufferAttribute(uv, 2)); return geo; };
  /* paint a texture in frame pixels */
  S.paint = (draw, pad = 0) => { const [c, g] = A.layer(W + 2 * pad, H + 2 * pad); g.translate(pad, pad); draw(g); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };

  /* ---------- sampled render: lens (depth of field), area light (soft shadow), shutter (motion blur), edges ---------- */
  const rt = new T.WebGLRenderTarget(W, H, {type: T.HalfFloatType, samples: 4}), sum = new T.WebGLRenderTarget(W, H, {type: T.HalfFloatType, depthBuffer: false});
  const quadCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(); qs.add(quad);
  const VS = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';
  const add = new T.ShaderMaterial({uniforms: {t: {value: null}, w: {value: 1}}, vertexShader: VS, fragmentShader: 'uniform sampler2D t; uniform float w; varying vec2 v; void main(){ gl_FragColor = texture2D(t, v) * w; }', blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, depthTest: false, transparent: true});
  const out = new T.ShaderMaterial({uniforms: {t: {value: null}}, vertexShader: VS, depthTest: false, blending: T.NoBlending, fragmentShader: 'uniform sampler2D t; varying vec2 v; void main(){ vec4 c = texture2D(t, v); vec3 k = c.a > 0. ? clamp(c.rgb / c.a, 0., 1.) : vec3(0.); k = mix(k * 12.92, 1.055 * pow(k, vec3(1. / 2.4)) - .055, step(.0031308, k)); gl_FragColor = vec4(k * c.a, c.a); }'});
  /* o: n samples, focus (depth that stays sharp), aperture (lens radius, world units), soft (light radius, world units), update(dt) for motion blur, shutter (s) */
  S.render = (r = {}) => {
    const n = r.n || 48, focus = r.focus || S.depth(V(0, 0, 0)), ap = r.aperture || 0, base = cam.position.clone(), P = cam.projectionMatrix.clone();
    const right = V(1, 0, 0).applyQuaternion(cam.quaternion), up = V(0, 1, 0).applyQuaternion(cam.quaternion), suns = []; S.scene.traverse(q => { if (q.isDirectionalLight && q.castShadow) suns.push([q, q.position.clone()]); });
    R.setRenderTarget(sum); R.clear();
    for (let i = 0; i < n; i++) {
      const k = Math.sqrt((i + .5) / n), a = i * 2.399963, dx = k * Math.cos(a) * ap, dy = k * Math.sin(a) * ap;   // golden-angle disc
      if (r.update) r.update(((i + .5) / n - .5) * (r.shutter || 0));
      cam.position.copy(base).addScaledVector(right, dx).addScaledVector(up, dy); cam.updateMatrixWorld(true);
      cam.projectionMatrix.copy(P); const e = cam.projectionMatrix.elements; e[8] += -dx * P.elements[0] / focus + ((i * .7548776) % 1 - .5) * 2 / W; e[9] += -dy * P.elements[5] / focus + ((i * .5698403) % 1 - .5) * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      const k2 = Math.sqrt(((i * 7) % n + .5) / n), a2 = ((i * 7) % n) * 2.399963; suns.forEach(([l, p]) => l.position.set(p.x + Math.cos(a2) * k2 * (r.soft || 0), p.y, p.z + Math.sin(a2) * k2 * (r.soft || 0)));
      R.setRenderTarget(rt); R.clear(); R.render(S.scene, cam);
      quad.material = add; add.uniforms.t.value = rt.texture; add.uniforms.w.value = 1 / n; R.setRenderTarget(sum); R.autoClear = false; R.render(qs, quadCam); R.autoClear = true;
    }
    cam.position.copy(base); cam.updateMatrixWorld(true); cam.projectionMatrix.copy(P); cam.projectionMatrixInverse.copy(P).invert(); suns.forEach(([l, p]) => l.position.copy(p));
    R.setRenderTarget(null); quad.material = out; out.uniforms.t.value = sum.texture; R.clear(); R.render(qs, quadCam);
    const [c, g] = A.layer(W, H); g.drawImage(R.domElement, 0, 0); return c;
  };

  /* Light rig that keeps painted colours exact: a flat surface in the light shows its own colour,
     in shadow it is multiplied by `shadow` (a css colour). from = direction TO the light. */
  S.rig = (shadow = '#9a70d0', from = [-.6, .7, -.4], o = {}) => {
    const amb = new T.Color(shadow), lit = o.lit ? new T.Color(o.lit) : new T.Color(1, 1, 1), d = V(...from).normalize(), keep = o.up ? o.up : V(0, 1, 0);
    const sun = new T.DirectionalLight(new T.Color(lit.r - amb.r, lit.g - amb.g, lit.b - amb.b), Math.PI / Math.max(.2, d.dot(keep))); sun.position.copy(d).multiplyScalar(20); sun.castShadow = true;
    const m = o.span || 12; Object.assign(sun.shadow.camera, {left: -m, right: m, top: m, bottom: -m, near: 1, far: 50}); sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02;
    S.scene.add(sun, new T.AmbientLight(amb, Math.PI)); return sun;
  };
  /* a small painted room for reflections on plastic and glass */
  S.env = (top = '#ffffff', mid = '#c9a0e0', low = '#5a3080') => {
    const sc = new T.Scene(), [c, g] = A.layer(512, 256); g.fillStyle = A.lin(g, 0, 0, 0, 256, [top, mid, low]); g.fillRect(0, 0, 512, 256); A.pool(g, 130, 60, 90, 50, '#ffffff', 1); A.pool(g, 400, 90, 40, 70, '#ffd0f0', .9);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; sc.add(new T.Mesh(new T.SphereGeometry(50, 32, 16), new T.MeshBasicMaterial({map: t, side: T.BackSide})));
    const p = new T.PMREMGenerator(R); return p.fromScene(sc).texture;
  };
  return S;
};

/* ---------- materials and solids ---------- */
A.matte = (color, o = {}) => new T.MeshLambertMaterial({color: o.map ? '#ffffff' : color, side: T.DoubleSide, ...o});
A.flatMat = (o = {}) => new T.MeshBasicMaterial({side: T.DoubleSide, transparent: true, ...o});
/* coloured plastic: glossy, lets light through when see > 0, never goes black (own glow) */
A.plastic = (color, env, o = {}) => new T.MeshPhysicalMaterial({color, roughness: o.rough ?? .22, metalness: 0, clearcoat: 1, clearcoatRoughness: .12, envMap: env, envMapIntensity: o.shine ?? .5, emissive: o.map ? '#ffffff' : color, emissiveMap: o.map || null, emissiveIntensity: o.glow ?? .18, map: o.map || null, transparent: !!o.see, opacity: 1 - (o.see || 0), depthWrite: !o.see, side: o.side ?? T.FrontSide});
A.mesh = (parent, geo, mat, x = 0, y = 0, z = 0, shadow = true) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = shadow; m.receiveShadow = shadow; parent.add(m); return m; };
/* rounded outline through corner points [[x,y],...], corner radius r */
A.shape = (p, r = 10, shape = new T.Shape()) => { const n = p.length, V2 = i => new T.Vector2(...p[(i + n) % n]); for (let i = 0; i < n; i++) { const a = V2(i - 1), b = V2(i), c = V2(i + 1), u = a.clone().sub(b), v = c.clone().sub(b), q = Math.min(r, u.length() / 2, v.length() / 2); const s = b.clone().addScaledVector(u.normalize(), q), e = b.clone().addScaledVector(v.normalize(), q); i ? shape.lineTo(s.x, s.y) : shape.moveTo(s.x, s.y); shape.quadraticCurveTo(b.x, b.y, e.x, e.y); } shape.closePath(); return shape; };
/* thick rounded solid from a shape, depth d, bevel b */
A.extrude = (shape, d, b) => { const g = new T.ExtrudeGeometry(shape, {depth: Math.max(.001, d - 2 * b), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 6, curveSegments: 20}); g.translate(0, 0, -(d - 2 * b) / 2); return g; };
/* "trace in pixels, build in 3D": corner points as seen in the frame, laid on the plane y, th thick (world units).
   With tex (painted in frame pixels) the top keeps exactly the painted picture, seen from this camera. */
A.traced = (S, pts, y, th, o = {}) => {
  const w = pts.map(p => S.onPlane(p[0], p[1], y + th)), rad = (o.r ?? 12) * S.depth(w[0]) / S.fpx;
  const geo = A.extrude(A.shape(w.map(v => [v.x, -v.z]), rad), th, Math.min(th / 2.2, o.bevel ?? .03)); geo.rotateX(-Math.PI / 2); geo.translate(0, y + th / 2, 0);
  if (o.tex) S.screenUV(geo, null, o.pad || 0);
  const top = o.mat || A.matte('#fff', {map: o.tex}), m = A.mesh(S.scene, geo, [top, o.side || top]); return m;
};
/* a flat card facing the camera, painted in frame pixels, hovering at depth dist; it still casts a shadow */
A.card = (S, pts, dist, tex, o = {}) => {
  const c = pts.reduce((a, p) => [a[0] + p[0] / pts.length, a[1] + p[1] / pts.length], [0, 0]), g = S.facing(c[0], c[1], dist);
  const geo = A.extrude(A.shape(pts.map(p => [p[0] - c[0], c[1] - p[1]]), o.r ?? 12), o.th ?? 6, o.bevel ?? 2); g.updateMatrixWorld(true); S.screenUV(geo, g.matrixWorld);
  A.mesh(g, geo, o.mat || new T.MeshBasicMaterial({map: tex, transparent: true, opacity: o.alpha ?? 1, depthWrite: (o.alpha ?? 1) > .9}), 0, 0, 0, o.shadow ?? false); return g;
};
/* paper on the plane, corner lifted and rolled. quad = TL,TR,BR,BL in frame pixels; curl: {from:[px,py], to:[px,py]} the fold runs
   through `from` and everything toward `to` (the corner) rolls up with radius rad (world units) */
A.curlSheet = (S, quad, tex, o = {}) => {
  const n = 60, y0 = o.y ?? .02, q = quad.map(p => S.onPlane(p[0], p[1], y0)), geo = new T.PlaneGeometry(1, 1, n, n), pos = geo.attributes.position;
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const u = i / n, v = j / n, a = q[0].clone().lerp(q[1], u), b = q[3].clone().lerp(q[2], u), p = a.lerp(b, v); pos.setXYZ(j * (n + 1) + i, p.x, p.y, p.z); }
  S.screenUV(geo, null, o.pad || 0);
  if (o.curl) { const f = S.onPlane(...o.curl.from, y0), dir = S.onPlane(...o.curl.to, y0).sub(f).normalize(), R = o.curl.rad || .7;
    for (let i = 0; i < pos.count; i++) { const p = V(pos.getX(i), pos.getY(i), pos.getZ(i)), s = p.clone().sub(f).dot(dir); if (s <= 0) continue; const th = Math.min(s / R, 2.6); p.addScaledVector(dir, R * Math.sin(th) - s); p.y += R * (1 - Math.cos(th)); pos.setXYZ(i, p.x, p.y, p.z); } }
  geo.computeVertexNormals();
  return A.mesh(S.scene, geo, o.mat || A.matte('#fff', {map: tex}));
};
/* arrow cursor: thick rounded plate from its frame-pixel outline, facing the camera at depth dist. tilt = [x,y] radians */
A.cursor = (S, pts, dist, env, o = {}) => {
  const c = pts.reduce((a, p) => [a[0] + p[0] / pts.length, a[1] + p[1] / pts.length], [0, 0]), g = S.facing(c[0], c[1], dist), inner = new T.Group(); g.add(inner);
  const th = o.th || 18, geo = A.extrude(A.shape(pts.map(p => [p[0] - c[0], c[1] - p[1]]), o.r ?? 10), th, th * .3);
  const [sc, s] = A.layer(256, 256), rn = A.rng(o.seed || 7); s.fillStyle = o.color || '#8a3fd0'; s.fillRect(0, 0, 256, 256); for (let i = 0; i < 420; i++) { s.fillStyle = rn() > .5 ? '#ffffffa0' : '#e9c0ff80'; s.beginPath(); s.arc(rn() * 256, rn() * 256, rn() * 1.3 + .3, 0, 7); s.fill(); }
  const tex = new T.CanvasTexture(sc); tex.colorSpace = T.SRGBColorSpace; tex.wrapS = tex.wrapT = T.RepeatWrapping; tex.repeat.set(1 / 220, 1 / 220);
  A.mesh(inner, geo, [A.plastic('#ffffff', env, {map: tex, glow: o.glow ?? .25, rough: .3}), A.plastic(o.side || '#6a22b8', env, {glow: .2})]);
  inner.rotation.set(...(o.tilt || [0, 0]), 0); return g;
};
/* pencil cup: see-through (or wire mesh) tube with pencils; h and r in world units */
A.cup = (S, base, r, h, o = {}) => {
  const g = new T.Group(); g.position.copy(base); S.scene.add(g); const rn = A.rng(o.seed || 3), cols = o.pencils || ['#4a7fd0', '#7a4fc0', '#3d8a60', '#d0504a', '#e8953a', '#c050c0', '#333a60'];
  let wall = A.plastic(o.color || '#e7b4e4', o.env, {see: .5, side: T.DoubleSide});
  if (o.mesh) { const [c, x] = A.layer(64, 64); x.strokeStyle = o.color || '#b49ac0'; x.lineWidth = o.wire || 11; for (let i = -64; i <= 128; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + 64, 64); x.moveTo(i + 64, 0); x.lineTo(i, 64); x.stroke(); } const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(o.cells || 16, (o.cells || 16) * .45); t.colorSpace = T.SRGBColorSpace; wall = new T.MeshLambertMaterial({map: t, transparent: true, side: T.DoubleSide, alphaTest: o.wire ? 0 : .3, depthWrite: !o.wire}); }
  A.mesh(g, new T.CylinderGeometry(r, r * .86, h, 48, 1, true), wall, 0, h / 2, 0); A.mesh(g, new T.CircleGeometry(r * .86, 48), A.matte(o.floor || '#c794cc'), 0, .02, 0).rotation.x = -Math.PI / 2;
  const rim = A.mesh(g, new T.TorusGeometry(r, r * .045, 10, 64), A.plastic(o.rim || '#d9a0d8', o.env), 0, h, 0); rim.rotation.x = Math.PI / 2; const foot = A.mesh(g, new T.TorusGeometry(r * .86, r * .055, 10, 64), A.plastic(o.rim || '#d9a0d8', o.env), 0, r * .05, 0); foot.rotation.x = Math.PI / 2;
  for (let i = 0; i < (o.n || 11); i++) { const a = rn() * 7, q = Math.sqrt(rn()) * r * .55, len = h * (1.25 + rn() * .45), lean = .08 + rn() * (o.lean || .2), p = new T.Group(), rr = r * .065; p.position.set(Math.cos(a) * q, 0, Math.sin(a) * q); p.rotation.set(Math.sin(a) * lean, 0, -Math.cos(a) * lean); A.mesh(p, new T.CylinderGeometry(rr, rr, len, 8), A.plastic(cols[i % cols.length], o.env), 0, len / 2, 0); A.mesh(p, new T.ConeGeometry(rr, rr * 3, 8), A.matte('#e8d0b0'), 0, len + rr * 1.5, 0); g.add(p); }
  return g;
};

/* ---------- finishing layers on the 2D canvas ---------- */
/* dot screen fading out from a corner or point */
A.halftone = (c, x, y, radius, o = {}) => { const p = o.pitch || 9, a = o.angle ?? .5, ca = Math.cos(a), sa = Math.sin(a); c.save(); c.fillStyle = o.color || '#ffffff'; c.globalAlpha = o.alpha ?? .7; c.globalCompositeOperation = o.mode || 'source-over'; const m = Math.ceil(radius / p); c.beginPath(); for (let i = -m; i <= m; i++) for (let j = -m; j <= m; j++) { const X = x + (i * ca - j * sa) * p, Y = y + (i * sa + j * ca) * p, d = Math.hypot(X - x, Y - y) / radius; if (d >= 1) continue; const r = p * (o.dot || .34) * Math.pow(1 - d, o.fall || .7); if (r < .25) continue; c.moveTo(X + r, Y); c.arc(X, Y, r, 0, 7); } c.fill(); c.restore(); };
/* floating dust / paint specks; drift = px per second */
A.specks = (c, o = {}) => { const rn = A.rng(o.seed || 5), [x0, y0, w, h] = o.box || [0, 0, c.canvas.width, c.canvas.height]; c.save(); c.fillStyle = o.color || '#ffffff'; for (let i = 0; i < (o.n || 140); i++) { const x = x0 + rn() * w + (o.t || 0) * (o.drift || 0), y = y0 + rn() * h, r = (o.min || .4) + Math.pow(rn(), 3) * (o.max || 2.2); c.globalAlpha = (o.alpha ?? .7) * (.3 + rn() * .7); c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } c.restore(); };
/* letterbox. keys = [[time, top, bottom], ...] in px; eased between keys, so bars open and close as emphasis */
A.bars = (c, t, keys, color = '#020205') => { let k = keys.findIndex(q => q[0] > t); k = k < 0 ? keys.length : k; const a = keys[Math.max(0, k - 1)], b = keys[Math.min(keys.length - 1, k)], u = a === b ? 0 : A.ease((t - a[0]) / (b[0] - a[0])), top = A.lerp(a[1], b[1], u), bot = A.lerp(a[2], b[2], u), {width: W, height: H} = c.canvas; c.fillStyle = color; c.fillRect(0, 0, W, top); c.fillRect(0, H - bot, W, bot); return [top, bot]; };
/* out-of-focus patches of a flat picture: spots [x, y, rx, ry] blur fully inside and fade to sharp at the rim */
A.softSpots = (src, spots, px, o = {}) => { const [out, g] = A.layer(src.width, src.height); g.drawImage(src, 0, 0);
  /* o.clamp: blur against a copy padded with its own edges, so the frame border does not go dark */
  const blurred = k => { const [b, h] = A.layer(src.width, src.height); h.filter = `blur(${k}px)`; if (o.clamp) { h.filter = 'none'; const P = Math.ceil(k * 3), [e, q] = A.layer(src.width + 2 * P, src.height + 2 * P), w = src.width, ht = src.height; for (const [sx, sy, sw, sh, dx, dy, dw, dh] of [[0, 0, w, 1, P, 0, w, P], [0, ht - 1, w, 1, P, ht + P, w, P], [0, 0, 1, ht, 0, P, P, ht], [w - 1, 0, 1, ht, w + P, P, P, ht], [0, 0, 1, 1, 0, 0, P, P], [w - 1, 0, 1, 1, w + P, 0, P, P], [0, ht - 1, 1, 1, 0, ht + P, P, P], [w - 1, ht - 1, 1, 1, w + P, ht + P, P, P]]) q.drawImage(src, sx, sy, sw, sh, dx, dy, dw, dh); q.drawImage(src, P, P); h.filter = `blur(${k}px)`; h.drawImage(e, -P, -P); h.filter = 'none'; } else h.drawImage(src, 0, 0); return [b, h]; }; for (const [x, y, rx, ry, p = px] of spots) { for (const [k, s] of [[.5, 1], [1, .75]]) { const [b, h] = blurred(p * k); h.filter = 'none'; h.globalCompositeOperation = 'destination-in'; h.translate(x, y); h.scale(rx * s, ry * s); const q = h.createRadialGradient(0, 0, .45, 0, 0, 1); q.addColorStop(0, '#000'); q.addColorStop(1, '#0000'); h.fillStyle = q; h.fillRect(-1, -1, 2, 2); g.save(); g.translate(x, y); g.scale(rx * s, ry * s); g.globalCompositeOperation = 'destination-out'; const e = g.createRadialGradient(0, 0, .45, 0, 0, 1); e.addColorStop(0, '#000'); e.addColorStop(1, '#0000'); g.fillStyle = e; g.fillRect(-1, -1, 2, 2); g.restore(); g.globalCompositeOperation = 'lighter'; g.drawImage(b, 0, 0); g.globalCompositeOperation = 'source-over'; } } return out; };
/* seeded soft value noise, several octaves, as an alpha layer of one colour: clouds, paper mottle */
A.noise = (W, H, o = {}) => { const s = o.scale || 4, [c, g] = A.layer(W / s, H / s), im = g.createImageData(c.width, c.height), rn = A.rng(o.seed || 9), N = 256, lat = Array.from({length: N * N}, rn), at = (x, y) => lat[((y & 255) << 8) | (x & 255)], val = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = A.ease(x - i), v = A.ease(y - j); return A.lerp(A.lerp(at(i, j), at(i + 1, j), u), A.lerp(at(i, j + 1), at(i + 1, j + 1), u), v); }; const col = o.color || [255, 255, 255], size = o.size || 220;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) { let v = 0, a = .5, f = 1; for (let k = 0; k < (o.oct || 5); k++) { v += a * val((x * s + (o.dx || 0)) / size * f + k * 17, y * s / size * f * (o.stretch || 1) + k * 31); a *= .55; f *= 2.1; } const d = A.ease((v - (o.cut ?? .5)) / (o.edge || .25)), i = (y * c.width + x) * 4; im.data.set([col[0], col[1], col[2], d * 255 * (o.alpha ?? 1)], i); }
  g.putImageData(im, 0, 0); const [b, h] = A.layer(W, H); h.imageSmoothingQuality = 'high'; h.drawImage(c, 0, 0, W, H); return b; };

/* bright day sky: two-tone ground, soft seeded clouds, sun fan at sun=[x,y] */
A.sky = (c, x, y, w, h, o = {}) => { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.fillStyle = A.lin(c, x, y, x, y + h, o.sky || ['#9fd2e2', '#b4deea', '#cfe8f0']); c.fillRect(x, y, w, h); const W = c.canvas.width, H = c.canvas.height;
  const cl = (seed, cut, edge, size, alpha, col) => c.drawImage(A.noise(W, H, {seed, cut, edge, size, alpha, color: col, oct: 6, dx: o.drift || 0, scale: 3}), 0, 0);
  for (const [sd, cut, edge, size, al, col] of o.clouds || [[11, .5, .22, 260, .9], [4, .56, .2, 120, .55]]) cl(sd, cut, edge, size, al, col);
  for (const [px, py, rx, ry, a, col] of o.puffs || []) A.pool(c, px, py, rx, ry, col || '#ffffff', a);
  if (o.sun) { const [sx, sy] = o.sun, rn = A.rng(2); A.pool(c, sx, sy, 190, 150, '#fff3ee', .95, 'screen'); c.globalCompositeOperation = 'screen'; for (let i = 0; i < 14; i++) { const a = .25 + i * .2 + rn() * .1, len = 220 + rn() * 260, sp = .015 + rn() * .03; c.fillStyle = A.lin(c, sx, sy, sx + Math.cos(a) * len, sy + Math.sin(a) * len, ['#ffffff30', '#ffffff00']); c.beginPath(); c.moveTo(sx, sy); c.lineTo(sx + Math.cos(a - sp) * len, sy + Math.sin(a - sp) * len); c.lineTo(sx + Math.cos(a + sp) * len, sy + Math.sin(a + sp) * len); c.fill(); } }
  c.restore(); };

/* ---------- umbrella (seen from a little below), built in frame pixels inside S.facing(...) ----------
   R rim radius, D dome height, L stick length under the apex, tilt = how much we look into it */
A.umbrella = (parent, env, o = {}) => {
  const R = o.R || 167, D = o.D || 86, L = o.L || 270, N = 8, g = new T.Group(), top = new T.Group(); parent.add(g); g.add(top);
  const under = o.under || '#e868ae', outer = o.outer || '#e09060';
  const P = (u, f, i) => { const a0 = i / N * Math.PI * 2 + (o.phase || 0), a1 = (i + 1) / N * Math.PI * 2 + (o.phase || 0), sin = Math.sin(u * Math.PI / 2 * .93) / Math.sin(Math.PI / 2 * .93), r = R * sin, y = D * (Math.cos(u * Math.PI / 2) ), sc = Math.sin(Math.PI * f) * Math.pow(u, 6); const x = A.lerp(Math.sin(a0), Math.sin(a1), f) * r * (1 - .045 * sc), z = A.lerp(Math.cos(a0), Math.cos(a1), f) * r * (1 - .045 * sc); return V(x, y + sc * D * .11, z); };
  for (let i = 0; i < N; i++) {
    const nu = 14, nf = 10, geo = new T.PlaneGeometry(1, 1, nf, nu), p = geo.attributes.position, col = [];
    for (let j = 0; j <= nu; j++) for (let k = 0; k <= nf; k++) { const q = P(j / nu, k / nf, i); p.setXYZ(j * (nf + 1) + k, q.x, q.y, q.z); }
    geo.computeVertexNormals();
    const shade = [1, .93, .86, .96, 1.05, .9, .84, .98][i];
    const inner = new T.MeshBasicMaterial({color: new T.Color(under).multiplyScalar(shade), side: T.BackSide, transparent: true, opacity: o.opacity ?? .93}), out = new T.MeshBasicMaterial({color: new T.Color(Math.cos((i + .5) / N * Math.PI * 2 + (o.phase || 0)) > .8 ? outer : (o.flank || under)).multiplyScalar(shade), side: T.FrontSide, transparent: true, opacity: o.opacity ?? .93});
    top.add(new T.Mesh(geo, inner), new T.Mesh(geo, out));
    const rib = new T.CatmullRomCurve3(Array.from({length: 9}, (_, j) => P(j / 8, 0, i).add(V(0, -3, 0))));
    top.add(new T.Mesh(new T.TubeGeometry(rib, 24, .75, 5), new T.MeshBasicMaterial({color: o.rib || '#9a3f9c'})));
    const tip = P(1, 0, i); const strut = new T.LineCurve3(V(0, -D * .15, 0), P(.55, 0, i).add(V(0, -4, 0))); top.add(new T.Mesh(new T.TubeGeometry(strut, 1, .9, 5), new T.MeshBasicMaterial({color: '#6a3a90'})));
    A.mesh(top, new T.SphereGeometry(2, 8, 8), new T.MeshBasicMaterial({color: '#a04070'}), tip.x, tip.y, tip.z, false);
  }
  const stick = (y0, y1, r, col) => A.mesh(top, new T.CylinderGeometry(r, r, y0 - y1, 16), A.plastic(col, env, {glow: .55}), 0, (y0 + y1) / 2, 0, false);
  stick(D + 12, D - 8, 4, '#c060a0'); stick(D, -30, 3, '#3a7fa0'); stick(-30, -(L - D - 52), 2.6, '#e860b0'); stick(-(L - D - 52), -(L - D - 20), 5.2, '#9a55c8'); stick(-(L - D - 20), -(L - D), 3.4, '#b060d0');
  top.rotation.x = -(o.tilt ?? .4);
  const end = V(0, -(L - D), 0).applyEuler(top.rotation), hook = new T.CatmullRomCurve3([[0, 0], [0, -14], [6, -27], [17, -30], [27, -23], [30, -10]].map(([x, y]) => V(end.x + x * R / 167, end.y + y * R / 167, end.z)));
  A.mesh(g, new T.TubeGeometry(hook, 40, 4.8 * R / 167, 12), A.plastic('#c468d0', env, {glow: .55}), 0, 0, 0, false); A.mesh(g, new T.SphereGeometry(4.8 * R / 167, 12, 8), A.plastic('#c468d0', env, {glow: .55}), end.x + 30 * R / 167, end.y - 10 * R / 167, end.z, false);
  return g;
};
})();

/* ---------- extra parts ---------- */
(() => { const A = window.PARTS3D, T = window.THREE;
/* fit one glyph (or word) into a box [x0, top, x1, bottom] of frame pixels, so the letter shapes come from the font but the layout is exact */
A.fitGlyph = (c, s, box, font, fill) => { c.save(); c.font = font; const m = c.measureText(s), l = -m.actualBoundingBoxLeft, w = m.actualBoundingBoxRight - l, a = m.actualBoundingBoxAscent, h = a + m.actualBoundingBoxDescent; c.translate(box[0], box[1]); c.scale((box[2] - box[0]) / w, (box[3] - box[1]) / h); c.fillStyle = fill; c.fillText(s, -l, a); c.restore(); };
/* a pen or marker from its writing tip toward its tail. S = stage, tip = world point, tail = world point.
   parts = [[fromU, toU, r0, r1, material], ...] with radii in frame pixels at the tip's depth, U = 0 tip .. 1 tail */
A.marker = (S, tip, tail, parts) => { const d = tail.clone().sub(tip), L = d.length(), u = S.depth(tip) / S.fpx, g = new T.Group(); g.position.copy(tip); g.quaternion.setFromUnitVectors(A.V(0, 1, 0), d.normalize()); S.scene.add(g);
  for (const [a, b, r0, r1, mat] of parts) { const pts = [new T.Vector2(.001, a * L)]; for (let i = 0; i <= 10; i++) pts.push(new T.Vector2(A.lerp(r0, r1, i / 10) * u, A.lerp(a, b, i / 10) * L)); pts.push(new T.Vector2(.001, b * L)); A.mesh(g, new T.LatheGeometry(pts, 48), mat); } return g; };
/* paper clip lying on the plane: centre in frame pixels, len and width in pixels there, turn in radians */
A.clip = (S, px, py, len, wid, turn, mat, y = .05) => { const c = S.onPlane(px, py, y), u = S.depth(c) / S.fpx, L = len * u / 2, R = wid * u / 2, pts = [], arc = (cx, r, a0, a1) => { for (let i = 0; i <= 10; i++) { const a = A.lerp(a0, a1, i / 10); pts.push(A.V(cx + Math.cos(a) * r, 0, Math.sin(a) * r)); } };
  arc(L - R, R * .5, -Math.PI / 2, Math.PI / 2); arc(-L + R * .75, R * .75, Math.PI / 2, Math.PI * 1.5); arc(L - R, R, -Math.PI / 2, Math.PI / 2); arc(-L + R, R, Math.PI / 2, Math.PI * 1.5);
  const m = A.mesh(S.scene, new T.TubeGeometry(new T.CatmullRomCurve3(pts, false, 'catmullrom', .2), 240, R * .13, 8), mat, c.x, c.y, c.z); m.rotation.y = turn; return m; };
})();

/* ---------- liquid glass and lit solids painted on the finished 2D frame ---------- */
(() => { const A = window.PARTS3D;
/* a pane of liquid glass: what is already on the canvas is seen blurred and magnified through it, bent harder in a band along the edge;
   then tint, light from above, an inner glow, an UNEVEN rim (bright upper left, fading, returning lower right) and a soft coloured shadow.
   o: x, y (centre), w, h, a (turn), r, tint [colour stops left to right], mix (tint strength), blur, zoom, rim, shadow [dx, dy, blur, colour], soft (blur of the content), draw(g) in pane pixels from its top left */
A.pane = (c, o) => { const {x, y, w, h} = o, r = o.r ?? 12, cv = c.canvas, [bg, bx] = A.layer(cv.width, cv.height); bx.drawImage(cv, 0, 0);
  const [sm, sx] = A.layer(cv.width, cv.height); sx.filter = `blur(${o.blur ?? 7}px) brightness(${o.bright ?? 1.08}) saturate(1.15)`; sx.drawImage(bg, 0, 0);
  const path = (in_ = 0) => { c.beginPath(); c.roundRect(-w / 2 + in_, -h / 2 + in_, w - 2 * in_, h - 2 * in_, Math.max(1, r - in_)); };
  const seen = (img, z) => { const m = c.getTransform(), p = m.transformPoint({x: 0, y: 0}); c.save(); c.setTransform(z, 0, 0, z, p.x * (1 - z), p.y * (1 - z)); c.drawImage(img, 0, 0); c.restore(); };
  c.save(); c.translate(x, y); c.rotate(o.a || 0);
  if (o.shadow) { const [dx, dy, bl, col] = o.shadow; c.save(); c.filter = `blur(${bl}px)`; c.translate(dx, dy); path(); c.fillStyle = col; c.fill(); c.restore(); }
  c.save(); path(); c.clip(); seen(sm, o.zoom ?? 1.07);
  c.save(); path(); c.roundRect(-w / 2 + 6, -h / 2 + 6, w - 12, h - 12, Math.max(1, r - 6)); c.clip('evenodd'); c.globalAlpha = .9; seen(sm, o.bend ?? 1.3); c.restore();
  c.globalAlpha = o.mix ?? .7; c.fillStyle = A.lin(c, -w / 2, 0, w / 2, 0, o.tint); c.fillRect(-w / 2, -h / 2, w, h); c.globalAlpha = 1;
  c.fillStyle = A.lin(c, 0, -h / 2, 0, h / 2, [[0, `rgba(255,255,255,${o.top ?? .34})`], [.42, 'rgba(255,255,255,.04)'], [.75, 'rgba(120,20,120,.06)'], [1, 'rgba(255,225,250,.22)']]); c.fillRect(-w / 2, -h / 2, w, h);
  /* window reflection sliding across */
  c.globalCompositeOperation = 'screen'; c.fillStyle = A.lin(c, -w * .2, -h, w * .2, h, [[0, '#0000'], [.4, '#0000'], [.47, 'rgba(255,240,255,.2)'], [.56, 'rgba(255,240,255,.05)'], [.6, '#0000'], [1, '#0000']]); c.fillRect(-w / 2, -h / 2, w, h);
  c.filter = 'blur(2.5px)'; c.lineWidth = 5; c.strokeStyle = A.lin(c, -w / 2, -h / 2, w * .2, h / 2, ['rgba(255,255,255,.75)', 'rgba(255,255,255,.05)', 'rgba(255,200,245,.4)']); path(1.5); c.stroke(); c.restore();
  c.lineWidth = o.rim ?? 1.6; c.strokeStyle = A.lin(c, -w / 2, -h, w / 2, h, [[0, '#fff'], [.3, 'rgba(255,255,255,.8)'], [.55, 'rgba(255,215,250,.35)'], [.8, 'rgba(255,255,255,.75)'], [1, 'rgba(255,255,255,.95)']]); path(.6); c.stroke();
  if (o.draw) { c.translate(-w / 2, -h / 2); if (o.soft) c.filter = `blur(${o.soft}px)`; o.draw(c); }
  c.restore(); };
/* a solid of revolution seen from the side, lit: axis from p0 to p1, radius r0 to r1, stops = colours ACROSS it (lit side first).
   o: cap (roundness of the ends as a share of r), shine [[where across 0..1, width px, alpha]], alpha */
A.rod = (c, p0, p1, r0, r1, stops, o = {}) => { const dx = p1[0] - p0[0], dy = p1[1] - p0[1], L = Math.hypot(dx, dy), cap = o.cap ?? .32, R = Math.max(r0, r1);
  c.save(); c.translate(...p0); c.rotate(Math.atan2(dy, dx)); c.globalAlpha = o.alpha ?? 1;
  const path = () => { c.beginPath(); c.moveTo(0, -r0); c.lineTo(L, -r1); c.ellipse(L, 0, Math.max(.1, r1 * cap), r1, 0, -Math.PI / 2, Math.PI / 2); c.lineTo(0, r0); c.ellipse(0, 0, Math.max(.1, r0 * cap), r0, 0, Math.PI / 2, Math.PI * 1.5, o.hollow ?? false); c.closePath(); };
  path(); c.fillStyle = A.lin(c, 0, -R, 0, R, stops); c.fill(); c.clip();
  for (const [at, wd, a, col] of o.shine || []) { const y0 = -r0 + 2 * r0 * at, y1 = -r1 + 2 * r1 * at; c.save(); c.filter = `blur(${Math.max(1, wd * .35)}px)`; c.strokeStyle = col || '#fff'; c.globalAlpha = a; c.lineWidth = wd; c.lineCap = 'round'; c.beginPath(); c.moveTo(wd, y0); c.lineTo(L - wd, y1); c.stroke(); c.restore(); }
  c.restore(); };
})();
(() => { const A = window.PARTS3D;
/* a cloud with a bumpy edge: every ellipse [x, y, rx, ry] is filled with many small discs (bigger in the middle), all one layer, then softened.
   o: colour, under (colour of its lower side), blur, alpha, seed, n discs per ellipse */
A.cloud = (c, list, o = {}) => { const W = c.canvas.width, H = c.canvas.height, [k, g] = A.layer(W, H), rn = A.rng(o.seed || 4); g.fillStyle = o.colour || '#ffffff';
  for (const [x, y, rx, ry] of list) for (let i = 0; i < (o.n || 90) * 3; i++) { const a = rn() * 6.283, edge = i % 3 > 0, q = edge ? .7 + .45 * rn() : Math.sqrt(rn()) * .85, r = Math.min(rx, ry) * (edge ? .03 + .15 * rn() * rn() : .18 + .2 * rn()); g.globalAlpha = edge ? .2 + .45 * rn() : .5 + .4 * rn(); g.beginPath(); g.arc(x + Math.cos(a) * q * (rx - r * .5), y + Math.sin(a) * q * (ry - r * .5), r, 0, 7); g.fill(); }
  /* break the inside and the edge with noise so no disc shows */
  g.globalCompositeOperation = 'destination-out'; g.globalAlpha = o.torn ?? .75; g.drawImage(A.noise(W, H, {seed: (o.seed || 4) + 3, size: 90, cut: .46, edge: .3, oct: 6, scale: 3, color: [0, 0, 0]}), 0, 0); g.globalCompositeOperation = 'source-over';
  if (o.under) { g.globalAlpha = 1; g.globalCompositeOperation = 'source-atop'; for (const [x, y, rx, ry] of list) A.pool(g, x, y + ry * .8, rx, ry * .7, o.under, .85, 'source-atop'); }
  c.save(); c.globalAlpha = o.alpha ?? 1; c.filter = `blur(${o.blur ?? 6}px)`; c.drawImage(k, 0, 0); c.restore(); };
/* warm broad sun rays: [angle, spread, length] wedges from (x, y) */
A.sunFan = (c, x, y, rays, col = '#fff0e4', a = .75) => { c.save(); c.globalCompositeOperation = 'screen'; c.filter = 'blur(12px)'; for (const [an, sp, len] of rays) { c.fillStyle = A.lin(c, x, y, x + Math.cos(an) * len, y + Math.sin(an) * len, [col, col + '00']); c.globalAlpha = a; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(an - sp) * len, y + Math.sin(an - sp) * len); c.lineTo(x + Math.cos(an + sp) * len, y + Math.sin(an + sp) * len); c.fill(); } c.restore(); };
/* a translucent umbrella seen a little from below, painted from traced frame points.
   o: top (outer edge, from the left tip over the dome to the right tip), tips (lower tips from right to left), hub, under [colours top to bottom], outer [colours left to right],
   cap (polygon of the far outer panel), stretch (ends of the stretchers), foot [x, handle top y, hook bottom y], w (shaft width), alpha, patches [x, y, rx, ry, colour, a] */
A.brolly = (c, o) => { const W = c.canvas.width, H = c.canvas.height, [k, g] = A.layer(W, H), [hx, hy] = o.hub, T = o.top, B = o.tips, L = T[0], R = T[T.length - 1];
  const scallop = (p, q, lift) => g.quadraticCurveTo((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - lift, ...q), ring = [R, ...B, L];
  const canopy = () => { g.beginPath(); g.moveTo(...L); for (let i = 1; i < T.length - 1; i++) g.quadraticCurveTo(...T[i], (T[i][0] + T[i + 1][0]) / 2, (T[i][1] + T[i + 1][1]) / 2); g.lineTo(...R); for (let i = 1; i < ring.length; i++) scallop(ring[i - 1], ring[i], Math.hypot(ring[i][0] - ring[i - 1][0], ring[i][1] - ring[i - 1][1]) * (o.scallop ?? .17)); g.closePath(); };
  const ys = [...T, ...B].map(p => p[1]), y0 = Math.min(...ys), y1 = Math.max(...ys), x0 = L[0], x1 = R[0], w = o.w || 4;
  const line = (p, q, col, lw, bow = 0) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.moveTo(...p); g.quadraticCurveTo((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - bow, ...q); g.stroke(); };
  g.lineCap = g.lineJoin = 'round';
  /* shaft and hook below the cloth */
  const [fx, hh, hb] = o.foot, r = o.hookR ?? (hb - hh) * .34;
  line([hx, hy], [fx, hh], A.lin(g, 0, hy, 0, hh, ['#2a80a0', '#e05898', '#d870c0', '#b070c8']), w);
  const hook = () => { g.beginPath(); g.moveTo(fx, hh); g.lineTo(fx - 1, hb - r); g.arc(fx - 1 + r, hb - r, r, Math.PI, -.12, true); };
  hook(); g.strokeStyle = A.lin(g, 0, hh, 0, hb, ['#8c58b8', '#b472c8', '#c884d0']); g.lineWidth = w * 1.75; g.stroke(); g.save(); g.translate(-w * .3, 0); hook(); g.strokeStyle = '#f4c8f480'; g.lineWidth = w * .45; g.stroke(); g.restore();
  /* cloth, lit from behind */
  g.save(); canopy(); g.globalAlpha = o.alpha ?? .95; g.fillStyle = A.lin(g, 0, y0, 0, y1, o.under); g.fill(); g.globalAlpha = 1; g.clip();
  ring.forEach((p, i) => { if (!i) return; const q = ring[i - 1]; g.fillStyle = A.lin(g, ...q, ...p, i % 2 ? ['#ffffff38', '#ffffff00', '#80206830'] : ['#80206818', '#ffffff10', '#ffffff30']); g.beginPath(); g.moveTo(hx, hy - 6); g.lineTo(...q); g.lineTo(...p); g.closePath(); g.fill(); });
  A.pool(g, x0 + (x1 - x0) * .2, y1 - 12, (x1 - x0) * .25, (y1 - y0) * .35, '#a860c0', .6); A.pool(g, x0 + (x1 - x0) * .78, hy + 18, (x1 - x0) * .25, (y1 - y0) * .3, '#ff98b8', .55); A.pool(g, hx, hy, (x1 - x0) * .2, (y1 - y0) * .25, '#a82880', .3);
  for (const [px, py, rx, ry, col, a] of o.patches || []) { g.save(); g.filter = 'blur(2px)'; g.globalAlpha = a; g.fillStyle = col; g.beginPath(); g.ellipse(px, py, rx, ry, -.35, 0, 7); g.fill(); g.restore(); }
  /* the outer side rolling over the top: a band under the upper edge */
  g.save(); g.filter = 'blur(1.4px)'; g.beginPath(); g.moveTo(L[0] - 8, L[1] + 4); for (const p of T) g.lineTo(p[0], p[1] - 6); g.lineTo(R[0] + 8, R[1] + 4); for (let i = T.length - 1; i >= 0; i--) { const t = i / (T.length - 1), e = Math.sin(t * Math.PI); g.lineTo(T[i][0] + (hx - T[i][0]) * .05, T[i][1] + 5 + e * (y1 - y0) * .14); } g.closePath(); g.fillStyle = A.lin(g, x0, 0, x1, 0, o.outer); g.fill(); g.restore();
  if (o.cap) { g.save(); g.filter = 'blur(.8px)'; g.beginPath(); o.cap.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fillStyle = A.lin(g, 0, o.cap[1][1], 0, o.cap[o.cap.length - 1][1], o.capCol || ['#e8a070', '#d88878']); g.fill(); g.restore(); }
  /* ribs and the nearly flat stretchers */
  for (const p of ring) line([hx, hy - 4], p, '#8c3a8870', 1, Math.abs(p[0] - hx) * .2);
  for (const p of o.stretch) line([hx, hy + 2], p, '#5a3484c0', 1.1, -2);
  g.restore();
  /* seam along the scallops */
  g.beginPath(); g.moveTo(...R); for (let i = 1; i < ring.length; i++) scallop(ring[i - 1], ring[i], Math.hypot(ring[i][0] - ring[i - 1][0], ring[i][1] - ring[i - 1][1]) * (o.scallop ?? .17)); g.strokeStyle = '#b04c90a0'; g.lineWidth = 1; g.stroke();
  /* the teal ferrule seen through the cloth, the hub */
  g.fillStyle = A.lin(g, 0, hy - (o.up ?? 26), 0, hy + (y1 - y0) * .42, ['#3a6a9c', '#1c7c9c', '#1c7c9c00']); g.beginPath(); g.moveTo(hx - 1.5, hy - (o.up ?? 26)); g.lineTo(hx + 2.5, hy - (o.up ?? 26)); g.lineTo(hx + w * .7, hy + 6); g.lineTo(hx + .5, hy + (y1 - y0) * .42); g.lineTo(hx - w * .7, hy + 6); g.fill(); A.pool(g, hx, hy, 8, 6, '#2a5890', .9);
  c.save(); c.filter = 'blur(.7px)'; c.drawImage(k, 0, 0); c.restore(); };
})();
(() => { const A = window.PARTS3D;
/* focus that changes over the picture: every pixel gets its own blur radius from spots [x, y, rx, ry, radius] (full inside, gone at the rim),
   mixed between a few blurred copies, so there is one soft edge and never a sharp copy inside a haze */
A.focusBlur = (src, spots, levels = [0, 2.5, 5, 8, 12, 17]) => { const w = src.width, h = src.height, imgs = levels.map(b => { const [k, g] = A.layer(w, h); if (b) g.filter = `blur(${b}px)`; g.drawImage(src, 0, 0); return g.getImageData(0, 0, w, h).data; }), [out, o] = A.layer(w, h), im = o.createImageData(w, h), d = im.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let r = 0; for (const [sx, sy, rx, ry, p] of spots) { const q = Math.hypot((x - sx) / rx, (y - sy) / ry); if (q < 1) r = Math.max(r, p * A.ease((1 - q) / .65)); }
    let i = 0; while (i < levels.length - 2 && r > levels[i + 1]) i++; const k = A.clamp((r - levels[i]) / (levels[i + 1] - levels[i])), n = (y * w + x) * 4, a = imgs[i], b = imgs[i + 1], a0 = a[n + 3] * (1 - k), a1 = b[n + 3] * k, al = a0 + a1; if (al) { for (let j = 0; j < 3; j++) d[n + j] = (a[n + j] * a0 + b[n + j] * a1) / al; d[n + 3] = al; } }
  o.putImageData(im, 0, 0); return out; };
})();
