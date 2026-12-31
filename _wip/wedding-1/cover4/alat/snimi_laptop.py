import time
from playwright.sync_api import sync_playwright
A=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A);c=b.new_context(viewport={'width':920,'height':630},device_scale_factor=2);g=c.new_page()
    g.goto('http://127.0.0.1:8931/product/wedding-tuscany-1-2026-12-26/');g.add_style_tag(content='.wed-demo{visibility:hidden!important}');time.sleep(9)
    g.evaluate("document.querySelector('.wed-open').click()");g.wait_for_selector('.wed-opened',timeout=60000);time.sleep(3)
    y=g.evaluate("(()=>{const q=s=>{const e=document.querySelector(s);const r=e.getBoundingClientRect();return [Math.round(r.top+scrollY),Math.round(r.bottom+scrollY)]};const rb=[...document.querySelectorAll('button,a')].filter(e=>e.textContent.trim()=='RSVP')[0].getBoundingClientRect();return [q('#wed-photo'),rb.top+scrollY,rb.bottom+scrollY]})()");print(y)
    for i,s in enumerate((y[1]-14,y[0][1]-616,y[0][0]-60)): g.evaluate(f"scrollTo(0,{s})");time.sleep(2.5);g.screenshot(path=f'shots/w920-{i}.png')
    b.close()
