// The picture a messenger shows next to the link (og:image, 1200 x 630): the real page on a wide screen, sealed — the terracotta envelope
// lying at the seat. No sample initials on the seal (the picture is the same for every couple), no "Tap to open", no demo pill, no sound button.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/preview_wed.mjs OUT.jpg
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { serve } from './serve.mjs';
const OUT = process.argv[2], PORT = 8930 + Math.floor(Math.random() * 30), sleep = ms => new Promise(r => setTimeout(r, ms));
const srv = await serve(PORT);
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const c = await b.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 }), p = await c.newPage(); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/`); await p.waitForSelector('.wed-tap'); await sleep(2500);
  await p.addStyleTag({ content: '.wed-demo,.wed-tap,.t-seal canvas,.t-snd{visibility:hidden!important}' }); await sleep(600);
  console.log(await p.evaluate(() => ({ wide: matchMedia('(min-aspect-ratio: 9 / 10)').matches, hidden: [...document.querySelectorAll('.wed-demo,.wed-tap,.t-seal canvas,.t-snd')].map(e => e.className).join(' | ') })));
  await p.screenshot({ path: OUT, type: 'jpeg', quality: 88 });
} finally { await b.close(); srv.kill(); }
