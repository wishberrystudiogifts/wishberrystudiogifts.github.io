# New Year card 1 - "Written in Light" (2026-12-31)

Animated card: a sparkler writes "<name>, Happy New Year" on a rooftop night sky, then fireworks, the year, a message and a signature.
- `index.html` + `card.js` (canvas, deterministic: `window.__card.at(ms)`, `window.__card.end`) + `letters.js` (one-stroke letters) - what the recipient opens.
- `personalize-n5yr.html` - the buyer's page (Etsy order number, up to 100 cards, 30 days). Product id `new-year-card-1`, mode `hash`: all words are inside the signed link.
- Data `{t: name <=16, m: message <=160, s: signature <=40, y: year}`. July-December writes the coming year, January-June the current one.
- Pictures: our own generations (terrace, sparklers), sources and tools in `_wip/new-year/`.
- Test: `node service/test/new-year-card.test.mjs`. Test order `1000000945`.
- Reduced motion and no-name versions are covered; the page has no sound.
