import asyncio, os, sys
from playwright.async_api import async_playwright
A='file:///home/claude/wishberrystudiogifts.github.io/product/christmas-card-1-2026-11-27/assets/'
N='file:///home/claude/naslovna/'
V = sys.argv[1] if len(sys.argv)>1 else 'a'
k=900/1728
LIT=[[620,558,585,52],[321,481,1087,132],[1049,363,205,127],[259,143,1059,208],[532,62,936,157],[212,0,502,190]]
lit=''.join('<img class="ab" src="%slit-land-%d.webp" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx">'%(A,i+1,x*k,y*k,w*k,h*k) for i,(x,y,w,h) in enumerate(LIT))
# envelope geometry (css px)
EW=262; EH=round(EW*1290/936); EX=246; EB=772; ET=EB-EH
CW=round(EW*297/312); CH=round(CW*1260/900); CX=EX+(EW-CW)//2
CT=ET-292   # how far the card is out
FH=round(EW*545/936)
env=('<div class="ab" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(-4deg);transform-origin:50%% 100%%">'%(EX,ET-FH,EW,EH+FH) +
     # contact shadow on the sill
     '<div class="ab" style="left:-4%%;right:-6%%;bottom:-10px;height:40px;background:rgba(20,10,4,.55);filter:blur(12px);border-radius:50%%"></div>' +
     '<img class="ab" src="%sflapin-up.png" style="left:0;top:%dpx;width:%dpx;filter:drop-shadow(0 -3px 5px rgba(0,0,0,.25))">'%(N,FH-round(EW*545/936)+2,EW) +
     '<img class="ab" src="%senv-back.webp" style="left:0;top:%dpx;width:%dpx">'%(A,FH,EW) +
     '<img class="ab card" src="%sfront.jpg" style="left:%dpx;top:%dpx;width:%dpx">'%(A,(EW-CW)//2,CT-(ET-FH),CW) +
     '<img class="ab" src="%senv-pocket.webp" style="left:0;top:%dpx;width:%dpx;filter:drop-shadow(0 -2px 3px rgba(0,0,0,.18))">'%(A,FH,EW) +
     '<div class="ab" style="left:0;top:%dpx;width:%dpx;height:%dpx;-webkit-mask:url(%senv-pocket.webp) 0 0/100%% 100%%;background:linear-gradient(160deg,rgba(255,226,170,.16) 0%%,rgba(255,226,170,0) 40%%,rgba(40,20,5,.22) 100%%)"></div>'%(FH,EW,EH,A) +
     '</div>')
seal='<img class="ab" src="%sseal.png" style="left:150px;top:560px;width:104px;transform:rotate(-16deg);filter:drop-shadow(3px 6px 6px rgba(0,0,0,.5))">'%N
PW=236; PH=round(PW*386/178)
phone='<div class="phone" style="left:598px;top:%dpx;width:%dpx;height:%dpx;transform:rotate(4deg)"><img src="%sscreen-msg.jpg"></div>'%(675-PH-58,PW,PH,N)
html='''<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#2a1d14}
.ab{position:absolute;display:block}
.card{box-shadow:0 10px 22px rgba(0,0,0,.45)}
.phone{position:absolute;border-radius:28px;background:#15181a;padding:7px;box-shadow:0 22px 40px rgba(0,0,0,.5),0 4px 10px rgba(0,0,0,.35)}
.phone img{width:100%%;height:100%%;object-fit:cover;object-position:top;border-radius:22px;display:block}
</style><div class="s">
<div class="ab" style="inset:-8px;filter:blur(%spx)"><div class="ab" style="left:8px;top:8px;width:900px;height:675px"><img class="ab" src="%sbg-land.jpg" style="width:900px;height:675px">%s</div></div>
<div class="ab" style="inset:0;background:radial-gradient(ellipse at 42%% 55%%,rgba(10,6,3,0) 42%%,rgba(10,6,3,.42))"></div>
%s%s%s</div>'''%('1.2',A,lit,env,seal,phone)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width':900,'height':675}, device_scale_factor=3)
        pg = await ctx.new_page(); fn='/tmp/cover_%s.html'%V; open(fn,'w').write(html)
        await pg.goto('file://'+fn); await pg.wait_for_timeout(600)
        miss = await pg.evaluate("[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)")
        if miss: print('MISSING',miss)
        await pg.screenshot(path='/tmp/cover.png'); await b.close()
    from PIL import Image
    im=Image.open('/tmp/cover.png').convert('RGB'); im.save('cover-%s.jpg'%V,quality=92)
    t=im.resize((253,190),Image.LANCZOS); t.save('cover-%s-thumb.png'%V)
    im.resize((1200,900),Image.LANCZOS).save('cover-%s-1200.jpg'%V,quality=88)
asyncio.run(main())
