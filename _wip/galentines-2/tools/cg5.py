from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    g=b.new_page(viewport={'width':390,'height':819},device_scale_factor=3.3); g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(600); g.evaluate('__at(1)'); g.wait_for_timeout(2500)
    g.evaluate("""()=>{document.querySelectorAll('.next,.strip,.kiss').forEach(e=>e.style.display='none');var s=document.querySelector('.stick');s.style.transition='none';s.style.opacity=1;s.style.transform='translate(735px,'+(1490)+'px) scale(1.24) rotate(-4deg)'}"""); g.wait_for_timeout(300); g.screenshot(path='ekran-d42.png'); b.close()
import cv2,numpy as np
a=cv2.imread('ekran-d42.png'); n=132; top=cv2.GaussianBlur(a[:6].mean(0,keepdims=True),(61,1),0); t=np.repeat(top,n,0)+np.random.default_rng(1).normal(0,1.2,(n,a.shape[1],1)); t=t*np.linspace(.93,1,n)[:,None,None]
cv2.imwrite('ekran-d42.png',np.vstack([np.clip(t,0,255).astype(np.uint8),a]))
