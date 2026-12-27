// First and last frame for the messenger: the same moment of the preview page, without and with the envelope. node frames.mjs OUTDIR
import fs from 'node:fs'; const d = new URL('../demo/', import.meta.url).pathname; let s = fs.readFileSync(d + 'film.mjs', 'utf8');
s = s.replace('width: 390, height: 844', 'width: 480, height: 832').replace(/  let tapped = false[\s\S]*console\.log\(k, 'frames'\);/, `  await p.addStyleTag({ content: '.wed-tap{display:none!important}' });
  for (const [n, o] of [['prvi', 0], ['poslednji', 1]]) { await p.evaluate(o => { WBDemo.frame(0.02); document.querySelectorAll('.env,.esh').forEach(e => { if (!o) e.style.opacity = 0; }); }, o); await p.screenshot({ path: OUT + '/glasnik-' + n + '.png' }); }`);
fs.writeFileSync(d + '_frames.mjs', s);
