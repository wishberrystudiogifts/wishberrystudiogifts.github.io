import sys
from playwright.sync_api import sync_playwright
src,out,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); s=float(sys.argv[5]) if len(sys.argv)>5 else 1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']); g=b.new_page(viewport={'width':w,'height':h},device_scale_factor=s)
    g.goto('file:///home/claude/gal2/'+src); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500); g.screenshot(path=out,omit_background='alpha' in sys.argv); b.close()
