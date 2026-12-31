from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    g=b.new_page(viewport={'width':390,'height':806},device_scale_factor=3); g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(600); g.evaluate('__at(1)'); g.wait_for_timeout(2500)
    g.evaluate("()=>{document.querySelectorAll('.sec')[5].style.visibility='hidden';const I=document.querySelectorAll('.reply input');I[0].value='Olivia';I[1].value='Prosecco and gossip';document.querySelectorAll('.ans button')[0].click();const s=document.querySelectorAll('.sec')[4];scrollTo({top:s.getBoundingClientRect().top+scrollY-60,behavior:'instant'})}"); g.wait_for_timeout(900); g.screenshot(path='ekran-rsvp.png'); b.close()
