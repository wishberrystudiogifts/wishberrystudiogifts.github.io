import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']); g=b.new_page(viewport={'width':390,'height':806},device_scale_factor=3.3)
    g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(700); g.evaluate('__at(1)'); g.wait_for_timeout(2500); g.evaluate("document.querySelector('.next').style.display='none'"); g.wait_for_timeout(200); g.screenshot(path='ekran.png'); b.close()
