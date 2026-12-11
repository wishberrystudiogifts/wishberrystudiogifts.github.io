import asyncio, base64, json, sys
from playwright.async_api import async_playwright
def enc(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
H = enc({"t":"Sophie","m":"Happy birthday to my favorite person! Wishing you a year full of cake, laughter and every little thing that makes you smile.","s":"Love always, Mia"})
W,Hh,DPR,PFX = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
TIMES=[float(x) for x in sys.argv[5].split(',')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        mob = W < 700
        ctx = await b.new_context(viewport={'width':W,'height':Hh}, device_scale_factor=DPR, is_mobile=mob, has_touch=mob)
        pg = await ctx.new_page()
        await pg.route('**/shared/product-link.js*', lambda r: r.fulfill(body='window.ProductLink={recipientPage:function(){},guard:function(f){return f;}};', content_type='application/javascript'))
        await pg.route('**/shared/keys.js*', lambda r: r.fulfill(body='', content_type='application/javascript'))
        await pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#controls,.hint{display:none!important}';document.head.appendChild(s)})")
        await pg.goto('http://localhost:8765/product/birthday-card-1-2026-11-27/index.html#m=%s&autoplay=1' % H)
        t0 = await pg.evaluate('performance.now()')
        for t in TIMES:
            now = (await pg.evaluate('performance.now()') - t0)/1000
            if t > now: await pg.wait_for_timeout(int((t-now)*1000))
            await pg.screenshot(path='%s-%04.1f.png' % (PFX, t))
        await b.close()
asyncio.run(main())
