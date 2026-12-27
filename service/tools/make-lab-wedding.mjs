// Remakes the TEST COPY of the wedding website (product lab-wedding-1) from the real product's folder.
// Run it after every change of product/wedding-tuscany-1-2026-12-26, before pushing to main:
//   node service/tools/make-lab-wedding.mjs
// The copy opens only with a test order number (service/config.json: lab:true, mock.ranges 1000002000-1000002099) and carries a
// TEST COPY ribbon; it is never linked from a listing. Nikola uses it to walk the buyer's whole path on his phone before a publish.
import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.join(path.dirname(new URL(import.meta.url).pathname), '..', '..'), SRC = path.join(ROOT, 'product/wedding-tuscany-1-2026-12-26'), DST = path.join(ROOT, 'product/lab-wedding-1-2026-12-27');
fs.rmSync(DST, { recursive: true, force: true }); fs.cpSync(SRC, DST, { recursive: true }); fs.rmSync(path.join(DST, 'personalize-d6sv.html')); fs.renameSync(path.join(DST, 'personalize-w9tk.html'), path.join(DST, 'personalize-t3wd.html'));
const ribbon = { 'index.html': 'TEST COPY &middot; not a real wedding page', 'personalize-t3wd.html': 'TEST COPY &middot; made with a test order number', 'edit.html': 'TEST COPY &middot; made with a test order number' };
for (const [f, text] of Object.entries(ribbon)) {
  let s = fs.readFileSync(path.join(DST, f), 'utf8');
  s = s.replace("ProductLink.recipientPage({ product: 'save-the-date-1' });\n", '').replaceAll("'wedding-site-1'", "'lab-wedding-1'").replace('(product wedding-site-1)', '(TEST COPY, product lab-wedding-1 — opens only with a test order number; not for sale)').replaceAll('wedding-tuscany-1-2026-12-26', 'lab-wedding-1-2026-12-27');
  if (!s.includes('name="robots"')) s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">');
  s = s.replace(/(<body[^>]*>)/, `$1\n<div class="wb-testribbon wb-top">${text}</div>`);
  fs.writeFileSync(path.join(DST, f), s);
}
console.log('test copy remade:', path.relative(ROOT, DST));
