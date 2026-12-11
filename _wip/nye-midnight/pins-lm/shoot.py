import asyncio, base64, json, sys
from playwright.async_api import async_playwright
def enc(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
D = {"t":"New Year’s Eve Party","h":"Emma & Jack","d":"2026-12-31","tm":"21:00","p":"The Loft, 12 Harbor Street","n":"Black tie optional. Champagne at midnight","r":"Emma","rd":"2026-12-28","c":"+1 555 014 2233"}
U = 'http://localhost:8765/product/new-years-eve-invitation-1-2026-11-27/index.html#'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def setup(ctx):
            pg = await ctx.new_page()
            await pg.route('**/shared/product-link.js*', lambda r: r.fulfill(body='window.ProductLink={recipientPage:function(){},guard:function(f){return f;}};', content_type='application/javascript'))
            await pg.route('**/shared/keys.js*', lambda r: r.fulfill(body='', content_type='application/javascript'))
            await pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='.hint{display:none!important}';document.head.appendChild(s)})")
            return pg
        for v in 'abc':
            ctx = await b.new_context(viewport={'width':480,'height':672}, device_scale_factor=3)
            pg = await setup(ctx)
            await pg.goto(U + 'm=%s&view=face' % enc(dict(D, v=v)))
            await pg.wait_for_timeout(2500)
            await pg.screenshot(path='shots/face-%s.png' % v, omit_background=True)
            await ctx.close()
        for v in 'abc':
            ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3, is_mobile=True, has_touch=True)
            pg = await setup(ctx)
            await pg.goto(U + 'm=%s&autoplay=1' % enc(dict(D, v=v)))
            t0 = await pg.evaluate('performance.now()')
            for t in [3.0, 9.0, 13.0]:
                now = (await pg.evaluate('performance.now()') - t0)/1000
                if t > now: await pg.wait_for_timeout(int((t-now)*1000))
                await pg.screenshot(path='shots/phone-%s-%04.1f.png' % (v, t))
            await ctx.close()
        await b.close()
asyncio.run(main())
