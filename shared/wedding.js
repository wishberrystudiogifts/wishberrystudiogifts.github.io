/* Wishberry — WEDDING WEBSITE, the engine (26 Dec 2026). Spec: _wip/wedding-1/SPEC.md. Service: service/src/site.js, service/README.md §18.
   Everything here is the same for every design. A design is a folder with its own design.js (window.WBDesign), design.css, assets, fonts.

   Pages (they need shared/config.js, shared/product-link.js and shared/rsvp.js before this file):
     WBWedding.guestPage()             index.html     #w=<site>  what guests see · no "#…" = the public demo (?level=1: the save the date)
     WBWedding.couplePage(session)     personalize-…  the buyer's page under their product link (makes the site, or upgrades a save the date)
     WBWedding.editPage()              edit.html      #s=<site>&k=<edit key>   the couple's own edit link; works after the product link has run out

   The design's side:
     WBDesign = {
       mount(stageEl, view, level)     draws the arrival scene and the sealed envelope into stageEl (it fills the first screen). Called again
                                       for new texts. view = { n1, n2, intro, date, dateText, time, timeText, city, venue, addr, initials }.
                                       stageEl carries two CSS variables, kept up to date by the engine: --wed-under = the height (px) of
                                       the "when / where + buttons" sheet that covers the bottom of the stage once the envelope is open,
                                       --wed-top = the height kept free at the top. The settled card belongs between the two.
       open()                          plays the opening; a Promise that ends when the card stands still
       arrived()                       optional: a promise, resolved when the envelope lies in its place (a design whose arrival is a film)
       instant()                       the finished state at once (returning guests, reduced motion, the couple's preview)
       fonts: ['16px "Family"', …]     loaded before the first draw
       replied(yes, before)            optional: the guest has just replied (before = false; may return a Promise, the page waits for it), or had
                                       replied on an earlier visit (before = true: show the state at once)
       sample(level)                   { date: 'YYYY-MM-DD', data: {…} } - the sample wedding of the demo
       samplePhoto: 'assets/…'         optional: the address of a photo of the sample couple; the demo shows a photo only when it is given
       stamps: { days: 'assets/…' }    optional: a small picture (72 x 88) at the top of a section's panel
     }

   Texts from the service are written with textContent only; addresses only from fields that end in "Url", https only.
   DATA as the service keeps it (it allows 3 levels, so the rows of the days stand in one flat list):
     n1 n2 intro time city venue addr mapUrl welcome dress gifts giftsUrl story host rsvpBy(date)
     days [{label, date}] · plan [{d: index of the day, t: 'HH:MM', what, where}] · travel [{h, text, linkUrl}] · faq [{q, a}]
     off { welcome countdown days venue travel dress faq gifts story madeBy }  true = hidden. The wedding date is the service's own "date".
     The couple's one photo is not in DATA: the service keeps it beside the site (photo: true, photoV) and the page shows it as
     <figure class="wed-photo"><img></figure>: level 2 at the top of the first section, level 1 under the countdown. */
(function () {
  'use strict';
  var ID = '[A-Za-z0-9_-]{22}', DATE_RE = /^\d{4}-\d{2}-\d{2}$/, TIME_RE = /^([01]\d|2[0-3]):[0-5]\d$/;
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var LIST_MAX = 24, BYTES_MAX = 16384; // must not exceed "sites" in service/config.json
  var PHOTO_SIDE = 1600, PHOTO_MAX = 307200; // the photo leaves the browser as a JPEG of at most this size (the service takes 350 KB)
  var W = { version: '2026-12-27a' };

  /* ---------- small helpers ---------- */
  function el(tag, cls, text, parent) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function btn(cls, text, parent, fn) { var b = el('button', cls, text, parent); b.type = 'button'; if (fn) b.addEventListener('click', fn); return b; }
  function clear(e) { while (e.firstChild) e.removeChild(e.firstChild); return e; }
  function store(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function readJson(k) { try { return JSON.parse(store(k) || 'null'); } catch (e) { return null; } }
  function str(v) { return typeof v === 'string' ? v : ''; }
  function list(v) { return Array.isArray(v) ? v.filter(function (x) { return x && typeof x === 'object'; }) : []; }
  function api(method, path, body) {
    var init = { method: method, mode: 'cors', cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer' };
    if (body instanceof Blob) { init.headers = { 'Content-Type': 'image/jpeg' }; init.body = body; }
    else if (body) { init.headers = { 'Content-Type': 'text/plain;charset=UTF-8' }; init.body = JSON.stringify(body); }
    return fetch(ProductLink.serviceUrl() + path, init).then(function (res) {
      return res.json().then(function (j) { return { status: res.status, body: j || {} }; }, function () { return { status: res.status, body: {} }; });
    }, function () { return { status: 0, body: {} }; });   // status 0 = the service could not be reached
  }
  function framed() { try { return window.top !== window.self; } catch (e) { return true; } }
  /* A wedding WEBSITE can be shown as a save the date for now (the couple's switch in the form, data.off.site): guests then get the
     save-the-date page on the same link, and the whole website the day the couple switches it on (27 Dec 2026). */
  function shownLevel(level, data) { return level === 2 && data && data.off && data.off.site === true ? 1 : level; }
  function reduced() { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  /* the same rule as cleanUrl in service/src/site.js: only https, "https://" may be left out */
  function cleanUrl(v) {
    var raw = str(v).trim();
    if (!raw || raw.length > 600) return '';
    try {
      var u = new URL(/^[a-z][a-z0-9+.-]*:/i.test(raw) ? raw : 'https://' + raw);
      return u.protocol !== 'https:' || u.username || u.password || u.hostname.indexOf('.') < 0 ? '' : u.href;
    } catch (e) { return ''; }
  }
  W.cleanUrl = cleanUrl;

  /* ---------- products ---------- */
  function product(key) { var ps = (window.WB_CONFIG || {}).products || {}; return Object.prototype.hasOwnProperty.call(ps, key) && ps[key].siteLevel ? ps[key] : null; }
  function levelOf(key) { var p = product(key); return p && p.siteLevel >= 2 ? 2 : 1; }
  function folderOf(p) { return '/' + String(p.folder).replace(/^\/+|\/+$/g, '') + '/'; }
  function listingUrl(key) { var p = product(key); return (p && cleanUrl(p.listingUrl)) || ''; }
  function shopUrl() { return (window.WB_CONFIG || {}).shopUrl || 'https://wishberrystudiogifts.etsy.com'; }
  /* the other half of a pair: same folder, the asked level */
  function sibling(key, level) {
    var ps = (window.WB_CONFIG || {}).products || {}, me = product(key);
    return me ? Object.keys(ps).filter(function (k) { return ps[k].folder === me.folder && ps[k].siteLevel === level; })[0] || '' : '';
  }
  function guestUrl(key, site) { return location.origin + folderOf(product(key)) + '#w=' + site; }
  function photoUrl(site, v) { return ProductLink.serviceUrl() + '/api/site/' + site + '/photo?v=' + v; }
  function editUrl(key, site, edit) { return location.origin + folderOf(product(key)) + 'edit.html#s=' + site + '&k=' + edit; }

  /* ---------- dates: a day is a day, the same everywhere ---------- */
  function dp(s) {
    if (!DATE_RE.test(s || '')) return null;
    var t = Date.parse(s + 'T12:00:00Z'), d = new Date(t);
    return isNaN(t) || d.toISOString().slice(0, 10) !== s ? null : { t: t, y: d.getUTCFullYear(), m: d.getUTCMonth(), d: d.getUTCDate(), wd: d.getUTCDay() };
  }
  function iso(t) { return new Date(t).toISOString().slice(0, 10); }
  function today() { var n = new Date(); return Date.UTC(n.getFullYear(), n.getMonth(), n.getDate(), 12); }
  function addDays(s, n) { var p = dp(s); return p ? iso(p.t + n * 86400000) : ''; }
  function fmtDate(s, noYear) { var p = dp(s); return p ? DAYS[p.wd] + ', ' + MONTHS[p.m] + ' ' + p.d + (noYear ? '' : ', ' + p.y) : ''; }
  function fmtDay(s) { var p = dp(s); return p ? MONTHS[p.m] + ' ' + p.d + ', ' + p.y : ''; }
  function fmtTime(s) {
    if (!TIME_RE.test(s || '')) return str(s);
    var h = +s.slice(0, 2);
    return (h % 12 || 12) + ':' + s.slice(3) + (h < 12 ? ' AM' : ' PM');
  }
  function daysTo(s) { var p = dp(s); return p ? Math.round((p.t - today()) / 86400000) : null; }
  W.dates = { fmtDate: fmtDate, fmtTime: fmtTime, addDays: addDays, parse: dp, today: today };

  function namesOf(d) { return [str(d.n1), str(d.n2)].filter(Boolean).join(' & ') || 'The couple'; }
  function joinText(a, sep) { return a.filter(Boolean).join(sep); }
  function viewOf(d, date) {
    var a = str(d.n1).trim(), b = str(d.n2).trim();
    return { n1: a, n2: b, intro: str(d.intro), date: date || '', dateText: fmtDate(date), time: str(d.time), timeText: fmtTime(d.time), city: str(d.city), venue: str(d.venue), addr: str(d.addr),
      initials: [Array.from(a)[0] || '', Array.from(b)[0] || ''] };
  }

  /* ================================================================ the guest's page ================================================================ */
  var G = null;   // the page that is shown: { root, stage, under, rest, level, key, date, data, event, mode: 'site' | 'demo' | 'preview', opened }

  function message(title, lines, o) {
    o = o || {};
    document.title = title;
    document.documentElement.className = 'wb-plain';
    clear(document.body).className = 'wb-page';
    var m = el('main', 'wb-card', null, document.body);
    el('h1', null, title, m);
    lines.forEach(function (t) { el('p', null, t, m); });
    if (o.retry) btn('wb-btn wb-primary wb-wide', 'Try again', m, function () { location.reload(); });
    if (o.link) { var a = el('a', 'wb-btn wb-primary wb-wide', o.link.text, m); a.href = o.link.href; if (o.link.top) { a.target = '_top'; a.rel = 'noopener'; } }
    return m;
  }

  W.guestPage = function () {
    window.addEventListener('hashchange', function () { location.reload(); });
    if (framed() && /[?&]preview=1(&|$)/.test(location.search)) return previewPage();
    var raw = String(location.hash || '').replace(/^#/, '');
    if (!raw) {
      var lv = /[?&]level=1(&|$)/.test(location.search) ? 1 : 2, s = WBDesign.sample(lv);
      return start({ mode: 'demo', level: lv, key: pageProduct(lv), date: s.date, data: s.data, event: '', photo: str(WBDesign.samplePhoto) });
    }
    var m = new RegExp('^w=(' + ID + ')(?![A-Za-z0-9_-])').exec(raw);
    if (!m) return incomplete();
    var id = m[1];
    api('GET', '/api/site/' + id).then(function (r) {
      var b = r.body;
      if (r.status === 200 && b.ok) {
        var p = product(b.product);
        if (!p) return incomplete();
        // a save the date upgraded to a website of ANOTHER design: the same link leads to that design's folder
        if (location.pathname.indexOf(folderOf(p)) !== 0) { location.replace(folderOf(p) + '#w=' + id); return; }
        return start({ mode: 'site', id: id, level: shownLevel(levelOf(b.product), b.data), key: b.product, date: b.date, data: b.data || {}, event: b.event, photo: b.photo ? photoUrl(id, b.photoV) : '' });
      }
      if (r.status === 404) return message('This page isn’t available', ['The link may be incomplete, or the page has already closed — a wedding page closes ' + (window.WBRsvp ? WBRsvp.keepDays : 60) + ' days after the wedding.', 'Please ask the couple to send you the link again.']);
      if (r.status === 429) return message('Please try again a little later', ['This page was opened many times from your internet connection in the last hour. Nothing is lost.'], { retry: true });
      message('We couldn’t open this page', ['Please check your internet connection and try again.'], { retry: true });
    });
  };
  function incomplete() { message('This link isn’t complete', ['A part of this link is missing, so we can’t open it.', 'Please ask the couple to send it to you again — the full link, exactly as they got it.']); }
  /* which product this folder shows at a level (for the demo and for the preview) */
  function pageProduct(level) {
    var ps = (window.WB_CONFIG || {}).products || {};
    return Object.keys(ps).filter(function (k) { return ps[k].siteLevel === level && location.pathname.indexOf(folderOf(ps[k])) === 0; })[0] || '';
  }

  function fontsReady() {
    var f = (WBDesign.fonts || []).map(function (x) { return document.fonts ? document.fonts.load(x) : null; });
    return Promise.race([Promise.all(f).catch(function () {}), new Promise(function (ok) { setTimeout(ok, 2500); })]);
  }

  function start(s) {
    return fontsReady().then(function () {
      G = s;
      build();
      if (s.mode === 'preview') return showOpened(false);
      var seen = s.mode === 'site' && Number(store('wb.wed.seen.' + s.id)) >= s.level;   // the website has a new opening for guests who saw the save the date
      if (seen) { callDesign('instant'); showOpened(false); }
    });
  }
  function callDesign(fn, a, b) { try { return WBDesign[fn] ? WBDesign[fn](a, b) : null; } catch (e) { if (window.console) console.error(e); return null; } }

  function build() {
    clear(document.body).className = 'wed-body wed-level' + G.level + (G.mode === 'preview' ? ' wed-preview' : '');
    var d = G.data;
    document.title = namesOf(d) + (G.level === 1 ? ' — Save the date' : ' — Our wedding');
    G.root = el('div', 'wed', null, document.body);
    var arr = G.arrival = el('header', 'wed-arrival', null, G.root);
    G.stage = el('div', 'wed-stage', null, arr);
    if (G.mode === 'demo') {
      var pill = el('a', 'wed-demo', null, arr);
      el('span', 'wed-demo1', 'LIVE DEMO', pill); el('span', 'wed-demo2', 'Make it yours on Etsy →', pill);
      outLink(pill, listingUrl(G.key) || shopUrl());
    }
    el('h1', 'wed-sr', namesOf(d) + (G.level === 1 ? ': save the date' : ': wedding invitation'), arr);
    G.openB = btn('wed-open', null, arr, open);
    el('span', 'wed-tap', 'Tap to open', G.openB);
    G.under = el('div', 'wed-under', null, arr);
    G.rest = el('main', 'wed-rest', null, G.root);
    fill();
    mountDesign();
    if (window.ResizeObserver) new ResizeObserver(measure).observe(G.under);
    window.addEventListener('resize', measure);
  }
  function mountDesign() {
    measure();
    G.view = viewOf(G.data, G.date);
    try { WBDesign.mount(G.stage, G.view, G.level); } catch (e) { if (window.console) console.error(e); }
  }
  function measure() {
    if (!G || !G.under) return;
    G.stage.style.setProperty('--wed-under', G.under.offsetHeight + 'px');
    G.stage.style.setProperty('--wed-top', (G.mode === 'demo' ? 58 : 16) + 'px');
  }
  function open() {
    if (G.opened || G.opening) return;
    G.opening = true;
    G.root.classList.add('wed-opening');
    if (G.mode === 'site') store('wb.wed.seen.' + G.id, String(G.level));
    if (reduced()) { callDesign('instant'); return showOpened(true); }
    // whatever happens to the picture part, the words and the buttons always come
    Promise.race([Promise.resolve(callDesign('open')), new Promise(function (ok) { setTimeout(ok, 15000); })]).then(function () { showOpened(true); }, function () { callDesign('instant'); showOpened(true); });
  }
  function showOpened(focus) {
    G.opened = true; G.opening = false;
    G.root.classList.add('wed-opened');
    G.openB.hidden = true;
    measure();
    if (focus) { var w = G.under.querySelector('.wed-when'); if (w) { w.tabIndex = -1; w.focus({ preventScroll: true }); } }
  }
  function watchAgain() {
    window.scrollTo(0, 0);
    G.root.classList.remove('wed-opened', 'wed-opening'); G.opened = false; G.opening = false; G.openB.hidden = false;
    mountDesign();
    Promise.resolve(callDesign('arrived')).then(function () { setTimeout(open, reduced() ? 0 : 700); });   // the envelope is brought again, then it opens
  }

  function outLink(a, url) { a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; }
  function hostName(url) { try { return new URL(url).hostname.replace(/^www\./, ''); } catch (e) { return 'the page'; } }
  function placeText(d) { return joinText([str(d.venue), str(d.addr) || str(d.city)], ', '); }
  function mapsUrl(d) {
    var own = cleanUrl(d.mapUrl); if (own) return own;
    var q = placeText(d); return q ? 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q) : '';
  }
  function smooth() { return reduced() ? 'auto' : 'smooth'; }
  function goTo(id) {
    var s = document.getElementById(id), i = G.rest.querySelector('.wed-photo img'), t = Date.now();
    var go = function () { s.scrollIntoView({ behavior: smooth(), block: 'start' }); };
    if (!s) return;
    if (i && !i.complete) { i.loading = 'eager'; i.addEventListener('load', function () { if (Date.now() - t < 3000) go(); }, { once: true }); }   // the photo arrives on the way and moves what is below it
    go();
  }

  /* everything the engine writes: the sheet under the card and the sections */
  function fill() {
    var d = G.data, L2 = G.level === 2, off = d.off && typeof d.off === 'object' ? d.off : {}, left = daysTo(G.date), after = left !== null && left < 0;
    var u = clear(G.under), sheet = el('div', 'wed-sheet', null, u);
    var ww = el('div', 'wed-when', null, sheet);
    if (G.date) el('p', 'wed-w1', fmtDate(G.date) + (L2 && d.time ? ' · ' + fmtTime(d.time) : ''), ww);
    var where = joinText([str(d.venue), str(d.city)], ', ');
    if (where) el('p', 'wed-w2', where, ww);
    var row = el('div', 'wed-btns', null, sheet), map = mapsUrl(d), canReply = !after;
    if (canReply) btn('wed-btn wed-primary', L2 ? 'RSVP' : 'Will you be there?', row, function () { goTo('wed-rsvp'); });
    if (G.date && !after) btn('wed-btn', 'Add to calendar', row, calendar);
    if (L2 && map) outLink(el('a', 'wed-btn', 'Directions', row), map);
    if (row.children.length % 2 === 0) row.classList.add('wed-even');
    if (L2) btn('wed-hint', 'The details ↓', sheet, function () { G.rest.scrollIntoView({ behavior: smooth(), block: 'start' }); });

    var r = clear(G.rest);
    var show = function (k) { return !off[k]; };
    var s, b;
    if (L2 && show('welcome') && d.welcome) { s = panel('welcome', 'Welcome'); para(s, d.welcome); }
    if (show('countdown') && left !== null) {
      s = panel('countdown', after ? 'Thank you' : 'Counting the days');
      if (after) para(s, 'Thank you for celebrating with us.');
      else if (left === 0) para(s, 'Today is the day!', 'wed-big wed-bigword');
      else { el('p', 'wed-big', String(left), s); para(s, (left === 1 ? 'day' : 'days') + ' to go', 'wed-script'); }
      s.classList.add('wed-center');
    }
    if (L2) {
      var days = nest(d);
      if (show('days') && days.length) {
        s = panel('days', days.length > 1 ? 'The weekend' : 'The day');
        days.forEach(function (x) {
          b = el('section', 'wed-day', null, s);
          if (x.label || x.date) el('h3', 'wed-dayname', x.label || fmtDate(x.date, true), b);
          if (x.label && x.date) el('p', 'wed-daydate', fmtDate(x.date, true), b);
          var ol = el('ul', 'wed-rows', null, b);
          x.rows.forEach(function (o) {
            var li = el('li', 'wed-row', null, ol);
            el('span', 'wed-time', fmtTime(o.t), li);
            var c = el('span', 'wed-what', null, li);
            el('span', 'wed-whatname', str(o.what), c);
            if (o.where) el('span', 'wed-whatwhere', str(o.where), c);
          });
        });
      }
      if (show('venue') && (d.venue || d.addr)) {
        s = panel('venue', 'The venue');
        if (d.venue) el('p', 'wed-lead', str(d.venue), s);
        para(s, str(d.addr) || str(d.city));
        if (map) outLink(el('a', 'wed-btn', 'Open in Maps', s), map);
        s.classList.add('wed-center');
      }
      var tr = list(d.travel).filter(function (x) { return x.h || x.text || cleanUrl(x.linkUrl); });
      if (show('travel') && tr.length) {
        s = panel('travel', 'Travel & stay');
        tr.forEach(function (x) {
          b = el('section', 'wed-item', null, s);
          if (x.h) el('h3', 'wed-itemh', str(x.h), b);
          para(b, x.text); link(b, x.linkUrl);
        });
      }
      if (show('dress') && d.dress) { s = panel('dress', 'Dress code'); para(s, d.dress); s.classList.add('wed-center'); }
      var fq = list(d.faq).filter(function (x) { return x.q && x.a; });
      if (show('faq') && fq.length) {
        s = panel('faq', 'Questions & answers');
        fq.forEach(function (x) { b = el('section', 'wed-item', null, s); el('h3', 'wed-itemh wed-q', str(x.q), b); para(b, x.a); });
      }
      if (show('gifts') && (d.gifts || cleanUrl(d.giftsUrl))) { s = panel('gifts', 'Gifts'); para(s, d.gifts); link(s, d.giftsUrl); s.classList.add('wed-center'); }
      if (show('story') && d.story) { s = panel('story', 'Our story'); para(s, d.story); }
    }
    if (canReply) replyPanel(off);
    if (G.photo) photo(L2 ? r.querySelector('.wed-panel') : null);
    if (!L2) el('p', 'wed-formal', 'Formal invitation to follow', r);

    var foot = el('footer', 'wed-foot', null, r);
    el('p', 'wed-footnames', namesOf(d), foot);
    btn('wed-again', 'Watch the opening again', foot, watchAgain);
    if (G.mode === 'demo') outLink(el('a', 'wed-btn wed-primary', 'Make it yours on Etsy →', foot), listingUrl(G.key) || shopUrl());

    function panel(id, title) {
      var p = el('section', 'wed-panel', null, r); p.id = 'wed-' + id;
      var st = el('div', 'stamp', null, p), src = WBDesign.stamps && WBDesign.stamps[id];
      st.hidden = !src;
      if (src) { var i = el('img', null, null, st); i.src = src; i.alt = ''; i.width = 72; i.height = 88; i.loading = 'lazy'; }
      el('h2', 'wed-h', title, p);
      return p;
    }
    function photo(p) {   // level 2: the top of the first section that is shown · level 1: under the countdown
      var f = el('figure', 'wed-photo'), i = el('img', null, null, f), c = document.getElementById('wed-countdown');
      f.id = 'wed-photo';
      i.alt = namesOf(d); i.loading = 'lazy'; i.decoding = 'async';
      i.addEventListener('error', function () { f.remove(); });   // removed in the meantime, or no connection: no empty frame
      if (p) p.insertBefore(f, p.firstChild); else r.insertBefore(f, c ? c.nextSibling : r.firstChild);
      i.src = G.photo;
    }
    function para(p, t, cls) { return t ? el('p', cls || 'wed-text', str(t), p) : null; }
    function link(p, url) { var x = cleanUrl(url); if (x) outLink(el('a', 'wed-btn', 'Visit ' + hostName(x) + ' →', p), x); }
    function replyPanel(offs) {
      var L = G.level === 2, p = panel('rsvp', L ? 'RSVP' : 'Will you be able to come?'), who = str(d.host) || namesOf(d);
      if (L && dp(d.rsvpBy)) el('p', 'wed-by', 'Kindly reply by ' + fmtDay(d.rsvpBy), p);
      if (!L) el('p', 'wed-by', 'Just so we can plan — you can change your answer later.', p);
      var mine = G.mode === 'site' ? readJson('wb.rsvp.' + G.event) : null;
      if (mine && typeof mine.yes === 'boolean') {
        G.mineEl = el('p', 'wed-mine', 'Your answer so far: ' + (mine.yes ? 'coming' + (mine.n > 1 ? ', ' + mine.n + ' people' : '') : 'can’t make it') + '. You can change it below.', p);
        callDesign('replied', mine.yes, true);
      } else G.mineEl = null;
      var holder = el('div', 'wed-reply', null, p);
      var url = listingUrl(G.key) || shopUrl(), sham = G.mode !== 'site';
      WBRsvp.form(holder, {
        event: G.event, demo: sham, title: false, host: who, yesText: L ? 'Joyfully accept' : 'Hope to come', noText: 'Can’t make it',
        wishLabel: L ? 'Meal choice, allergies or a note' : 'A note (optional)', noWishLabel: 'A note for ' + who + ' (optional)', wishPlaceholder: L ? 'For example: vegetarian, no nuts' : '',
        madeBy: offs.madeBy ? undefined : { url: url },
        onDone: function (a, how) {
          if (G.mineEl) G.mineEl.hidden = true;
          var mb = holder.querySelector('.wbr-mbtext'), ml = holder.querySelector('.wbr-mblink'); if (mb) mb.remove(); if (ml) { ml.textContent = 'Made by Wishberry Studio'; ml.parentNode.classList.add('wed-madeby'); }   // 28 Dec 2026: one quiet line, never an advert on somebody's wedding
          var t = holder.querySelector('.wbr-done .wbr-text');
          if (t && how === 'demo') t.textContent = 'This is a demo — nothing was sent. On your own page you see every reply on a private guest list.';
          var go = function () { goTo('wed-rsvp'); };
          Promise.race([Promise.resolve(callDesign('replied', !!(a && a.yes), false)), new Promise(function (ok) { setTimeout(ok, 6000); })]).then(go, go);
        }
      });
      var pv = holder.querySelector('.wbr-privacy');   // shared/rsvp.js speaks of "the host" and "the party"
      if (pv && !sham) pv.textContent = 'Only ' + who + (who === namesOf(d) && d.n1 && d.n2 ? ' see' : ' sees') + ' your reply. It is deleted ' + WBRsvp.keepDays + ' days after the wedding.';
      if (pv && G.mode === 'preview') pv.textContent = 'This is a preview — nothing is sent.';
    }
  }

  /* ---------- calendar: an ALL-DAY event with the hour in its text. A wedding is often in another time zone: a timed entry
     made at home would move to a wrong hour once the guest's phone changes its zone; a day never moves. ---------- */
  function calText() {
    var d = G.data, lines = [];
    if (G.level === 2) { if (d.time) lines.push('Starts at ' + fmtTime(d.time) + ' local time'); if (d.dress) lines.push('Dress code: ' + str(d.dress)); } else lines.push('Formal invitation to follow');
    if (G.mode === 'site') lines.push('All the details: ' + guestUrl(G.key, G.id));
    return { title: namesOf(d) + ' — wedding' + (G.level === 2 && d.time ? ', ' + fmtTime(d.time) : ''), place: G.level === 2 ? placeText(d) : joinText([str(d.venue), str(d.city)], ', '), text: lines.join('\n'),
      a: G.date.replace(/-/g, ''), b: addDays(G.date, 1).replace(/-/g, '') };
  }
  function icsFile() {
    var c = calText(), e = function (s) { return s.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); };
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//WishberrystudioGifts//Wedding//EN', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
      'UID:' + (G.id || 'demo') + '@wishberrystudiogifts.github.io', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]|\.\d+/g, ''),
      'DTSTART;VALUE=DATE:' + c.a, 'DTEND;VALUE=DATE:' + c.b, 'SUMMARY:' + e(c.title)];
    if (c.place) L.push('LOCATION:' + e(c.place));
    if (c.text) L.push('DESCRIPTION:' + e(c.text));
    return L.concat('TRANSP:TRANSPARENT', 'END:VEVENT', 'END:VCALENDAR').map(fold).join('\r\n') + '\r\n';
  }
  function fold(line) {   // RFC 5545: at most 75 bytes a line
    var out = '', n = 0;
    Array.from(line).forEach(function (ch) { var b = new TextEncoder().encode(ch).length; if (n + b > 74) { out += '\r\n '; n = 1; } out += ch; n += b; });
    return out;
  }
  function calendar() {
    var c = calText(), dlg = el('dialog', 'wed-dialog', null, document.body), url = null;
    dlg.setAttribute('aria-label', 'Add to your calendar');
    el('p', 'wed-h', 'Add to your calendar', dlg);
    try { url = URL.createObjectURL(new Blob([icsFile()], { type: 'text/calendar;charset=utf-8' })); } catch (e) {}
    if (url) { var a = el('a', 'wed-btn', 'Apple or Outlook calendar', dlg); a.href = url; a.download = 'wedding.ics'; }
    outLink(el('a', 'wed-btn', 'Google Calendar', dlg), 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(c.title) + '&dates=' + c.a + '/' + c.b
      + (c.place ? '&location=' + encodeURIComponent(c.place) : '') + '&details=' + encodeURIComponent(c.text));
    btn('wed-again', 'Close', dlg, function () { close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    dlg.addEventListener('close', done);
    function close() { if (dlg.close) dlg.close(); else done(); }
    function done() { if (url) setTimeout(function () { URL.revokeObjectURL(url); }, 60000); dlg.remove(); }
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
  }

  /* ---------- the schedule: one flat list in the service, days with rows on the pages ---------- */
  function nest(d) {
    var days = list(d.days).map(function (x) { return { label: str(x.label), date: dp(x.date) ? x.date : '', rows: [] }; });
    list(d.plan).forEach(function (x) { if (days[x.d] && (x.t || x.what || x.where)) days[x.d].rows.push({ t: str(x.t), what: str(x.what), where: str(x.where) }); });
    return days.filter(function (x) { return x.rows.length || x.label || x.date; });
  }
  function flat(days) {
    var o = { days: [], plan: [] };
    days.forEach(function (x) {
      var rows = x.rows.filter(function (r) { return r.t || r.what || r.where; });
      if (!rows.length && !x.label) return;
      rows.forEach(function (r) { o.plan.push({ d: o.days.length, t: r.t, what: r.what, where: r.where }); });
      o.days.push({ label: x.label, date: x.date });
    });
    return o;
  }

  /* ---------- the page inside the couple's editor ---------- */
  function previewPage() {
    var first = true, last = '';
    function show(s) {
      s = { mode: 'preview', level: shownLevel(s.level === 1 ? 1 : 2, s.data), key: s.product, date: str(s.date), data: s.data || {}, event: '', photo: str(s.photo) };
      if (first || G.level !== s.level) { first = false; return start(s).then(function () { last = JSON.stringify(G.view); callDesign('instant'); }); }
      var y = window.scrollY;
      G.data = s.data; G.date = s.date; G.photo = s.photo;
      fill(); measure();
      if (JSON.stringify(viewOf(s.data, s.date)) !== last) { mountDesign(); last = JSON.stringify(G.view); callDesign('instant'); }
      window.scrollTo(0, y);
    }
    var chain = Promise.resolve();
    window.addEventListener('message', function (e) {
      if (e.origin !== location.origin || e.source !== window.parent || !e.data || e.data.wb !== 'wedding') return;
      var m = e.data;
      chain = chain.then(function () {
        if (m.data) return show(m);
        if (!G) return;
        if (m.play) watchAgain();
        else if (m.show) { var t = document.getElementById('wed-' + m.show); if (t) t.scrollIntoView({ block: 'start' }); else if (m.show === 'top') window.scrollTo(0, 0); }
      });
    });
    window.parent.postMessage({ wb: 'wedding-ready' }, location.origin);
  }

  /* ================================================================ the couple's page ================================================================ */
  var KEEP = function () { return window.WBRsvp ? WBRsvp.keepDays : 60; };
  /* The form. lv: 2 = only on the whole website. off: the section's switch. show: where the preview goes. */
  var FAQ_IDEAS = ['Can I bring a plus-one?', 'Are children welcome?', 'Is there parking at the venue?', 'What will the weather be like?', 'Can I take photos during the ceremony?'];
  var PLAN_IDEAS = ['Welcome drinks', 'Ceremony', 'Cocktail hour', 'Dinner', 'Dancing', 'Farewell brunch'];

  W.couplePage = function (session) {
    document.body.classList.add('wedc-body');
    if (!session || session.mode !== 'hash') {
      return message('Open your page with your order number', ['This page needs your personal link. Please message us on Etsy and we will help — we reply within 24 hours.']);
    }
    var key = session.product;
    editor({ product: key, hash: session.hash });
  };

  W.editPage = function () {
    document.body.classList.add('wedc-body');
    window.addEventListener('hashchange', function () { location.reload(); });
    if (framed()) return message('Open this page in its own tab', ['For your safety, your edit page does not open inside another website.'], { link: { text: 'Open my page', href: location.href, top: true } });
    var k = readEditLink('#' + String(location.hash).replace(/^#/, ''));
    if (!k) return message('This link isn’t complete', ['Open your edit link exactly as you saved it — the full link. It is in the email you sent yourself, or in your notes.', 'Lost it? While your personal link from Etsy is open, that page always brings you back here.', 'Still stuck? Message us on Etsy — we reply within 24 hours.']);
    editor({ site: k.site, edit: k.edit });
  };
  function readEditLink(t) { var m = new RegExp('#s=(' + ID + ')&k=(' + ID + ')(?![A-Za-z0-9_-])').exec(t || ''); return m ? { site: m[1], edit: m[2] } : null; }

  /* ---------- the photo: made small and drawn anew in the browser, so nothing else of the file (place, time, phone) goes with it ---------- */
  function shrink(file) {   // a Promise of a JPEG Blob of at most PHOTO_MAX bytes; fails for what the browser cannot show
    return new Promise(function (ok, no) {
      var u = URL.createObjectURL(file), i = new Image();
      i.onload = function () { URL.revokeObjectURL(u); if (i.naturalWidth && i.naturalHeight) ok(i); else no(new Error('empty')); };
      i.onerror = function () { URL.revokeObjectURL(u); no(new Error('unreadable')); };
      i.src = u;
    }).then(function (i) {
      var side = PHOTO_SIDE;
      function draw(q) {
        var k = Math.min(1, side / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement('canvas'), x;
        c.width = Math.max(1, Math.round(i.naturalWidth * k)); c.height = Math.max(1, Math.round(i.naturalHeight * k));
        x = c.getContext('2d');
        x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high';
        x.drawImage(i, 0, 0, c.width, c.height);
        return new Promise(function (ok) { c.toBlob(ok, 'image/jpeg', q); }).then(function (b) {
          if (!b || b.type !== 'image/jpeg') throw new Error('no jpeg');
          if (b.size <= PHOTO_MAX) return b;
          if (q > .55) return draw(q - .1);
          side = Math.round(side * .8);
          return draw(.75);
        });
      }
      return draw(.88);
    });
  }

  function editor(E) {
    /* E: product, hash (under the product link), site + edit (once the site exists), v, event, key, date, d (texts as the form holds them) */
    var root = el('div', 'wedc', null, document.body), F = {}, dirty = false, busy = false, frameReady = false, tmr = null, savedDays = {};
    el('p', 'wedc-loading', 'Opening your page…', root);

    (E.site ? api('POST', '/api/site/mine', { site: E.site, edit: E.edit }) : api('POST', '/api/site', { hash: E.hash })).then(function (r) {
      var b = r.body;
      if (r.status === 200 && b.ok) {
        if (!product(b.product)) return message('This page isn’t ready yet', ['Something on our side is not set up for this page. Please message us on Etsy and we will fix it — we reply within 24 hours.']);
        take(b); return form('');
      }
      if (E.hash && r.status === 400 && b.error === 'bad_date') return fresh();   // no site yet
      if (r.status === 404) return message('We can’t open this page', ['The link may be incomplete, or your page has already closed — it closes ' + KEEP() + ' days after the wedding.', 'Need help? Message us on Etsy — we reply within 24 hours.']);
      if (r.status === 410 && b.error === 'closed') return message('This wedding page has closed', ['A wedding page and its guest list are deleted ' + KEEP() + ' days after the wedding.', 'Need help? Message us on Etsy — we reply within 24 hours.']);
      if (r.status === 410) return message('Your personal link has expired', ['Your wedding page itself keeps working: open it with the edit link you saved.', 'Lost the edit link? Message us on Etsy with your order number.']);
      if (r.status === 429) return message('Please try again a little later', ['This page was opened many times from your internet connection in the last hour. Nothing is lost.'], { retry: true });
      message('We couldn’t open your page', ['Please check your internet connection and try again.'], { retry: true });
    });

    function take(b) {   // what the service answered becomes what the form holds
      if (b.site) E.site = b.site;
      if (b.edit) E.edit = b.edit;
      E.product = b.product; E.v = b.v; E.event = b.event; E.key = b.key; E.date = b.date; E.photoV = b.photo ? b.photoV : ''; E.newPhoto = undefined;
      hold(b.data);
    }
    function hold(data) {
      var d = JSON.parse(JSON.stringify(data || {}));
      d.days = nest(d); delete d.plan;
      d.travel = list(d.travel); d.faq = list(d.faq); d.off = d.off && typeof d.off === 'object' ? d.off : {};
      E.d = d;
    }
    function level() { return levelOf(E.product); }
    function fresh() {
      hold({});
      E.date = ''; E.v = null; E.photoV = '';
      if (level() === 2) E.d.days = [{ label: '', date: '', rows: [{ t: '', what: '', where: '' }] }];
      form('');
    }

    /* ---------- a save the date bought earlier: behind one quiet link in the form (28 Dec 2026; before, every buyer had to pass this question) ---------- */
    function askFirst() {
      window.scrollTo(0, 0);
      clear(root);
      head('Your wedding website', 'Continue from your save the date');
      var box = el('section', 'wedc-step wedc-ask', null, root);
      el('h2', 'wedc-h', 'Already sent a save the date with us?', box);
      el('p', 'wedc-help', 'Then keep the same link: your guests’ save the date turns into the whole website, and every reply you already have stays.', box);
      var lab = el('label', 'wedc-label', 'Paste your edit link', box), inp = el('input', 'wedc-input', null, box);
      inp.id = 'wedc-paste'; lab.htmlFor = inp.id; inp.type = 'text'; inp.autocomplete = 'off'; inp.placeholder = 'https://… edit.html#s=…';
      var old = store('wb.wed.std'); if (old && readEditLink(old)) inp.value = old;   // made on this very phone or computer
      el('p', 'wedc-help', 'It is the link you saved for yourselves after making your save the date — not the one you sent to guests.', box);
      var err = el('p', 'wedc-err', null, box); err.hidden = true; err.setAttribute('role', 'alert');
      var go = btn('wedc-btn wedc-primary', 'Use the same link', box, function () {
        var k = readEditLink(inp.value.trim());
        if (!k) return fail(/#w=/.test(inp.value) ? 'That is the link for your guests. Please paste your own edit link — it has “edit.html” in it.' : 'That doesn’t look like an edit link. Please paste the whole link — it has “edit.html” in it.');
        go.disabled = true; err.hidden = true;
        api('POST', '/api/site/upgrade', { hash: E.hash, site: k.site, edit: k.edit }).then(function (r) {
          go.disabled = false;
          if (r.status === 200 && r.body.ok) { take(r.body); store('wb.wed.std', null); return form('Your save the date is now your whole wedding website — same link, and your replies are all here. Add the details below and save.'); }
          var c = r.body.error;
          fail(r.status === 404 ? 'We can’t find a save the date with that link. Please check that you pasted all of it.'
            : c === 'not_an_upgrade' ? 'That page is already a whole wedding website, so there is nothing to upgrade.'
            : c === 'already_used' ? 'This purchase already has its own website, so it can’t be joined to another page. Message us on Etsy and we will help.'
            : r.status === 410 ? 'Your personal link has expired. Message us on Etsy with your order number.'
            : 'We couldn’t reach our service just now. Please try again in a minute.');
        });
      });
      btn('wedc-btn wedc-wide', '← Back to the form', root, function () { form(''); });
      el('p', 'wedc-help wedc-mid', 'Once you save a new website, it can’t be joined to an earlier save the date.', root);
      function fail(t) { err.textContent = t; err.hidden = false; }
    }

    function head(title, lead) {
      el('div', 'wedc-top', level() === 2 ? 'Wedding website' : 'Save the date', root);
      el('h1', 'wedc-title', title, root);
      el('p', 'wedc-lead', lead, root);
    }

    /* ---------- the form ---------- */
    function draftKey() { return 'wedDraft-' + (E.site || E.product); }
    function form(note) {
      var L2 = level() === 2, dr = readJson(draftKey()), restored = false;
      if (dr && dr.d && dr.v === E.v) { E.d = dr.d; E.date = str(dr.date); restored = dirty = true; }   // typed earlier on this device, never saved
      else if (dr) store(draftKey(), null);
      clear(root); F = {};
      head(L2 ? 'Your wedding website' : 'Your save the date', E.site ? 'Change anything, any time — your guests’ link stays the same.' : 'Fill in the form and get one link for all your guests. You can change it any time.');
      F.note = el('p', 'wedc-note', null, root); F.note.hidden = true; F.note.setAttribute('role', 'status');
      if (note) say(note);
      if (restored && E.site) {
        say('We kept the changes you hadn’t saved yet. ');
        btn('wedc-link', 'Discard them', F.note, function () { store(draftKey(), null); reload(); });
      }

      var grid = el('div', 'wedc-grid', null, root);
      var pv = F.pv = el('section', 'wedc-pv', null, grid); pv.setAttribute('aria-label', 'Preview');
      var box = el('div', 'wedc-phone', null, pv);
      var fr = F.frame = el('iframe', null, null, box); fr.title = 'What your guests see'; fr.src = folderOf(product(E.product)) + 'index.html?preview=1';
      var tap = btn('wedc-tapover', null, box, function () { full(true); }); tap.setAttribute('aria-label', 'See the whole page');
      var pb = el('div', 'wedc-pvbtns', null, pv);
      btn('wedc-btn wedc-small', '▶ Watch it open', pb, function () { full(true); tell({ play: true }); });
      F.back = btn('wedc-btn wedc-back', '← Back to the form', pv, function () { full(false); });

      var col = F.col = el('form', 'wedc-form', null, grid); col.setAttribute('novalidate', ''); col.addEventListener('submit', function (e) { e.preventDefault(); save(); });
      var d = E.d, n = 0, g;

      if (L2) {   // the website holds the save the date too: one switch decides what guests see on the same link
        var md = el('fieldset', 'wedc-mode', null, col); el('legend', null, 'What do your guests see right now?', md);
        var mrow = el('div', 'wedc-modes', null, md), mhint = el('p', 'wedc-modehint', null, md);
        var paintMode = function () {
          var std = d.off.site === true;
          mb1.setAttribute('aria-pressed', std ? 'true' : 'false'); mb2.setAttribute('aria-pressed', std ? 'false' : 'true');
          mhint.textContent = std ? 'Guests see your save the date: your names, the date, the place and a countdown. Fill in the rest whenever you like — it stays hidden until you switch to the whole website. The link stays the same.'
            : 'Guests see everything you fill in below. Not ready yet? Start with the save the date and switch to the whole website later — the link stays the same.';
        };
        var mb1 = btn('wedc-btn wedc-modebtn', 'Save the date', mrow, function () { d.off.site = true; paintMode(); changed(); });
        var mb2 = btn('wedc-btn wedc-modebtn', 'The whole website', mrow, function () { delete d.off.site; paintMode(); changed(); });
        mb1.type = mb2.type = 'button'; paintMode();
      }
      if (L2 && !E.site) { var old = el('p', 'wedc-help wedc-old', 'Did you buy a save the date from us before? ', col), go0 = btn('wedc-link', 'Keep its link', old, askFirst); go0.type = 'button'; }

      g = group('The two of you', 'top', true);
      two(g, function (a) { field(a, d, 'n1', 'First name', { max: 40, ph: 'Sofia', req: true }); }, function (a) { field(a, d, 'n2', 'Second name', { max: 40, ph: 'Luca', req: true }); });
      field(g, d, 'intro', 'A line under your names', { opt: true, max: 60, ph: 'together with their families', chips: L2 ? ['together with their families', 'are getting married'] : ['are getting married', 'we said yes!'] });
      photoField(g);
      if (L2) {
        field(g, d, 'welcome', 'A welcome note', { opt: true, area: 4, max: 900, ph: 'We can’t wait to celebrate with you…', off: 'welcome' });
        field(g, d, 'story', 'Our story', { opt: true, area: 5, max: 1200, ph: 'How you met, how you got here…', off: 'story' });
      }

      g = group('The day', 'top', true);
      if (L2) two(g, dateField, function (a) { field(a, d, 'time', 'Time it starts', { type: 'time', help: 'Local time at the venue.' }); }, true); else dateField(g);
      field(g, d, 'city', L2 ? 'Town and region' : 'Where', { opt: !L2, max: 80, ph: 'Castellina in Chianti, Tuscany' });
      field(g, d, 'venue', 'Venue', { opt: true, max: 80, ph: 'Villa Le Fontanelle', off: L2 ? 'venue' : '' });
      if (L2) {
        field(g, d, 'addr', 'Full address', { opt: true, max: 160, ph: 'Street, town, country', help: 'Guests get a button that opens it in their maps.' });
        field(g, d, 'mapUrl', 'Your own map link', { opt: true, url: true, ph: 'https://maps.app.goo.gl/…', help: 'Only if the address alone doesn’t lead to the right place.' });
      }
      sw(g, 'countdown', 'Show a countdown of the days');

      if (L2) {
        g = group('The weekend', 'days'); sw(g, 'days', 'Show the schedule'); F.days = el('div', null, null, g); drawDays();
        g = group('Getting there', 'travel'); sw(g, 'travel', 'Show travel and places to stay');
        el('p', 'wedc-help', 'Airports, shuttles, hotels — one card for each.', g);
        F.travel = el('div', null, null, g); drawList(F.travel, 'travel', 8, 'Add a card', function (b, o) {
          field(b, o, 'h', 'Heading', { max: 80, ph: 'Where to stay' }); field(b, o, 'text', 'Text', { area: 3, max: 600 }); field(b, o, 'linkUrl', 'Link', { opt: true, url: true, ph: 'https://…' });
        });
        g = group('Good to know', 'dress');
        field(g, d, 'dress', 'Dress code', { opt: true, area: 3, max: 300, ph: 'Summer formal', off: 'dress' });
        el('h3', 'wedc-sub', 'Questions & answers', g); sw(g, 'faq', 'Show questions and answers');
        F.faq = el('div', null, null, g); drawFaq();
        g = group('Gifts', 'gifts'); sw(g, 'gifts', 'Show this section');
        field(g, d, 'gifts', 'A few words', { opt: true, area: 3, max: 500, ph: 'Your presence is our present…' });
        field(g, d, 'giftsUrl', 'Link to your registry or fund', { opt: true, url: true, ph: 'https://…' });
      }

      g = group('Replies', 'rsvp', !L2);
      el('p', 'wedc-help', 'Guests reply right on the page. You see every reply on your private guest list.', g);
      field(g, d, 'host', 'Who the replies go to', { opt: true, max: 60, ph: 'Sofia & Luca', help: 'Leave it empty to use your two names.' });
      if (L2) field(g, d, 'rsvpBy', 'Reply by', { opt: true, type: 'date' });
      sw(g, 'madeBy', 'Show a small “made by Wishberry Studio” note after a guest replies');

      F.err = el('p', 'wedc-err wedc-saveerr', null, col); F.err.hidden = true; F.err.setAttribute('role', 'alert');
      F.conflict = el('section', 'wedc-conflict', null, col); F.conflict.hidden = true;
      F.links = el('section', 'wedc-links', null, col); F.links.hidden = true;
      var lg = el('p', 'wedc-help wedc-legal', null, col);
      lg.appendChild(document.createTextNode('What you write here, and your photo if you add one, is kept by our small service so your guests’ link can stay the same. It is deleted ' + KEEP() + ' days after the wedding. '));
      var ta = el('a', null, 'Terms and privacy', lg); outLink(ta, '/shared/terms.html');

      var bar = el('div', 'wedc-bar', null, root);
      F.state = el('span', 'wedc-state', null, bar); F.state.setAttribute('role', 'status');
      btn('wedc-btn wedc-see', 'Preview', bar, function () { full(true); });
      F.save = btn('wedc-btn wedc-primary', '', bar, save);
      if (E.site) links(false);
      paintBar(); setTimeout(preview, 0);

      function dateField(a) { field(a, E, 'date', 'Wedding date', { type: 'date', req: true }); }
      function group(title, showId, isOpen) {
        var s = el('details', 'wedc-step', null, col); s.open = !!isOpen;
        var h = el('summary', 'wedc-sum', null, s);
        el('span', 'wedc-num', String(++n), h); el('h2', 'wedc-h', title, h);
        var b = el('div', 'wedc-in', null, s);
        s.addEventListener('focusin', function () { if (F.at !== showId) { F.at = showId; tell({ show: showId }); } });
        return b;
      }
    }

    function two(p, a, b, stack) { var t = el('div', 'wedc-two' + (stack ? ' wedc-stack' : ''), null, p); a(el('div', null, null, t)); b(el('div', null, null, t)); }
    function sw(p, k, text) {
      var l = el('label', 'wedc-sw', null, p), c = el('input', null, null, l); c.type = 'checkbox'; c.checked = !E.d.off[k]; c.setAttribute('data-off', k);
      el('span', null, text, l);
      c.addEventListener('change', function () { if (c.checked) delete E.d.off[k]; else E.d.off[k] = true; changed(); });
    }
    var serial = 0;
    function field(p, obj, key, label, o) {
      var w = el('div', 'wedc-field', null, p), id = 'wedc-' + key + (obj === E.d || obj === E ? '' : '-' + (++serial));
      var lab = el('label', 'wedc-label', label, w); lab.htmlFor = id;
      if (o.opt) { lab.appendChild(document.createTextNode(' ')); el('span', 'wedc-opt', '(optional)', lab); }
      var i = el(o.area ? 'textarea' : 'input', 'wedc-input', null, w); i.id = id;
      if (o.area) i.rows = o.area; else i.type = o.type || 'text';
      if (o.url) { i.inputMode = 'url'; i.autocapitalize = 'none'; i.spellcheck = false; i.maxLength = 600; i.setAttribute('data-url', '1'); }
      if (o.max) i.maxLength = o.max;
      if (o.ph) i.placeholder = o.ph;
      i.autocomplete = 'off'; i.value = str(obj[key]);
      var err = el('p', 'wedc-err', null, w); err.hidden = true; err.id = id + '-err'; i.setAttribute('aria-describedby', err.id);
      if (o.chips) {
        var c = el('div', 'wedc-chips', null, w);
        o.chips.forEach(function (t) { btn('wedc-chip', t, c, function () { i.value = t; obj[key] = t; changed(); }); });
      }
      if (o.help) el('p', 'wedc-help', o.help, w);
      if (o.off) sw(w, o.off, 'Show this on the page');
      i.addEventListener('input', function () { obj[key] = i.value; err.hidden = true; changed(); });
      return i;
    }
    /* E.newPhoto = what the next save does: undefined nothing · { blob, url } sends it · null removes the one that is kept */
    function myPhoto() { return E.newPhoto ? E.newPhoto.url : E.newPhoto === undefined && E.photoV ? photoUrl(E.site, E.photoV) : ''; }
    function photoField(p) {
      var w = el('div', 'wedc-field wedc-photo', null, p);
      var lab = el('label', 'wedc-label', 'A photo of the two of you ', w), i = el('input', null, null, w);
      el('span', 'wedc-opt', '(optional)', lab);
      i.type = 'file'; i.accept = 'image/*'; i.id = 'wedc-photo'; i.hidden = true; lab.htmlFor = i.id;
      var img = el('img', 'wedc-photoimg', null, w); img.alt = 'Your photo';
      var row = el('div', 'wedc-photobtns', null, w);
      var pick = btn('wedc-btn', '', row, function () { i.click(); });
      var rm = btn('wedc-link', 'Remove photo', row, function () { set(E.photoV ? null : undefined); });
      var err = el('p', 'wedc-err', null, w); err.hidden = true; err.setAttribute('role', 'alert');
      el('p', 'wedc-help', 'We resize it in your browser; location data is removed. Everyone with your guest link can see it.', w);
      i.addEventListener('change', function () {
        var f = i.files && i.files[0]; i.value = '';
        if (!f) return;
        err.hidden = true; pick.disabled = true; pick.textContent = 'Getting it ready…';
        shrink(f).then(function (b) { set({ blob: b, url: URL.createObjectURL(b) }); }, function () {
          paint(); err.textContent = 'We can’t open this picture here. Please choose a JPG or PNG photo.'; err.hidden = false;
        });
      });
      paint();
      function set(v) {
        if (E.newPhoto) URL.revokeObjectURL(E.newPhoto.url);
        E.newPhoto = v; err.hidden = true; dirty = true; paint(); paintBar(); preview();
        if (v) tell({ show: 'photo' });
      }
      function paint() {
        var u = myPhoto();
        pick.disabled = false; pick.textContent = u ? 'Choose another photo' : 'Choose a photo';
        rm.hidden = img.hidden = !u;
        if (u) img.src = u; else img.removeAttribute('src');
      }
    }
    /* after the words are saved; true = done (or nothing to do) */
    function sendPhoto() {
      var p = E.newPhoto;
      if (p === undefined) return Promise.resolve(true);
      return api(p ? 'PUT' : 'DELETE', '/api/site/' + E.site + '/photo?k=' + E.edit, p ? p.blob : undefined).then(function (r) {
        if (r.status !== 200 || !r.body.ok) return false;
        E.photoV = r.body.photoV;
        if (E.newPhoto === p) E.newPhoto = undefined;   // another one may have been chosen meanwhile
        return true;
      });
    }
    function removeB(p, what, fn) { var b = btn('wedc-link wedc-rm', 'Remove', p, fn); b.setAttribute('aria-label', 'Remove ' + what); }

    function drawDays() {
      var box = clear(F.days), days = E.d.days, total = days.reduce(function (a, x) { return a + x.rows.length; }, 0);
      days.forEach(function (x, i) {
        var c = el('fieldset', 'wedc-card', null, box), h = el('div', 'wedc-cardhead', null, c);
        el('span', 'wedc-cardname', 'Day ' + (i + 1), h);
        removeB(h, 'day ' + (i + 1), function () { days.splice(i, 1); drawDays(); changed(); });
        two(c, function (a) { field(a, x, 'date', 'Date', { type: 'date' }); }, function (a) { field(a, x, 'label', 'Name of the day', { opt: true, max: 60, ph: i ? 'The wedding day' : 'Welcome evening' }); }, true);
        x.rows.forEach(function (r, j) {
          var q = el('div', 'wedc-prow', null, c);
          var t = field(q, r, 't', 'Time', { type: 'time' }); t.parentNode.classList.add('wedc-ptime');
          field(q, r, 'what', 'What', { max: 80, ph: 'Ceremony' }); field(q, r, 'where', 'Where', { opt: true, max: 100, ph: 'The garden' });
          removeB(q, 'this line', function () { x.rows.splice(j, 1); drawDays(); changed(); });
        });
        if (total < LIST_MAX) {
          var ch = el('div', 'wedc-chips', null, c);
          btn('wedc-chip wedc-add', '+ Add a line', ch, function () { add(x, ''); });
          PLAN_IDEAS.forEach(function (t) { if (!days.some(function (y) { return y.rows.some(function (r) { return r.what === t; }); })) btn('wedc-chip', t, ch, function () { add(x, t); }); });
        }
      });
      if (days.length < 7 && total < LIST_MAX) btn('wedc-btn wedc-wide', '+ Add a day', box, function () {
        var last = days[days.length - 1];
        days.push({ label: '', date: last && last.date ? addDays(last.date, 1) : E.date || '', rows: [{ t: '', what: '', where: '' }] }); drawDays(); changed();
      });
      function add(x, what) {
        var empty = x.rows.filter(function (r) { return !r.t && !r.what && !r.where; })[0];
        if (what && empty) empty.what = what; else x.rows.push({ t: '', what: what, where: '' });
        drawDays(); changed();
      }
    }
    function drawList(box, key, max, addText, build) {
      var a = E.d[key]; clear(box);
      a.forEach(function (o, i) {
        var c = el('fieldset', 'wedc-card', null, box), h = el('div', 'wedc-cardhead', null, c);
        el('span', 'wedc-cardname', String(i + 1), h);
        removeB(h, 'card ' + (i + 1), function () { a.splice(i, 1); drawList(box, key, max, addText, build); changed(); });
        build(c, o);
      });
      if (a.length < max) btn('wedc-btn wedc-wide', '+ ' + addText, box, function () { a.push({}); drawList(box, key, max, addText, build); changed(); var l = box.querySelectorAll('.wedc-card'), f = l[l.length - 1].querySelector('.wedc-input'); if (f) f.focus(); });
    }
    function drawFaq() {
      var one = function (b, o) { field(b, o, 'q', 'Question', { max: 140 }); field(b, o, 'a', 'Answer', { area: 2, max: 600 }); };
      var box = clear(F.faq), hold2 = el('div', null, null, box);
      drawList(hold2, 'faq', 12, 'Add a question', one);
      var ch = el('div', 'wedc-chips', null, box);
      FAQ_IDEAS.forEach(function (t) { btn('wedc-chip', t, ch, function () { if (E.d.faq.length < 12 && !E.d.faq.some(function (x) { return x.q === t; })) { E.d.faq.push({ q: t, a: '' }); drawFaq(); changed(); } }); });
      el('p', 'wedc-help', 'A question shows on your page once it has an answer.', box);
    }

    /* ---------- what goes to the service and to the preview ---------- */
    function tidy() {
      var o = {}, d = E.d;
      Object.keys(d).forEach(function (k) {   // a value this page does not know stays as it is
        var v = d[k];
        if (k === 'days' || k === 'travel' || k === 'faq' || k === 'off') return;
        if (typeof v === 'string') v = v.trim();
        if (v !== '' && v !== null && v !== undefined) o[k] = v;
      });
      var f = flat(d.days); if (f.days.length) o.days = f.days; if (f.plan.length) o.plan = f.plan;
      var tr = d.travel.filter(function (x) { return str(x.h).trim() || str(x.text).trim() || str(x.linkUrl).trim(); }); if (tr.length) o.travel = tr;
      var fq = d.faq.filter(function (x) { return str(x.q).trim(); }); if (fq.length) o.faq = fq;
      if (Object.keys(d.off).length) o.off = d.off;
      return o;
    }
    function changed() {
      dirty = true;
      store(draftKey(), JSON.stringify({ v: E.v, date: E.date, d: E.d }));
      paintBar(); clearTimeout(tmr); tmr = setTimeout(preview, 180);
    }
    function tell(m) { if (!frameReady) return; m.wb = 'wedding'; try { F.frame.contentWindow.postMessage(m, location.origin); } catch (e) {} }
    function preview() {
      var o = tidy(); if (!o.n1) o.n1 = 'Your name'; if (!o.n2) o.n2 = 'Your love';
      tell({ level: level(), product: E.product, date: E.date, data: o, photo: myPhoto() });
    }
    window.addEventListener('message', function (e) {
      if (e.origin === location.origin && F.frame && e.source === F.frame.contentWindow && e.data && e.data.wb === 'wedding-ready') { frameReady = true; preview(); }
    });
    window.addEventListener('beforeunload', function (e) { if (dirty && E.site) { e.preventDefault(); e.returnValue = ''; } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') full(false); });
    function full(on) { if (F.pv) { F.pv.classList.toggle('wedc-full', on); document.documentElement.classList.toggle('wedc-lock', on && getComputedStyle(F.pv).position === 'fixed'); } }
    function say(t) { F.note.textContent = t; F.note.hidden = false; }
    function paintBar() {
      F.save.textContent = busy ? 'Saving…' : !E.site ? 'Make our page' : 'Save changes'; F.save.disabled = busy;
      F.state.textContent = busy ? '' : dirty ? (E.site ? 'Not saved' : '') : E.site ? 'Saved ✓' : '';
    }

    /* ---------- saving ---------- */
    function bad(id, t) {
      var i = typeof id === 'string' ? document.getElementById(id) : id, e = document.getElementById(i.id + '-err'), s = i.closest('details');
      if (s) s.open = true;
      e.textContent = t; e.hidden = false; full(false); i.focus(); i.scrollIntoView({ block: 'center', behavior: smooth() });
      return false;
    }
    function valid() {
      if (!str(E.d.n1).trim()) return bad('wedc-n1', 'Please write a name.');
      if (!str(E.d.n2).trim()) return bad('wedc-n2', 'Please write a name.');
      if (!dp(E.date)) return bad('wedc-date', 'Please choose the date — it also decides when everything is deleted.');
      var u = Array.prototype.filter.call(F.col.querySelectorAll('[data-url]'), function (i) { return i.value.trim() && !cleanUrl(i.value); })[0];
      if (u) return bad(u, 'This link can’t be used. Please paste the full address, starting with https://');
      return true;
    }
    function fail(t) { F.err.textContent = t; F.err.hidden = false; F.err.scrollIntoView({ block: 'center', behavior: smooth() }); }
    function save() {
      if (busy || !valid()) return;
      F.err.hidden = true; F.conflict.hidden = true;
      var data = tidy(), sent = JSON.stringify([E.date, E.d]);
      if (new TextEncoder().encode(JSON.stringify(data)).length > BYTES_MAX - 200) return fail('That is a little too much text for one page. Please shorten a few of the longer parts and save again.');
      busy = true; paintBar();
      var first = !E.site;
      (first ? api('POST', '/api/site', { hash: E.hash, date: E.date, data: data }) : api('POST', '/api/site/save', { site: E.site, edit: E.edit, v: E.v, date: E.date, data: data })).then(function (r) {
        var b = r.body, saved = r.status === 200 && b.ok && !(first && b.made === false);
        busy = saved;   // the photo still has to go
        if (saved) {
          store(draftKey(), null);
          if (first) { E.site = b.site; E.edit = b.edit; E.event = b.event; E.key = b.key; }
          E.v = b.v; dirty = JSON.stringify([E.date, E.d]) !== sent;   // typed while it was being saved
          if (dirty) changed();
          if (level() === 1) store('wb.wed.std', editUrl(E.product, E.site, E.edit));
          return sendPhoto().then(function (sent) {
            busy = false; if (E.newPhoto !== undefined) dirty = true;
            F.note.hidden = true; paintBar(); full(false); links(sent);
            if (!sent) fail('Your words are saved, but the photo isn’t there yet. Please check your internet connection and tap “Save changes” again.');
          });
        }
        paintBar();
        if (r.status === 200) { E.site = b.site; E.edit = b.edit; return conflict('Your page was already made on another device in the meantime.'); }   // made: false
        if (r.status === 409 && b.error === 'changed_meanwhile') return conflict('Someone else with your edit link saved a change in the meantime.');
        if (r.status === 400 && b.error === 'bad_date') return bad('wedc-date', 'Please choose a date within the next three years.');
        if (r.status === 400 && b.error === 'too_long') return fail('That is a little too much text for one page. Please shorten a few of the longer parts and save again.');
        if (r.status === 429) return fail('That was a lot of saves in a short time. Please wait a few minutes and save again — nothing you typed is lost.');
        if (r.status === 410) return fail('Your personal link has expired. Message us on Etsy with your order number.');
        if (r.status === 404) return fail('This page has closed or was withdrawn, so it can’t be changed any more. Need help? Message us on Etsy.');
        fail('We couldn’t save just now. Please check your internet connection and try again — nothing you typed is lost.');
      });
    }
    function conflict(why) {
      var c = clear(F.conflict); c.hidden = false; c.setAttribute('role', 'alert');
      el('h2', 'wedc-h', 'Nothing was overwritten', c);
      el('p', 'wedc-help', why + ' Load the latest version, then add your change again. What you typed here stays on this screen until you do.', c);
      btn('wedc-btn wedc-primary', 'Load the latest version', c, reload);
      full(false); c.scrollIntoView({ block: 'center', behavior: smooth() });
    }
    function reload() {
      api('POST', '/api/site/mine', { site: E.site, edit: E.edit }).then(function (r) {
        if (r.status !== 200 || !r.body.ok) return fail('We couldn’t load it just now. Please try again in a minute.');
        store(draftKey(), null); dirty = false; frameReady = false; take(r.body); form(''); window.scrollTo(0, 0); say('This is the latest version.');
      });
    }

    /* ---------- the links ---------- */
    /* "Email" opens the mail app of the device (mailto:). A computer where mail is read in the browser has none, and then nothing happens —
       so on a computer the same message is also offered in Gmail and Outlook on the web (27 Dec 2026, found by Nikola on the live test copy). */
    function mailB(r, label, subject, body, touch) {
      var q = encodeURIComponent(subject), w = encodeURIComponent(body);
      el('a', 'wedc-btn', !touch && label === 'Email' ? 'Mail app' : label, r).href = 'mailto:?subject=' + q + '&body=' + w;
      if (touch) return;
      outLink(el('a', 'wedc-btn wedc-webmail', 'Gmail', r), 'https://mail.google.com/mail/?view=cm&fs=1&su=' + q + '&body=' + w);
      outLink(el('a', 'wedc-btn wedc-webmail', 'Outlook', r), 'https://outlook.live.com/mail/0/deeplink/compose?subject=' + q + '&body=' + w);
    }
    function copyB(p, text, value, cls) {
      var b = btn(cls || 'wedc-btn', text, p, function () {
        var ok = function () { b.textContent = 'Copied ✓'; setTimeout(function () { b.textContent = text; }, 2200); };
        var old = function () { var t = el('textarea', null, null, document.body); t.value = value; t.style.position = 'fixed'; t.style.opacity = '0'; t.select(); try { if (document.execCommand('copy')) ok(); } catch (e) {} t.remove(); };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(value).then(ok, old); else old();
      });
      return b;
    }
    function linkBox(p, id, label, value) { var l = el('label', 'wedc-label', label, p), i = el('input', 'wedc-input wedc-url', null, p); i.id = id; l.htmlFor = id; i.readOnly = true; i.value = value; i.addEventListener('focus', function () { i.select(); }); }
    function links(scroll) {
      var b = clear(F.links), L2 = level() === 2, gu = guestUrl(E.product, E.site), eu = editUrl(E.product, E.site, E.edit), nm = [str(E.d.n1).trim(), str(E.d.n2).trim()].join(' & ');
      b.hidden = false;
      if (scroll) { var ok = el('p', 'wedc-ok', '✓ Saved. Your guests see it right away.', b); ok.setAttribute('role', 'status'); }

      var g = el('div', 'wedc-lbox', null, b);
      el('h2', 'wedc-h', 'For your guests', g);
      el('p', 'wedc-help', 'Send this one link to everyone. It stays the same whenever you change the page.', g);
      linkBox(g, 'wedc-guest', 'Guest link', gu);
      var t = (L2 ? 'You’re invited to our wedding! ' : 'Save the date! ') + nm, touch = window.matchMedia && matchMedia('(pointer: coarse)').matches, r = el('div', 'wedc-lbtns', null, g);
      copyB(r, 'Copy guest link', gu, 'wedc-btn wedc-primary');
      if (touch && navigator.share) btn('wedc-btn', 'Send with my phone…', r, function () { navigator.share({ title: t, text: t, url: gu }).catch(function () {}); });
      outLink(el('a', 'wedc-btn', 'WhatsApp', r), 'https://wa.me/?text=' + encodeURIComponent(t + ' ' + gu));
      if (touch) el('a', 'wedc-btn', 'Text message', r).href = 'sms:?&body=' + encodeURIComponent(t + ' ' + gu);
      mailB(r, 'Email', t, t + '\n\n' + gu, touch);
      outLink(el('a', 'wedc-btn', 'Open the page', r), gu);

      var k = el('div', 'wedc-lbox wedc-keep', null, b);
      el('h2', 'wedc-h', 'Keep this edit link', k);
      el('p', 'wedc-help wedc-strong', 'This is your key to change the page. We don’t store it, so we can’t send it to you again later. Save it now — and keep it between the two of you.', k);
      linkBox(k, 'wedc-edit', 'Your edit link', eu);
      r = el('div', 'wedc-lbtns', null, k);
      copyB(r, 'Copy edit link', eu, 'wedc-btn wedc-primary');
      mailB(r, 'Email it to myself', 'Our wedding page — edit link (keep this)', 'Our private edit link. With it we can change our wedding page any time. Not for guests!\n\n' + eu + '\n\nThe link for our guests:\n' + gu, touch);
      el('p', 'wedc-help wedc-nomail', 'Nothing opens when you tap Email? Then this device has no mail app set up. Copy the link and paste it into a message or a note to yourself.', k);

      var h = el('div', 'wedc-lbox', null, b), hu = WBRsvp.hostUrl(E.event, E.key, 'wedding');
      el('h2', 'wedc-h', 'Your guest list', h);
      el('p', 'wedc-help', 'Every reply lands here by itself: who is coming, how many, and their note. Keep this link to yourself — anyone who has it can open the list.', h);
      r = el('div', 'wedc-lbtns', null, h);
      var a = outLink(el('a', 'wedc-btn wedc-primary', 'Open the guest list', r), hu); a.id = 'wedc-guests';
      copyB(r, 'Copy guest list link', hu);

      var up = L2 ? '' : listingUrl(sibling(E.product, 2));   // empty until the website listing is published: then no box at all
      if (up) {
        var q = el('div', 'wedc-lbox wedc-up', null, b);
        el('h2', 'wedc-h', 'Turn this into your whole wedding website', q);
        el('p', 'wedc-help', 'Same link, replies stay. Your guests’ save the date becomes the page with the schedule, travel, answers and RSVP.', q);
        outLink(el('a', 'wedc-btn', 'See it on Etsy →', q), up);
      }
      el('p', 'wedc-help wedc-mid', 'Your page and your guest list stay online until ' + fmtDay(addDays(E.date, KEEP())) + ', ' + KEEP() + ' days after the wedding.', b);
      if (scroll) b.scrollIntoView({ behavior: smooth(), block: 'start' });
    }
  }

  window.WBWedding = W;
})();
