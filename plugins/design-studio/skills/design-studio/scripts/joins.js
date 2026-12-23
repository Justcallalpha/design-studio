/* Joins for hand-made films: one scene becomes the next, nobody sees a cut. Copy into the project, load after GSAP.
   const J = joins(tl);                       tl = the paused timeline HyperFrames plays
   J.swap(".a", ".b", 3.2)                    the person or product stays, the words round them change: old ones leave with blur while new ones arrive
   J.travel(".a", ".b", 5, {dir: "left"})     one long board: both scenes move together (left right up down), with motion blur in that direction
   J.dive(".a", ".b", 7, {into: "#screen"})   the camera goes into an object of scene a, and its surface is scene b
   J.morph("#glass", [{t: 0, x, y, w, h, r}, {t: 3, x, y, w, h, r}, ...])   one object lives through the whole film: pill, card, phone, button. It stretches where it travels and settles softly
   J.drift(".a .bg", 0, 5, {scale: 1.08})     so that nothing stands still while people read
   t = the moment the new scene is there. Scenes are full-size layers, stacked; the kit shows and hides them. Every option d = seconds. */
function joins(tl) {
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", 0); svg.setAttribute("height", 0); svg.style.position = "absolute"; document.body.appendChild(svg);
  let n = 0; const $ = q => typeof q === "string" ? document.querySelector(q) : q, seen = new Set();
  const start = e => { if (!seen.has(e)) { seen.add(e); gsap.set(e, { autoAlpha: 0 }); } };                       // a scene is hidden until its join
  const first = e => { if (!seen.has(e)) { seen.add(e); gsap.set(e, { autoAlpha: 1 }); } };
  const smear = (els, axis, most, t, d) => {                                                                       // blur along the movement only, strongest at full speed
    const id = "smear" + n++; svg.insertAdjacentHTML("beforeend", `<filter id="${id}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="0 0"/></filter>`);
    const b = svg.lastElementChild.firstElementChild, v = k => axis === "x" ? `${k} 0` : `0 ${k}`;
    tl.set(els, { filter: `url(#${id})` }, t).fromTo(b, { attr: { stdDeviation: v(0) } }, { attr: { stdDeviation: v(most) }, duration: d / 2, ease: "power2.in", immediateRender: false }, t)
      .to(b, { attr: { stdDeviation: v(0) }, duration: d / 2, ease: "power2.out" }, t + d / 2).set(els, { filter: "none" }, t + d);
  };
  return {
    swap(a, b, t, o = {}) {
      a = $(a); b = $(b); const d = o.d || .4, k = o.move ?? 90; first(a); start(b);
      tl.fromTo(a, { y: 0, scale: 1, opacity: 1, filter: "blur(0px)" }, { y: -k, scale: 1.05, opacity: 0, filter: "blur(18px)", duration: d, ease: "power2.in", immediateRender: false }, t - d * .85).set(a, { autoAlpha: 0 }, t + d * .15)
        .set(b, { autoAlpha: 1 }, t - .06).fromTo(b, { y: k, scale: .97, opacity: 0, filter: "blur(16px)" }, { y: 0, scale: 1, opacity: 1, filter: "blur(0px)", duration: d + .15, ease: "expo.out", immediateRender: false }, t - .06);
    },
    travel(a, b, t, o = {}) {
      a = $(a); b = $(b); const d = o.d || .7, [axis, s] = { left: ["x", -1], right: ["x", 1], up: ["y", -1], down: ["y", 1] }[o.dir || "left"], P = axis + "Percent", at = t - d * .55; first(a); start(b);
      tl.set(b, { autoAlpha: 1 }, at).fromTo(a, { [P]: 0 }, { [P]: s * 100, duration: d, ease: "power3.inOut", immediateRender: false }, at).fromTo(b, { [P]: -s * 100 }, { [P]: 0, duration: d, ease: "power3.inOut", immediateRender: false }, at).set(a, { autoAlpha: 0 }, at + d);
      smear([a, b], axis, o.blur ?? 34, at, d);
    },
    dive(a, b, t, o = {}) {
      a = $(a); b = $(b); const d = o.d || .8, at = t - d * .6, A = a.getBoundingClientRect(), I = (o.into ? $(o.into) : a).getBoundingClientRect(), r = o.r ?? 40; first(a); start(b);
      const box = o.into ? { l: I.left - A.left, t: I.top - A.top, w: I.width, h: I.height } : { l: A.width * .4, t: A.height * .4, w: A.width * .2, h: A.height * .2 }, z = Math.max(A.width / box.w, A.height / box.h) * 1.02, cx = box.l + box.w / 2, cy = box.t + box.h / 2;
      const p = { v: 0, get k() { return this.v; }, set k(v) { this.v = v; draw(); } }, end = { x: A.width / 2 - cx, y: A.height / 2 - cy };
      const draw = () => {                                                                                       // both scenes read the same camera, so the edge of the object stays the edge of the new scene
        const k = p.k, s = Math.pow(z, k), m = z > 1.001 ? (s - 1) / (z - 1) : k, x = end.x * m, y = end.y * m;
        gsap.set(a, { transformOrigin: `${cx}px ${cy}px`, x, y, scale: s });
        const w = box.w * s, h = box.h * s, l = cx + x - w / 2, u = cy + y - h / 2, f = v => Math.max(0, v).toFixed(1) + "px";
        gsap.set(b, { clipPath: `inset(${f(u)} ${f(A.width - l - w)} ${f(A.height - u - h)} ${f(l)} round ${(r * s * (1 - k ** 4)).toFixed(1)}px)`, transformOrigin: "50% 50%", scale: 1 + .12 * (1 - k), opacity: Math.min(1, k * 5) });
      };
      tl.set(b, { autoAlpha: 1 }, at).fromTo(p, { k: 0 }, { k: 1, duration: d, ease: "power3.inOut", immediateRender: false }, at).set(b, { clipPath: "none" }, at + d + .01).set(a, { autoAlpha: 0 }, at + d + .01);
    },
    morph(e, poses, o = {}) {
      e = $(e); const put = q => ({ x: q.x, y: q.y, width: q.w, height: q.h, borderRadius: q.r ?? Math.min(q.w, q.h) / 2 }); gsap.set(e, { position: "absolute", left: 0, top: 0, ...put(poses[0]) });
      poses.slice(1).forEach((q, i) => {
        const p = poses[i], d = q.d || o.d || .8, at = q.t - d * .5, dx = q.x + q.w / 2 - p.x - p.w / 2, dy = q.y + q.h / 2 - p.y - p.h / 2, far = Math.min(.16, Math.hypot(dx, dy) / 6000), h = Math.abs(dx) > Math.abs(dy);
        tl.fromTo(e, put(p), { ...put(q), duration: d, ease: "back.inOut(1.15)", immediateRender: false }, at)
          .to(e, { scaleX: h ? 1 + far : 1 - far / 2, scaleY: h ? 1 - far / 2 : 1 + far, duration: d * .5, ease: "sine.in" }, at).to(e, { scaleX: 1, scaleY: 1, duration: d * .8, ease: "elastic.out(1,.6)" }, at + d * .5);
      });
    },
    drift(e, t0, t1, o = {}) { tl.fromTo(e, { scale: 1, x: 0, y: 0 }, { scale: o.scale ?? 1.06, x: o.x || 0, y: o.y || 0, duration: t1 - t0, ease: "none", immediateRender: false }, t0); }
  };
}
