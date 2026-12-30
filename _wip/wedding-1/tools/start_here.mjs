// "01 Start Here" PDF for a wedding product: the buyer's link + three steps, large type, one page that reads well on a phone.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/start_here.mjs OUT.pdf "<product name>" <entry page>
import { createRequire } from 'node:module'; import path from 'node:path'; const { chromium } = createRequire(import.meta.url)('playwright');
const [, , out, name = 'Wedding website “A Letter from Tuscany”', entry = 'personalize-w9tk.html'] = process.argv, here = path.dirname(new URL(import.meta.url).pathname), F = 'file://' + path.join(here, '../../../product/wedding-tuscany-1-2026-12-26/fonts/');
const url = 'https://wishberrystudiogifts.github.io/product/wedding-tuscany-1-2026-12-26/' + entry, STD = /d6sv/.test(entry);   // the save the date (30 Dec 2026)
const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:T;src:url(${F}della-respira-latin-400-normal.woff2)}@font-face{font-family:B;src:url(${F}cardo-latin-400-normal.woff2)}@font-face{font-family:B;font-weight:700;src:url(${F}cardo-latin-700-normal.woff2)}@font-face{font-family:B;font-style:italic;src:url(${F}cardo-latin-400-italic.woff2)}
@page{size:5.5in 8.5in;margin:0}*{box-sizing:border-box}body{margin:0;background:#f3ecdf;color:#2f3524;font:16.3px/1.45 B,Georgia,serif}
main{padding:.42in .44in .3in}p{margin:0}.k{font:11.5px/1 B;letter-spacing:.22em;text-transform:uppercase;color:#964a2a}h1{font:400 33px/1.12 T;margin:8px 0 4px}.n{font-style:italic;color:#964a2a;font-size:18.5px}
hr{border:0;border-top:1.5px solid #964a2a;width:54px;margin:12px 0}a.b{display:block;margin:12px 0 7px;padding:15px 14px;border-radius:9px;background:#4c5436;color:#fff;font:700 20px/1.2 B;text-align:center;text-decoration:none}
.u{font-size:12.2px;line-height:1.35;word-break:break-all;color:#62594c}ol{margin:14px 0 0;padding-left:23px}li{margin:0 0 9px;padding-left:3px}b{font-weight:700}
.x{margin-top:11px;padding:11px 14px;border:1.5px solid #964a2a;border-radius:9px;background:#fbf6ec;font-size:15px}.f{margin-top:11px;font-size:12.6px;color:#62594c}
</style><main><p class="k">Start here</p><h1>${STD ? 'Your save the date is one tap away' : 'Your wedding page is one tap away'}</h1><p class="n">${name}</p><hr>
<p>Thank you for your order! Tap the button to open your personal page:</p><a class="b" href="${url}">Open my page</a>
<p class="u">If the button does not open, copy this address into your browser:<br>${url}</p>
<ol><li><b>Type your Etsy order number.</b> It is in your Etsy email after “Order #”, or on etsy.com under You → Purchases.</li>
<li><b>${STD ? 'Type your names, your date and your place.' : 'Fill in your names, date and details.'}</b> You see your page as you type.${STD ? '' : ' Every part is optional.'}</li>
<li><b>Tap “Make our page”</b> and send the link to your guests — by text, WhatsApp or email.</li></ol>
<div class="x"><b>Keep your edit link.</b> When you make your page, you get a private edit link. Save it: it is your key to change the page later and to open your guest list.</div>
<p class="f">${STD ? 'Want the whole wedding website later? You can move up from your page — your guests keep the same link.' : 'Not ready for the whole website? In your form choose “Save the date” — you can switch on the whole website later, on the same link.'}<br>Your setup page stays open for 30 days after you first open it. Questions? Message us on Etsy — we reply within 24 hours. · Wishberry Studio</p></main>`;
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] }), p = await b.newPage(); const tmp = path.join(here, '_start-here.html'); (await import('node:fs')).writeFileSync(tmp, html); await p.goto('file://' + tmp, { waitUntil: 'load' });   // a file page, so that the fonts (file://) load await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: out, width: '5.5in', height: '8.5in', printBackground: true }); await b.close(); (await import('node:fs')).unlinkSync(tmp); console.log('written', out);
