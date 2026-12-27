// A small local file server that answers Range requests (a video can only be stepped frame by frame if the server allows seeking; python's http.server does not).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const MIME = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', svg: 'image/svg+xml', mp4: 'video/mp4', m4a: 'audio/mp4', woff2: 'font/woff2', ico: 'image/x-icon' };
export function serve(port, root = process.cwd()) {
  const s = http.createServer((q, r) => {
    let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root)) { r.writeHead(403); return r.end(); }
    try { if (fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); const st = fs.statSync(f), h = { 'Content-Type': MIME[f.split('.').pop()] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-store' }, m = /bytes=(\d*)-(\d*)/.exec(q.headers.range || '');
      if (m) { const a = m[1] ? +m[1] : st.size - +m[2], z = m[1] && m[2] ? Math.min(+m[2], st.size - 1) : st.size - 1; r.writeHead(206, { ...h, 'Content-Range': `bytes ${a}-${z}/${st.size}`, 'Content-Length': z - a + 1 }); fs.createReadStream(f, { start: a, end: z }).pipe(r); }
      else { r.writeHead(200, { ...h, 'Content-Length': st.size }); fs.createReadStream(f).pipe(r); }
    } catch (e) { r.writeHead(404); r.end(); }
  });
  return new Promise(ok => s.listen(port, '127.0.0.1', () => ok({ kill: () => s.close() })));
}
