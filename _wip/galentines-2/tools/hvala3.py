from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    g=b.new_page(viewport={'width':340,'height':749},device_scale_factor=3.785); g.on('pageerror',lambda e:print('ERR',e)); g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(600); g.evaluate('__at(1)'); g.wait_for_timeout(2500)
    g.click("text=I’m in"); g.fill('.reply input >> nth=0','Olivia'); g.fill('.reply input >> nth=1','prosecco'); g.click('text=Send my reply'); g.wait_for_timeout(1600)
    g.evaluate("document.querySelectorAll('.sec').forEach((e,i,a)=>{if(i===a.length-1)e.style.visibility='hidden'});scrollTo({top:document.querySelector('.thanks').getBoundingClientRect().top+scrollY-34,behavior:'instant'})"); g.evaluate("document.querySelector('.thanks .btn').style.opacity=0"); g.wait_for_timeout(300); g.screenshot(path='ekran-hvala3.png'); g.click('text=Change my reply'); g.wait_for_timeout(400); print('vraca se', g.locator('.reply').count()); b.close()
