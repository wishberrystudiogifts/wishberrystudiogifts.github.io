// Pictures of single moments of the guest page (the demo on the bare link): the sealed first screen, moments of the opening, the open card.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/moments_wed.mjs [OUT] [W] [H] [query]
// Serves the repo itself on a free port (python3 -m http.server) and stops it. Uses WBDesign.at(seconds).
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const OUT = process.argv[2] || '_wip/wedding-1/out/moments', W = Number(process.argv[3]) || 390, H = Number(process.argv[4]) || 844, Q = process.argv[5] || '';
const PORT = 8790 + Math.floor(Math.random() * 60); fs.mkdirSync(OUT, { recursive: true });
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  await sleep(900);
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), c = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: W < 700 ? 2 : 1, isMobile: W < 700, hasTouch: W < 700 });
  const p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/${Q}`); await p.waitForSelector('.wed-tap'); await sleep(1200);
  if (process.env.CLEAN) await p.addStyleTag({ content: '.wed-demo{display:none!important}' + (process.env.CLEAN === '2' ? '.wed-tap{display:none!important}' : '') });   // as a guest sees a real page
  const shot = async (n) => p.screenshot({ path: path.join(OUT, n + '.png') });
  await shot('00-sealed');
  for (const t of (process.env.T || '0.5,1.05,1.5,1.9,2.3,2.7,3.1,3.5,3.75,4.1,4.4').split(',').map(Number)) { await p.evaluate((s) => WBDesign.at(s), t); await sleep(120); await shot('t' + t.toFixed(2)); }
  await p.evaluate(() => WBDesign.at(-1)); await sleep(100);
  await p.click('.wed-open'); await p.waitForSelector('.wed-opened', { timeout: 15000 }); await sleep(1500); await shot('zz-open');
  if (errs.length) console.log('PAGE ERRORS:', errs.slice(0, 6));
  await b.close(); console.log('ok', OUT);
} finally { srv.kill(); }
