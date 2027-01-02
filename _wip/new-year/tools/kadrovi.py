# frames of the real card page for the listing pictures: kadrovi.py  (server: python3 -m http.server 8141 from the repository root)
import base64,json,sys,os
from playwright.sync_api import sync_playwright
O='/home/claude/ny/_wip/new-year/out/kadrovi/';os.makedirs(O,exist_ok=True);U='http://127.0.0.1:8141/product/new-year-card-1-2026-12-31/index.html'
D=dict(mia=('Mia','To late nights, good friends and a year that sparkles.','Love, Sophie'),mama=('Mom & Dad','Miles apart tonight, but raising a glass to you. Here’s to our year.','Love, Emma and Jack'),baka=('Grandma','Wishing you health, love and every good thing in the new year.','With love, Noah'),bez=('','',''))
def enc(k,y='2027'):
    t,m,s=D[k];return base64.urlsafe_b64encode(json.dumps(dict(t=t,m=m,s=s,y=y if k!='bez' else '')).encode()).decode().rstrip('=')
JOBS=[tuple(j.split(':')) for j in sys.argv[1:]]   # name:frame(ms|end|idle):WxH
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for k,f,sz in JOBS:
        w,h=map(int,sz.split('x'));g=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=3).new_page();g.on('pageerror',lambda e:print('ERR',e));g.route('**/shared/product-link.js*',lambda r:r.fulfill(content_type='text/javascript',body=open('/home/claude/ny/shared/product-link.js').read()+'\n;ProductLink.guard=function(b){return b};'))
        g.goto(U+('#view=face&m=' if f=='end' else '#m=')+enc(k));g.wait_for_timeout(3500)
        if f not in('end','idle'): g.evaluate(f'()=>{{window.__card.at({int(f)})}}');g.wait_for_timeout(150)
        g.add_style_tag(content='#controls{display:none!important}');g.screenshot(path=O+f'{k}-{f}-{w}x{h}.png');print(k,f,g.evaluate('window.__card&&window.__card.end'),flush=True);g.close()
    b.close()
