/* Wishberry — GUEST LIST (RSVP), shared page code. Added 2 Dec 2026 for the birthday invitation series. Guide: service/README.md §15.

   Three pieces, used by a product's pages (they need shared/config.js and shared/product-link.js before this file):

   1) Buyer page — the buyer's own guest list (one per purchase; the same list comes back every time):
        WBRsvp.event({ date: '2027-03-14' }).then(function (ev) { … })
      ev = { event, key, hostUrl, deleteAt } or null (mode 'direct', or the service could not be reached — the
      invitation then simply works without a list, and the guest's reply goes as a message, as before).
      Put ev.event into the invitation's data BEFORE it is signed; show ev.hostUrl to the buyer ("Your guest list").
      Option words: 'memory' (6 Dec 2026, 70th "The Long Lunch") = the guests' optional words are a favorite MEMORY, not a
      wish: the host link then carries &w=memory and the host page gathers them under "Memories from your guests".
      Same field, same API, nothing changes in the service.
      Option words: 'song' (11 Dec 2026, 40th "The Greatest Hits") = the guests' optional words are a SONG REQUEST for the party
      playlist: the host link carries &w=song and the host page gathers them under "Songs for the playlist" (shown like memories).
      Option words: 'bring' and 'drink' (21 Dec 2026, Galentine's "Love Is in the Air"; the host picks one on the buyer page) =
      the guests' optional words are what they are BRINGING, or their go-to DRINK: the host link carries &w=bring / &w=drink
      and the host page gathers them under "Who’s bringing what" / "Drink orders" (shown like memories and songs).
      Option words: 'decade' (9 Dec 2026, 80th "The Family Album") = the guest also taps how long they have known the guest of
      honor (Family, 1950s … 2020s); the choice travels at the very start of the same field as "[1970s] " (+ the guest's own
      words, so those are at most 191 characters). The host link then carries &w=decade and the host page groups the coming
      guests under "Friends from every decade" (Family first, then "Since the 1950s" …, "More guests" without a choice).
      A host page opened without &w=decade shows such a message as it is (prefix visible).
      Option words: 'secret' (20 Dec 2026, Surprise 40th "Top Secret") = the words stay a plain birthday wish, but a guest who
      comes may tap "I swear" on the thank-you screen; the oath travels at the very start of the same field as the exact token
      SWORN_TOKEN ("⟦sworn⟧", two characters nobody types by accident) + " " + the guest's own words (so those are at most 192
      characters). The host link carries &w=secret and the host page shows a "sworn" badge next to each coming guest who swore
      and "N of the M who said yes have sworn to keep the secret"; the token is never shown.
      Option words: 'wedding' (27 Dec 2026, wedding websites; shared/wedding.js makes the link) = the host page speaks of notes and of
      the wedding instead of wishes and a party, counts the replies with a note, and can show only those. The service also marks
      such a list (site: true), so the page is right even when the link lost its &w=wedding.

   2) Recipient (guest) page — the reply form:
        WBRsvp.form(container, { event: data.ev, fallback: function (answer) { …open the old SMS/e-mail message… } })
      Options (all optional except event): host (whose name the thanks line uses), yesText, noText, preset (true/false =
      the answer the guest already tapped), wish (false = no wish field), wishLabel, wishPlaceholder, title, maxParty (default 10),
      words ('decade' = the "How long have you known {who}?" chips, shown with "how many of you"), who (the guest of honor's name),
      onDone(answer, how) — how is 'list' (saved on the guest list) or 'message' (fallback was used). Without an event id the form is not shown.
      20 Dec 2026 (Surprise 40th), both opt-in - without them nothing changes:
        words 'secret' + who (the FIRST word of the guest of honor's name) + date ('YYYY-MM-DD', the party): the thank-you screen
          says "You’re in, Agent #N." (N = the guest's place among those coming, from the service), "Not a word to {who}." and
          offers "I swear" (stored with the reply, see above); from the party day on: "The secret’s out!" and no oath.
          A guest who already replied on this phone sees the thank-you screen at once (with "Change my reply").
        madeBy: { url } - a quiet "made by Wishberry Studio" note with a link at the bottom of the thank-you screen.
      23 Dec 2026 (all products): the thank-you screen scrolls its box back to the top (container.scrollTop = 0), and the
        "made by" note is one short line ("Planning one of your own? Wishberry Studio made this.").
      23 Dec 2026 (Galentine's, opt-in): noWishLabel / noWishPlaceholder - the label and the hint of the words field for a
        guest who tapped "Can't make it" (a guest who is not coming is not asked what she is bringing: "A note for Emma").
        On the host page the words 'bring' and 'drink' gather only the answers of guests who COME (yesOnly); the words of a
        guest who can't come stand in her own row, as a note. Other words (memory, song, decade, secret) are as before.
      29 Dec 2026 (the seven invitations whose form opens in a box over the card), opt-in - without it nothing changes:
        inBox: true - what the guest typed is kept in this page's memory (not in the browser's storage), so "Close" and
          opening the form again does not lose it. The answer the guest tapped last wins, also when it is the button that
          opens the form again. (How the box fits the screen: shared/rsvp.css, #controls.rsvpopen.)
      22 Dec 2026 (Galentine's; the public demo of a product = its bare address with sample details), opt-in - without it
      nothing changes:
        demo: true - the same form WITHOUT a guest list: no event id is needed, nothing is read from or written to this
          browser, nothing is sent. The line under the form and the thank-you screen say so ("This is a demo - nothing was
          sent"), and onDone gets how = 'demo'.

   3) Host page — /shared/guests.html#e=<event>&k=<key>  (WBRsvp.hostPage(), nothing else to do).

   The guest's words are always shown as text (textContent), never as HTML. Nothing here uses cookies; the guest's own
   reply is remembered only in this browser (localStorage), so the same phone changes its reply instead of adding one. */
(function () {
  'use strict';
  var ID_RE = /^[A-Za-z0-9_-]{22}$/;
  var KEEP_DAYS = 60; // must equal "keepDaysAfterParty" in service/config.json (tools/check-consistency.mjs compares them)
  var R = { version: '2026-12-29a', keepDays: KEEP_DAYS };

  function store(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      if (v === null) { localStorage.removeItem(k); return null; }
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function readJson(k) { try { return JSON.parse(store(k) || 'null'); } catch (e) { return null; } }
  function el(tag, cls, text, parent) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function serviceUrl() {
    if (window.ProductLink && ProductLink.serviceUrl) return ProductLink.serviceUrl();
    return String((window.WB_CONFIG && WB_CONFIG.serviceUrl) || '').replace(/\/+$/, '');
  }
  function api(path, body) {
    return fetch(serviceUrl() + path, {
      method: 'POST', mode: 'cors', cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer',
      headers: { 'Content-Type': 'text/plain;charset=UTF-8' }, body: JSON.stringify(body)
    }).then(function (res) {
      return res.json().then(function (j) { return { status: res.status, body: j || {} }; }, function () { return { status: res.status, body: {} }; });
    });
  }
  function randomId() {
    var b = new Uint8Array(16), s = '';
    (window.crypto || window.msCrypto).getRandomValues(b);
    for (var i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '').slice(0, 22);
  }
  /* A party date is stored as that day at 12:00 UTC, so it is shown in UTC: the same calendar day everywhere. */
  function fmtDay(ms) {
    try { return new Date(ms).toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' }); }
    catch (e) { return new Date(ms).toISOString().slice(0, 10); }
  }
  function fmtWhen(ms) {
    try { return new Date(ms).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }); }
    catch (e) { return new Date(ms).toString(); }
  }
  function plural(n, one, many) { return n + ' ' + (n === 1 ? one : many); }

  // what the guests' optional words are, per product (the host page names them so); only these values are ever used
  var WORDS = { memory: { heading: 'Memories from your guests', noun: 'memories', copy: 'Memories' },
    song: { heading: 'Songs for the playlist', noun: 'songs', copy: 'Songs' },   // 11 Dec 2026, 40th "The Greatest Hits": song requests
    bring: { heading: 'Who\u2019s bringing what', noun: 'answers', copy: 'Bringing', yesOnly: true },   // 21 Dec 2026, Galentine's: what each guest brings
    drink: { heading: 'Drink orders', noun: 'drink orders', copy: 'Drinks', yesOnly: true },   // 21 Dec 2026, Galentine's: each guest's go-to drink
    decade: { heading: 'Friends from every decade', noun: 'messages', groups: true } };
  // words 'decade': the guest's choice is stored as a prefix of the reply's words - only these exact tokens, at the very start
  var DECADES = ['Family', '1950s', '1960s', '1970s', '1980s', '1990s', '2000s', '2010s', '2020s'];
  var DECADE_RE = /^\[(Family|1950s|1960s|1970s|1980s|1990s|2000s|2010s|2020s)\](?: ([\s\S]*))?$/;
  var WISH_MAX = 200, DECADE_ROOM = WISH_MAX - '[Family] '.length;   // the service keeps 200 characters in all
  function splitDecade(w) { var m = DECADE_RE.exec(w || ''); return m ? { tag: m[1], text: m[2] || '' } : { tag: '', text: w || '' }; }
  function joinDecade(tag, text) { return tag ? '[' + tag + ']' + (text ? ' ' + text : '') : text; }
  function decadeTitle(tag) { return tag === 'Family' ? 'Family' : 'Since the ' + tag; }
  R.splitDecade = splitDecade; R.joinDecade = joinDecade; R.decades = DECADES.slice();
  // words 'secret' (20 Dec 2026): the oath is stored as this exact prefix of the reply's words; shown nowhere
  WORDS.wedding = { noun: 'notes', wedding: true };   // 27 Dec 2026, wedding websites: the words are a meal choice, an allergy or a note
  WORDS.secret = { noun: 'wishes', secret: true };
  var SWORN_TOKEN = '\u27E6sworn\u27E7', SECRET_ROOM = WISH_MAX - (SWORN_TOKEN + ' ').length;
  function splitSworn(w) {
    w = w || '';
    if (w === SWORN_TOKEN) return { sworn: true, text: '' };
    if (w.indexOf(SWORN_TOKEN + ' ') === 0) return { sworn: true, text: w.slice(SWORN_TOKEN.length + 1) };
    return { sworn: false, text: w };
  }
  function joinSworn(sworn, text) { return sworn ? SWORN_TOKEN + (text ? ' ' + text : '') : text; }
  R.splitSworn = splitSworn; R.joinSworn = joinSworn; R.swornToken = SWORN_TOKEN;
  function localDay() { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function safeUrl(u) { return typeof u === 'string' && /^https?:\/\/[^\s]+$/i.test(u) ? u : ''; }
  function wordsOf(w) { return Object.prototype.hasOwnProperty.call(WORDS, w) ? w : ''; }
  R.hostUrl = function (event, key, words) {
    return location.origin + '/shared/guests.html#e=' + event + '&k=' + key + (wordsOf(words) ? '&w=' + wordsOf(words) : '');
  };

  /* ---------- 1) buyer page ---------- */
  R.event = function (opts) {
    var s = (window.ProductLink && ProductLink.session) || null;
    if (!s || s.mode !== 'hash' || !ID_RE.test(s.hash || '')) return Promise.resolve(null);
    var date = opts && typeof opts.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(opts.date) ? opts.date : '';
    var words = wordsOf(opts && opts.words);
    var cacheKey = 'wb.ev.' + s.hash, cached = readJson(cacheKey);
    if (cached && ID_RE.test(cached.event || '') && ID_RE.test(cached.key || '') && cached.date === date) {
      return Promise.resolve({ event: cached.event, key: cached.key, hostUrl: R.hostUrl(cached.event, cached.key, words), deleteAt: cached.deleteAt || null });
    }
    var body = { hash: s.hash };
    if (date) body.date = date;
    return api('/api/event', body).then(function (r) {
      var b = r.body || {};
      if (r.status === 400 && b.error === 'bad_date' && date) return R.event({ words: words }); // a date the service does not accept: the list still works
      if (r.status !== 200 || !b.ok || !ID_RE.test(b.event || '') || !ID_RE.test(b.key || '')) return null;
      store(cacheKey, JSON.stringify({ event: b.event, key: b.key, date: date, deleteAt: b.deleteAt || null }));
      return { event: b.event, key: b.key, hostUrl: R.hostUrl(b.event, b.key, words), deleteAt: b.deleteAt || null };
    }, function () { return null; });
  };

  /* ---------- 2) guest page: the reply form ---------- */
  var drafts = {};   // inBox: event id -> what the guest has typed and not sent yet; gone when the page is left
  R.form = function (container, o) {
    o = o || {};
    var demo = o.demo === true;   // 22 Dec 2026: the public demo - the same form, nothing stored, nothing sent
    if (!container || (!demo && !ID_RE.test(o.event || ''))) return null;
    if (demo) o.event = 'demo00';   // only for the ids of the two fields
    var max = Math.max(1, Math.min(10, o.maxParty || 10));
    var mineKey = 'wb.rsvp.' + o.event;
    var mine = demo ? {} : (readJson(mineKey) || {});
    if (!ID_RE.test(mine.g || '')) mine = { g: randomId() };
    var state = { yes: typeof mine.yes === 'boolean' ? mine.yes : null, n: mine.n >= 1 ? Math.min(mine.n, max) : 1 };
    var byDecade = o.words === 'decade', prev = byDecade ? splitDecade(mine.wish) : { tag: '', text: mine.wish || '' };
    state.tag = prev.tag;
    var bySecret = o.words === 'secret';
    if (bySecret) { var ps = splitSworn(mine.wish); prev = { tag: '', text: ps.text }; state.sworn = ps.sworn; }
    var secretOut = bySecret && typeof o.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(o.date) && localDay() >= o.date;
    var secretWho = String(o.who || '').trim().split(/\s+/)[0] || 'them';
    var draft = o.inBox ? drafts[o.event] : null;
    if (draft) { state.yes = draft.yes; state.n = Math.min(draft.n, max); state.tag = draft.tag; }
    if (typeof o.preset === 'boolean') state.yes = o.preset; // the guest already tapped "I'll be there" / "Can't make it"

    while (container.firstChild) container.removeChild(container.firstChild);
    var box = el('form', 'wbr-form', null, container);
    box.setAttribute('novalidate', '');
    if (o.title !== false) el('p', 'wbr-title', o.title || 'Will you be there?', box);

    var nameLab = el('label', 'wbr-label', 'Your name', box);
    var name = el('input', 'wbr-input', null, box);
    name.type = 'text'; name.maxLength = 60; name.autocomplete = 'name'; name.id = 'wbr-name-' + o.event.slice(0, 6);
    nameLab.setAttribute('for', name.id);
    name.value = draft ? draft.name : mine.name || '';

    var choice = el('div', 'wbr-choice', null, box);
    choice.setAttribute('role', 'group'); choice.setAttribute('aria-label', 'Your answer');
    var yesB = el('button', 'wbr-pick wbr-yes', o.yesText || 'I’ll be there', choice); yesB.type = 'button';
    var noB = el('button', 'wbr-pick wbr-no', o.noText || 'Can’t make it', choice); noB.type = 'button';

    var countRow = el('div', 'wbr-count', null, box);
    el('span', 'wbr-label wbr-inline', 'How many of you?', countRow);
    var minus = el('button', 'wbr-step', '−', countRow); minus.type = 'button'; minus.setAttribute('aria-label', 'One fewer');
    var num = el('output', 'wbr-num', String(state.n), countRow); num.setAttribute('aria-live', 'polite');
    var plus = el('button', 'wbr-step', '+', countRow); plus.type = 'button'; plus.setAttribute('aria-label', 'One more');
    var decRow = null, decBtns = [];
    if (byDecade) {   // "How long have you known …?" - optional, one choice; tap it again to take it back
      decRow = el('div', 'wbr-decade', null, box);
      var dq = el('p', 'wbr-label', 'How long have you known ' + (o.who ? String(o.who) : 'them') + '?', decRow);
      dq.id = 'wbr-dq-' + o.event.slice(0, 6);
      var grid = el('div', 'wbr-decades', null, decRow);
      grid.setAttribute('role', 'group'); grid.setAttribute('aria-labelledby', dq.id);
      DECADES.forEach(function (tag) {
        var b = el('button', 'wbr-dec', tag, grid); b.type = 'button'; b.setAttribute('data-tag', tag);
        b.addEventListener('click', function () { state.tag = state.tag === tag ? '' : tag; paint(); });
        decBtns.push(b);
      });
    }

    var wish = null, wishCount = null, wishLabelEl = null;
    if (o.wish !== false) {
      var wl = el('label', 'wbr-label', o.wishLabel || 'A birthday wish (optional)', box); wishLabelEl = wl;
      wish = el('textarea', 'wbr-input wbr-wish', null, box);
      wish.maxLength = byDecade ? DECADE_ROOM : bySecret ? SECRET_ROOM : WISH_MAX; wish.rows = 3; wish.id = 'wbr-wish-' + o.event.slice(0, 6);
      if (o.wishPlaceholder) wish.placeholder = String(o.wishPlaceholder);
      wl.setAttribute('for', wish.id);
      wish.value = draft ? draft.wish : prev.text;
      wishCount = el('p', 'wbr-small wbr-right', '', box);
    }
    var err = el('p', 'wbr-err', null, box); err.hidden = true; err.setAttribute('role', 'alert');
    var send = el('button', 'wbr-send', 'Send my reply', box); send.type = 'submit';
    var done = el('div', 'wbr-done', null, container); done.hidden = true; done.setAttribute('role', 'status');
    el('p', 'wbr-small wbr-privacy', demo ? 'This is a demo \u2014 nothing is sent or saved.' : 'Only the host sees your reply. It is deleted ' + KEEP_DAYS + ' days after the party.', box);

    function paint() {
      yesB.setAttribute('aria-pressed', state.yes === true ? 'true' : 'false');
      noB.setAttribute('aria-pressed', state.yes === false ? 'true' : 'false');
      countRow.hidden = state.yes !== true;
      if (decRow) { decRow.hidden = state.yes !== true; decBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tag') === state.tag ? 'true' : 'false'); }); }
      num.textContent = String(state.n);
      minus.disabled = state.n <= 1; plus.disabled = state.n >= max;
      if (wishCount) wishCount.textContent = wish.value.length ? (wish.maxLength - Array.from(wish.value).length) + ' characters left' : '';
      if (wish && o.noWishLabel) {   // 23 Dec 2026 (opt-in): a guest who can't come gets her own label and hint for the words
        var isNo = state.yes === false;
        wishLabelEl.textContent = isNo ? String(o.noWishLabel) : (o.wishLabel || 'A birthday wish (optional)');
        wish.placeholder = isNo ? String(o.noWishPlaceholder || '') : String(o.wishPlaceholder || '');
      }
    }
    yesB.addEventListener('click', function () { state.yes = true; err.hidden = true; paint(); });
    noB.addEventListener('click', function () { state.yes = false; err.hidden = true; paint(); });
    minus.addEventListener('click', function () { if (state.n > 1) state.n--; paint(); });
    plus.addEventListener('click', function () { if (state.n < max) state.n++; paint(); });
    if (wish) wish.addEventListener('input', paint);
    paint();
    function keep() { drafts[o.event] = { name: name.value, yes: state.yes, n: state.n, tag: state.tag, wish: wish ? wish.value : '' }; }
    if (o.inBox) {
      box.addEventListener('input', keep);
      box.addEventListener('click', function (ev) { if (ev.target.closest && ev.target.closest('.wbr-pick, .wbr-step, .wbr-dec')) keep(); });
    }

    function fail(t) { err.textContent = t; err.hidden = false; send.disabled = false; send.textContent = 'Send my reply'; }
    function answer() {
      var w = wish ? wish.value.trim() : '';
      if (byDecade) w = joinDecade(state.yes ? state.tag : '', w);   // the decade only for a guest who comes
      if (bySecret) w = joinSworn(!!state.sworn, splitSworn(w).text);   // the oath stays with a changed reply; typed tokens are dropped
      return { name: name.value.trim(), yes: state.yes, n: state.yes ? state.n : 0, wish: w };
    }
    function showDone(a, how) {
      if (how !== 'message') delete drafts[o.event];   // sent; a message is only prepared - the guest may still come back to the form
      box.hidden = true; done.hidden = false;
      while (done.firstChild) done.removeChild(done.firstChild);
      if (bySecret) secretTop(a, how);
      else el('p', 'wbr-title', a.yes ? 'See you there, ' + a.name + '!' : 'Thank you, ' + a.name + '.', done);
      var line = how === 'demo'
        ? 'This is a demo \u2014 nothing was sent. On a real invitation ' + (o.host || 'the host') + ' sees every reply on a private guest list.'
        : how === 'message'
        ? 'We opened a message to ' + (o.host || 'the host') + ' with your reply — just press send.'
        : (o.words === 'secret' ? 'Only ' + (o.host || 'the host') + ' sees your reply' + (a.yes && a.n > 1 ? ' (you answered for ' + a.n + ' people)' : '') + '.'   // secret: the reply goes ONLY to the host - said so; fresh eye: "(2 people)" alone read oddly
          : (o.host || 'The host') + ' will see your reply' + (a.yes ? ' (' + plural(a.n, 'person', 'people') + ')' : '') + '.');
      el('p', 'wbr-text', line, done);
      var again = el('button', 'wbr-link', 'Change my reply', done); again.type = 'button';
      again.addEventListener('click', function () { done.hidden = true; box.hidden = false; send.disabled = false; send.textContent = 'Send my reply'; });
      var mbUrl = o.madeBy && safeUrl(o.madeBy.url);
      if (mbUrl) {   // 20 Dec 2026 (opt-in): a quiet note for guests who host something of their own; nothing is stored or counted
        var mb = el('div', 'wbr-madeby', null, done);
        el('p', 'wbr-mbtext', 'Planning one of your own? Wishberry Studio made this.', mb);   // 23 Dec 2026: shorter, so the whole thank-you screen fits a phone
        var ma = el('a', 'wbr-mblink', 'See it on Etsy →', mb); ma.href = mbUrl; ma.target = '_blank'; ma.rel = 'noopener';
      }
      // 23 Dec 2026: the box the form lives in is usually scrolled down to "Send my reply"; the thank-you screen must open at
      // its first line (on a 390 x 664 phone the guest otherwise read the "made by" note first and the title was above the box)
      try { container.scrollTop = 0; } catch (e) {}
      if (typeof o.onDone === 'function') { try { o.onDone(a, how); } catch (e) {} }
    }
    // words 'secret' (20 Dec 2026): "You’re in, Agent #N." + "Not a word to {who}." + "I swear" (or the SWORN TO SECRECY badge)
    function secretTop(a, how) {
      var agent = a.yes && how === 'list' && mine.no >= 1 ? 'Agent #' + mine.no : a.name;
      el('p', 'wbr-title', a.yes ? 'You’re in, ' + agent + '.' : 'Thank you, ' + a.name + '.', done);
      el('p', 'wbr-text wbr-secretline', secretOut ? 'The secret’s out!' : (a.yes ? 'Not a word to ' : 'Still — not a word to ') + secretWho + '.', done);
      if (!a.yes || (!state.sworn && (secretOut || how !== 'list'))) return;   // nothing to show: no empty space either
      var slot = el('div', 'wbr-oath', null, done);
      function badge(thump) { while (slot.firstChild) slot.removeChild(slot.firstChild); el('span', 'wbr-sworn' + (thump ? ' wbr-thump' : ''), 'SWORN TO SECRECY', slot); }
      if (state.sworn) { badge(false); return; }
      if (secretOut || how !== 'list') return;
      var sw = el('button', 'wbr-swear', 'I swear', slot); sw.type = 'button';
      var serr = el('p', 'wbr-err', null, slot); serr.hidden = true; serr.setAttribute('role', 'alert');
      sw.addEventListener('click', function () {
        sw.disabled = true; serr.hidden = true;
        var w = joinSworn(true, splitSworn(mine.wish).text);
        api('/api/rsvp/' + o.event, { g: mine.g, name: mine.name, yes: true, n: mine.n, wish: w }).then(function (r) {
          if (r.status === 200 && r.body && r.body.ok) {
            state.sworn = true; mine.wish = w; if (r.body.no >= 1) mine.no = r.body.no;
            store(mineKey, JSON.stringify(mine)); badge(true); return;
          }
          sw.disabled = false; serr.textContent = 'We couldn’t save that just now. Please try again.'; serr.hidden = false;
        }, function () { sw.disabled = false; serr.textContent = 'We couldn’t reach our service. Please try again.'; serr.hidden = false; });
      });
    }
    function useMessage(a) {
      if (typeof o.fallback === 'function') { try { o.fallback(a); } catch (e) {} showDone(a, 'message'); return true; }
      return false;
    }

    box.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var a = answer();
      if (!a.name) { fail('Please type your name.'); name.focus(); return; }
      if (state.yes === null) { fail('Please choose: will you be there?'); return; }
      if (demo) { err.hidden = true; showDone(a, 'demo'); return; }
      err.hidden = true; send.disabled = true; send.textContent = 'Sending…';
      api('/api/rsvp/' + o.event, { g: mine.g, name: a.name, yes: a.yes, n: a.n, wish: a.wish }).then(function (r) {
        if (r.status === 200 && r.body && r.body.ok) {
          mine = { g: mine.g, name: a.name, yes: a.yes, n: a.yes ? a.n : 1, wish: a.wish };
          if (bySecret && r.body.no >= 1) mine.no = r.body.no;   // words 'secret': the guest's agent number
          store(mineKey, JSON.stringify(mine));
          showDone(a, 'list');
          return;
        }
        if (r.status === 429) return fail('Lots of replies from your connection just now. Please try again in a few minutes.');
        if (r.status === 400) return fail('Please check your answer and try again.');
        // the list is gone (after the party), full, or our service has a problem: the old way still works
        if (!useMessage(a)) fail('We couldn’t save your reply just now. Please try again in a minute.');
      }, function () {
        if (!useMessage(a)) fail('We couldn’t reach our service. Please check your internet connection and try again.');
      });
    });
    // words 'secret': a guest who already replied on this phone sees the thank-you screen (and the badge) at once
    if (!draft && bySecret && typeof mine.yes === 'boolean' && mine.name && (typeof o.preset !== 'boolean' || o.preset === mine.yes)) {
      showDone({ name: mine.name, yes: mine.yes, n: mine.yes ? mine.n : 0, wish: mine.wish || '' }, 'list');
    }
    return { element: box };
  };

  /* ---------- 3) host page: /shared/guests.html#e=…&k=… ---------- */
  R.hostPage = function () {
    var q = new URLSearchParams(String(location.hash || '').replace(/^#/, ''));
    var event = q.get('e') || '', key = q.get('k') || '', W = WORDS[wordsOf(q.get('w'))] || null;
    // words 'secret' (20 Dec 2026): the words are plain wishes (shown like the default, without the oath token) + "sworn" badges.
    // M = the words gathered in a section (memory / song / bring / drink); for every other product M is exactly W, as before.
    var SEC = !!(W && W.secret), WED = !!(W && W.wedding), M = SEC || WED ? null : W;
    var notesOnly = false;   // wedding: "Show only replies with a note" (stays while the page refreshes itself)
    function wishOf(r) { return SEC ? splitSworn(r.wish).text : r.wish; }
    function swore(r) { return SEC && r.yes && splitSworn(r.wish).sworn; }
    function swornLine(d) {
      var m = d.replies.filter(function (r) { return r.yes; }).length, n = d.replies.filter(swore).length;
      return n + ' of the ' + m + ' who said yes have sworn to keep the secret';   // m = replies that are coming (not the head count above)
    }
    var root = document.getElementById('wbr-host') || document.body;
    var timer = null, armed = null, last = null;

    function clear() { while (root.firstChild) root.removeChild(root.firstChild); }
    function message(title, lines, retry) {
      clear();
      el('h1', null, title, root);
      (lines || []).forEach(function (t) { el('p', null, t, root); });
      if (retry) { var b = el('button', 'wb-btn wb-primary wb-wide', 'Try again', root); b.type = 'button'; b.addEventListener('click', load); }
    }
    function asText(d) {
      var lines = [];
      if (W && W.groups) {
        lines = groupsText(d); lines.push('');
        lines.push('Coming: ' + plural(d.totals.people, 'person', 'people') + ' (' + plural(d.totals.yes, 'reply', 'replies') + ') · Can’t come: ' + d.totals.no);
        return lines.join('\n');
      }
      if (SEC) { lines.push(swornLine(d)); lines.push(''); }
      d.replies.forEach(function (r) {
        lines.push(r.name + ' — ' + (r.yes ? 'coming' + (r.n > 1 ? ' (' + r.n + ')' : '') : 'can’t come') + (swore(r) ? ' · sworn' : '') + (wishOf(r) && (!M || (M.yesOnly && !r.yes)) ? ' — “' + wishOf(r) + '”' : ''));
      });
      var mem = M ? d.replies.filter(function (r) { return r.wish && (!M.yesOnly || r.yes); }) : [];
      if (mem.length) {
        lines.push(''); lines.push(M.copy + ':');
        mem.forEach(function (r) { lines.push('“' + r.wish + '” — ' + r.name); });
      }
      lines.push('');
      lines.push('Coming: ' + plural(d.totals.people, 'person', 'people') + ' (' + plural(d.totals.yes, 'reply', 'replies') + ') · Can’t come: ' + d.totals.no);
      return lines.join('\n');
    }
    function render(d) {
      last = d;
      if (d.site === true && !W) WED = true;
      clear();
      el('p', 'wb-badge', 'Your guest list', root);
      el('h1', null, d.partyAt ? fmtDay(d.partyAt) : 'Who’s coming', root);

      var sum = el('div', 'wbr-totals', null, root);
      var c1 = el('div', 'wbr-total wbr-total-yes', null, sum);
      el('span', 'wbr-big', String(d.totals.people), c1);
      el('span', null, (d.totals.people === 1 ? 'person' : 'people') + ' coming', c1);
      var c2 = el('div', 'wbr-total', null, sum);
      el('span', 'wbr-big', String(d.totals.no), c2);
      el('span', null, 'can’t come', c2);
      var notes = WED ? d.replies.filter(function (r) { return r.wish; }).length : 0;
      if (WED) {
        sum.classList.add('wbr-totals3');
        var c3 = el('div', 'wbr-total wbr-total-notes', null, sum);
        el('span', 'wbr-big', String(notes), c3);
        el('span', null, 'with a note', c3);
      }
      el('p', 'wb-small', plural(d.totals.replies, 'reply', 'replies') + ' so far · updated ' + fmtWhen(d.now), root);

      if (d.replies.length && W && W.groups) {
        renderGroups(d);
      } else if (!d.replies.length) {
        el('p', 'wbr-empty', WED ? 'No replies yet. As soon as a guest replies on your wedding page, they appear here.' : 'No replies yet. As soon as a guest answers your invitation, they appear here.', root);
      } else {
        var mem = M ? d.replies.filter(function (r) { return r.wish && (!M.yesOnly || r.yes); }) : [];   // yesOnly (bring / drink): only guests who come
        if (mem.length) {   // the memories together, ready to read aloud at the table
          var ms = el('section', 'wbr-memories', null, root);
          el('h2', 'wbr-mhead', M.heading, ms);
          mem.forEach(function (r) {
            var q1 = el('blockquote', 'wbr-memory', null, ms);
            el('p', 'wbr-mtext', '“' + r.wish + '”', q1);
            el('p', 'wbr-mname', '— ' + r.name, q1);
          });
        }
        if (SEC) el('p', 'wbr-swornsum', swornLine(d), root);
        if (!notes) notesOnly = false;
        if (notes) {
          var ol = el('label', 'wbr-only', null, root), only = el('input', null, null, ol);
          only.type = 'checkbox'; only.checked = notesOnly;
          el('span', null, 'Show only replies with a note', ol);
          only.addEventListener('change', function () { notesOnly = only.checked; sift(); });
        }
        var ul = el('ul', 'wbr-list', null, root), quiet = [];   // quiet = the rows without a note
        var sift = function () { quiet.forEach(function (x) { x.hidden = notesOnly; }); };
        d.replies.slice().reverse().forEach(function (r) {
          var li = el('li', 'wbr-row' + (r.yes ? ' wbr-row-yes' : ' wbr-row-no'), null, ul);
          if (!r.wish) quiet.push(li);
          var top = el('div', 'wbr-row-top', null, li);
          var nm = el('span', 'wbr-name', r.name, top);
          if (swore(r)) { nm.appendChild(document.createTextNode(' ')); el('span', 'wbr-swornbadge', 'sworn', nm); }
          el('span', 'wbr-tag', r.yes ? (r.n > 1 ? 'coming · ' + r.n : 'coming') : 'can’t come', top);
          if (wishOf(r) && (!M || (M.yesOnly && !r.yes))) el('p', 'wbr-wishline', '“' + wishOf(r) + '”', li);   // yesOnly: the note of a guest who can't come stays in her row
          var meta = el('div', 'wbr-row-meta', null, li);
          el('span', null, fmtWhen(r.at), meta);
          var rm = el('button', 'wbr-remove', 'Remove', meta); rm.type = 'button';
          rm.addEventListener('click', function () {
            if (armed !== r.id) { armed = r.id; rm.textContent = 'Tap again to remove'; rm.classList.add('wbr-armed'); return; }
            rm.disabled = true;
            api('/api/guests', { event: event, key: key, remove: r.id }).then(function (x) { if (x.status === 200 && x.body.ok) render(x.body); else load(); }, load);
          });
        });
        sift();
      }

      var row = el('div', 'wb-btns', null, root);
      var ref = el('button', 'wb-btn wb-primary', 'Refresh', row); ref.type = 'button'; ref.addEventListener('click', load);
      var cp = el('button', 'wb-btn wb-ghost', 'Copy the list', row); cp.type = 'button';
      cp.addEventListener('click', function () {
        var text = asText(last);
        var ok = function () { cp.textContent = 'Copied ✓'; setTimeout(function () { cp.textContent = 'Copy the list'; }, 2000); };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, function () { fallbackCopy(text); ok(); });
        else { fallbackCopy(text); ok(); }
      });
      el('p', 'wb-small wb-legal', 'Keep this link to yourself — anyone who has it can see your guest list. Save it in your notes or bookmarks. '
        + 'Guests’ names and ' + (WED ? 'notes' : W ? W.noun : 'wishes') + ' are deleted on ' + fmtDay(d.deleteAt) + (d.partyAt ? ' (' + KEEP_DAYS + ' days after the ' + (WED ? 'wedding' : 'party') + ')' : '') + '.', root);
    }
    // words 'decade': the coming guests grouped by how long they have known the guest of honor (Family first, then the
    // decades in order, then "More guests" without a choice), then "Can't come"; each reply shows its words without the prefix
    function groupsOf(d) {
      var by = {}, more = [], no = [];
      d.replies.slice().reverse().forEach(function (r) {
        var x = splitDecade(r.wish);
        var item = { r: r, text: x.text };
        if (!r.yes) no.push(item); else if (x.tag) (by[x.tag] = by[x.tag] || []).push(item); else more.push(item);
      });
      var out = [];
      DECADES.forEach(function (tag) { if (by[tag]) out.push({ title: decadeTitle(tag), items: by[tag] }); });
      if (more.length) out.push({ title: 'More guests', items: more });
      if (no.length) out.push({ title: 'Can’t come', items: no, no: true });
      return out;
    }
    function renderGroups(d) {
      el('h2', 'wbr-mhead', W.heading, root);
      groupsOf(d).forEach(function (g) {
        var sec = el('section', 'wbr-group' + (g.no ? ' wbr-group-no' : ''), null, root);
        var people = 0; g.items.forEach(function (it) { people += it.r.yes ? it.r.n : 0; });
        var h = el('h3', 'wbr-ghead', null, sec);
        el('span', null, g.title, h);
        el('span', 'wbr-gcount', g.no ? String(g.items.length) : plural(people, 'person', 'people'), h);
        var ul = el('ul', 'wbr-list', null, sec);
        g.items.forEach(function (it) {
          var r = it.r;
          var li = el('li', 'wbr-row' + (r.yes ? ' wbr-row-yes' : ' wbr-row-no'), null, ul);
          var top = el('div', 'wbr-row-top', null, li);
          el('span', 'wbr-name', r.name, top);
          el('span', 'wbr-tag', r.yes ? (r.n > 1 ? 'coming · ' + r.n : 'coming') : 'can’t come', top);
          if (it.text) el('p', 'wbr-wishline', '“' + it.text + '”', li);
          var meta = el('div', 'wbr-row-meta', null, li);
          el('span', null, fmtWhen(r.at), meta);
          var rm = el('button', 'wbr-remove', 'Remove', meta); rm.type = 'button';
          rm.addEventListener('click', function () {
            if (armed !== r.id) { armed = r.id; rm.textContent = 'Tap again to remove'; rm.classList.add('wbr-armed'); return; }
            rm.disabled = true;
            api('/api/guests', { event: event, key: key, remove: r.id }).then(function (x) { if (x.status === 200 && x.body.ok) render(x.body); else load(); }, load);
          });
        });
      });
    }
    function groupsText(d) {
      var lines = [W.heading];
      groupsOf(d).forEach(function (g) {
        lines.push(''); lines.push(g.title);
        g.items.forEach(function (it) {
          var r = it.r;
          lines.push('• ' + r.name + (r.yes ? (r.n > 1 ? ' (' + r.n + ')' : '') : '') + (it.text ? ' — “' + it.text + '”' : ''));
        });
      });
      return lines;
    }
    function fallbackCopy(text) {
      var t = el('textarea', null, null, document.body); t.value = text; t.style.position = 'fixed'; t.style.opacity = '0';
      t.select(); try { document.execCommand('copy'); } catch (e) {} document.body.removeChild(t);
    }
    function load() {
      armed = null;
      if (!ID_RE.test(event) || !ID_RE.test(key)) {
        message('This link isn’t complete', ['Open the guest list link exactly as you got it on your personal page — the full link.']);
        return;
      }
      if (!last) message('Opening your guest list…', []);
      api('/api/guests', { event: event, key: key }).then(function (r) {
        if (r.status === 200 && r.body && r.body.ok) return render(r.body);
        if (r.status === 404) return message('This guest list isn’t available', ['The link is incomplete, or the list was deleted ' + KEEP_DAYS + ' days after the ' + (WED ? 'wedding' : 'party') + '.', 'Need help? Message us on Etsy — we reply within 24 hours.']);
        if (r.status === 429) return message('Please try again a little later', ['This list was opened many times from your connection in the last hour. Nothing is lost.'], true);
        message('We couldn’t open your guest list', ['Please check your internet connection and try again.'], true);
      }, function () { message('We couldn’t open your guest list', ['Please check your internet connection and try again.'], true); });
    }
    load();
    window.addEventListener('hashchange', function () { location.reload(); });
    // refreshes by itself every minute while the page is in front
    timer = setInterval(function () { if (document.visibilityState === 'visible' && last) load(); }, 60000);
    return { reload: load, stop: function () { clearInterval(timer); } };
  };

  window.WBRsvp = R;
})();
