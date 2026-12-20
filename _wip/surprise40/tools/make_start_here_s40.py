#!/usr/bin/env python3
# START-HERE (file 01) of the Surprise 40th "Top Secret" (20 Dec 2026, Opus; from the series' make_start_here.py, PHONE format
# P-261121-1: ONE page of 5.5 x 8.5 in, every text >= 14 pt, the button >= 20 pt). Only this product's entry; text adapted from
# the 40th (no playlist; the guest list shows who has sworn; one extra tip: keep the link away from the guest of honor).
# Lettering of the product: band, headings Alfa Slab One; "Instant download" Cutive Mono; running text in the series' working fonts
# Barlow Semi Condensed, then Barlow Condensed if needed (20 Dec regeneration: TTFs from google/fonts in fonts-ttf/, OFL there; before:
# Roboto narrowed, with lines cut to fit - restored now as on the 40th's file 01); navy #1e2a52, red button #b0261e.
#   python3 make_start_here_s40.py surprise-40-1-hash BUILD/start-here.html s4hq
#   python3 render_start_here_s40.py BUILD/start-here.html 01_START-HERE.pdf <expected link>
# Next to the HTML: face.jpg (the card with sample words, 750 x 1050) and fonts/ (AlfaSlabOne-Regular.ttf, CutiveMono-Regular.ttf,
#   BarlowSemiCondensed-{Regular,SemiBold,Bold}.ttf, BarlowCondensed-{Regular,SemiBold,Bold}.ttf).
import sys, html

SITE = 'https://wishberrystudiogifts.github.io/'
ICON = {
 'send': '<path d="M21 3L10 14"/><path d="M21 3l-6.5 18-3.5-7-7-3.5z"/>',
 'print': '<path d="M7 8V3h10v5"/><rect x="3" y="8" width="18" height="9" rx="2"/><rect x="7" y="13" width="10" height="8"/>',
 'phone': '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M10.5 9l4 3-4 3z"/>',
 'video': '<rect x="3" y="5" width="13" height="14" rx="2"/><path d="M16 10l5-3v10l-5-3z"/>',
}
F04 = 'Pictures (JPG, PNG) &mdash; in one ZIP file; on a phone, tap it in Files to open'
HELP = '<b>Can&rsquo;t find your files?</b> Open <b>etsy.com</b> in a web browser (Chrome or Safari), not in the Etsy app. Then go to <b>You &rarr; Purchases &rarr; Download files</b>.'
FOOT = ['<b>Stuck?</b> Message us on Etsy &mdash; we reply within 24 hours.', 'Loved it? A short review helps our small shop.']
NOTE = 'Printing at home? Choose <b>&ldquo;Actual size&rdquo;</b> and cut on the corner marks.'
CARD_FILES = ['Start here &mdash; this page', 'For a print shop &mdash; 5x7 card', 'For your printer &mdash; Letter &amp; A4', F04, 'Ready-made video for phones']
INV_FILES = ['Start here &mdash; this page', 'For a print shop &mdash; 5&times;7', 'For your printer &mdash; Letter &amp; A4', F04, 'Preview video: what guests see']
LEAD = 'Thank you for your order! Add your own words and send it to anyone &mdash; it takes about one minute.'
AFTER = 'Type your words, tap <b>Send my card</b> and share the link by WhatsApp, text or email &mdash; or tap <b>Make it a video</b>.'
VIDEO_WAY = ('phone', 'Send a video', 'Tap <b>Make it a video</b> on the same page: your words in a 12&#8209;second video. File 05 is a ready one.')
INV_WAYS = [('send', 'Send it online', 'Guests open the envelope, reply to you and add the party to their calendar.'),
            ('video', 'Make it a video', 'Tap <b>Make it a video</b> on the same page: a 12&#8209;second video with your details, for any chat.'),
            ('print', 'Print it', 'Tap <b>5&nbsp;&times;&nbsp;7</b>, <b>Letter</b> or <b>A4</b> on the same page &mdash; or write by hand on files 02&ndash;04.')]
INV_LEAD = 'Thank you for your order! Pick one of the 3 designs, add your party details and send one link to all your guests by WhatsApp, text or email.'

PRODUCTS = {}
# Surprise 40th birthday invitation "Top Secret" (20 Dec 2026) - same flow as the birthday series, guest list on with the
# "secret" words (Agent #N, I swear, sworn badges on the host's list).
PRODUCTS['surprise-40-1-hash'] = dict(title='Start here — Surprise 40th Birthday Invitation', dark='#1e2a52', band='Surprise 40th Invitation',
   img='face.jpg', alt='The surprise 40th birthday invitation: a cream case file in a red CLASSIFIED frame with a big red 40, a TOP SECRET stamp and the name in bold navy lettering', h1='Your invitation is ready',
   lead='Thank you! Add the details, then send one link to all your guests &mdash; they reply right on the invitation.',
   btn='MAKE YOUR INVITATION', url='product/surprise-40-invitation-1-2026-12-20/personalize-%(code)s.html',
   after=['On that page, type your <b>Etsy order number</b> (in Etsy&rsquo;s email, after &ldquo;Order&nbsp;#&rdquo;), add the details and tap <b>Send my invitation</b>. You also get your <b>guest list</b> link &mdash; no names to type: it fills itself as guests reply. Save it.',
          'Your page stays open for <b>30 days</b> after you first open it (up to 100 invitation links). Sent links and your files never expire. Replies stay on your guest list until 60 days after the party &mdash; tap <b>Copy the list</b> to keep them.'],
   urlintro='Button not working? Type this address:', h2='Three ways to use it',
   ways=[('send', 'Send it online', 'Guests open the TOP SECRET envelope and tap to reply.'),
         ('video', 'Make it a video', 'Tap <b>Make it a video</b>: 12 seconds, with your details.'),
         ('print', 'Print it', 'Tap <b>5&nbsp;&times;&nbsp;7</b>, <b>Letter</b> or <b>A4</b> &mdash; or write by hand on files 02&ndash;04.')],
   files_h='Your 5 files', files=INV_FILES, note=NOTE,
   tips=['<b>Keep the link away from the guest of honor</b> &mdash; anyone who opens it sees the whole plan.'])

CSS = '''
@font-face{font-family:'Alfa Slab One';src:url('fonts/AlfaSlabOne-Regular.ttf');font-weight:400}
@font-face{font-family:'Cutive Mono';src:url('fonts/CutiveMono-Regular.ttf');font-weight:400}
@font-face{font-family:'Barlow Semi Condensed';src:url('fonts/BarlowSemiCondensed-Regular.ttf');font-weight:400}
@font-face{font-family:'Barlow Semi Condensed';src:url('fonts/BarlowSemiCondensed-SemiBold.ttf');font-weight:600}
@font-face{font-family:'Barlow Semi Condensed';src:url('fonts/BarlowSemiCondensed-Bold.ttf');font-weight:700}
@font-face{font-family:'Barlow Condensed';src:url('fonts/BarlowCondensed-Regular.ttf');font-weight:400}
@font-face{font-family:'Barlow Condensed';src:url('fonts/BarlowCondensed-SemiBold.ttf');font-weight:600}
@font-face{font-family:'Barlow Condensed';src:url('fonts/BarlowCondensed-Bold.ttf');font-weight:700}
@page{size:5.5in 8.5in;margin:0}
/* the render tool tightens these four until everything fits on the ONE page (never below 14 pt = 18.67 px) */
:root{--fs:19.4px;--lh:1.22;--g:1;--thumb:88px;--body:'Barlow Semi Condensed'}
*{box-sizing:border-box}
html,body{margin:0}
body{font-family:var(--body),sans-serif;color:#1a1d2b;font-size:var(--fs);line-height:var(--lh)}
.page{width:5.5in;height:8.5in;background:#f6f0e4;position:relative;overflow:hidden}
.band{background:var(--dark);border-bottom:3px solid #b0261e;color:#f3ecdb;min-height:40px;padding:6px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px}
.band b{font-family:'Alfa Slab One';font-weight:400;line-height:1.15;letter-spacing:.01em}
.band span{font-family:'Cutive Mono';color:#E2BE7E;white-space:nowrap;-webkit-text-stroke:.4px #E2BE7E}
.flow{padding:calc(11px*var(--g)) 20px 0}
.hero{display:flex;gap:13px;align-items:flex-start}
.hero img{width:var(--thumb);aspect-ratio:5/7;object-fit:cover;border-radius:3px;box-shadow:0 6px 14px rgba(20,30,40,.28);flex:none}
.hero img.wide{aspect-ratio:200/215;object-fit:contain;box-shadow:none;width:calc(var(--thumb) + 26px);margin:-2px -4px 0 -6px}
h1{font-family:'Alfa Slab One';font-weight:400;font-size:23px;line-height:1.1;color:var(--dark);margin:0 0 calc(5px*var(--g))}
p{margin:0}
.btn{display:flex;align-items:center;justify-content:center;gap:12px;background:#b0261e;color:#fff;text-decoration:none;font-weight:700;font-size:27px;line-height:1.1;letter-spacing:.04em;padding:calc(12px*var(--g)) 14px;border-radius:40px;margin-top:calc(9px*var(--g));box-shadow:0 4px 12px rgba(176,38,30,.35)}
.btn svg{flex:none}
.blk{margin-top:calc(7px*var(--g))}
.url a{color:var(--dark);font-weight:600;text-decoration:none;overflow-wrap:anywhere}
h2{font-family:'Alfa Slab One';font-weight:400;font-size:20px;line-height:1.15;color:var(--dark);margin:calc(10px*var(--g)) 0 calc(4px*var(--g))}
.way{display:flex;gap:9px;align-items:flex-start;margin-top:calc(4px*var(--g))}
.way .n{width:26px;height:26px;border-radius:50%;background:var(--dark);flex:none;display:flex;align-items:center;justify-content:center}
.way b.t{color:var(--dark)}
.file{display:flex;gap:8px}
.files2{display:grid;grid-template-columns:1fr 1fr;column-gap:10px}
.files2 .file:last-child{grid-column:1 / span 2}
.file .k{font-weight:700;color:#b0261e;flex:none;width:25px}
.help{margin-top:calc(9px*var(--g));background:var(--dark);color:#f3ecdb;border-radius:10px;padding:calc(8px*var(--g)) 13px}
.help b{color:#fff}
.foot{margin-top:calc(8px*var(--g));border-top:1px solid #d9c49a;padding-top:calc(6px*var(--g));text-align:center;color:#4a4e5e}
.foot b{color:var(--dark)}
'''

def build(key, code='xxxx'):
    p = PRODUCTS[key]
    url = SITE + (p['url'] % {'code': code})
    # the printed address breaks only after a "/" (as on the 40th's file 01), never at a hyphen inside a folder name
    shown = '/<wbr>'.join('<span style="white-space:nowrap">%s</span>' % seg for seg in url.replace('https://', '').split('/'))
    o = ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8">', '<title>%s</title>' % html.escape(p['title']),
         '<!-- START-HERE (01), PHONE format: one page 5.5 x 8.5 in, text >= 14 pt, button >= 20 pt (P-261121-1, 24 Nov 2026).',
         '     Made by make_start_here.py (key: %s). The button and the printed address = the buyer page; never change that address after the first sale.' % key,
         '     Render: python3 render_start_here.py <this file> 01_START-HERE.pdf   (fits the page, checks sizes and links) -->',
         '<style>' + CSS + ':root{--dark:%s}' % p['dark'] + '</style></head>', '<body>', '<div class="page">',
         '  <div class="band"><b>%s</b><span>Instant download</span></div>' % p['band'], '  <div class="flow">',
         '    <div class="hero">', '      <img src="%s"%s alt="%s">' % (p['img'], ' class="wide"' if p.get('wide') else '', html.escape(p['alt'])),
         '      <div><h1>%s</h1><p class="lead">%s</p></div>' % (p['h1'], p['lead']), '    </div>',
         '    <a class="btn" href="%s">%s <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>' % (url, p['btn'])]
    for a in p['after']:
        o.append('    <p class="blk after">%s</p>' % a)
    o.append('    <p class="blk url">%s <a href="%s">%s</a></p>' % (p.get('urlintro', 'Button not working? Type this address into your browser:'), url, shown))
    o.append('    <h2>%s</h2>' % p['h2'])
    for ic, t, d in p['ways']:
        o.append('    <div class="way"><div class="n"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#f3ecdb" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg></div><p><b class="t">%s.</b> %s</p></div>' % (ICON[ic], t, d))
    o.append('    <h2>%s</h2>' % p['files_h'])
    if p.get('files2'): o.append('    <div class="files2">')
    for i, f in enumerate(p['files']):
        o.append('    <div class="file"><span class="k">%02d</span><span>%s</span></div>' % (i + 1, f))
    if p.get('files2'): o.append('    </div>')
    o.append('    <p class="blk note">%s</p>' % p['note'])
    for t in p.get('tips', []): o.append('    <p class="blk note">%s</p>' % t)
    o.append('    <div class="help">%s</div>' % p.get('help', HELP))
    o.append('    <div class="foot"><div>%s</div><div>%s</div></div>' % tuple(FOOT))
    o += ['  </div>', '</div>', '</body></html>', '']
    return '\n'.join(o)

if __name__ == '__main__':
    key, out = sys.argv[1], sys.argv[2]
    code = sys.argv[3] if len(sys.argv) > 3 else 'xxxx'
    open(out, 'w', encoding='utf-8').write(build(key, code))
    print('wrote', out, '(' + key + ')')
