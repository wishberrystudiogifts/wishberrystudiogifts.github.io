import sys,time
from playwright.sync_api import sync_playwright
A=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']
U='http://127.0.0.1:8931/product/wedding-tuscany-1-2026-12-26/'
HIDE="""const s=document.createElement('style');s.textContent='.wed-demo{visibility:hidden!important}';document.documentElement.appendChild(s)"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A)
    c=b.new_context(viewport={'width':390,'height':774},device_scale_factor=3,is_mobile=True,has_touch=True);g=c.new_page()
    g.goto(U);print(g.evaluate("[...document.querySelectorAll('body *')].filter(e=>/LIVE DEMO/.test(e.textContent)).map(e=>e.tagName+'.'+e.className).slice(-4)"));g.evaluate(HIDE);t=time.time()
    print(g.evaluate("[...document.querySelectorAll('video')].map(v=>[v.className,v.duration,v.currentTime])"))
    for k in range(14): g.screenshot(path=f'shots/k3-{k}-{int((time.time()-t)*1000)}.png')
    c.close()
    c=b.new_context(viewport={'width':1000,'height':684},device_scale_factor=1.8);g=c.new_page();g.goto(U);g.evaluate(HIDE);time.sleep(9)
    try:g.click('.wed-open',position={'x':500,'y':540},timeout=4000)
    except Exception: g.evaluate("document.querySelector('.wed-open').click()")
    g.wait_for_selector('.wed-opened',timeout=60000);time.sleep(4);g.screenshot(path='shots/lap-00.png')
    H=g.evaluate("document.documentElement.scrollHeight");print('visina',H,g.evaluate("[...document.querySelectorAll('[id^=wed-]')].map(e=>[e.id,Math.round(e.getBoundingClientRect().top+scrollY),e.offsetHeight])"))
    for i,y in enumerate((250,400,550,700,900,1100,1300)): g.evaluate(f"scrollTo(0,{y})");time.sleep(2);g.screenshot(path=f'shots/lap-{i+1:02d}-{y}.png')
    b.close()
