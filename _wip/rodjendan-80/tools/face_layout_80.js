// 80th (9 Dec 2026): the page's OWN layout of the sample words, for build_face_80.py (LAYOUT=<file>), so the composed sample
// face (listing, package) shows exactly the lines, sizes and places of the guest page / print / video. Needs serve_series.sh.
// Every text line of the face view: per character its x (card units, left of its advance box) and the line's baseline,
// plus font (family, style, weight, size), colour and text-transform; the ornament's two rules and its diamond.
// usage: NODE_PATH=/opt/npm-tools/node_modules node face_layout_80.js OUT.json [NAME]   (env YEAR, the rest = the series sample)
const { chromium } = require('playwright');
const OUT = process.argv[2], NAME = process.argv[3] || 'Eleanor';
const BASE = 'http://127.0.0.1:8771/product/birthday-80-invitation-1-2026-12-09/';
const D = { k: 'Please join us to celebrate', s: 'Eighty Years of', t: NAME, y: process.env.YEAR || '1947', d: '2027-05-15', tm: '15:00', p: 'The Garden Room, 12 Elm Street, Savannah',
  sc: '3:00 Afternoon tea · 4:00 Toasts & stories · 5:00 Cake', n: 'Please bring a favorite photograph', h: 'Anna, Peter & the grandchildren', r: 'Anna', rd: '2027-05-01', c: '+1 555 014 2233' };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 480, height: 672 } });
  await p.goto(BASE + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), D);
  await p.goto('about:blank'); await p.goto(BASE + 'index.html#view=face&m=' + m);
  await p.waitForTimeout(1500); await p.evaluate(() => document.fonts.ready);
  const L = await p.evaluate(() => {
    const face = document.querySelector('.iface'), fr = face.getBoundingClientRect(), k = 480 / fr.width, inner = face.querySelector('.iin');
    const fx = v => +((v - fr.left) * k).toFixed(2), fy = v => +((v - fr.top) * k).toFixed(2);
    function baseOff(cs) {
      const q = document.createElement('div'); q.style.cssText = 'position:absolute;left:0;top:0;white-space:nowrap;visibility:hidden';
      ['fontStyle', 'fontWeight', 'fontSize', 'lineHeight', 'fontFamily', 'letterSpacing'].forEach(x => { q.style[x] = cs[x]; });
      const t = document.createTextNode('Hx'); q.appendChild(t); const mk = document.createElement('span'); mk.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline'; q.appendChild(mk);
      document.body.appendChild(q); const r = document.createRange(); r.setStart(t, 0); r.setEnd(t, 1); const off = mk.getBoundingClientRect().top - r.getClientRects()[0].top; document.body.removeChild(q); return off;
    }
    const out = { fit: inner.style.fontSize, lines: [], orn: [] };
    for (const el of inner.children) {
      const cs = getComputedStyle(el);
      if (el.classList.contains('orn')) { for (const c of el.children) { const s = getComputedStyle(c); const keep = c.style.transform; c.style.transform = 'none'; const r = c.getBoundingClientRect(); c.style.transform = keep; out.orn.push({ tag: c.tagName, cx: fx(r.left + r.width / 2), cy: fy(r.top + r.height / 2), w: +(r.width * k).toFixed(2), h: +(r.height * k).toFixed(2), color: s.backgroundColor, opacity: +s.opacity }); } continue; }
      const node = el.firstChild; if (!node || node.nodeType !== 3) continue;
      const off = baseOff(cs), rg = document.createRange(), fsz = parseFloat(cs.fontSize); let line = null;
      for (let i = 0; i < node.data.length; i++) {
        const ch = node.data[i]; rg.setStart(node, i); rg.setEnd(node, i + 1);
        const r = [...rg.getClientRects()].find(x => x.width > 0 || x.height > 0); if (!r) continue;
        if (/\s/.test(ch)) continue;
        const top = fy(r.top);
        if (!line || Math.abs(top - line.top) > fsz * 0.4 * k) { line = { top, base: +(top + off * k).toFixed(2), chars: [] }; out.lines.push(Object.assign(line, { cls: el.className, family: cs.fontFamily.split(',')[0].replace(/["']/g, ''), style: cs.fontStyle, weight: cs.fontWeight, size: +(fsz * k).toFixed(3), color: cs.color, upper: cs.textTransform === 'uppercase' })); }
        line.chars.push([cs.textTransform === 'uppercase' ? ch.toUpperCase() : ch, fx(r.left)]);
      }
    }
    return out;
  });
  require('fs').writeFileSync(OUT, JSON.stringify(L, null, 1));
  console.log(OUT, L.fit, L.lines.length + ' lines');
  await b.close();
})();
