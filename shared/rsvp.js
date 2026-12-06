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

   2) Recipient (guest) page — the reply form:
        WBRsvp.form(container, { event: data.ev, fallback: function (answer) { …open the old SMS/e-mail message… } })
      Options (all optional except event): host (whose name the thanks line uses), yesText, noText, preset (true/false =
      the answer the guest already tapped), wish (false = no wish field), wishLabel, wishPlaceholder, title, maxParty (default 10),
      onDone(answer, how) — how is 'list' (saved on the guest list) or 'message' (fallback was used). Without an event id the form is not shown.

   3) Host page — /shared/guests.html#e=<event>&k=<key>  (WBRsvp.hostPage(), nothing else to do).

   The guest's words are always shown as text (textContent), never as HTML. Nothing here uses cookies; the guest's own
   reply is remembered only in this browser (localStorage), so the same phone changes its reply instead of adding one. */
(function () {
  'use strict';
  var ID_RE = /^[A-Za-z0-9_-]{22}$/;
  var KEEP_DAYS = 60; // must equal "keepDaysAfterParty" in service/config.json (tools/check-consistency.mjs compares them)
  var R = { version: '2026-12-06a', keepDays: KEEP_DAYS };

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
  var WORDS = { memory: { heading: 'Memories from your guests', noun: 'memories', copy: 'Memories' } };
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
  R.form = function (container, o) {
    o = o || {};
    if (!container || !ID_RE.test(o.event || '')) return null;
    var max = Math.max(1, Math.min(10, o.maxParty || 10));
    var mineKey = 'wb.rsvp.' + o.event;
    var mine = readJson(mineKey) || {};
    if (!ID_RE.test(mine.g || '')) mine = { g: randomId() };
    var state = { yes: typeof mine.yes === 'boolean' ? mine.yes : null, n: mine.n >= 1 ? Math.min(mine.n, max) : 1 };
    if (typeof o.preset === 'boolean') state.yes = o.preset; // the guest already tapped "I'll be there" / "Can't make it"

    while (container.firstChild) container.removeChild(container.firstChild);
    var box = el('form', 'wbr-form', null, container);
    box.setAttribute('novalidate', '');
    if (o.title !== false) el('p', 'wbr-title', o.title || 'Will you be there?', box);

    var nameLab = el('label', 'wbr-label', 'Your name', box);
    var name = el('input', 'wbr-input', null, box);
    name.type = 'text'; name.maxLength = 60; name.autocomplete = 'name'; name.id = 'wbr-name-' + o.event.slice(0, 6);
    nameLab.setAttribute('for', name.id);
    name.value = mine.name || '';

    var choice = el('div', 'wbr-choice', null, box);
    choice.setAttribute('role', 'group'); choice.setAttribute('aria-label', 'Your answer');
    var yesB = el('button', 'wbr-pick wbr-yes', o.yesText || 'I’ll be there', choice); yesB.type = 'button';
    var noB = el('button', 'wbr-pick wbr-no', o.noText || 'Can’t make it', choice); noB.type = 'button';

    var countRow = el('div', 'wbr-count', null, box);
    el('span', 'wbr-label wbr-inline', 'How many of you?', countRow);
    var minus = el('button', 'wbr-step', '−', countRow); minus.type = 'button'; minus.setAttribute('aria-label', 'One fewer');
    var num = el('output', 'wbr-num', String(state.n), countRow); num.setAttribute('aria-live', 'polite');
    var plus = el('button', 'wbr-step', '+', countRow); plus.type = 'button'; plus.setAttribute('aria-label', 'One more');

    var wish = null, wishCount = null;
    if (o.wish !== false) {
      var wl = el('label', 'wbr-label', o.wishLabel || 'A birthday wish (optional)', box);
      wish = el('textarea', 'wbr-input wbr-wish', null, box);
      wish.maxLength = 200; wish.rows = 3; wish.id = 'wbr-wish-' + o.event.slice(0, 6);
      if (o.wishPlaceholder) wish.placeholder = String(o.wishPlaceholder);
      wl.setAttribute('for', wish.id);
      wish.value = mine.wish || '';
      wishCount = el('p', 'wbr-small wbr-right', '', box);
    }
    var err = el('p', 'wbr-err', null, box); err.hidden = true; err.setAttribute('role', 'alert');
    var send = el('button', 'wbr-send', 'Send my reply', box); send.type = 'submit';
    var done = el('div', 'wbr-done', null, container); done.hidden = true; done.setAttribute('role', 'status');
    el('p', 'wbr-small wbr-privacy', 'Only the host sees your reply. It is deleted ' + KEEP_DAYS + ' days after the party.', box);

    function paint() {
      yesB.setAttribute('aria-pressed', state.yes === true ? 'true' : 'false');
      noB.setAttribute('aria-pressed', state.yes === false ? 'true' : 'false');
      countRow.hidden = state.yes !== true;
      num.textContent = String(state.n);
      minus.disabled = state.n <= 1; plus.disabled = state.n >= max;
      if (wishCount) wishCount.textContent = wish.value.length ? (200 - Array.from(wish.value).length) + ' characters left' : '';
    }
    yesB.addEventListener('click', function () { state.yes = true; err.hidden = true; paint(); });
    noB.addEventListener('click', function () { state.yes = false; err.hidden = true; paint(); });
    minus.addEventListener('click', function () { if (state.n > 1) state.n--; paint(); });
    plus.addEventListener('click', function () { if (state.n < max) state.n++; paint(); });
    if (wish) wish.addEventListener('input', paint);
    paint();

    function fail(t) { err.textContent = t; err.hidden = false; send.disabled = false; send.textContent = 'Send my reply'; }
    function answer() { return { name: name.value.trim(), yes: state.yes, n: state.yes ? state.n : 0, wish: wish ? wish.value.trim() : '' }; }
    function showDone(a, how) {
      box.hidden = true; done.hidden = false;
      while (done.firstChild) done.removeChild(done.firstChild);
      el('p', 'wbr-title', a.yes ? 'See you there, ' + a.name + '!' : 'Thank you, ' + a.name + '.', done);
      var line = how === 'message'
        ? 'We opened a message to ' + (o.host || 'the host') + ' with your reply — just press send.'
        : (o.host || 'The host') + ' will see your reply' + (a.yes ? ' (' + plural(a.n, 'person', 'people') + ')' : '') + '.';
      el('p', 'wbr-text', line, done);
      var again = el('button', 'wbr-link', 'Change my reply', done); again.type = 'button';
      again.addEventListener('click', function () { done.hidden = true; box.hidden = false; send.disabled = false; send.textContent = 'Send my reply'; });
      if (typeof o.onDone === 'function') { try { o.onDone(a, how); } catch (e) {} }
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
      err.hidden = true; send.disabled = true; send.textContent = 'Sending…';
      api('/api/rsvp/' + o.event, { g: mine.g, name: a.name, yes: a.yes, n: a.n, wish: a.wish }).then(function (r) {
        if (r.status === 200 && r.body && r.body.ok) {
          mine = { g: mine.g, name: a.name, yes: a.yes, n: a.yes ? a.n : 1, wish: a.wish };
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
    return { element: box };
  };

  /* ---------- 3) host page: /shared/guests.html#e=…&k=… ---------- */
  R.hostPage = function () {
    var q = new URLSearchParams(String(location.hash || '').replace(/^#/, ''));
    var event = q.get('e') || '', key = q.get('k') || '', W = WORDS[wordsOf(q.get('w'))] || null;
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
      d.replies.forEach(function (r) {
        lines.push(r.name + ' — ' + (r.yes ? 'coming' + (r.n > 1 ? ' (' + r.n + ')' : '') : 'can’t come') + (r.wish && !W ? ' — “' + r.wish + '”' : ''));
      });
      var mem = W ? d.replies.filter(function (r) { return r.wish; }) : [];
      if (mem.length) {
        lines.push(''); lines.push(W.copy + ':');
        mem.forEach(function (r) { lines.push('“' + r.wish + '” — ' + r.name); });
      }
      lines.push('');
      lines.push('Coming: ' + plural(d.totals.people, 'person', 'people') + ' (' + plural(d.totals.yes, 'reply', 'replies') + ') · Can’t come: ' + d.totals.no);
      return lines.join('\n');
    }
    function render(d) {
      last = d;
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
      el('p', 'wb-small', plural(d.totals.replies, 'reply', 'replies') + ' so far · updated ' + fmtWhen(d.now), root);

      if (!d.replies.length) {
        el('p', 'wbr-empty', 'No replies yet. As soon as a guest answers your invitation, they appear here.', root);
      } else {
        var mem = W ? d.replies.filter(function (r) { return r.wish; }) : [];
        if (mem.length) {   // the memories together, ready to read aloud at the table
          var ms = el('section', 'wbr-memories', null, root);
          el('h2', 'wbr-mhead', W.heading, ms);
          mem.forEach(function (r) {
            var q1 = el('blockquote', 'wbr-memory', null, ms);
            el('p', 'wbr-mtext', '“' + r.wish + '”', q1);
            el('p', 'wbr-mname', '— ' + r.name, q1);
          });
        }
        var ul = el('ul', 'wbr-list', null, root);
        d.replies.slice().reverse().forEach(function (r) {
          var li = el('li', 'wbr-row' + (r.yes ? ' wbr-row-yes' : ' wbr-row-no'), null, ul);
          var top = el('div', 'wbr-row-top', null, li);
          el('span', 'wbr-name', r.name, top);
          el('span', 'wbr-tag', r.yes ? (r.n > 1 ? 'coming · ' + r.n : 'coming') : 'can’t come', top);
          if (r.wish && !W) el('p', 'wbr-wishline', '“' + r.wish + '”', li);
          var meta = el('div', 'wbr-row-meta', null, li);
          el('span', null, fmtWhen(r.at), meta);
          var rm = el('button', 'wbr-remove', 'Remove', meta); rm.type = 'button';
          rm.addEventListener('click', function () {
            if (armed !== r.id) { armed = r.id; rm.textContent = 'Tap again to remove'; rm.classList.add('wbr-armed'); return; }
            rm.disabled = true;
            api('/api/guests', { event: event, key: key, remove: r.id }).then(function (x) { if (x.status === 200 && x.body.ok) render(x.body); else load(); }, load);
          });
        });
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
        + 'Guests’ names and ' + (W ? W.noun : 'wishes') + ' are deleted on ' + fmtDay(d.deleteAt) + (d.partyAt ? ' (' + KEEP_DAYS + ' days after the party)' : '') + '.', root);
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
        if (r.status === 404) return message('This guest list isn’t available', ['The link is incomplete, or the list was deleted ' + KEEP_DAYS + ' days after the party.', 'Need help? Message us on Etsy — we reply within 24 hours.']);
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
