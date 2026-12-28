// First and last picture for the film of the waiter's hand, taken from the page itself at the photo's own size (1152 x 2048), seal without letters.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/hand_frames.mjs OUTDIR X Y W H [wide]     -> prvi.png (empty place), poslednji.png (the envelope lies there)
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { serve } from './serve.mjs'; import fs from 'node:fs';
const [OUT, X, Y, W, H, WIDE] = process.argv.slice(2), clip = { x: +X, y: +Y, width: +W, height: +H }, PORT = 8960, sleep = (ms) => new Promise((r) => setTimeout(r, ms)); fs.mkdirSync(OUT, { recursive: true });
const srv = await serve(PORT), b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const p = await (await b.newContext({ viewport: WIDE ? { width: 2048, height: 1152 } : { width: 1152, height: 2048 }, deviceScaleFactor: 1 })).newPage();
  await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/`); await p.waitForSelector('.wed-tap'); for (let i = 0; i < 100 && !(await p.evaluate(() => !!WBDesign.sky.draw)); i++) await sleep(200);
  await p.addStyleTag({ content: '.wed-demo,.wed-tap,.t-snd,.t-seal canvas{display:none!important}.off .t-eg,.off .t-esh{visibility:hidden!important}.off .t-eg *{visibility:hidden!important}' }); await sleep(1500);
  await p.screenshot({ path: OUT + '/poslednji.png', clip }); await p.evaluate(() => document.documentElement.classList.add('off')); await sleep(400); await p.screenshot({ path: OUT + '/prvi.png', clip });
} finally { await b.close(); srv.kill(); }
