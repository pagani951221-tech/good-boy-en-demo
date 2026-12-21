// Good Boy motion: bubble intro (once per session), reveals, pinned "bath → dry → trim → bandana" scene,
// drifting photo strip, lightbox, desktop cursor + magnetic buttons. Scroll work writes only transform/opacity in one rAF.
(() => {
  const R = document.documentElement;
  R.classList.add('js');
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FINE = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = t => 1 - Math.pow(1 - t, 3);
  const back = t => 1 + 2.4 * Math.pow(t - 1, 3) + 1.4 * Math.pow(t - 1, 2); // overshoot, for the bandana drop

  /* ---------- lightbox (works with or without motion) ---------- */
  const lb = $('#lightbox'), lbImg = $('#lb-img');
  $$('.zoomable').forEach(b => b.addEventListener('click', () => {
    lbImg.src = b.dataset.full; lbImg.alt = b.getAttribute('aria-label').replace('Enlarge photo: ', '');
    lb.showModal();
  }));
  $('.lb-close').addEventListener('click', () => lb.close());
  lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });

  const heroIn = () => $$('.hero .lines, .hero .reveal').forEach(e => e.classList.add('in'));
  const reveals = $$('.lines, .reveal');
  if (RM || !('IntersectionObserver' in window)) { reveals.forEach(e => e.classList.add('in')); R.classList.remove('pre'); return; }

  /* ---------- intro: only the first visit in this tab session ---------- */
  if (!R.classList.contains('seen')) {
    try { sessionStorage.setItem('gbg-intro', '1'); } catch (e) {}
    setTimeout(() => {
      R.classList.add('go');
      setTimeout(heroIn, 250);
      setTimeout(() => R.classList.remove('pre', 'go'), 700);
    }, 1600);
  } else { R.classList.remove('pre'); heroIn(); }

  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting || e.target.closest('.hero')) return;
    e.target.classList.add('in'); io.unobserve(e.target);
  }), { rootMargin: '0px 0px -12% 0px' });
  reveals.forEach(e => io.observe(e));

  /* ---------- scroll scenes ---------- */
  const bar = $('.progress i'), nav = $('.nav'), heroImg = $('.hero-img img');
  const groom = $('.groom'), countEl = $('.count-n'), steps = $$('.step'), rail = $$('.rail li'), pill = $('.rail-pill');
  const pops = $$('.pop'), bandana = $('.bandana');
  const fresh = $('.fresh'), row = $('.fresh-row');
  const TILT = [-6, 5, -4];
  let M = {}, lastStep = 0, queued = false;

  const measure = () => {
    const y = scrollY, vw = innerWidth, vh = innerHeight;
    const box = el => { const r = el.getBoundingClientRect(); return { top: r.top + y, h: el.offsetHeight }; };
    M = { vh, max: R.scrollHeight - vh, groom: box(groom), fresh: box(fresh), drift: Math.max(0, row.scrollWidth - vw + 40) };
    frame();
  };

  const setStep = st => {
    if (st === lastStep) return;
    steps[lastStep].classList.remove('on'); steps[st].classList.add('on');
    rail[lastStep].classList.remove('on'); rail[st].classList.add('on');
    pill.style.transform = `translateX(${st * 100}%)`;
    countEl.textContent = '0' + (st + 1);
    countEl.classList.remove('bump'); void countEl.offsetWidth; countEl.classList.add('bump');
    lastStep = st;
  };
  rail[0].classList.add('on');

  const frame = () => {
    queued = false;
    const y = scrollY, vh = M.vh;
    bar.style.transform = `scaleX(${clamp(y / M.max)})`;
    nav.classList.toggle('scrolled', y > 8);
    if (y < vh * 1.3) heroImg.style.transform = `translate3d(0,${y * .1}px,0) rotate(${y * .012}deg)`;

    // groom: four photos pop up from the bottom of the frame, one per step
    const gt = y - M.groom.top, gh = M.groom.h - vh;
    if (gt > -vh && gt < gh + vh) {
      const p = clamp(gt / gh);
      setStep(clamp(Math.floor((p + .03) * 4), 0, 3));
      pops.forEach((el, i) => {
        const inP = i ? ease(clamp((p - i * .25 + .1) / .15)) : 1;
        const nxt = i < 3 ? ease(clamp((p - (i + 1) * .25 + .1) / .15)) : 0;
        const r = i ? (1 - inP) * (i % 2 ? 9 : -9) : 0;
        el.style.transform = `translate3d(0,${(1 - inP) * 115 - nxt * 5}%,0) rotate(${r + TILT[i % 3] * nxt}deg) scale(${1 - .1 * nxt})`;
      });
      const b = clamp((p - .8) / .1);
      bandana.style.opacity = clamp(b * 4);
      bandana.style.transform = `translate3d(0,${(1 - back(b)) * -180}%,0) rotate(${(1 - b) * -28}deg)`;
    }

    // fresh strip drifts sideways while it crosses the screen
    const ft = (y + vh - M.fresh.top) / (M.fresh.h + vh);
    if (ft > -.1 && ft < 1.1) row.style.transform = `translate3d(${-M.drift * clamp(ft)}px,0,0)`;
  };
  const onScroll = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', () => requestAnimationFrame(measure));
  addEventListener('load', measure);
  measure();

  /* ---------- desktop only: cursor + magnetic buttons ---------- */
  if (!FINE) return;
  const cur = $('.cursor'), dot = $('.c-dot'), ring = $('.c-ring');
  let mx = -100, my = -100, rx = -100, ry = -100, running = false;
  const loop = () => {
    rx += (mx - rx) * .2; ry += (my - ry) * .2;
    ring.style.transform = `translate3d(${rx}px,${ry}px,0)`;
    if (Math.abs(mx - rx) + Math.abs(my - ry) > .3) requestAnimationFrame(loop); else running = false;
  };
  addEventListener('pointermove', e => {
    mx = e.clientX; my = e.clientY;
    dot.style.transform = `translate3d(${mx}px,${my}px,0)`;
    cur.classList.remove('hide');
    if (!running) { running = true; requestAnimationFrame(loop); }
  }, { passive: true });
  document.addEventListener('pointerleave', () => cur.classList.add('hide'));
  $$('.zoomable').forEach(el => {
    el.addEventListener('pointerenter', () => cur.classList.add('big'));
    el.addEventListener('pointerleave', () => cur.classList.remove('big'));
  });
  $$('.btn, .chip').forEach(b => {
    b.addEventListener('pointermove', e => {
      const r = b.getBoundingClientRect();
      b.style.transition = 'background-color .3s, transform .2s';
      b.style.transform = `translate3d(${(e.clientX - r.left - r.width / 2) * .22}px,${(e.clientY - r.top - r.height / 2) * .32}px,0)`;
    });
    b.addEventListener('pointerleave', () => { b.style.transition = 'background-color .3s, transform .7s cubic-bezier(.34,1.56,.64,1)'; b.style.transform = ''; });
  });
})();
