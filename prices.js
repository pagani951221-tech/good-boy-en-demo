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
  const show3 = $('.show'), h = document.documentElement, bar = () => { const b = show3.getBoundingClientRect().bottom; h.classList.toggle('done', b < innerHeight - 30); h.classList.toggle('past', scrollY > 80); };
  addEventListener('scroll', bar, { passive: true }); bar();
  console.assert(time(150) === '2 h 30 min' && time(45) === '45 min' && time(60) === '1 h', 'time format');
})();
