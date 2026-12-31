# listing pictures of the New Year card from real frames of the page (kadrovi.py): slike.py [1 2 3 ...]
exec(open('/home/claude/ny/_wip/new-year/tools/tel.py').read())
import sys,os,subprocess
K='/home/claude/ny/_wip/new-year/out/kadrovi/';T='/home/claude/ny/_wip/new-year/tools/tmp/';os.makedirs(T,exist_ok=True);O='/home/claude/ny/_wip/new-year/out/listing/'
def gold(F):  # rose gold rim -> champagne gold
    l=F.mean(2,keepdims=True);s=np.clip((F.max(2,keepdims=True)-F.min(2,keepdims=True)-14)/30,0,1)*(F[...,2:3]>F[...,0:1]);return F*(1-s)+np.clip(l*np.array([.66,.93,1.10]),0,255)*s
def tel(o,png,bw,x,y):
    F,A=phone(K+png,bw);h,w=A.shape;e=np.ones((h,w),np.float32);m=int(bw*.052);e[m:-m,m:-m]=0;F=gold(F)*e[...,None]+F*(1-e[...,None]);return put(o,F,A,x,y)
def stars(o,n,seed,free=None):
    r=np.random.default_rng(seed);k=0
    while k<n:
        x,y=r.uniform(60,W-60),r.uniform(60,H-60)
        if free and not any(a<=x<=c and b<=y<=d for a,b,c,d in free): continue
        o=star(o,x,y,r.uniform(17,40),r.uniform(0,6));k+=1
    return o
def out(o,n): cv2.imwrite(T+f'b{n}.png',np.clip(o,0,255).astype(np.uint8))
want=[int(a) for a in sys.argv[1:]] or [1,2,3,4,5,6,7]
def html(n,body): open(T+f's{n}.html','w').write(f'<!doctype html><meta charset=utf-8><link rel=stylesheet href=../okvir.css><body><img class=b src=b{n}.png>{body}')
S='390x812';W1,W2=os.environ.get('W1','2600'),os.environ.get('W2','4400')
if 1 in want:   # cover: two big phones on champagne satin
    o=bg(523,0,tone=(.86,.955,1.0),gam=1.0);o=stars(o,22,5,[(40,40,480,1980),(2240,40,2660,1980)]);o=tel(o,f'mia-{W2}-{S}.png',1070,270,452);o=tel(o,f'mia-end-{S}.png',1070,1362,452);out(o,1)
    html(1,'<h1 style="top:20px;font-size:122px;color:#3a270b">New Year Card</h1><p style="top:150px;font:600 53px/1 f;color:#4a3312">Animated ecard with their name</p>')
if 2 in want:   # three moments
    o=bg(522,0,tone=(.86,.955,1.0),gam=1.05);o=stars(o,14,3,[(60,1500,2640,1980),(60,300,2640,900)])
    for i,(f,y) in enumerate(((f'mia-idle-{S}.png',470),(f'mia-{W1}-{S}.png',330),(f'mia-end-{S}.png',470))): o=tel(o,f,790,105+i*850,y)
    out(o,2);html(2,'<h1 style="top:34px;font-size:80px">They tap. The sparkler writes.</h1>')
if 3 in want:   # different names
    o=bg(523,1,tone=(.86,.955,1.0),gam=1.05);o=stars(o,14,8,[(60,1500,2640,1980),(60,300,2640,900)])
    for i,(f,y) in enumerate(((f'baka-end-{S}.png',330),(f'mia-end-{S}.png',470),(f'mama-end-{S}.png',330))): o=tel(o,f,790,105+i*850,y)
    out(o,3);html(3,'<h1 style="top:28px;font-size:80px">One purchase, a card for everyone</h1>')
if 4 in want:   # one frame, very close
    I=cv2.imread(K+f'mia-{W1}-760x570.png') if os.path.exists(K+f'mia-{W1}-760x570.png') else None
    s=cv2.imread(K+f'mia-4100-{S}.png');h,w=s.shape[:2];c=s[int(h*.035):int(h*.035)+int(w*.75)];o=cv2.resize(c,(2700,2025),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);out(o,4);html(4,'')
if 5 in want:   # how
    o=bg(522,1,tone=(.86,.955,1.0),gam=1.05);i=cv2.imread(K+'forma.png');i=cv2.copyMakeBorder(i[:-120],120,0,0,0,cv2.BORDER_CONSTANT,value=(238,247,251));cv2.imwrite(K+'forma2.png',i);o=tel(o,'forma2.png',900,1480,250);out(o,5)
    html(5,'''<h1 style="top:70px;left:70px;right:auto;text-align:left;font-size:92px;width:640px">Ready in about a minute</h1><div style="position:absolute;left:70px;top:340px;width:640px;font:400 42px/1.28 f">
    <div style="display:flex;gap:22px;margin-bottom:30px"><b style="font:400 66px/1 g;color:#8a6420;width:44px">1</b><span>Open your page with your Etsy order number</span></div><div style="display:flex;gap:22px;margin-bottom:30px"><b style="font:400 66px/1 g;color:#8a6420;width:44px">2</b><span>Type a name, your message and how you sign it</span></div><div style="display:flex;gap:22px;margin-bottom:44px"><b style="font:400 66px/1 g;color:#8a6420;width:44px">3</b><span>Send the link by text, WhatsApp or email</span></div>
    <div style="font:600 38px/1.3 f">No Canva, no app, no account</div></div>''')
if 6 in want:   # what you get
    o=bg(523,0,tone=(.86,.955,1.0),gam=1.05);o=tel(o,f'mia-end-{S}.png',640,150,560);o=tel(o,f'bez-end-{S}.png',640,860,560);c=cv2.imread(K+'print.png').astype(np.float32);c=cv2.resize(c,(960,1344),interpolation=cv2.INTER_AREA);A=np.ones(c.shape[:2],np.float32);o=put(o,c,A,1590,600);out(o,6)
    L='position:absolute;text-align:center;font:400 31px/1.25 f;top:'
    html(6,f'<h1 style="top:40px;font-size:88px">What you get</h1><div style="{L}186px;left:50px;width:370px"><b>With a name:</b><br>animated card, up to 100</div><div style="{L}186px;left:425px;width:330px"><b>No name:</b><br>video and picture</div><div style="{L}186px;left:780px;width:510px"><b>No name:</b><br>5x7 to print at home, Letter and A4</div>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport=dict(width=1350,height=1012),device_scale_factor=2)
    for n in want:
        if n>6: continue
        g.goto('file://'+T+f's{n}.html');g.wait_for_timeout(400);g.evaluate('document.fonts.ready');g.screenshot(path=T+f'o{n}.png');i=cv2.imread(T+f'o{n}.png');i=cv2.copyMakeBorder(i,0,2025-i.shape[0],0,0,cv2.BORDER_REPLICATE);cv2.imwrite(O+f'{n:02d}.jpg',i,[1,91]);print(n,os.path.getsize(O+f'{n:02d}.jpg')//1024)
    b.close()
