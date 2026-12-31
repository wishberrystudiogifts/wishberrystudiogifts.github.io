from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    # telefon: ekran u trenutku kad karmin zavrsava "Galentine?"
    g=b.new_page(viewport={'width':390,'height':859},device_scale_factor=3.3); g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(700)
    g.evaluate("""()=>{D=0;}"""); 
    g.evaluate('__at(1)'); g.wait_for_timeout(2500); g.evaluate("document.querySelectorAll('.next,.stick').forEach(e=>e.style.display='none')"); g.screenshot(path='ekran-d20.png')
    # samo ogledalo, siroko, bez ispisa (podloga za verziju bez telefona)
    b.close()
