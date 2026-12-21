// "What does my pet need?" picker + "open now" badge. Sample services, times and prices for a fictional studio.
(() => {
  const $ = id => document.getElementById(id);
  const time = m => [Math.floor(m / 60) && `${Math.floor(m / 60)}h`, m % 60 && `${m % 60}m`].filter(Boolean).join(' ');
  // dog: [small, medium, large] minutes and sample prices
  const DOG = {
    short: { name: 'Bath & tidy', min: [60, 75, 90], price: [45, 55, 70], inc: ['Warm bath with coat-matched shampoo', 'Towel and quiet blow-dry', 'Nail trim and ear clean', 'A fresh bandana'], tip: 'Short coats shed less with a bath every 6–8 weeks.' },
    long: { name: 'Full groom', min: [90, 120, 150], price: [75, 90, 110], inc: ['Bath and conditioner', 'Brush-out and gentle de-matting', 'Trim to the shape you like', 'Nails, ears and paw pads', 'A fresh bandana'], tip: 'Long coats stay tangle-free with a groom every 4–6 weeks.' },
    curly: { name: 'Full groom + curl care', min: [120, 150, 180], price: [85, 100, 125], inc: ['Bath and curl conditioner', 'Fluff-dry by hand, brushed straight', 'Scissor trim, face and feet tidy', 'Nails and ears', 'A fresh bandana'], tip: 'Curly coats mat fast. Every 4 weeks keeps the fluff soft.' }
  };
  const CAT = {
    short: { name: 'Cat comfort bath', min: 45, price: 60, inc: ['Quiet room, no dogs nearby', 'Gentle bath or waterless clean', 'De-shed brush-out', 'Nail trim', 'A tiny bow (optional)'], tip: 'Short-haired cats often only need this two or three times a year.' },
    long: { name: 'Comb-out or lion cut', min: 75, price: 95, inc: ['Quiet room and short breaks', 'Full comb-out, mats removed', 'Lion cut or sanitary trim if you’d like', 'Nail trim', 'A tiny bow (optional)'], tip: 'Long-haired cats feel lighter after a comb-out every 8 weeks.' },
    curly: { name: 'Rex coat care', min: 60, price: 80, inc: ['Quiet room and short breaks', 'Gentle bath for oily rex coats', 'Soft-glove brush, no harsh combs', 'Nail trim and ear clean', 'A tiny bow (optional)'], tip: 'Rex coats are delicate, so we skip the dryer and towel dry.' }
  };
  const S = { pet: 'dog', size: 's', coat: 'long' };
  const sizeSet = $('nd-size-set'), tail = document.querySelector('.tail'), nameEl = $('nd-name');

  const render = () => {
    const cat = S.pet === 'cat', k = ['s', 'm', 'l'].indexOf(S.size);
    const r = cat ? CAT[S.coat] : DOG[S.coat];
    sizeSet.hidden = cat;
    $('nd-coat-n').textContent = cat ? '2' : '3';
    [['nd-pet', 'pet'], ['nd-size', 'size'], ['nd-coat', 'coat']].forEach(([id, key]) =>
      $(id).querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c.dataset.v === S[key])));
    nameEl.textContent = r.name;
    $('nd-time').textContent = time(cat ? r.min : r.min[k]);
    $('nd-price').textContent = `$${cat ? r.price : r.price[k]}`;
    $('nd-inc').innerHTML = r.inc.map(t => `<li>${t}</li>`).join('');
    $('nd-tip').textContent = r.tip;
  };
  const react = () => {
    const cls = S.pet === 'cat' ? 'flick' : 'wag';
    tail.classList.remove('wag', 'flick'); nameEl.classList.remove('pop-in');
    void tail.getBoundingClientRect();
    tail.classList.add(cls); nameEl.classList.add('pop-in');
  };
  [['nd-pet', 'pet'], ['nd-size', 'size'], ['nd-coat', 'coat']].forEach(([id, key]) =>
    $(id).addEventListener('click', e => {
      const c = e.target.closest('.chip'); if (!c || S[key] === c.dataset.v) return;
      S[key] = c.dataset.v; render(); react();
    }));
  render();
  console.assert(time(150) === '2h 30m' && time(45) === '45m' && time(60) === '1h', 'time format');

  // Open-now badge (visitor's own clock; demo only)
  const OPEN = { 0: [10, 15], 1: null, 2: [9, 18], 3: [9, 18], 4: [9, 18], 5: [9, 18], 6: [9, 18] };
  const now = new Date(), o = OPEN[now.getDay()], h = now.getHours() + now.getMinutes() / 60;
  const badge = $('open-now'), isOpen = o && h >= o[0] && h < o[1];
  badge.classList.toggle('yes', !!isOpen);
  badge.querySelector('span').textContent = isOpen ? `Open now · until ${o[1] - 12}:00pm` : 'Closed right now (by your device’s clock)';
  document.querySelectorAll('.hours [data-d]').forEach(r => r.classList.toggle('today', r.dataset.d.split(',').includes(String(now.getDay()))));
})();
