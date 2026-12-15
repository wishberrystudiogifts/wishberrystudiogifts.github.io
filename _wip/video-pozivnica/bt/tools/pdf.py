F='/home/claude/vi/fonts/node_modules/@fontsource'; LINK='https://canva.link/81fv9evn0yqiquf'
css=f"""@font-face{{font-family:'Great Vibes';src:url(file://{F}/great-vibes/files/great-vibes-latin-400-normal.woff2)}}
@font-face{{font-family:'Cinzel';font-weight:400;src:url(file://{F}/cinzel/files/cinzel-latin-400-normal.woff2)}}
@font-face{{font-family:'Montserrat';font-weight:400;src:url(file://{F}/montserrat/files/montserrat-latin-400-normal.woff2)}}
@font-face{{font-family:'Montserrat';font-weight:600;src:url(file://{F}/montserrat/files/montserrat-latin-600-normal.woff2)}}
@page{{size:8.5in 11in;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0}}
.pg{{width:8.5in;height:11in;padding:.62in .75in;background:#16151a;color:#F1E9DB;font:400 13.5pt/1.55 'Montserrat',sans-serif;position:relative;page-break-after:always;-webkit-print-color-adjust:exact}}
.pg::before{{content:"";position:absolute;inset:.3in;border:1.5pt solid #C9A257}}
h1{{font:400 27pt/1.2 'Cinzel',serif;color:#E6C67E;letter-spacing:.06em;text-align:center;margin:.1in 0 0}}
.sub{{font:400 30pt/1.1 'Great Vibes',cursive;color:#E6C67E;text-align:center;margin:.02in 0 .12in}}
h2{{font:400 15pt/1.2 'Cinzel',serif;color:#E6C67E;letter-spacing:.08em;margin:.24in 0 .08in}}
.btn{{display:block;margin:.16in auto .06in;width:5.2in;padding:.17in 0;text-align:center;background:#E6C67E;color:#16151a;font:600 15pt/1 'Montserrat',sans-serif;letter-spacing:.12em;text-decoration:none;border-radius:6pt}}
.url{{text-align:center;font-size:11pt;color:#E6C67E;word-break:break-all}}.url a{{color:#E6C67E}}
ol,ul{{margin:0;padding-left:.28in}}li{{margin:0 0 .07in}}b{{color:#E6C67E;font-weight:600}}
.row{{display:flex;gap:.3in;align-items:flex-start}}.row img{{width:1.75in;border:1pt solid #C9A257;display:block}}
.pg.last{{page-break-after:auto}}.pg li{{margin-bottom:.1in}}.small{{font-size:10.5pt;color:#D9CDB8}}"""
html=f"""<!doctype html><meta charset=utf-8><style>{css}</style>
<div class=pg><h1>START HERE</h1><div class=sub>Black Tie Birthday Dinner Video Invitation</div>
<p style="text-align:center;margin:0">Thank you for your order! Your editable video invitation opens in Canva.<br>A free Canva account is enough.</p>
<a class=btn href="{LINK}">OPEN YOUR TEMPLATE</a>
<div class=url>If the button does not work, copy this address into your browser:<br><a href="{LINK}">{LINK}</a></div>
<h2>Three steps</h2>
<div class=row><div style="flex:1"><ol>
<li><b>Open.</b> Click the button above, then <b>View template</b> and <b>Open in editor</b> (on some screens the button says <b>Use template</b>). Sign in to Canva or create a free account. Your own copy of the template opens — on a phone, tablet or computer.</li>
<li><b>Edit.</b> Go to <b>page 2</b> ("Invitation - edit your details here"). Tap or double-click any line of text and type your own: the occasion, the name, date, time, place, the short note and the RSVP line. Page 1 (the envelope opening) has nothing to edit.</li>
<li><b>Download.</b> Tap <b>Share → Download</b>, choose <b>MP4 Video</b>, keep "All pages" selected and download. Send the video by text message, WhatsApp, Messenger or email.</li>
</ol></div><img src="file:///home/claude/vi/li/out/etsy-listing-07.jpg" style="width:2.5in"></div>
<p class=small style="text-align:center;margin-top:.5in">Tips and good-to-know notes are on the next page.</p></div>
<div class="pg last"><h1 style="font-size:22pt">Tips</h1><ul style="margin-top:.2in">
<li>Any birthday: change "Birthday Dinner" to "40th Birthday Dinner", "50th Birthday" or your own words.</li>
<li>Keep each line about as long as the sample so everything stays inside the gold frame. If a line is too long (a very long name, for example), select it and choose a smaller font size.</li>
<li>Do not need a line? Delete it.</li>
<li>Press <b>Play</b> in Canva to preview the whole video before you download.</li>
<li>Music: the video is silent. To add your own track, upload an audio file in Canva (Uploads) and add it to the design before you download.</li>
</ul>
<h2>Good to know</h2><ul class=small>
<li>The animation and the artwork (the scene, the envelope, the seal, the card) are a finished video and cannot be changed. All text can.</li>
<li>The video is vertical, 1080 × 1920, about 12 seconds — made for phones.</li>
<li>The template is for your own event. Please do not resell or share it.</li>
<li>Questions? Message us on Etsy — WishberrystudioGifts. We reply within 24 hours.</li>
</ul></div>"""
open('start.html','w').write(html)
