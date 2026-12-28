/* Liquid glass that is a solid block, not a plate with an outline. Every ray is bent on the way in, runs through the block, can hit letters that stand INSIDE it, is bent on the way out and only then
   sees the picture behind. Edge shine, darker underside, smeared reflections and the bent background come out of that; nothing is drawn round it.
   GLASS(behind, o) -> canvas of the same size, only the glass (transparent elsewhere): c.drawImage(behind, 0, 0); c.drawImage(GLASS(behind, o), 0, 0)
   behind   canvas with everything that is behind the glass, finished and out of focus. An empty or plain ground makes dull glass: it lives from what it bends
   o.quad   four corners of the FRONT as seen in the picture (top left, top right, bottom right, bottom left; go on past the round corners). Any slant: the block gets the true perspective
   o.depth .16  thickness, o.round .4  corner radius, o.edge .07  how far the edge is rounded: all as shares of the height (edge at most half the depth)
   o.tint "#e39be8", o.milk .55 (0 clear water .. 1 milky), o.low "#b95cc4" colour of long ways through the glass (underside, corners), o.ior 1.38, o.rough 2 (blur of what is behind), o.far .9 (distance of the background, in heights)
   o.word   (c, w, h) => draw the letters flat in black on a canvas w x h (the front of the block); o.wordAt [.35, .8] from front to back; o.face, o.side colours
   o.inside (c, w, h) => things that float in the middle: sparkles, bubbles
   o.room   (c, w, h) => the room for reflections, all round the block: w = 360 degrees (middle = behind the camera), h = up to down. Large soft windows, strips; default: two windows
   o.lamp [-.3, -1]  where the light comes from, on the front (left, above): that border shines, the opposite one goes deep
   o.shine 1, o.lens 30 (degrees, vertical), o.ss 2 (samples per pixel side)
   A still or a few hero shots: some seconds a frame without a graphics card. For buttons on a website: Kit.glass(). Example: python parts.py code glass */
window.GLASS = (() => {
  const lay = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const rgb = s => { const c = lay(1, 1).getContext('2d'); c.fillStyle = s; c.fillRect(0, 0, 1, 1); return [...c.getImageData(0, 0, 1, 1).data].slice(0, 3).map(v => (v / 255) ** 2.2); };
  const FS = `#version 300 es
precision highp float; out vec4 O; uniform sampler2D bg, word, room, inn; uniform mat3 M, Mi; uniform vec3 T, tint, low, face, side; uniform vec2 res; uniform float f, D, r, e, milk, ior, rough, far, shine, ss; uniform vec2 b, za, lamp; uniform bool hasW, hasI;
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
float sd(vec3 p){ vec2 q = abs(p.xy) - b + r; float d = length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; vec2 k = vec2(d, abs(p.z) - D) + e; return length(max(k, 0.)) + min(max(k.x, k.y), 0.) - e; }
vec3 nor(vec3 p){ vec2 h = vec2(1.2, 0.); return normalize(vec3(sd(p + h.xyy) - sd(p - h.xyy), sd(p + h.yxy) - sd(p - h.yxy), sd(p + h.yyx) - sd(p - h.yyx))); }
vec2 uv(vec3 p){ return p.xy / b * .5 + .5; }
vec3 look(vec3 d){ d = normalize(M * d); vec2 u = vec2(atan(d.x, -d.z) / 6.2832 + .5, acos(clamp(-d.y, -1., 1.)) / 3.1416); return lin(textureLod(room, u, 1.5).rgb); }
vec3 back(vec3 p, vec3 d){ vec3 P = M * p + T, V = normalize(M * d); if (V.z < .12) return look(d); P += V * far / V.z; vec2 u = (P.xy / P.z * f + res * .5) / res; return lin(textureLod(bg, clamp(u, .002, .998), rough).rgb); }
vec3 edge(vec3 col, vec3 n, float k){ float s = length(n.xy); if (s < .02) return col; float a = dot(n.xy, lamp) / s, up = smoothstep(.1, .95, a), down = 1. - smoothstep(-.9, -.1, a);
  float line = smoothstep(.86, 1., s), band = exp(-pow((s - .42) / .17, 2.)); col = mix(col, vec3(1., .97, 1.), k * (up * (line * .85 + band * .24) + (1. - down) * line * .3)); return mix(col, low * .85, k * down * smoothstep(.04, .5, s) * .9); }
vec3 far1;
vec4 shot(vec2 px){
  vec3 o = Mi * (-T), d = normalize(Mi * vec3((px - res * .5) / f, 1.)); float t = max(0., length(o) - length(vec3(b, D)) - 5.), s = 0.; bool hit = false, done2 = false;
  for (int i = 0; i < 90; i++) { s = sd(o + d * t); if (s < .15) { hit = true; break; } t += s; if (t > 9000.) break; } if (!hit) return vec4(0.);
  vec3 p = o + d * t, n = nor(p); float c = max(0., -dot(d, n)), F = .035 + .965 * pow(1. - c, 5.); vec3 refl = look(reflect(d, n)) * F * shine;
  vec3 k = refract(d, n, 1. / ior), q = p - n * 1.; float way = 0.; vec3 col = vec3(0.), through = vec3(1.), end = vec3(0.); far1 = vec3(0.); bool done = false;
  for (int j = 0; j < 3 && !done; j++) {
    float u = 0.; for (int i = 0; i < 70; i++) { float v = -sd(q + k * u); if (v < .12 && u > 1.) break; u += max(v, .6); }
    if (hasW) { float z0 = q.z, zd = k.z; float a = 0.; bool was = false; for (int i = 0; i < 110; i++) { float g = u * (float(i) + .5) / 110.; vec3 w = q + k * g; bool in_ = w.z > za.x && w.z < za.y; float m = in_ ? textureLod(word, uv(w), 0.).r : 0.;
        if (m > .5) { float l = way + g, fog = exp(-l * milk * .0042); vec2 h = vec2(1.5) / (b * 2.); vec2 gr = vec2(textureLod(word, uv(w) + vec2(h.x, 0.), 1.).r - textureLod(word, uv(w) - vec2(h.x, 0.), 1.).r, textureLod(word, uv(w) + vec2(0., h.y), 1.).r - textureLod(word, uv(w) - vec2(0., h.y), 1.).r);
          vec3 cw = was ? mix(side, side * 1.35, clamp(.5 + dot(gr, vec2(.6, .8)), 0., 1.)) : face * (1.06 - .12 * uv(w).y); end = mix(tint, cw, fog); done = true; done2 = true; break; } if (in_) was = true; } if (done) break; }
    if (hasI) { float g = -q.z / k.z; if (g > 0. && g < u) { vec4 m = textureLod(inn, uv(q + k * g), 0.); col += through * lin(m.rgb) * m.a * .8; through *= 1. - m.a * .8; } }
    q += k * u; way += u; vec3 m = nor(q), x = refract(k, -m, ior); if (j == 0) far1 = m;
    if (dot(x, x) > .01) { end = back(q, x); float c2 = max(0., dot(x, m)), F2 = .04 + .96 * pow(1. - c2, 5.); end = mix(end, look(reflect(k, -m)), F2 * .6); done = true; }
    else { k = reflect(k, -m); q -= m * 1.5; end = look(k); }
  }
  float H = b.y * 2., deep = 1. - exp(-max(0., way - D * 2.1) / H * 2.2), fill = 1. - exp(-way / H * milk * 5.); vec3 body = mix(end, end * tint * 1.15, .35);
  body = mix(body, tint, fill * .9); body = mix(body, low, deep * .5); if (!done2) body = edge(body, far1, .7); col += through * body; col = edge(col, n, 1.); return vec4(col * (1. - F) + refl, 1.);
}
void main(){ vec2 px = vec2(gl_FragCoord.x, res.y * ss - gl_FragCoord.y) / ss; vec4 a = vec4(0.); for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) a += shot(px + (vec2(i, j) - .5) * .5 / ss); a /= 4.; O = vec4(a.a > 0. ? pow(max(a.rgb / a.a, 0.), vec3(1. / 2.2)) * a.a : vec3(0.), a.a); }`;
  const room0 = (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fff'); g.addColorStop(.5, '#e6d3f0'); g.addColorStop(1, '#8a5aa0'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.filter = 'blur(6px)'; c.fillStyle = '#fff'; c.fillRect(w * .3, h * .12, w * .16, h * .22); c.fillRect(w * .56, h * .2, w * .06, h * .3); };
  /* the picture of a flat square onto four corners: columns = where x, y and the middle go */
  const homo = q => { const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, z = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / z, h = (dx1 * sy - sx * dy1) / z;
    const a = [x1 - x0 + g * x1, y1 - y0 + g * y1, g], b = [x3 - x0 + h * x3, y3 - y0 + h * y3, h], c = [x0, y0, 1]; return [a, b, c.map((v, i) => v + a[i] / 2 + b[i] / 2)]; };
  return (behind, o) => {
    const W = behind.width, H = behind.height, ss = o.ss || 2, f = H / 2 / Math.tan((o.lens || 30) * Math.PI / 360), K = v => [(v[0] - W / 2 * v[2]) / f, (v[1] - H / 2 * v[2]) / f, v[2]], len = v => Math.hypot(...v), mul = (v, k) => v.map(x => x * k);
    const [a, b, c] = homo(o.quad).map(K), h = 300, w = h * len(a) / len(b), s = h / len(b), X = mul(a, s / w), Y = mul(b, s / h), T = mul(c, s); let Z = [X[1] * Y[2] - X[2] * Y[1], X[2] * Y[0] - X[0] * Y[2], X[0] * Y[1] - X[1] * Y[0]]; Z = mul(Z, 1 / len(Z)); if (T[2] < 0) throw Error('GLASS: corners in the wrong order');
    const D = (o.depth ?? .16) * h, m = [...X, ...Y, ...Z], det = X[0] * (Y[1] * Z[2] - Z[1] * Y[2]) - Y[0] * (X[1] * Z[2] - Z[1] * X[2]) + Z[0] * (X[1] * Y[2] - Y[1] * X[2]);
    const inv = [Y[1] * Z[2] - Z[1] * Y[2], Z[1] * X[2] - X[1] * Z[2], X[1] * Y[2] - Y[1] * X[2], Z[0] * Y[2] - Y[0] * Z[2], X[0] * Z[2] - Z[0] * X[2], Y[0] * X[2] - X[0] * Y[2], Y[0] * Z[1] - Z[0] * Y[1], Z[0] * X[1] - X[0] * Z[1], X[0] * Y[1] - Y[0] * X[1]].map(v => v / det);
    T.forEach((v, i) => T[i] = v + Z[i] * D / 2);      // the corners are those of the front
    const cv = lay(W * ss, H * ss), g = cv.getContext('webgl2', {premultipliedAlpha: true, preserveDrawingBuffer: true, antialias: false}); if (!g) throw Error('GLASS needs WebGL2');
    const sh = (t, x) => { const q = g.createShader(t); g.shaderSource(q, x); g.compileShader(q); if (!g.getShaderParameter(q, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(q)); return q; }, P = g.createProgram();
    g.attachShader(P, sh(g.VERTEX_SHADER, '#version 300 es\nvoid main(){ vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1.; gl_Position = vec4(p, 0., 1.); }')); g.attachShader(P, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(P); g.useProgram(P);
    const U = n => g.getUniformLocation(P, n); let unit = 0; const tex = (n, cv2) => { g.activeTexture(g.TEXTURE0 + unit); g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, cv2); g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE); g.uniform1i(U(n), unit++); };
    const flat = (fn, W2, H2, inv2) => { const k = lay(W2, H2), x = k.getContext('2d'); if (inv2) { x.fillStyle = '#000'; } fn(x, W2, H2); if (!inv2) return k; const k2 = lay(W2, H2), y = k2.getContext('2d'); y.fillStyle = '#000'; y.fillRect(0, 0, W2, H2); x.setTransform(1, 0, 0, 1, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'source-in'; x.fillStyle = '#fff'; x.fillRect(0, 0, W2, H2); y.drawImage(k, 0, 0); return k2; }, ww = Math.round(w * 2), hh = h * 2;
    tex('bg', behind); tex('word', flat(o.word || (() => {}), ww, hh, 1)); tex('room', flat(o.room || room0, 1024, 512)); tex('inn', flat(o.inside || (() => {}), ww, hh));
    g.uniformMatrix3fv(U('M'), false, m); g.uniformMatrix3fv(U('Mi'), false, inv); g.uniform3f(U('T'), ...T); g.uniform2f(U('b'), w / 2, h / 2); g.uniform2f(U('res'), W, H); { const l = o.lamp || [-.3, -1], q = Math.hypot(...l); g.uniform2f(U('lamp'), l[0] / q, l[1] / q); } const wa = o.wordAt || [.35, .8]; g.uniform2f(U('za'), -D / 2 + wa[0] * D, -D / 2 + wa[1] * D); g.uniform1i(U('hasW'), o.word ? 1 : 0); g.uniform1i(U('hasI'), o.inside ? 1 : 0);
    Object.entries({tint: o.tint || '#e39be8', low: o.low || '#b95cc4', face: o.face || '#a83f9a', side: o.side || '#cf6cc8'}).forEach(([n, v]) => g.uniform3f(U(n), ...rgb(v)));
    Object.entries({f, D: D / 2, r: (o.round ?? .4) * h, e: Math.min((o.edge ?? .07) * h, D / 2 - .5), milk: o.milk ?? .55, ior: o.ior || 1.38, rough: o.rough ?? 2, far: (o.far ?? .9) * h, shine: o.shine ?? 1, ss}).forEach(([n, v]) => g.uniform1f(U(n), v));
    g.viewport(0, 0, W * ss, H * ss); g.drawArrays(g.TRIANGLES, 0, 3); const out = lay(W, H), x = out.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(cv, 0, 0, W, H); g.getExtension('WEBGL_lose_context')?.loseContext(); return out;
  };
})();
