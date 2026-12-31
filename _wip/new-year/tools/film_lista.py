# films from the real page, frame by frame: film_lista.py kadrovi <name> <WxH> <dpr> <folder> | film_lista.py listing <folder> <out.mp4>
import sys,os,base64,json
if sys.argv[1]=='kadrovi':
    from playwright.sync_api import sync_playwright
    exec(open(__file__.replace('film_lista','kadrovi')).read().split('JOBS=')[0]);_,_,k,sz,d,out=sys.argv;w,h=map(int,sz.split('x'));os.makedirs(out,exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        g=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=float(d)).new_page();g.on('pageerror',lambda e:print('ERR',e))
        g.route('**/shared/product-link.js*',lambda r:r.fulfill(content_type='text/javascript',body=open('/home/claude/ny/shared/product-link.js').read()+'\n;ProductLink.guard=function(b){return b};'))
        g.goto(U+'#m='+enc(k));g.wait_for_timeout(3000);g.add_style_tag(content='#controls{display:none!important}');end=g.evaluate('window.__card.end');n=0
        for i in range(18): g.screenshot(path=f'{out}/{n:04d}.jpg',type='jpeg',quality=94);n+=1
        t=0.
        while t<=end+1400: g.evaluate(f'()=>{{window.__card.at({t})}}');g.screenshot(path=f'{out}/{n:04d}.jpg',type='jpeg',quality=94);n+=1;t+=1000/30
        b.close();print(n,'kadrova',end)
else:
    exec(open('/home/claude/ny/_wip/new-year/tools/slike.py').read().split('want=')[0]);import glob,subprocess
    F_=sorted(glob.glob(sys.argv[2]+'/*.jpg'));vw,vh=1440,1080;K='';bw=1180;x,y=760,120
    cv2.imwrite('/tmp/cr.png',np.zeros((1624,780,3),np.uint8));cv2.imwrite('/tmp/be.png',np.full((1624,780,3),255,np.uint8))
    base=stars(bg(523,0,tone=(.86,.955,1.0),gam=1.0),26,5,[(40,40,640,1980),(2060,40,2660,1980)]);B=cv2.resize(tel(base.copy(),'/tmp/cr.png',bw,x,y),(vw,vh),interpolation=cv2.INTER_AREA);X=cv2.resize(tel(base.copy(),'/tmp/be.png',bw,x,y),(vw,vh),interpolation=cv2.INTER_AREA);M=np.clip((X-B)/235.,0,1)
    m=M.mean(2);xs=np.where(m.max(0)>.5)[0];ys=np.where(m.max(1)>.5)[0];x0,x1,y0=xs[0],xs[-1]+1,ys[0];k=(x1-x0)/780.
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{vw}x{vh}','-r','30','-i','-','-vf','format=yuv420p','-c:v','libx264','-crf','19','-movflags','+faststart','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',sys.argv[3]],stdin=subprocess.PIPE)
    for f in F_:
        s=cv2.imread(f).astype(np.float32);s=cv2.warpAffine(s,np.float32([[k,0,x0],[0,k,y0]]),(vw,vh),flags=cv2.INTER_AREA);o=B+M*s;pr.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
        if f==F_[-1]: cv2.imwrite('/tmp/lv.png',np.clip(o,0,255).astype(np.uint8))
    pr.stdin.close();pr.wait();print(len(F_)/30,'s',os.path.getsize(sys.argv[3])//1024,'KB')
