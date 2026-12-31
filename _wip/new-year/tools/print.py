# the 5x7 card (no name) at 2100x2940 from the page itself; then 04 PDF (Letter + A4 with cut marks), 03 phone picture
import base64,json,os
from playwright.sync_api import sync_playwright
exec(open('/home/claude/ny/_wip/new-year/tools/kadrovi.py').read().split('JOBS=')[0])
R='/home/claude/ny/';PG=R+'_wip/new-year/out/paket/'
D['p']=('','Wishing you health, love and every good thing in the new year.','')
def body(f,a=None):
    t=open(R+f).read()
    for x,y in(a or []): assert x in t,x;t=t.replace(x,y)
    return t
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for nm,w,h,d,ch in(('print',500,700,4.2,[('H * .5625','H * .7143')]),('telefon',360,640,3,None)):
        c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=d);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.add_init_script(f'window.__cardDpr={d}')
        g.route('**/shared/product-link.js*',lambda r:r.fulfill(content_type='text/javascript',body=body('shared/product-link.js')+'\n;ProductLink.guard=function(b){return b};'))
        if ch: g.route('**/card.js*',lambda r:r.fulfill(content_type='text/javascript',body=body('product/new-year-card-1-2026-12-31/card.js',ch)))
        g.goto(U+'#view=face&m='+base64.urlsafe_b64encode(json.dumps(dict(t='',m=D['p'][1],s='',y='')).encode()).decode().rstrip('='));g.wait_for_timeout(4000);g.add_style_tag(content='#controls{display:none!important}')
        g.screenshot(path=O+nm+'.png');print(nm)
        if nm=='telefon': g.screenshot(path=PG+'03_New-Year-Picture_Phone.jpg',type='jpeg',quality=93)
    g=b.new_page();from PIL import Image;Image.open(O+'print.png').convert('RGB').save('/tmp/print.jpg',quality=93,dpi=(420,420));import base64 as B;im='data:image/jpeg;base64,'+B.b64encode(open('/tmp/print.jpg','rb').read()).decode()
    pgs=''
    for n,W_,H_ in(('Letter',8.5,11),('A4',8.268,11.693)):
        x,y=(W_-5)/2,(H_-7)/2-.2;m=''
        for X in(x,x+5):
            for Y in(y-.32,y+7+.07): m+=f'<i style="left:{X}in;top:{Y}in;width:0;height:.25in;border-left:.5pt solid #000"></i>'
        for Y in(y,y+7):
            for X in(x-.32,x+5+.07): m+=f'<i style="left:{X}in;top:{Y}in;height:0;width:.25in;border-top:.5pt solid #000"></i>'
        pgs+=f'<section style="page:{n};width:{W_}in;height:{H_-.01}in"><img src="{im}" style="left:{x}in;top:{y}in">{m}<p style="top:{y+7+.42}in">{n} paper. Print at 100% (“Actual size”), cut on the marks. Finished card: 5 × 7 in. Write your message on the back.</p></section>'
    g.set_content('<style>@page Letter{size:8.5in 11in;margin:0}@page A4{size:8.268in 11.693in;margin:0}body{margin:0}section{position:relative;overflow:hidden;break-after:page}img{position:absolute;width:5in;height:7in}i{position:absolute}p{position:absolute;left:0;right:0;text-align:center;font:11pt Arial;margin:0}</style>'+pgs);g.pdf(path=PG+'04_Print-at-Home_5x7_Letter-A4.pdf',prefer_css_page_size=True,print_background=True)
    b.close()
