// Prices by coat and size: choose twice, read one answer. The dog in the picture changes with it (dog.js listens for "coat"). Sample content.
(() => {
  const $ = s => document.querySelector(s), time = m => [m >= 60 && `${Math.floor(m / 60)} h`, m % 60 && `${m % 60} min`].filter(Boolean).join(' ');
  const KG = ['Under 10 kg', '10 to 25 kg', 'Over 25 kg'], dog = (name, price, min, inc) => KG.map((size, i) => ({ size, name, price: price[i], min: min[i], inc }));
  const COATS = [
    dog('Bath and tidy', [45, 55, 70], [60, 75, 90], ['Shampoo chosen for the skin', 'Towel and low-speed dryer', 'Loose hair brushed out', 'Nails trimmed, ears cleaned']),
    dog('Full groom', [75, 90, 110], [90, 120, 150], ['Bath and conditioner', 'Brushed out to the skin, small mats removed', 'Trimmed to the length you ask for', 'Nails, ears and hair between the pads']),
    dog('Full groom with hand drying', [85, 100, 125], [120, 150, 180], ['Bath and conditioner for curls', 'Dried by hand and brushed straight', 'Scissor cut all over, face and feet', 'Nails trimmed, ears cleaned and plucked if needed']),
    [{ size: 'Short hair', name: 'Cat brush and nails', price: 60, min: 45, inc: ['A room with no dogs in it', 'Damp cloth or a bath, your choice', 'Loose hair combed out', 'Nail trim'] },
     { size: 'Long hair', name: 'Comb-out or lion cut', price: 95, min: 75, inc: ['A room with no dogs in it', 'Combed to the skin, mats clipped out', 'Lion cut only after we ask you', 'Nail trim'] },
     { size: 'Rex coat', name: 'Rex bath', price: 80, min: 60, inc: ['A room with no dogs in it', 'Bath to take the oil off the skin', 'Towel dried, no dryer', 'Nail trim and ear clean'] }]];
  const f = $('#ask'), out = $('#answer');
  const show = () => {
    const c = +f.coat.value, k = +f.size.value, r = COATS[c][k], cat = c === 3;
    [...$('#sizes').querySelectorAll('span')].forEach((e, i) => { e.textContent = cat ? ['Short hair', 'Long hair', 'Rex'][i] : ['Small', 'Medium', 'Large'][i]; });
    out.innerHTML = `<p class="sum"><b>$${r.price}</b> <span>${time(r.min)}</span></p><p class="what">${r.name}. ${cat ? 'Wednesday mornings only' : r.size}.</p><ul>${r.inc.map(t => `<li>${t}</li>`).join('')}</ul>`;
    $('#cat').hidden = !cat; document.dispatchEvent(new CustomEvent('coat', { detail: { c, k } }));
  };
  f.addEventListener('change', show); f.addEventListener('submit', e => e.preventDefault());
  document.querySelectorAll('.book [data-d]').forEach(r => r.classList.toggle('today', r.dataset.d.split(',').includes(String(new Date().getDay()))));
  // the header gets a ground as soon as the pinned story starts to move up under it

})();
// The change: bath foam comes up over the picture, covers it and runs off at the top; the next picture is clean underneath.
const PV = {
  d: 1500, w: .62,
  foam(w, h, seed, many) {
    let s = seed; const R = (a, b) => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return a + (b - a) * ((t ^ t >>> 14) >>> 0) / 4294967296; }, u = Math.sqrt(w * 900) / 100, B = [];
    const ball = (x, y, r) => B.push(`<g transform="translate(${x.toFixed(0)} ${y.toFixed(0)}) scale(${r.toFixed(1)})"><circle r="1" fill="url(#b)"/><ellipse cx="-.36" cy="-.42" rx=".24" ry=".14" transform="rotate(-38 -.36 -.42)" fill="#fff"/></g>`);
    for (let i = 0; i < many; i++) ball(R(0, w), R(h * .15, h * .85), R(1.6, 6.4) * u);
    // both edges are uneven, with big bubbles in front
    for (const [y, d] of [[.12, -1], [.88, 1]]) for (let x = -5 * u; x < w + 5 * u; x += R(4, 8) * u) { ball(x, h * y - d * R(0, 6) * u, R(5, 9) * u); ball(x + R(-4, 4) * u, h * y + d * R(1, 8) * u, R(3, 6.5) * u); ball(x + R(-5, 5) * u, h * y + d * R(8, 13) * u, R(1, 3) * u); }
    return `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><defs><radialGradient id="b" cx=".42" cy=".38"><stop offset="0" stop-color="#fff"/><stop offset=".62" stop-color="#f6f9ff"/><stop offset=".88" stop-color="#dbe5f8"/><stop offset="1" stop-color="#bccbec"/></radialGradient></defs><rect y="${h * .15}" width="${w}" height="${h * .7}" fill="#e6edfb"/>${B.join('')}</svg>`)}")`;
  },
  swap({ box, b, W, H, mv, el, till }) {
    const w = Math.round(W * 1.04), h = Math.round(H * 1.62), k = `${w},${h}`; till(.5);
    if (PV.k != k) { PV.k = k; PV.f = PV.foam(w, h, 11, 330); }
    const y = v => ({ transform: `translateY(${v * H}px)` });
    mv(el('fxh', box, `left:-2%;width:${w}px;height:${h}px;background:${PV.f} 0 0/100% 100%`), [{ ...y(1.02), offset: 0, easing: 'cubic-bezier(.4,.1,.5,.9)' }, { ...y(-.26), offset: .47, easing: 'linear' }, { ...y(-.35), offset: .54, easing: 'cubic-bezier(.5,.1,.6,.9)' }, { ...y(-1.68), offset: 1 }]);
    return b;
  }
};
// Photo version: one full-screen photograph per stop. Scrolling, the buttons, a sideways swipe or a tap on the picture bring the next one.
// How it changes is the site's own PV.swap: it puts the moving pieces into box and returns the scene that lies underneath; going back plays the same thing backwards.
(() => {
  const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], { min, max, abs, round } = Math;
  const RM = matchMedia('(prefers-reduced-motion:reduce)').matches, show = $('.pv'), wall = $('.pw', show), SC = $$('.ps', wall), SAY = $$('.py>*', show), TB = $$('[data-go]', show);
  const N = SC.length - 1, D = PV.d || 1100, EZ = 'cubic-bezier(.66,0,.2,1)';
  let cur = 0, want = 0, busy = false, hold = null, ht = 0, drift = [];
  const el = (c, p, css = '', html = '') => { const e = document.createElement('div'); e.className = c; e.style.cssText = css; e.innerHTML = html; p?.append(e); return e; };
  const poly = P => `polygon(${P.map(p => `${p[0].toFixed(1)}px ${p[1].toFixed(1)}px`).join(',')})`;

  function prep(a, b, back) {
    const W = wall.clientWidth, H = wall.clientHeight, A = [], box = el('fx');
    box.setAttribute('aria-hidden', 'true');
    // a second copy of a whole scene, in the state it is in now
    const copy = (s, p, x = 0, y = 0) => {
      const c = s.cloneNode(true), t = getComputedStyle($('img', s)).transform;
      c.classList.add('on'); c.style.cssText += `;inset:auto;left:${x}px;top:${y}px;width:${W}px;height:${H}px`;
      $$('img', c).forEach(i => { i.style.transform = t; }); p?.append(c); return c;
    };
    // mv(piece, from, to, start 0..1, end 0..1, easing) or mv(piece, whole list of keyframes)
    const mv = (e, f, to, t0 = 0, t1 = 1, ez = EZ) => {
      let K = f;
      if (!Array.isArray(f)) { K = [{ ...f, offset: 0 }]; if (t0) K.push({ ...f, offset: t0 }); K.at(-1).easing = ez; K.push({ ...to, offset: t1 }); if (t1 < 1) K.push({ ...to, offset: 1 }); }
      A.push(e.animate(K, { duration: D, fill: 'both', direction: back ? 'reverse' : 'normal' })); return e;
    };
    // a window of radius R (css gives its shape) that moves and grows over the picture while scene b stands still behind it; f(0..1) gives x, y from the middle and the scale
    const iris = (R, css, f, t0 = 0, t1 = 1) => {
      const k0 = 2 * R / min(W, H), w = el('fxl', box, `left:${W / 2 - R}px;top:${H / 2 - R}px;width:${2 * R}px;height:${2 * R}px;${css}`), i = el('fxh', w), n = 44, K = [], L = [];
      copy(b, i, W / 2 * -1 + R, H / 2 * -1 + R);
      for (let j = 0; j <= n; j++) {
        const { x = 0, y = 0, s } = f(j / n), g = min(1, s * k0), o = t0 + (t1 - t0) * j / n;
        K.push({ transform: `translate(${x}px,${y}px) scale(${s})`, offset: o }); L.push({ transform: `scale(${min(k0, 1 / s)}) translate(${-x * g}px,${-y * g}px)`, offset: o });
      }
      [K, L].forEach(q => { if (t0) q.unshift({ ...q[0], offset: 0 }); if (t1 < 1) q.push({ ...q.at(-1), offset: 1 }); });
      mv(w, K); mv(i, L); return w;
    };
    // for coverings: scene a is there until the middle, then it is gone
    const till = (t = .5) => mv(copy(a, box), [{ opacity: 1, offset: 0 }, { opacity: 1, offset: t }, { opacity: 0, offset: t }, { opacity: 0, offset: 1 }]);
    const under = PV.swap({ box, a, b, W, H, P: W < H, copy, mv, el, poly, till, iris });
    if (!back && under == b) {
      $$('img', b).forEach(i => mv(i, { transform: 'scale(1.12)' }, { transform: 'none' }, .1, 1, 'cubic-bezier(.2,.6,.2,1)'));
      $$('.pt', b).forEach((e, i) => mv(e, { translate: '0 .4em', opacity: 0 }, { translate: '0 0', opacity: 1 }, min(.6, (PV.w ?? .4) + .08 * i), 1, 'cubic-bezier(.2,.7,.2,1)'));
    }
    return { box, A, under };
  }
  async function swing(a, b, back) {
    const { box, A, under } = prep(a, b, back);
    under.classList.add('on'); wall.append(box); (under == b ? a : b).classList.remove('on');
    await Promise.all(A.map(x => x.finished));
    (back ? a : b).classList.add('on'); (back ? b : a).classList.remove('on'); A.forEach(x => x.cancel()); box.remove();
  }
  const ready = s => Promise.race([Promise.all($$('img', s).map(m => { m.loading = 'eager'; return m.decode().catch(() => { }); })), new Promise(r => setTimeout(r, 900))]);
  const ui = i => {
    show.dataset.i = i;
    const s = SC[i].style;
    document.documentElement.style.setProperty('--hk', s.getPropertyValue('--h') || s.getPropertyValue('--k'));
    SAY.forEach((e, k) => e.classList.toggle('on', k == i));
    TB.forEach(e => e.setAttribute('aria-pressed', e.dataset.go == i));
    dispatchEvent(new CustomEvent('stop', { detail: i }));
  };
  // while a picture stands still the camera moves in a little
  const live = () => { drift.forEach(d => d.cancel()); if (!RM) drift = $$('img', SC[cur]).map(i => i.animate([{ transform: 'none' }, { transform: 'scale(1.05)' }], { duration: 9000, easing: 'cubic-bezier(.35,0,.65,1)', fill: 'forwards' })); };
  async function go(i) {
    want = i; ui(i); if (busy) return; busy = true;
    while (cur != want) {
      const a = cur, b = want;
      await ready(SC[b]);
      if (!RM) await swing(SC[min(a, b)], SC[max(a, b)], b < a);
      cur = b; SC.forEach((s, k) => s.classList.toggle('on', k == b)); live();
    }
    busy = false;
  }
  // with a wall after the pictures (.up) the last picture stays one screen longer, for the wall to come up over it
  const span = () => show.offsetHeight - innerHeight * (show.classList.contains('up') ? 2 : 1), at = () => round(min(1, max(0, (scrollY - show.offsetTop) / span())) * N);
  // a button goes straight to its picture; the scroll position follows without playing the ones in between
  const jump = i => {
    hold = show.offsetTop + span() * i / N; clearTimeout(ht); ht = setTimeout(() => { hold = null; }, 1800);
    scrollTo({ top: hold, behavior: RM ? 'instant' : 'smooth' }); go(i);
  };
  addEventListener('scroll', () => {
    if (hold != null) { if (abs(scrollY - hold) < 3) hold = null; return; }
    const i = at(); if (i != want) go(i);
  }, { passive: true });
  ['wheel', 'touchstart'].forEach(e => addEventListener(e, () => { hold = null; }, { passive: true }));
  TB.forEach(b => b.addEventListener('click', () => jump(+b.dataset.go)));
  let x0 = 0, y0 = 0;
  wall.addEventListener('pointerdown', e => { x0 = e.clientX; y0 = e.clientY; });
  wall.addEventListener('pointerup', e => {
    if (e.button || e.target.closest('a,button,label')) return;
    const x = e.clientX - x0, y = e.clientY - y0, i = abs(x) > 44 && abs(x) > 1.4 * abs(y) ? want - Math.sign(x) : abs(x) + abs(y) < 9 ? want + 1 : want;
    if (i != want && i >= 0 && i <= N) jump(i);
  });
  // the first time such layers are drawn costs a hitch: draw the middle of one change once, almost transparent, right after loading
  addEventListener('load', async () => {
    for (const s of SC) await ready(s);
    $$('.wk img').forEach(i => { if (i.offsetParent) i.loading = 'eager'; });   // not the wall for the other orientation
    if (RM || busy || cur) return;
    const { box, A } = prep(SC[0], SC[1]);
    box.style.opacity = .004;
    A.forEach(x => { if (box.contains(x.effect.target)) { x.pause(); x.currentTime = D * .45; } else x.cancel(); });
    wall.append(box); setTimeout(() => { A.forEach(x => x.cancel()); box.remove(); }, 250);
  });
  ui(0); live(); if (at()) go(at());
})();
