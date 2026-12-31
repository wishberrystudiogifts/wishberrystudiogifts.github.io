import sys,time,os
from playwright.sync_api import sync_playwright
WANT=set(eval(open('/tmp/k7/want').read()));w,h,d,dur,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];os.makedirs(out,exist_ok=True)
JS="""(()=>{let T=0,Q=[],M=[],id=1,on=0;const rs=window.setTimeout.bind(window),ra=window.requestAnimationFrame.bind(window),rc=window.clearTimeout.bind(window);
window.requestAnimationFrame=f=>on?(Q.push(f),id++):ra(f);window.setTimeout=(f,ms,...a)=>on?(M.push({f,t:T+(ms||0),i:++id}),id):rs(f,ms,...a);window.clearTimeout=i=>{M=M.filter(m=>m.i!==i);rc(i)};
window.__on=()=>{on=1};const S=new Map();
window.__step=ms=>{T+=ms;const due=M.filter(m=>m.t<=T).sort((a,b)=>a.t-b.t);M=M.filter(m=>m.t>T);due.forEach(m=>m.f());const q=Q;Q=[];q.forEach(f=>f(T));document.body&&document.body.offsetWidth;
 document.getAnimations().forEach(a=>{if(!S.has(a)){S.set(a,T);a.pause()}const e=a.effect.getComputedTiming().endTime,c=T-S.get(a);if(c>=e){try{a.finish()}catch(x){a.currentTime=e}}else a.currentTime=c});return T}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=d);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.add_init_script(JS)
    g.goto('http://127.0.0.1:8101/index.html');g.wait_for_timeout(3500);g.evaluate('__on()');t0=time.time();n=int(dur*30);i0=int(sys.argv[6]) if len(sys.argv)>6 else 0
    for i in range(n):
        if i==14: g.evaluate("document.querySelector('.scene').click()")
        g.evaluate('__step(16.667)');g.evaluate('__step(16.667)')
        if i in WANT: g.screenshot(path=f'{out}/{i:04d}.png')
        if i in(5,40): print(i,round(time.time()-t0,1),flush=True)
    b.close();print('gotovo',n,round(time.time()-t0))
