F='/home/claude/vi/fonts/node_modules/@fontsource'
css=f"""@font-face{{font-family:'Great Vibes';src:url(file://{F}/great-vibes/files/great-vibes-latin-400-normal.woff2)}}
@font-face{{font-family:'Cinzel';font-weight:400;src:url(file://{F}/cinzel/files/cinzel-latin-400-normal.woff2)}}
@font-face{{font-family:'Cinzel';font-weight:600;src:url(file://{F}/cinzel/files/cinzel-latin-600-normal.woff2)}}
@font-face{{font-family:'Montserrat';font-weight:400;src:url(file://{F}/montserrat/files/montserrat-latin-400-normal.woff2)}}
@font-face{{font-family:'Montserrat';font-weight:500;src:url(file://{F}/montserrat/files/montserrat-latin-500-normal.woff2)}}
@font-face{{font-family:'Montserrat';font-weight:600;src:url(file://{F}/montserrat/files/montserrat-latin-600-normal.woff2)}}
*{{box-sizing:border-box}}html,body{{margin:0}}
.s{{position:relative;width:2700px;height:2025px;overflow:hidden;background:#15141a url(fr/bg.jpg) center/cover;font-family:'Montserrat',sans-serif;color:#F4ECDD}}
.dark::before{{content:"";position:absolute;inset:0;background:rgba(18,16,20,.90)}}
.dim::before{{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(40,24,8,0) 40%,rgba(40,24,8,.38) 100%)}}
.ph{{position:absolute;background:#0b0b0d;border-radius:86px;padding:22px;box-shadow:0 60px 110px rgba(40,20,4,.55),0 12px 26px rgba(30,14,2,.5),inset 0 0 0 3px #2c2b30,inset 0 0 0 5px #000}}
.ph .sc{{position:relative;width:100%;height:100%;border-radius:66px;overflow:hidden;background:#000}}
.ph img{{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;display:block}}
.ph::after{{content:"";position:absolute;left:50%;top:40px;width:150px;height:36px;margin-left:-75px;border-radius:20px;background:#050506}}
.lab{{position:absolute;left:0;right:0;text-align:center;font-weight:600;letter-spacing:.42em;text-indent:.42em;text-transform:uppercase}}
.h{{font-family:'Cinzel',serif;font-weight:400;color:#E6C67E;letter-spacing:.08em;text-align:center}}
.scr{{font-family:'Great Vibes',cursive;color:#E6C67E}}
.rule{{position:absolute;height:3px;background:linear-gradient(90deg,rgba(201,162,87,0),#C9A257 20%,#F1DC9E 50%,#C9A257 80%,rgba(201,162,87,0))}}
.card{{position:absolute;background:rgba(22,21,26,.94);border:3px solid #C9A257;box-shadow:0 40px 80px rgba(30,14,2,.45);padding:70px 80px}}
.card h3{{margin:0 0 26px;font:400 78px/1.15 'Cinzel',serif;color:#E6C67E;letter-spacing:.06em}}
.card p{{margin:0;font:400 60px/1.4 'Montserrat',sans-serif;color:#F1E9DB}}
.num{{font:400 150px/1 'Cinzel',serif;color:#E6C67E}}
.crop{{position:absolute;overflow:hidden;box-shadow:0 50px 100px rgba(30,14,2,.5);border:3px solid #C9A257}}
.crop img{{position:absolute;display:block}}
ul{{margin:0;padding:0;list-style:none}}li{{position:relative;padding-left:90px;margin:0 0 52px;font:400 66px/1.36 'Montserrat',sans-serif;color:#F1E9DB}}
li::before{{content:"";position:absolute;left:8px;top:22px;width:34px;height:34px;background:#E6C67E;clip-path:polygon(50% 0,62% 38%,100% 50%,62% 62%,50% 100%,38% 62%,0 50%,38% 38%)}}
li b{{color:#E6C67E;font-weight:600}}
"""
def phone(x,y,w,rot,img,ov=None):
    h=round(w*1920/1080); 
    o=f'<img src="fr/{ov}">' if ov else ''
    return f'<div class="ph" style="left:{x}px;top:{y}px;width:{w+44}px;height:{h+44}px;transform:rotate({rot}deg)"><div class="sc"><img src="fr/{img}">{o}</div></div>'
S={}
S['01']=f'''<div class="s dim">{phone(440,330,860,-5,'p-1.75.jpg')}{phone(1360,330,860,5,'blank.jpg','text-overlay.png')}
<div class="lab" style="top:120px;font-size:66px;color:#1c1712">Digital Video Invitation</div>
<div class="rule" style="left:950px;top:232px;width:800px"></div></div>'''
S['03']=f'''<div class="s dim"><div class="crop" style="left:330px;top:150px;width:2040px;height:1725px"><img src="fr/blank.jpg" style="left:-6px;top:-535px;width:2052px"><img src="fr/text-overlay.png" style="left:-6px;top:-535px;width:2052px"></div></div>'''
S['04']=f'''<div class="s dim">
<div class="crop" style="left:150px;top:330px;width:1150px;height:1150px"><img src="fr/p-1.75.jpg" style="left:-640px;top:-1790px;width:2430px"></div>
<div class="crop" style="left:1400px;top:330px;width:1150px;height:1150px"><img src="fr/p-2.98.jpg" style="left:-175px;top:-470px;width:1500px"></div>
<div class="h" style="position:absolute;left:0;right:0;top:120px;font-size:100px;color:#1c1712">Sealed in gold. Lined in gold.</div>
<div class="lab" style="top:1600px;font-size:52px;color:#1c1712;letter-spacing:.2em">Your guests watch the seal pressed, the envelope open<br>and your invitation rise out of it</div></div>'''
S['05']=f'''<div class="s dark">{phone(190,230,800,-4,'blank.jpg','text-overlay.png')}
<div class="h" style="position:absolute;left:1180px;top:270px;width:1400px;font-size:120px;text-align:left">What you get</div>
<div class="rule" style="left:1180px;top:436px;width:900px"></div>
<ul style="position:absolute;left:1180px;top:520px;width:1400px">
<li><b>1 PDF</b> with your private link to the template</li>
<li><b>Editable Canva video template</b> — 2 pages, about 12 seconds</li>
<li>Change every word: name, date, time, place, RSVP</li>
<li>Download as <b>MP4 video</b>, 1080 × 1920, made for phones</li>
<li>Works with a <b>free Canva account</b></li>
</ul></div>'''
S['06']=f'''<div class="s dark"><div class="h" style="position:absolute;left:0;right:0;top:150px;font-size:112px">How it works</div><div class="rule" style="left:900px;top:310px;width:900px"></div>
<div class="card" style="left:140px;top:520px;width:760px;height:1130px"><div class="num">1</div><h3 style="margin-top:40px">Open</h3><p>Click the link in your PDF. The template opens in Canva — on your phone or computer. A free account is enough.</p></div>
<div class="card" style="left:970px;top:520px;width:760px;height:1130px"><div class="num">2</div><h3 style="margin-top:40px">Edit</h3><p>Tap any line and type your own details. Nothing else needs to be changed.</p></div>
<div class="card" style="left:1800px;top:520px;width:760px;height:1130px"><div class="num">3</div><h3 style="margin-top:40px">Send</h3><p>Download the MP4 video and send it by text, WhatsApp or email.</p></div></div>'''
S['07']=f'''<div class="s dim">{phone(470,330,700,-3,'blank.jpg','text-overlay.png')}{phone(1490,330,700,3,'blank.jpg','text-overlay-b.png')}
<div class="h" style="position:absolute;left:0;right:0;top:110px;font-size:100px;color:#1c1712">Every word is yours to change</div>
<div class="lab" style="top:1700px;left:470px;right:auto;width:744px;font-size:50px;color:#1c1712">The sample</div>
<div class="lab" style="top:1700px;left:1490px;right:auto;width:744px;font-size:50px;color:#1c1712">Your party</div></div>'''
S['08']=f'''<div class="s dark">{phone(1700,230,800,4,'p-1.75.jpg')}
<div class="h" style="position:absolute;left:160px;top:300px;width:1500px;font-size:120px;text-align:left">Send it in seconds</div>
<div class="rule" style="left:160px;top:466px;width:900px"></div>
<ul style="position:absolute;left:160px;top:560px;width:1420px">
<li>A standard <b>MP4 video</b> — it plays on every phone</li>
<li>Send by <b>text message, WhatsApp, Messenger or email</b></li>
<li>Post it to a group chat or to your story</li>
<li>Vertical 9:16 — it fills the whole screen</li>
<li>Want music? Add your own track in Canva before you download</li>
</ul></div>'''
S['09']=f'''<div class="s dark"><div class="h" style="position:absolute;left:0;right:0;top:150px;font-size:112px">Good to know</div><div class="rule" style="left:900px;top:310px;width:900px"></div>
<ul style="position:absolute;left:300px;top:500px;width:2120px">
<li>This is a <b>digital product</b> — nothing is printed or shipped</li>
<li>You edit the template yourself in <b>Canva</b> (free account)</li>
<li>All <b>text</b> can be changed; the animation and the artwork stay as shown</li>
<li>The video has <b>no music</b> — add your own in Canva if you like</li>
<li>No age is printed on the design — it suits <b>any birthday</b>: 30th, 40th, 50th, 60th…</li>
<li>Colours may look slightly different from screen to screen</li>
</ul></div>'''
S['10']=f'''<div class="s dark"><div class="h" style="position:absolute;left:0;right:0;top:130px;font-size:112px">Questions &amp; answers</div><div class="rule" style="left:900px;top:290px;width:900px"></div>
<div class="card" style="left:140px;top:400px;width:1180px;height:700px"><h3>Do I need to pay for Canva?</h3><p>No. A free Canva account is enough to edit the text and download your video.</p></div>
<div class="card" style="left:1380px;top:400px;width:1180px;height:700px"><h3>Can I edit it on my phone?</h3><p>Yes — in the free Canva app or in a browser, on a phone, tablet or computer.</p></div>
<div class="card" style="left:140px;top:1160px;width:1180px;height:700px"><h3>How long does it take?</h3><p>A few minutes. Type your details, download the video, send it.</p></div>
<div class="card" style="left:1380px;top:1160px;width:1180px;height:700px"><h3>How many times can I use it?</h3><p>The template stays in your Canva account. Edit and download it as often as you need for your own event.</p></div></div>'''
for k,v in S.items(): open(f's{k}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}</style>{v}')
print(list(S))
