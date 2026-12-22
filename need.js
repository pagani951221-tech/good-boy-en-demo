// Price list by coat and size. Choosing a price shows what that groom includes. Sample content for a fictional studio.
(() => {
  const $ = id => document.getElementById(id);
  const time = m => [Math.floor(m / 60) && `${Math.floor(m / 60)}\u00a0h`, m % 60 && `${m % 60}\u00a0min`].filter(Boolean).join(' ');
  const SIZES = ['Small, under 10 kg', 'Medium, 10 to 25 kg', 'Large, over 25 kg'];
  const dog = (name, price, min, inc, tip) => SIZES.map((size, i) => ({ size, name, price: price[i], min: min[i], inc, tip }));
  const COATS = [
    { title: 'Short coat', face: 'short', eg: 'Terriers, bulldogs, beagles', img: 'ready.jpg', w: 1100, h: 734, pos: '56% 40%', alt: 'Black, tan and white terrier with a short glossy coat',
      rows: dog('Bath and tidy', [45, 55, 70], [60, 75, 90], ['Bath with shampoo chosen for the skin', 'Towel and low-speed dryer', 'Loose hair brushed out', 'Nails trimmed, ears cleaned'], 'Every six to eight weeks is enough for most short coats.') },
    { title: 'Long coat', face: 'long', eg: 'Spitz, collies, spaniels', img: 'dry.jpg', w: 1100, h: 734, pos: '50% 20%', alt: 'Red long-haired spitz wrapped in a pink towel, being combed',
      rows: dog('Full groom', [75, 90, 110], [90, 120, 150], ['Bath and conditioner', 'Brushed out to the skin, small mats removed', 'Trimmed to the length you ask for', 'Nails, ears and hair between the pads'], 'Book every four to six weeks, and brush behind the ears in between.') },
    { title: 'Curly coat', face: 'curly', eg: 'Poodles, doodles, bichons', img: 'sink.jpg', w: 1100, h: 734, pos: '62% 60%', alt: 'Curly apricot puppy sitting in a steel grooming sink',
      rows: dog('Full groom with hand drying', [85, 100, 125], [120, 150, 180], ['Bath and conditioner for curls', 'Dried by hand and brushed straight', 'Scissor cut all over, face and feet', 'Nails trimmed, ears cleaned and plucked if needed'], 'Curly coats mat quickly. Every four weeks is best, six at most.') },
    { title: 'Cats', face: 'cat', eg: 'Wednesday mornings only', img: 'trim.jpg', w: 1100, h: 939, pos: '60% 72%', alt: 'Ginger and white long-haired cat having its face trimmed with scissors',
      rows: [
        { size: 'Short hair', name: 'Cat brush and nails', price: 60, min: 45, inc: ['A room with no dogs in it', 'Wash with a damp cloth or a bath, your choice', 'Loose hair combed out', 'Nail trim'], tip: 'Short-haired cats rarely need this more than two or three times a year.' },
        { size: 'Long hair', name: 'Comb-out or lion cut', price: 95, min: 75, inc: ['A room with no dogs in it', 'Combed to the skin, mats clipped out', 'Lion cut if the coat is too far gone, only after we ask you', 'Nail trim'], tip: 'A comb-out every eight weeks stops mats forming under the legs.' },
        { size: 'Rex coat', name: 'Rex bath', price: 80, min: 60, inc: ['A room with no dogs in it', 'Bath to take the oil off the skin', 'Towel dried, no dryer', 'Nail trim and ear clean'], tip: 'Rex coats break easily, so we use a soft glove and no comb.' }] }
  ];
  const box = $('prices'), phone = matchMedia('(max-width:640px)'), calm = matchMedia('(prefers-reduced-motion:reduce)');
  // Phones: four photos, two by two; the prices for a coat open under its own row of photos. Wide screens hide the photos-as-buttons.
  const tile = (c, i) => `<button type="button" class="tile" data-tile="${i}" aria-expanded="false"><img src="img/m-${c.face}.jpg" alt="${c.alt}" width="560" height="448" loading="lazy"><span>${c.title} <small>from $${Math.min(...c.rows.map(r => r.price))}</small></span></button>`;
  const coat = (c, i) => `<div class="coat"><img src="img/${c.img}" alt="${c.alt}" width="${c.w}" height="${c.h}" loading="lazy" style="object-position:${c.pos}">
    <h2>${c.title}</h2><p>${c.eg}</p>
    ${c.rows.map((r, k) => `<button type="button" data-c="${i}" data-r="${k}" aria-pressed="false"><span>${r.size}</span><b>$${r.price}</b><small>${time(r.min)}</small></button>`).join('')}</div>`;
  box.innerHTML = [0, 2].map(n => [tile, coat].map(f => COATS.slice(n, n + 2).map((c, i) => f(c, n + i)).join('')).join('')).join('')
    + '<div class="included" id="included" aria-live="polite"></div>';
  const out = $('included');

  const tiles = [...box.querySelectorAll('.tile')], coats = [...box.querySelectorAll('.coat')];

  const open = i => { // -1 closes them all
    coats.forEach((c, n) => c.classList.toggle('on', n === i));
    tiles.forEach((t, n) => t.setAttribute('aria-expanded', n === i));
  };
  const show = (i, k) => {
    const r = COATS[i].rows[k], b = coats[i].querySelectorAll('button')[k];
    box.querySelectorAll('[data-c]').forEach(x => x.setAttribute('aria-pressed', x === b));
    out.innerHTML = `<div><h3>${r.name}</h3><p>${COATS[i].title === 'Cats' ? 'Cat, ' + r.size.toLowerCase() : `${COATS[i].title}, ${r.size.toLowerCase()}`}. $${r.price}, about\u00a0${time(r.min)}.</p></div>
      <ul>${r.inc.map(t => `<li>${t}</li>`).join('')}</ul><p>${r.tip}</p>`;
    out.hidden = false;
    (phone.matches ? b : coats[i]).after(out);   // on phones the answer opens under the row you tapped; on wide screens CSS keeps it below all four
  };
  const hide = () => { out.hidden = true; box.querySelectorAll('[data-c]').forEach(x => x.setAttribute('aria-pressed', false)); };

  // Phones: what opens drops out from behind the thing you tapped and pushes everything under it down, with a little weight.
  const DROP = CSS.supports('transition-timing-function', 'linear(0, 1)') ? 'linear(0, .19 9%, .56 22%, .87 36%, 1.01 50%, 1.026 60%, 1.012 76%, 1)' : 'cubic-bezier(.2,.9,.3,1)';
  const slide = (tapped, change, fresh) => {
    const parts = () => [...tiles, ...box.querySelectorAll('.coat.on [data-c]'), document.querySelector('.sample'), $('extras')];
    const y = tapped.getBoundingClientRect().top, was = new Map(parts().map(el => [el, el.getBoundingClientRect().top]));
    change();
    scrollBy({ top: tapped.getBoundingClientRect().top - y, behavior: 'instant' });   // what you tapped must not jump
    if (!phone.matches) return;
    const el = fresh();
    const need = el ? Math.min(el.getBoundingClientRect().bottom + 12 - innerHeight, y - 58) : 0;   // measured before anything moves
    if (!calm.matches) {
      const moved = parts().map(p => [p, was.has(p) ? was.get(p) - p.getBoundingClientRect().top : 0]);
      moved.forEach(([p, d]) => { if (Math.abs(d) > 1) p.animate([{ transform: `translateY(${d}px)` }, { transform: 'none' }], { duration: 480, easing: DROP }); });
      if (el) el.animate([{ transform: `translateY(${-el.offsetHeight}px)` }, { transform: 'none' }], { duration: 480, easing: DROP });
    }
    if (need > 0) scrollBy({ top: need, behavior: calm.matches ? 'instant' : 'smooth' });   // bring its end into view, but keep what was tapped
  };
  box.addEventListener('click', e => {
    const t = e.target.closest('.tile'), b = e.target.closest('[data-c]');
    if (t) { const i = +t.dataset.tile, on = coats[i].classList.contains('on'); slide(t, () => { hide(); open(on ? -1 : i); }, () => on ? null : coats[i]); }
    if (b) { const on = phone.matches && b.getAttribute('aria-pressed') === 'true'; slide(b, () => { hide(); if (!on) show(+b.dataset.c, +b.dataset.r); }, () => on ? null : out); }
  });
  const start = () => { open(-1); hide(); if (!phone.matches) show(2, 0); };
  start(); phone.addEventListener('change', start);

  // Phones: the links stay at the top and show where you are. They step aside for the booking section, which has the number.
  const nav = document.querySelector('.top nav'), links = [...nav.children], mark = nav.appendChild(document.createElement('i'));
  const here = () => {
    if (!phone.matches) return;
    let n = -1; links.forEach((a, k) => { if (document.querySelector(a.hash).getBoundingClientRect().top < innerHeight * .4) n = k; });
    links.forEach((a, k) => a.toggleAttribute('aria-current', k === n));
    mark.style.transform = n < 0 ? 'scaleX(0)' : `translateX(${links[n].offsetLeft}px) scaleX(${links[n].offsetWidth / 100})`;
    nav.classList.toggle('away', $('hours').getBoundingClientRect().top < 120);
  };
  addEventListener('scroll', here, { passive: true }); addEventListener('resize', here); document.fonts.ready.then(here); here();

  // Open now? Uses the visitor's own clock.
  const OPEN = { 0: [10, 15], 1: null, 2: [9, 18], 3: [9, 18], 4: [9, 18], 5: [9, 18], 6: [9, 18] };
  const now = new Date(), o = OPEN[now.getDay()], h = now.getHours() + now.getMinutes() / 60;
  if (o && h >= o[0] && h < o[1]) $('open-now').textContent = `Open now, until ${o[1] - 12} pm`;
  document.querySelectorAll('.hours [data-d]').forEach(r => r.classList.toggle('today', r.dataset.d.split(',').includes(String(now.getDay()))));
  console.assert(time(150) === '2\u00a0h 30\u00a0min' && time(45) === '45\u00a0min' && time(60) === '1\u00a0h', 'time format');
})();
