from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']); g=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True); g.on('pageerror',lambda e:print('ERR',e))
    g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(600); g.mouse.click(200,300)
    for i,t in enumerate((500,700,2500)): g.wait_for_timeout(t); g.screenshot(path=f'r{i}.png')
    g.wait_for_selector('.next.in',timeout=20000); g.wait_for_timeout(900); g.screenshot(path='r3.png'); g.click('.next'); g.wait_for_timeout(1200); print('scrollY',g.evaluate('scrollY'))
    g.click("text=I’m in"); g.fill('#tryname','Mackenzie Rose'); g.wait_for_timeout(700); g.locator('.reply').screenshot(path='r4.png'); g.click('text=Write it'); g.wait_for_selector('.next.in',timeout=20000); g.wait_for_timeout(1200); g.screenshot(path='r5.png'); print('sirina',g.evaluate('document.documentElement.scrollWidth')); b.close()
