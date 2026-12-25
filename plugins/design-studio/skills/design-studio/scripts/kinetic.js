/* Words that carry a whole film (a song, a voice, a script). Copy into the project, load after GSAP and after the fonts are ready.
   const K = kinetic(tl);                     tl = the paused timeline HyperFrames plays. A box is an empty, positioned element with a width and a height
   K.tower("#box", words)                     the words build a house: one wall, round the corner, the other wall. The camera turns with them
   K.board("#box", words)                     the words build one tight block; the camera always stands on the newest word and the one before it
   K.wheel("#box", ["a", "b", ...], stops)    a list rolls, the one in the middle is lit. stops = [[second, index], ...]
   K.ring("#box", "I CANNOT FOCUS ", 0, 5)    a sentence runs round and round, from second 0 to 5. The middle stays free for one thing
   K.slam("#el", 6.8)                         the last word: far too large for a moment, then it stands
   words = [["every", .3], ["you", .8, {hot: 1}], ...]     [text, second it is heard, options]. Options: hot (accent colour), size (1 = normal), font, color
     tower: wall "left" or "right" (alone it changes after every two words)       board: at "right" or "below" the word before (alone: below, short words right)
   Colours: --ink and --accent on the box. Weight, letters and font come from the box's CSS. */
function kinetic(tl) {
  const $ = q => typeof q === "string" ? document.querySelector(q) : q, el = (p, css) => { const e = document.createElement("div"); e.style.cssText = css; p.appendChild(e); return e; };
  const word = (p, [text, , o = {}]) => { const e = el(p, `position:absolute;left:0;top:0;white-space:nowrap;line-height:1;font-size:100px;color:${o.color || (o.hot ? "var(--accent,#e5202b)" : "var(--ink,#fff)")}${o.font ? ";font-family:" + o.font : ""}`); e.textContent = text; return [e, e.offsetWidth / 100]; };
  const go = (e, was, to, t, d, ease) => tl.fromTo(e, was, { ...to, duration: d, ease, immediateRender: false }, Math.max(0, t));
  const gap = (ws, i) => i + 1 < ws.length ? ws[i + 1][1] - ws[i][1] : 9;                       // a move is over before the next word comes
  return {
    tower(box, ws, o = {}) {
      box = $(box); const W = box.clientWidth, fill = o.fill || .74, grow = o.grow || 1.07, seen = { right: o.show || 24, left: 90 - (o.show || 24) }; box.style.perspective = W * 2.2 + "px";
      const cam = el(box, "position:absolute;left:50%;top:50%;width:0;height:0;transform-style:preserve-3d"), pos = el(cam, "position:absolute;transform-style:preserve-3d"), house = el(pos, "position:absolute;transform-style:preserve-3d");
      const wall = { right: el(house, "position:absolute;transform-origin:0 0"), left: el(house, "position:absolute;transform-origin:0 0;transform:rotateY(-90deg)") }, y = { right: 0, left: 0 }; let was = null;
      ws.forEach((w, i) => {
        const [, t, q = {}] = w, s = q.wall || (Math.floor(i / 2) % 2 ? "left" : "right"), [e, ratio] = word(wall[s], w), wide = W * .5 * Math.pow(grow, i) * (q.size || 1), size = Math.min(wide / ratio, wide * .55), ww = size * ratio, h = size * .86;
        const other = s === "right" ? "left" : "right", top = Math.max(y[s], y[other] - h * 1.6); y[s] = top + h;
        gsap.set(e, { fontSize: size, x: s === "right" ? size * .06 : -ww - size * .06, y: top, transformOrigin: "50% 0%", autoAlpha: 0 });
        const b = seen[s] * Math.PI / 180, d = Math.min(o.d || .42, Math.max(.16, gap(ws, i) * .95)), mid = ww / 2 + size * .06, near = s === "right" ? Math.cos(b) : Math.sin(b);
        const now = { turn: seen[s], x: s === "right" ? -mid * Math.cos(b) : mid * Math.sin(b), y: -(top + h * .3), z: s === "right" ? mid * Math.sin(b) : mid * Math.cos(b), k: W * fill / (ww * near + W * .12 * Math.pow(grow, i)) };
        was = was || { ...now, k: now.k * .8 };
        go(house, { rotationY: was.turn }, { rotationY: now.turn }, t - .06, d, "expo.out"); go(pos, { x: was.x, y: was.y, z: was.z }, { x: now.x, y: now.y, z: now.z }, t - .06, d, "expo.out"); go(cam, { scale: was.k }, { scale: now.k }, t - .06, d, "expo.out");
        go(e, { autoAlpha: 0, scaleY: .1 }, { autoAlpha: 1, scaleY: 1 }, t - .05, Math.min(d, .2), "power3.out"); was = now;
      });
      const a = ws[0], b0 = seen[a[2] && a[2].wall || "right"]; gsap.set(house, { rotationY: b0 }); return cam;
    },
    board(box, ws, o = {}) {
      box = $(box); const W = box.clientWidth, H = box.clientHeight, fill = o.fill || .6, cam = el(box, "position:absolute;left:50%;top:50%;width:0;height:0"), sheet = el(cam, "position:absolute"); let p = null, was = null;
      ws.forEach((w, i) => {
        const [, t, q = {}] = w, [e, ratio] = word(sheet, w), size = 100 * (q.size || 1), ww = size * ratio, h = size * .84, at = q.at || (ratio < 1.3 ? "right" : "below"); let x = 0, y = 0;
        if (p) [x, y] = at === "right" ? [p.x + p.w + size * .1, p.y + p.h - h] : [p.x, p.y + p.h + size * .04];
        const r = { x, y, w: ww, h }; gsap.set(e, { fontSize: size, x, y, autoAlpha: 0 });
        const d = Math.min(o.d || .4, Math.max(.14, gap(ws, i) * .95)), f = p ? { l: Math.min(p.x, x), r: Math.max(p.x + p.w, x + ww), u: Math.min(p.y, y), d: y + h } : { l: x, r: x + ww, u: y, d: y + h };   // the newest word and the one before it stay in the picture
        const k = Math.min(W * fill / ww, W * .84 / (f.r - f.l), H * .6 / (f.d - f.u), was ? was.k * 1.25 : 9), now = { x: -(f.l + f.r) / 2, y: -(f.u + f.d) / 2, k }; was = was || { ...now, k: k * .85 };
        go(cam, { scale: was.k }, { scale: k }, t - .06, d, "expo.out"); go(sheet, { x: was.x, y: was.y }, { x: now.x, y: now.y }, t - .06, d, "expo.out");
        go(e, { autoAlpha: 0, y: y + h * .35, filter: "blur(6px)" }, { autoAlpha: 1, y, filter: "blur(0px)" }, t - .05, Math.min(d, .22), "power3.out"); p = r; was = now;
      });
      return cam;
    },
    wheel(box, list, stops, o = {}) {
      box = $(box); const size = o.size || 90, step = size * (o.step || 1.25), dim = o.dim ?? .22, col = el(box, `position:absolute;left:0;top:50%;width:100%;margin-top:${-step / 2}px`), rows = list.map((t, i) => { const e = el(col, `position:absolute;left:0;width:100%;top:${i * step}px;height:${step}px;line-height:${step}px;font-size:${size}px;text-align:${o.align || "center"};white-space:nowrap;color:var(--ink,#fff)`); e.textContent = t; return e; });
      const lit = (i, k) => ({ opacity: i === k ? 1 : Math.max(.05, dim - .05 * (Math.abs(i - k) - 1)), color: i === k ? "var(--accent,#e5202b)" : "var(--ink,#fff)" }); let was = stops[0][1]; gsap.set(col, { y: -was * step }); rows.forEach((r, i) => gsap.set(r, lit(i, was)));
      stops.slice(1).forEach(([t, k]) => { const d = o.d || .34; go(col, { y: -was * step }, { y: -k * step }, t - d * .6, d, "back.out(1.3)"); rows.forEach((r, i) => { tl.set(r, { color: lit(i, k).color }, t); go(r, { opacity: lit(i, was).opacity }, { opacity: lit(i, k).opacity }, t - d * .6, d, "power2.out"); }); was = k; });
      return col;
    },
    ring(box, text, t0, t1, o = {}) {
      box = $(box); const R = Math.min(box.clientWidth, box.clientHeight) / 2, size = o.size || R * .24, rings = o.rings || 1;
      for (let q = 0; q < rings; q++) {
        const r = (o.r || R - size) + q * size * 1.05, g = el(box, "position:absolute;left:50%;top:50%;width:0;height:0"), [e, ratio] = word(g, [text.replace(/ /g, "\u00a0"), 0]); e.remove(); const n = Math.max(1, Math.round(2 * Math.PI * r / (ratio * size))), all = [...text.repeat(n)]; let run = 0;
        const parts = all.map(c => { const [s, w] = word(g, [c === " " ? "\u00a0" : c, 0]); return [s, w]; }), sum = parts.reduce((v, [, w]) => v + w, 0);
        parts.forEach(([s, w]) => { gsap.set(s, { fontSize: size, xPercent: -50, x: 0, y: -r - size / 2, transformOrigin: `50% ${r + size / 2}px`, rotation: (run + w / 2) / sum * 360 }); run += w; });
        go(g, { rotation: 0 }, { rotation: (q % 2 ? -1 : 1) * 360 * (o.turns ?? .25) }, t0, t1 - t0, "none");
      }
    },
    slam(e, t, o = {}) { e = $(e); gsap.set(e, { autoAlpha: 0 }); tl.set(e, { autoAlpha: 1 }, t - .06); go(e, { scale: .5 }, { scale: o.big || 1.7, }, t - .06, .13, "power2.in"); tl.to(e, { scale: 1, duration: .3, ease: "expo.out" }, t + .07); }
  };
}
