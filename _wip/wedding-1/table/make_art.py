"""The envelope, seal, liner and retouched scene for "A Seat at the Long Table". Run: gcc -O3 marble.c -o /tmp/marble -lm; /tmp/marble /tmp/marble.ppm 1536 1024 7; python3 make_art.py
Everything is built from our own generated photos (src/) and the computed marbled paper; no text is baked in except the preview initials (seal-SL)."""
import cv2, numpy as np
from PIL import Image
rng=np.random.default_rng(12); W,H,F=1400,1000,520            # envelope; F = flap height
G=lambda a,s: cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def save(a,n,q=92): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('art/'+n+'.webp',quality=q,method=6)
# 1. scene retouch: only the five specks
sc=cv2.imread('src/scena-u-270103_00001_.png'); m=np.zeros(sc.shape[:2],np.uint8); L=cv2.cvtColor(sc,cv2.COLOR_BGR2GRAY).astype(np.float32); d=G(L,9)-L
for x,y in ((370,1705),(392,1640),(486,1735),(505,1670),(713,1735)):
    w=np.zeros_like(m); w[y-22:y+22,x-22:x+22]=1; m|=((d>9)*w).astype(np.uint8)
m=cv2.dilate(m,np.ones((5,5),np.uint8)); clean=cv2.inpaint(sc,m,4,cv2.INPAINT_TELEA)
noise=(sc.astype(np.float32)-G(sc,1.6)); src=np.roll(noise,(37,29),(0,1)); clean=np.where(m[...,None]>0,np.clip(clean+src,0,255),sc).astype(np.uint8)
cv2.imwrite('art/scena-u.png',clean); print('retouched pixels',int(m.sum()))
# 2. paper: fibre detail of the photo on an even terracotta
p=cv2.resize(cv2.cvtColor(cv2.imread('src/papir-terakota-270303_00001_.png'),cv2.COLOR_BGR2RGB),(1536,1024),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2); det=p/G(p,28); det=1+(det-1)*1.5
def paper(h,w,ox=0,oy=0,flip=False,col=(172,90,60)):
    t=np.roll(det,(oy,ox),(0,1)); t=t[::-1] if flip else t; t=np.tile(t,(1,1))[:h,:w]; slow=1+.03*(G(rng.standard_normal((h//8+1,w//8+1)),6)*20); slow=cv2.resize(np.clip(slow,.982,1.018),(w,h),interpolation=cv2.INTER_CUBIC)
    return np.array(col,np.float32)*(t*slow)[...,None]
# geometry helpers: polygon -> soft mask; deckle = torn edge
def mask(poly,h=H,w=W):
    a=np.zeros((h,w),np.uint8); cv2.fillPoly(a,[np.round(np.array(poly)*16).astype(np.int32)],255,cv2.LINE_AA,4); return a.astype(np.float32)/255
def curve(pts,n=60):                                              # Catmull-Rom through points
    P=[pts[0]]+list(pts)+[pts[-1]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,e=[np.array(q,float) for q in P[i-1:i+3]]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3))
    return o+[np.array(pts[-1],float)]
def deckle(line,amp,seed):
    r=np.random.default_rng(seed); L=np.array(line); s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; u=np.arange(0,s[-1],2.0); Q=np.c_[np.interp(u,s,L[:,0]),np.interp(u,s,L[:,1])]
    k=r.standard_normal(len(u)); f=lambda w:np.convolve(np.pad(k,60,'wrap'),np.hanning(w)/np.hanning(w).sum(),'same')[60:-60]; z=f(41)*3.2+f(13)*1.1+f(5)*.35
    T=np.gradient(Q,axis=0); T/=np.hypot(*T.T)[:,None]; return list(Q+np.c_[-T[:,1],T[:,0]]*(z*amp)[:,None])
def rgba(c,a): return np.dstack([np.clip(c,0,255),np.clip(a,0,1)*255])
rr=14; body=np.zeros((H,W),np.uint8); cv2.rectangle(body,(rr,0),(W-rr-1,H-1),255,-1); cv2.rectangle(body,(0,rr),(W-1,H-rr-1),255,-1)
for x in (rr,W-rr-1):
    for y in (rr,H-rr-1): cv2.circle(body,(x,y),rr,255,-1,cv2.LINE_AA)
body=body.astype(np.float32)/255
# 28 Dec: the outline is hand-cut paper (tiny wander, softer corners); the light says the envelope is filled (a letter inside) and lies / is held under an evening sky
def outline(rad,amp,seed):
    P=[]
    for cx,cy,a0 in ((W-rad,rad,-90),(W-rad,H-rad,0),(rad,H-rad,90),(rad,rad,180)): P+=[(cx+rad*np.cos(np.radians(a0+q)),cy+rad*np.sin(np.radians(a0+q))) for q in range(0,91,9)]
    L=np.array(P+[P[0]],float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; u=np.arange(0,s[-1],4.0); Q=np.c_[np.interp(u,s,L[:,0]),np.interp(u,s,L[:,1])]; r=np.random.default_rng(seed)
    g=lambda w,n:np.convolve(np.pad(r.standard_normal(n),400,'wrap'),np.hanning(w)/np.sqrt((np.hanning(w)**2).sum()),'same')[400:-400]; z=1.5*g(301,len(u))+.8*g(61,len(u))+.25*g(9,len(u)); c=np.array([W/2,H/2]); d=Q-c; d/=np.hypot(*d.T)[:,None]; return Q-d*(np.abs(z)*amp+1.2)[:,None]
body=mask(outline(20,1.0,41))
_y,_x=np.mgrid[0:H,0:W].astype(np.float32); _d=np.clip(np.minimum(np.minimum(_x,W-_x),np.minimum(_y,H-_y)),0,170)/170; _h=40*(_d*_d*(3-2*_d))+cv2.resize(G(np.random.default_rng(77).standard_normal((H//10,W//10)),13)*13*9,(W,H),interpolation=cv2.INTER_CUBIC)
_h=G(_h,9); _gy,_gx=np.gradient(_h); LIGHT=np.clip(1+.50*(.34*_gx+.80*_gy),.76,1.13)*(1.03-.13*_y/H)*(1+.03*np.exp(-((_x-W*.46)/420)**2-(_y/330)**2))
LIGHT=LIGHT*(1+.12*np.exp(-_y/4))*(1-.30*np.exp(-(H-_y)/5)); WARM=1+np.stack([.006*(1-_y/H),.004*(1-_y/H),-.012*(1-_y/H)],2)
def lit(c,y0=0): h=c.shape[0]; return c*LIGHT[y0:y0+h,:,None]*WARM[y0:y0+h]
# 3. flap outline (closed, pointing down): slightly curved sides, soft tip, torn edge
th=np.linspace(0,np.pi/2,14); half=[(700-700*np.cos(t)**.92,500*np.sin(t)**.86) for t in th]; half[0]=(0,0); half[-1]=(700,500); right=[(W-x,y) for x,y in half[::-1]]   # one round arch, like the rose arch of the scene
edge=curve(half)+curve(right)[1:]; tornF=deckle(edge,1.7,3); flap=mask([(0,-6)]+tornF+[(W,-6)],F); inner=G(flap,3.2)
rim=np.clip((flap-np.clip((G(flap,2.6)-.62)/.3,0,1)),0,1)            # exposed lighter core along the torn edge
fib=np.clip(.75+G(rng.standard_normal((F,W)),1.2)*1.3,.35,1.2); rim=np.clip(rim*fib,0,1)
yy,xx=np.mgrid[0:F,0:W].astype(np.float32)
c=paper(F,W,300,90)*(1.05-.07*yy/F)[...,None]; bev=(G(flap,5)-G(flap,1.2)); c=c*(1+.0*bev[...,None]); c=c*(1-rim[...,None]*.85)+np.array([226,168,138])*rim[...,None]*.85
fold=np.exp(-(yy/9)**2)*.06; c=c*(1+fold[...,None]); lip=np.clip(G(1-flap,16),0,1)*flap; c=c*(1+.13*lip[...,None]); c=lit(c); save(rgba(c,flap*body[:F]),'env-flap')   # the free edge of the flap curls up a little and catches the light
# 4. flap from inside, opened up (mirrored): marbled liner inset, terracotta margin
fi=flap[::-1]; m2=cv2.cvtColor(cv2.imread('/tmp/marble.ppm'),cv2.COLOR_BGR2RGB).astype(np.float32)*det[...,None]**.7
d_in=cv2.distanceTransform((cv2.copyMakeBorder(flap,40,1,1,1,cv2.BORDER_REPLICATE)>.5).astype(np.uint8),cv2.DIST_L2,5)[40:-1,1:-1]
lin=np.minimum(np.clip((d_in-44)/1.6+.5,0,1),np.clip((np.minimum(xx,W-1-xx)-44)/1.6+.5,0,1))[::-1]; inn=paper(F,W,700,400,col=(186,102,70))
sl=np.clip(G(lin,4)-lin,0,1)*.45; c=inn*(1-sl[...,None]); c=c*(1-lin[...,None])+m2[40:40+F,60:60+W]*lin[...,None]
hl=np.clip(lin-np.roll(lin,(2,2),(0,1)),0,1); c=c+hl[...,None]*26; ri=rim[::-1]; c=c*(1-ri[...,None]*.8)+np.array([226,168,138])*ri[...,None]*.8; c=c*(1-.16*np.exp(-((F-yy)/60)**2))[...,None]*(1.05-.14*np.abs(yy/F-.45))[...,None]*(1-.10*((xx-W/2)/(W/2))**2)[...,None]; fi=fi*np.clip((np.minimum(xx,W-xx)-1.5)/1.5,0,1); save(rgba(c,fi),'env-flapin')
# 5. inside back (seen behind the card)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); li=np.clip(np.minimum(xx,W-xx)/1.6-26,0,1); m3=cv2.resize(m2,(W,int(W/1.5)))[:H]; m3=np.vstack([m3,m3[::-1]])[:H]
c=paper(H,W,200,700,col=(186,102,70)); c=c*(1-li[...,None])+m3*li[...,None]; c=c*(np.clip(.60+.24*np.exp(-yy/260),0,1))[...,None]; save(rgba(c,body),'env-back')
# 6. pocket: two side flaps, then the bottom flap on top of them
def side(x0,s,off): return mask([(x0,-4),(x0,H+4)]+[(abs(x0-x),y) for x,y in [(600,560),(560,506),(20,24)]])
lf=mask(curve([(0,0),(24,22),(300,262),(560,486),(640,540)])+[(690,560),(690,620),(0,H)]); rf=lf[:,::-1]
bot=deckle(curve([(0,H-4),(40,H-44),(330,742),(600,520),(660,482),(700,472)])+[(W-x,y) for x,y in curve([(0,H-4),(40,H-44),(330,742),(600,520),(660,482),(700,472)])[::-1]][1:],1.0,8); bf=mask(bot+[(W,H),(0,H)])
al=np.maximum(np.maximum(lf,rf),bf)*body; base=paper(H,W,500,300)
c=base*(1.0-.03*(yy/H))[...,None]
def drop(under,top,s,dx,dy,k):                                       # soft shadow of `top` onto what is under it
    sh=G(np.roll(top,(dy,dx),(0,1)),s)*(1-top); return under*(1-k*sh)[...,None]
c=drop(c,rf,5,-2,2,.22); r2=paper(H,W,40,820)*(.985); c=c*(1-rf[...,None])+r2*rf[...,None]; l2=paper(H,W,980,140)*1.0; vis=lf*(xx<W/2)
c=c*(1-vis[...,None])+l2*vis[...,None]; c=drop(c,bf,3,0,-1,.55); c=drop(c,bf,14,0,-5,.38)
b2=paper(H,W,830,510)*(1.035-.05*np.clip((yy-480)/520,0,1))[...,None]; rb=np.clip(bf-np.clip((G(bf,2.2)-.62)/.3,0,1),0,1)*(yy<H-30)*np.clip(.75+G(rng.standard_normal((H,W)),1.2)*1.3,.3,1.2)
b2=b2*(1-rb[...,None]*.62)+np.array([222,160,130])*rb[...,None]*.62; c=c*(1-bf[...,None])+b2*bf[...,None]
c=lit(c); lipk=np.clip(np.clip(al-np.roll(al,(3,0),(0,1)),0,1),0,1); c=c+lipk[...,None]*np.array([34,26,20]); pocket=c; pal=al
ao=np.clip(.50*G(al,5)+.34*G(al,17),0,1)*(1-al)*body*np.clip((_y-14)/60,0,1); A=al+ao*(1-al); cc=(c*al[...,None]+np.array([34,14,8])*(ao*(1-al))[...,None])/np.maximum(A,1e-3)[...,None]; save(rgba(cc,A),'env-pocket')   # the soft dark line where the pocket meets the letter
# 7. seal: cut from the photo, drop on the lower rim removed, colour a touch warmer; crack halves
s=cv2.imread('src/pecat-prazan-270201_00001_.png'); mm=np.zeros(s.shape[:2],np.uint8); cv2.circle(mm,(568,828),13,255,-1); s=cv2.inpaint(s,mm,5,cv2.INPAINT_TELEA)
lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(np.float32); g=np.full(s.shape[:2],cv2.GC_PR_BGD,np.uint8); warm=lab[...,2]-128
g[warm>11]=cv2.GC_PR_FGD; g[cv2.erode((warm>16).astype(np.uint8),np.ones((9,9)))>0]=cv2.GC_FGD; g[lab[...,0]<158]=cv2.GC_BGD; g[:60]=g[-60:]=0; g[:,:60]=0; g[:,-60:]=0
b=np.zeros((1,65)); f=np.zeros((1,65)); cv2.grabCut(s,g,None,b,f,6,cv2.GC_INIT_WITH_MASK); fg=((g==1)|(g==3)).astype(np.uint8)
ct,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); k=max(ct,key=cv2.contourArea)[:,0].astype(np.float32); n=len(k); ker=np.hanning(41)/np.hanning(41).sum()
k=np.stack([np.convolve(np.pad(k[:,i],40,'wrap'),ker,'same')[40:-40] for i in (0,1)],1); ctr=k.mean(0); k=ctr+(k-ctr)*.99; sm=mask(k,*s.shape[:2]); print('seal contour',n,'centre',ctr)
x0,y0=k.min(0).astype(int)-6; x1,y1=k.max(0).astype(int)+6; seal=cv2.cvtColor(s,cv2.COLOR_BGR2RGB).astype(np.float32)[y0:y1,x0:x1]; sa=sm[y0:y1,x0:x1]
lum=seal.mean(2,keepdims=True); face=np.median(lum[(np.hypot(*(np.mgrid[0:y1-y0,0:x1-x0]-np.array([518-y0,530-x0])[:,None,None]))<120)]); tl=np.clip(lum/face,0,1.35)[...,0]
tone=np.stack([np.interp(tl,[0,.55,.8,1,1.12,1.35],v) for v in ([176,190,212,228,243,252],[158,174,200,217,234,246],[126,146,174,194,215,232])],2); seal=.8*tone+.2*np.clip(seal*(228/face),0,255); save(rgba(seal,sa),'seal',95); sh,sw=sa.shape
bk=G(seal.mean(2),14); bk=bk/bk.mean(); tex=1+.022*G(rng.standard_normal((sh,sw)),3)*6+.03*G(rng.standard_normal((sh,sw)),22)*36; e1=np.clip((G(sa,7)-.5)/.5,0,1); e2=np.clip((G(sa,26)-.5)/.5,0,1); vy=np.linspace(0,1,sh)[:,None]; back=np.array([226,212,184],np.float32)*(tex*(.70+.20*e1+.12*e2)*(.93+.10*vy))[...,None]; save(rgba(back[::-1],sa[::-1]),'sealback',92)   # the back of the wax: seen past the tip of the open flap
print('seal size',sw,sh)

# 8. preview initials pressed into the wax (on the page they are live text)
from fontTools.ttLib import TTFont
from PIL import ImageDraw, ImageFont
f=TTFont('../../../product/wedding-tuscany-1-2026-12-26/fonts/della-respira-latin-400-normal.woff2'); f.flavor=None; f.save('/tmp/dr.ttf')
cx,cy=int(530-x0),int(518-y0); im=Image.new('L',(sw,sh),0); ImageDraw.Draw(im).text((cx,cy),'S\u00b7L',font=ImageFont.truetype('/tmp/dr.ttf',245),fill=255,anchor='mm')
h=G(np.asarray(im),2.4)/255; e=np.clip((np.roll(h,(-4,-3),(0,1))-h),-1,1); q=seal*(1-.22*h)[...,None]; q=q-np.clip(-e,0,1)[...,None]*0+np.clip(np.roll(h,(5,4),(0,1))-h,0,1)[...,None]*30-np.clip(h-np.roll(h,(6,5),(0,1)),0,1)[...,None]*np.array([92,104,112]); save(rgba(q,sa),'seal-SL',95)
# 9. closed envelope, flat, for the table (own soft shadows included)
fl=cv2.cvtColor(cv2.imread('art/env-flap.webp',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32); fa=np.zeros((H,W),np.float32); fa[:F]=fl[...,3]/255; fc=np.zeros((H,W,3),np.float32); fc[:F]=fl[...,:3]
bk=cv2.cvtColor(cv2.imread('art/env-back.webp',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32); c=bk[...,:3]*(1-pal[...,None])+pocket*pal[...,None]
c=drop(c,fa,3,0,2,.6); c=drop(c,fa,16,0,8,.42); c=c*(1-fa[...,None])+fc*fa[...,None]
for name in ('seal','seal-SL'):
    z=cv2.cvtColor(cv2.imread('art/'+name+'.webp',-1),cv2.COLOR_BGRA2RGBA); sz=310; z=cv2.resize(z,(sz,int(sz*sh/sw)),interpolation=cv2.INTER_AREA).astype(np.float32); X,Y=700-sz//2,500-z.shape[0]//2+14
    a=np.zeros((H,W),np.float32); a[Y:Y+z.shape[0],X:X+sz]=z[...,3]/255; o=drop(drop(c,a,3,2,3,.55),a,9,6,6,.42); zc=np.zeros((H,W,3),np.float32); zc[Y:Y+z.shape[0],X:X+sz]=z[...,:3]; o=o*(1-a[...,None])+zc*a[...,None]; save(rgba(o,body),'closed'+name[4:],94)
