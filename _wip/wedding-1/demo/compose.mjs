// Puts the filmed screen into a phone with Serbian captions. node compose.mjs FRAMES FPS OUT.mp4
import { createRequire } from 'node:module'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname), F = 'file://' + path.join(here, '../../../product/wedding-tuscany-1-2026-12-26/fonts/'), [, , fr, fps, out] = process.argv;
const C = [[0, 3.2, 'Gost otvori link na telefonu'], [3.2, 4.6, 'Dodirne kovertu'], [4.6, 8.2, 'Koverta se otvara, pada veče'], [8.2, 10.2, 'Pozivnica sa imenima para'], [10.2, 19.9, 'Ispod je ceo svadbeni sajt'], [19.9, 26.2, 'Gost odmah potvrdi dolazak'], [26.2, 32, 'Na kraju ostaje živa noć']];
const X = 157, Y = 236, W = 766, H = 1658, R = 78;
const { chromium } = createRequire(path.join(here, 'x.js'))('playwright'), b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const html = (n, t) => `<style>@font-face{font-family:C;src:url(${F}cardo-latin-400-normal.woff2);unicode-range:U+20-FF}@font-face{font-family:C;src:url(${F}cardo-latin-ext-400-normal.woff2);unicode-range:U+100-24F}
body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:C,serif;color:#2f2a24}
.h{position:absolute;left:${X}px;top:${Y}px;width:${W}px;height:${H}px;border-radius:${R}px;box-shadow:0 0 0 14px #17181a,0 0 0 17px #4a4b4d,0 0 0 2000px #efe6d8}
.s{position:absolute;left:${X - 14}px;top:${Y - 14}px;width:${W + 28}px;height:${H + 28}px;border-radius:${R + 14}px;box-shadow:0 30px 60px rgba(60,35,15,.35);clip-path:inset(-80px -80px -120px -80px)}
.c{position:absolute;left:0;right:0;top:0;height:${Y - 14}px;display:flex;gap:26px;align-items:center;justify-content:center;font-size:58px;letter-spacing:-.2px}
.n{flex:none;width:78px;height:78px;border-radius:50%;background:#b0603f;color:#fff;display:flex;align-items:center;justify-content:center;font-size:44px}</style><div class="h"></div><div class="c"><span class="n">${n}</span>${t}</div>`;
await p.goto('file://' + here + '/extra.css');
for (let i = 0; i < C.length; i++) { await p.setContent(html(i + 1, C[i][2])); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); await p.screenshot({ path: `/tmp/cap${i}.png`, omitBackground: true }); }
await p.setContent('<body style="margin:0"><div style="width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,.42);border:5px solid rgba(255,255,255,.95);box-sizing:border-box;box-shadow:0 0 26px rgba(0,0,0,.45)"></div>'); await p.screenshot({ path: '/tmp/tap.png', omitBackground: true, clip: { x: 0, y: 0, width: 120, height: 120 } }); await b.close();
const taps = [[2.7, 3.3, 540, 1350], [21.7, 22.2, 366, 854], [23.6, 24.15, 540, 1486]];
let g = `color=#efe6d8:s=1080x1920:r=${fps}[bg];[0:v]scale=${W}:${H}:flags=lanczos[v];[bg][v]overlay=${X}:${Y}:shortest=1[a0]`, n = 0;
taps.forEach(([a, z, x, y]) => { g += `;[${C.length + 1}:v]copy[t${n}];[a${n}][t${n}]overlay=${x - 60}:${y - 60}:enable='between(t,${a},${z})'[a${n + 1}]`; n++; });
C.forEach(([a, z], i) => { g += `;[a${n}][${i + 1}:v]overlay=0:0:enable='gte(t,${a})*lt(t,${z})'[a${n + 1}]`; n++; });
execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', fps, '-i', fr + '/%04d.jpg', ...C.flatMap((_, i) => ['-i', `/tmp/cap${i}.png`]), '-i', '/tmp/tap.png', '-filter_complex', g, '-map', `[a${n}]`, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]);
