// Builds a Pinterest "bulk create Pins" CSV from pins/raspored.json.
// Columns per Pinterest help (bulk upload): Title, Media URL, Pinterest board, Thumbnail,
// Description, Link, Publish date, Keywords. Max 200 rows per file.
// Items already in "published" or in opts.skipKeys are left out. Publish dates: never earlier
// than tomorrow (Europe/Budapest), at most opts.perDay pins per day, keeping schedule order.
const COLS = ['Title', 'Media URL', 'Pinterest board', 'Thumbnail', 'Description', 'Link', 'Publish date', 'Keywords'];
const q = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
const addDays = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
export function todayBudapest(now = new Date()) {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Budapest', year: 'numeric', month: '2-digit', day: '2-digit' }).format(now);
}
export function mediaUrl(item) { return item.page.replace(/[^/]+\.html$/, 'pin-' + item.key + '.jpg'); }
export function buildCsv(j, opts = {}) {
  const today = opts.today || todayBudapest();
  const perDay = opts.perDay || 2;
  const time = opts.time || '15:00:00';
  const skip = new Set([...(j.published || []).map(p => p.key), ...(opts.skipKeys || [])]);
  const skipTitles = new Set(opts.skipTitles || []);
  const items = (j.schedule || []).filter(s => !skip.has(s.key) && !skipTitles.has(s.title))
    .sort((a, b) => a.date.localeCompare(b.date));
  const count = {}; const rows = []; const errors = [];
  let floor = addDays(today, 1);
  for (const s of items) {
    let d = s.date > floor ? s.date : floor;
    while ((count[d] || 0) >= perDay) d = addDays(d, 1);
    count[d] = (count[d] || 0) + 1;
    if (s.title.length > 100) errors.push(s.key + ': title ' + s.title.length + ' > 100');
    if ((s.description || '').length > 500) errors.push(s.key + ': description > 500');
    if (!/^https:\/\/wishberrystudiogifts\.etsy\.com\/listing\/\d+/.test(s.link)) errors.push(s.key + ': link');
    rows.push({ key: s.key, date: d, title: s.title, media: mediaUrl(s), board: s.board, description: s.description, link: s.link });
  }
  const csv = [COLS.join(',')].concat(rows.map(r => [r.title, r.media, r.board, '', r.description, r.link, r.date + 'T' + time, ''].map(q).join(','))).join('\r\n') + '\r\n';
  return { csv, rows, errors, today };
}
