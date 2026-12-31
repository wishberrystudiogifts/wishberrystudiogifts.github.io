import sys,base64,io,time,numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
w,h,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=1,has_touch=w<900,is_mobile=w<900);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    F=[];cd=c.new_cdp_session(g)
    def fr(e): F.append((e['metadata']['timestamp'],e['data'])) if len(F)<1500 else None;cd.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
    cd.on('Page.screencastFrame',fr);cd.send('Page.startScreencast',dict(format='jpeg',quality=80,everyNthFrame=1))
    g.goto('http://127.0.0.1:8101/index.html#to=Olivia');g.wait_for_timeout(2500);n0=len(F)
    (g.tap if w<900 else g.click)('.scene',position=dict(x=w/2,y=h*.55))
    for k in range(3): g.wait_for_timeout(500);(g.tap if w<900 else g.click)('.scene',position=dict(x=w/2,y=h*.45),force=True)
    t=time.time()
    while not g.evaluate("document.querySelector('.next').classList.contains('in')") and time.time()-t<60: g.wait_for_timeout(300)
    g.wait_for_timeout(900);cd.send('Page.stopScreencast');b.close()
import os,shutil
shutil.rmtree(out,ignore_errors=True);os.makedirs(out);A=[];ts=[x[0] for x in F]
for k,(q,d) in enumerate(F):
    im=Image.open(io.BytesIO(base64.b64decode(d))).convert('RGB');A.append(np.asarray(im.resize((97,h*97//w)),np.float32))
    if k>=n0-1: im.resize((im.width*420//im.height,420)).save(f'{out}/{k:04d}.jpg',quality=80)
    F[k]=None
print('kadrova',len(A),'pre dodira',n0,'greske',er);L=[a.mean() for a in A];bad=[]
for i in range(1,len(A)-1):
    if A[i].shape!=A[i-1].shape or A[i].shape!=A[i+1].shape: print('velicina',i);continue
    d1=np.abs(A[i]-A[i-1]).mean();d2=np.abs(A[i+1]-A[i]).mean();d3=np.abs(A[i+1]-A[i-1]).mean()
    if min(d1,d2)>1.2 and d3<.6*min(d1,d2): bad.append((i,round(float(d1),1),round(float(d2),1),round(float(d3),1)))
print('treptaji:',bad);print('najveci skokovi',sorted(((round(float(abs(L[i]-L[i-1])),1),i) for i in range(1,len(L))),reverse=True)[:6]);print('trajanje',round(ts[-1]-ts[n0],1),'s')
