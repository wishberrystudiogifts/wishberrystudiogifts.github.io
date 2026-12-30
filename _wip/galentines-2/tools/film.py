from playwright.sync_api import sync_playwright
import subprocess
STEP=1000/30
ADV="""d=>{for(const a of document.getAnimations()){if(!a.__p){a.__p=1;a.pause();a.currentTime=a.currentTime||0}else a.currentTime+=d}}"""
n=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2); g.on('pageerror',lambda e:print('ERR',e))
    g.clock.install(time=1798668000); g.goto('file:///home/claude/gal2/site/index.html'); g.wait_for_timeout(600); g.clock.pause_at(1798668060); g.evaluate('document.fonts.ready')
    def fr(k):
        global n
        for _ in range(k):
            g.clock.run_for(round(STEP*(_+1))-round(STEP*_)); g.evaluate(ADV,STEP); g.screenshot(path=f'fr/{n:04d}.jpg',type='jpeg',quality=93); n+=1
    fr(30); g.mouse.click(195,300)
    while not g.evaluate("document.querySelector('.next').classList.contains('in')") and n<700: fr(10)
    print('ispisano do kadra',n); fr(55)
    H=g.evaluate("document.documentElement.scrollHeight-innerHeight"); T=g.evaluate("[...document.querySelectorAll('.sec')].map(e=>e.getBoundingClientRect().top+scrollY)"); y=0
    for t,hold in((T[0]-40,34),(T[2]-60,34),(T[4]-60,16)):
        for i in range(1,31):
            e=i/30; e=e*e*(3-2*e); g.evaluate('y=>scrollTo({top:y,behavior:"instant"})',y+(min(t,H)-y)*e); fr(1)
        y=min(t,H); fr(hold)
    g.evaluate("[...document.querySelectorAll('.ans button')][0].click()"); fr(50); b.close()
subprocess.run('ffmpeg -y -loglevel error -framerate 30 -i fr/%04d.jpg -c:v libx264 -crf 19 -pix_fmt yuv420p -movflags +faststart "Snimak pozivnice.mp4"',shell=True,check=True); print(n)
