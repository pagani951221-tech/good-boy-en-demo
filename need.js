// Price list by coat and size. Choosing a price shows what that groom includes. Sample content for a fictional studio.
(() => {
  const $ = id => document.getElementById(id);
  const time = m => [Math.floor(m / 60) && `${Math.floor(m / 60)}\u00a0h`, m % 60 && `${m % 60}\u00a0min`].filter(Boolean).join(' ');
  const SIZES = ['Small, under 10 kg', 'Medium, 10 to 25 kg', 'Large, over 25 kg'];
  const dog = (name, price, min, inc, tip) => SIZES.map((size, i) => ({ size, name, price: price[i], min: min[i], inc, tip }));
  const COATS = [
    { title: 'Short coat', eg: 'Terriers, bulldogs, beagles', img: 'ready.jpg', w: 1100, h: 734, pos: '56% 40%', alt: 'Black, tan and white terrier with a short glossy coat',
      rows: dog('Bath and tidy', [45, 55, 70], [60, 75, 90], ['Bath with shampoo chosen for the skin', 'Towel and low-speed dryer', 'Loose hair brushed out', 'Nails trimmed, ears cleaned'], 'Every six to eight weeks is enough for most short coats.') },
    { title: 'Long coat', eg: 'Spitz, collies, spaniels', img: 'dry.jpg', w: 1100, h: 734, pos: '50% 20%', alt: 'Red long-haired spitz wrapped in a pink towel, being combed',
      rows: dog('Full groom', [75, 90, 110], [90, 120, 150], ['Bath and conditioner', 'Brushed out to the skin, small mats removed', 'Trimmed to the length you ask for', 'Nails, ears and hair between the pads'], 'Book every four to six weeks, and brush behind the ears in between.') },
    { title: 'Curly coat', eg: 'Poodles, doodles, bichons', img: 'sink.jpg', w: 1100, h: 734, pos: '62% 60%', alt: 'Curly apricot puppy sitting in a steel grooming sink',
      rows: dog('Full groom with hand drying', [85, 100, 125], [120, 150, 180], ['Bath and conditioner for curls', 'Dried by hand and brushed straight', 'Scissor cut all over, face and feet', 'Nails trimmed, ears cleaned and plucked if needed'], 'Curly coats mat quickly. Every four weeks is best, six at most.') },
    { title: 'Cats', eg: 'Wednesday mornings only', img: 'trim.jpg', w: 1100, h: 939, pos: '60% 72%', alt: 'Ginger and white long-haired cat having its face trimmed with scissors',
      rows: [
        { size: 'Short hair', name: 'Cat brush and nails', price: 60, min: 45, inc: ['A room with no dogs in it', 'Wash with a damp cloth or a bath, your choice', 'Loose hair combed out', 'Nail trim'], tip: 'Short-haired cats rarely need this more than two or three times a year.' },
        { size: 'Long hair', name: 'Comb-out or lion cut', price: 95, min: 75, inc: ['A room with no dogs in it', 'Combed to the skin, mats clipped out', 'Lion cut if the coat is too far gone, only after we ask you', 'Nail trim'], tip: 'A comb-out every eight weeks stops mats forming under the legs.' },
        { size: 'Rex coat', name: 'Rex bath', price: 80, min: 60, inc: ['A room with no dogs in it', 'Bath to take the oil off the skin', 'Towel dried, no dryer', 'Nail trim and ear clean'], tip: 'Rex coats break easily, so we use a soft glove and no comb.' }] }
  ];
  const box = $('prices');
  box.innerHTML = COATS.map((c, i) => `<div class="coat"><img src="img/${c.img}" alt="${c.alt}" width="${c.w}" height="${c.h}" style="object-position:${c.pos}">
    <h2>${c.title}</h2><p>${c.eg}</p>
    ${c.rows.map((r, k) => `<button type="button" data-c="${i}" data-r="${k}" aria-pressed="false"><span>${r.size}</span><b>$${r.price}</b><small>${time(r.min)}</small></button>`).join('')}</div>`).join('')
    + '<div class="included" id="included" aria-live="polite"></div>';
  const out = $('included');

  const show = (i, k) => {
    const r = COATS[i].rows[k];
    box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.c === i && +b.dataset.r === k));
    out.innerHTML = `<div><h3>${r.name}</h3><p>${COATS[i].title === 'Cats' ? 'Cat, ' + r.size.toLowerCase() : `${COATS[i].title}, ${r.size.toLowerCase()}`}. $${r.price}, about ${time(r.min)}.</p></div>
      <ul>${r.inc.map(t => `<li>${t}</li>`).join('')}</ul><p>${r.tip}</p>`;
    box.querySelectorAll('.coat')[i].after(out);   // on phones the answer opens under the coat you tapped; on wide screens CSS keeps it below all four
  };
  box.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const y = b.getBoundingClientRect().top;
    show(+b.dataset.c, +b.dataset.r);
    scrollBy({ top: b.getBoundingClientRect().top - y, behavior: 'instant' });   // the tapped row must not jump when the panel moves
  });
  show(2, 0);

  // Open now? Uses the visitor's own clock.
  const OPEN = { 0: [10, 15], 1: null, 2: [9, 18], 3: [9, 18], 4: [9, 18], 5: [9, 18], 6: [9, 18] };
  const now = new Date(), o = OPEN[now.getDay()], h = now.getHours() + now.getMinutes() / 60;
  if (o && h >= o[0] && h < o[1]) $('open-now').textContent = `Open now, until ${o[1] - 12} pm`;
  document.querySelectorAll('.hours [data-d]').forEach(r => r.classList.toggle('today', r.dataset.d.split(',').includes(String(now.getDay()))));
  console.assert(time(150) === '2\u00a0h 30\u00a0min' && time(45) === '45\u00a0min' && time(60) === '1\u00a0h', 'time format');
})();
