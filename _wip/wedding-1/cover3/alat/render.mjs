import { createRequire } from 'node:module'; const { chromium } = createRequire('/opt/npm-tools/node_modules/')('playwright'); import fs from 'node:fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--allow-file-access-from-files'] });
const src = fs.readFileSync('cover.html', 'utf8');
for (const [n, l, p] of JSON.parse(process.argv[2])) { fs.writeFileSync(`_${n}.html`, src.replace('LAPTOP', l).replace('PHONE', p)); const c = await b.newPage({ viewport: { width: 2700, height: 2025 } }); await c.goto('file:///home/claude/rad/n3/_' + n + '.html'); await c.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())])); await c.screenshot({ path: n + '.png' }); await c.close(); }
await b.close();
