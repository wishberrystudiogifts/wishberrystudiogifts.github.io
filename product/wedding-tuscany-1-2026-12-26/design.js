/* "A Letter from Tuscany" — design 1 of the wedding websites (26 Dec 2026). The engine is shared/wedding.js; its head comment
   describes this interface. PLACEHOLDER ART: the envelope, the seal, the card face and the opening are flat shapes. The real art
   replaces what mount / open / instant draw; fonts, sample and the interface stay. */
window.WBDesign = (function () {
  'use strict';
  var stage = null, timer = null;
  function el(tag, cls, text, parent) { var e = document.createElement(tag); e.className = cls; if (text) e.textContent = text; parent.appendChild(e); return e; }

  function mount(stageEl, v, level) {
    clearTimeout(timer);
    stage = stageEl; stage.textContent = ''; stage.classList.remove('t-opening', 't-done');
    var scene = el('div', 't-scene', '', stage), env = el('div', 't-env', '', scene);
    el('i', 't-back', '', env); el('i', 't-pocket', '', env); el('i', 't-flap', '', env);
    el('span', 't-seal', v.initials.filter(Boolean).join('\u00b7'), env);
    el('div', 't-dim', '', stage);
    var c = el('div', 't-in', '', el('div', 't-card', '', stage));
    if (level === 1) { el('p', 't-cap', 'Save the date', c); el('span', 't-rule', '', c); }
    var names = [el('p', 't-name', v.n1, c)];
    el('p', 't-and', 'and', c);
    names.push(el('p', 't-name', v.n2, c));
    if (v.intro) el('p', 't-intro', v.intro, c);
    el('span', 't-rule', '', c);
    if (v.dateText) el('p', 't-date', v.dateText, c);
    if (level === 2 && v.timeText) el('p', 't-date', v.timeText, c);
    var place = level === 2 && v.venue ? v.venue : v.city || v.venue;
    if (place) el('p', 't-place', place, c);
    var room = c.clientWidth * 0.92, widest = Math.max.apply(null, names.map(function (n) { return n.scrollWidth; }));   // long names get smaller letters
    if (widest > room && room > 0) c.style.setProperty('--fit', (room / widest).toFixed(3));
  }
  function open() {
    stage.classList.add('t-opening');
    return new Promise(function (ok) { timer = setTimeout(ok, 2100); });
  }
  function instant() { clearTimeout(timer); stage.classList.remove('t-opening'); stage.classList.add('t-done'); }

  function sample(level) {
    // 12 June 2027; once its "reply by" day (1 April) is over, the second Saturday of the next June
    var now = new Date(), y = Math.max(2027, now.getFullYear() + (now.getMonth() >= 3 ? 1 : 0)), first = new Date(Date.UTC(y, 5, 1, 12)).getUTCDay();
    var day = function (n) { return new Date(Date.UTC(y, 5, 1 + (6 - first) + 7 + n, 12)).toISOString().slice(0, 10); };
    var d = { n1: 'Sofia', n2: 'Luca', intro: level === 1 ? 'are getting married' : 'together with their families', city: 'Castellina in Chianti, Tuscany', venue: 'Villa Le Fontanelle', host: '' };
    if (level === 1) return { date: day(0), data: d };
    d.time = '17:00'; d.addr = 'Castellina in Chianti, Siena, Italy'; d.rsvpBy = y + '-04-01';
    d.welcome = 'We can’t wait to have you all around one long table.\n\nCome for the day or stay for the whole weekend — everything you need is on this page, and we’ll keep it up to date.';
    d.days = [{ label: 'Welcome aperitivo', date: day(-1) }, { label: 'The wedding day', date: day(0) }, { label: 'Farewell brunch', date: day(1) }];
    d.plan = [
      { d: 0, t: '18:30', what: 'Spritz and small bites', where: 'Piazza del Comune, Castellina' }, { d: 0, t: '20:30', what: 'Pizza from the wood oven', where: 'Come as you are' },
      { d: 1, t: '17:00', what: 'Ceremony', where: 'The cypress lawn' }, { d: 1, t: '18:00', what: 'Aperitivo', where: 'The terrace' }, { d: 1, t: '20:00', what: 'Dinner under the stars', where: 'The long table' }, { d: 1, t: '22:30', what: 'Dancing', where: 'The old wine cellar' },
      { d: 2, t: '10:30', what: 'Brunch in the garden', where: 'Until the last coffee' }];
    d.travel = [
      { h: 'Getting there', text: 'Fly to Florence (FLR) or Pisa (PSA). The villa is about an hour from Florence and an hour and a half from Pisa by car.' },
      { h: 'Shuttle from Siena', text: 'A bus leaves Siena at 3:45 PM on Saturday and drives back at midnight and at 1:30 AM. Tell us in your reply if you’d like a seat.' },
      { h: 'Stay: Borgo Le Vigne', text: 'A small country inn, ten minutes from the villa. Mention our names for the wedding rate.' },
      { h: 'Stay: Albergo della Torre', text: 'In the middle of Castellina — cafés at the door, and the shuttle stops outside.' }];
    d.dress = 'Summer formal — linen and light colors welcome; the lawn is uneven, block heels are kind.';
    d.faq = [
      { q: 'Can I bring a plus-one?', a: 'If your invitation says so, yes! If you’re not sure, just ask us.' },
      { q: 'Are children welcome?', a: 'Very much. There will be a small table, crayons and early pasta.' },
      { q: 'What if it rains?', a: 'June is usually dry. If not, we move into the old cellar, which is just as lovely.' },
      { q: 'Do I need a car?', a: 'It’s a beautiful drive, but no — the shuttle covers Saturday, and taxis run from Castellina.' }];
    d.gifts = 'Your presence is our present. If you’d like to give something more, you can add to our honeymoon fund.'; d.giftsUrl = 'https://www.example.com/honeymoon';
    return { date: day(0), data: d };
  }

  return { mount: mount, open: open, instant: instant, sample: sample, stamps: {},
    fonts: ['20px "Della Respira"', '18px "Cardo"', 'italic 18px "Cardo"', '30px "Corinthia"'] };
})();
