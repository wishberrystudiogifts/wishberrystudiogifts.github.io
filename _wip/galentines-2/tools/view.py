import sys
from playwright.sync_api import sync_playwright
from PIL import Image
out=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    for w,h in ((390,844),(390,664),(1280,760)):
        g=b.new_page(viewport={'width':w,'height':h},device_scale_factor=2 if w<900 else 1); er=[]; g.on('pageerror',lambda e:print('ERR',e))
        g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(700); g.screenshot(path=f'v{w}{h}a.png')
        g.evaluate('__at(.38)'); g.wait_for_timeout(1900); g.screenshot(path=f'v{w}{h}b.png'); g.evaluate('__at(1)'); g.wait_for_timeout(2600); g.screenshot(path=f'v{w}{h}c.png')
        if h!=664:
            g.evaluate("document.querySelector('.scene').style.height='100px'"); g.locator('.plan').screenshot(path=f'v{w}plan.png')
        g.close()
    b.close()
