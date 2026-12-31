"""S-koverta-na-stolu-311711 without the envelope: bezel, hinge, keyboard and palm rest rebuilt from the visible parts of the same laptop."""
import cv2, numpy as np
im=cv2.imread('S711.png').astype(np.float32);h,w=im.shape[:2];K=3
OX,OY,WX,HX=560,640,900,430
src=cv2.resize(im[OY:OY+HX,OX:OX+WX],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC);H,W=src.shape[:2]
s=K/1.5   # z (1.5x) -> K
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);zx,zy=xx/s,yy/s
L=lambda x,x0,y0,x1,y1:y0+(x-x0)*(y1-y0)/(x1-x0)
scr=lambda x:L(x,312,262,1392,366)          # screen bottom
kt=lambda x:L(x,200,330,1335,425)           # keyboard top
kb=lambda x:np.interp(x,[0,100,560,800,1235,1400],[383,394,448.5,471,506,519])           # keyboard bottom
fe=lambda x:L(x,375,531,1200,630)           # front edge of the deck
def samp(zx_,zy_): return cv2.remap(src,(zx_*s).astype(np.float32),(zy_*s).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
out=src.copy()
# 1 bezel + hinge
v=(zy-scr(zx))/(kt(zx)-scr(zx));def_=[]
a=samp(np.full_like(zx,0)+500+((zx*7)%60)*0+ (zx-500)*0.06, scr(500+(zx-500)*.06)+v*(kt(500+(zx-500)*.06)-scr(500+(zx-500)*.06)))
c=samp(1290+(zx-1290)*.04, scr(1290+(zx-1290)*.04)+v*(kt(1290+(zx-1290)*.04)-scr(1290+(zx-1290)*.04)))
t=np.clip((zx-600)/650,0,1)[...,None];B=a*(1-t)+c*t
# 2 keyboard, two shifted copies cross-faded
u=(zy-kt(zx))/(kb(zx)-kt(zx))
def key(P,x0): sx=x0+np.mod(zx-560,P); return samp(sx,kt(sx)+u*(kb(sx)-kt(sx)))
PR=215;sx1=338+np.mod(zx-560+60,PR);k1=samp(sx1,kt(sx1)+u*(kb(sx1)-kt(sx1)));sx2=338+np.mod(zx-560+60+PR/2,PR);k2=samp(sx2,kt(sx2)+u*(kb(sx2)-kt(sx2)))
ph=np.mod(zx-560+60,PR);m=np.clip((np.minimum(ph,PR-ph))/24,0,1)[...,None];KB=k1*m+k2*(1-m)
right=samp(np.clip(zx,1250,1330),zy);KB=KB*(1-np.clip((zx-900)/500,0,1)[...,None]*.25)
# 3 palm rest: smooth grey, light from the left part
pg=lambda x,d:None
ref=src[int(462*s):int(474*s),int(470*s):int(560*s)].mean((0,1));low=src[int(540*s):int(556*s),int(620*s):int(660*s)].mean((0,1));print('ref',ref,'low',low)
q=np.clip((zy-kb(zx))/(fe(zx)-kb(zx)),0,1)[...,None];tt=np.clip((zx-560)/680,0,1)[...,None]
gray=lambda l:np.float32([1.0,.985,.985])*l
Lr=ref.mean();P=gray(Lr*(1.0-.02*tt+.03*q))*np.ones_like(src)
P=P*(ref/ref.mean())/np.float32([1.0,.985,.985])
rg=np.random.default_rng(4);n=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),1.6*K/2)[...,None];n=n/n.std()*.55;P=P+n
rc=src[int(512*s):int(535*s),int(1250*s):int(1275*s)].mean((0,1));print('desno',rc);wr=np.clip((zx-1130)/115,0,1)[...,None];wr=wr*wr*(3-2*wr);P=P*(1-wr)+(rc+n)*wr
def line(p0,p1,amp,wd):
    global P
    d=np.array(p1)-p0;Ln=np.hypot(*d);d=d/Ln;px,py=zx-p0[0],zy-p0[1];al=px*d[0]+py*d[1];pe=np.abs(-px*d[1]+py*d[0]);P=P+(amp*np.exp(-(pe/wd)**2)*np.clip(al/8,0,1)*np.clip((Ln-al)/8,0,1))[...,None]
# assemble inside a mask that covers envelope + its shadow/reflection
soft=lambda e,b:np.clip(e/b+.5,0,1)
R=B.copy();ak=soft(zy-kt(zx),3)[...,None];R=R*(1-ak)+KB*ak;ap=soft(zy-kb(zx),3)[...,None];R=R*(1-ap)+P*ap
sc=soft(scr(zx)-zy,2)[...,None];R=R*(1-sc)+255*sc
env=np.zeros((H,W),np.uint8);poly=np.array([[648,70],[1292,118],[1292,140],[1262,380],[1228,560],[1210,628],[900,592],[640,562],[560,551],[520,520],[525,470],[556,452],[600,300]],np.float32)*s
cv2.fillPoly(env,[poly.astype(np.int32)],255);am=cv2.GaussianBlur(cv2.dilate(env,np.ones((9,9),np.uint8)).astype(np.float32)/255,(0,0),6)
am=am*soft(fe(zx)-3-zy,4);gr=np.zeros((H,W),np.uint8);cv2.fillPoly(gr,[(np.array([[1119,557],[1128,558],[1160,567],[1196,582],[1232,602],[1290,640],[1290,662],[1240,646],[1200,629],[1165,608],[1138,585]],np.float32)*s).astype(np.int32)],255,cv2.LINE_AA);am=am*(1-cv2.GaussianBlur(gr.astype(np.float32)/255,(0,0),1.3));am=am[...,None]
out=out*(1-am)+R*am
sx=np.minimum(zx,1082+(zx-1082)*.12);fb=samp(sx,zy-(fe(zx)-fe(sx)));fm=(np.clip((zx-1088)/16,0,1)*np.clip((1196-(zy-630)*.5-zx)/8,0,1)*soft(zy-fe(zx)+2,3)*soft(fe(zx)+26-zy,6))[...,None]*(1-cv2.GaussianBlur(gr.astype(np.float32)/255,(0,0),1.5)[...,None]);gg=((src[...,1]>src[...,0]+12)&(zy>620)).astype(np.float32)*0;out=out*(1-fm)+fb*fm
# track pad outline out, keyboard neutral, pink cast of the envelope off the deck
lm=np.zeros((H,W),np.uint8)
for a_,b_ in (((222,512),(372,434)),((350,436),(600,472)),((760,578),(850,505))): cv2.line(lm,(int(a_[0]*s),int(a_[1]*s)),(int(b_[0]*s),int(b_[1]*s)),255,int(9*s))
low=cv2.resize(out,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);lo=cv2.inpaint(np.clip(low,0,255).astype(np.uint8),(cv2.resize(lm,(low.shape[1],low.shape[0]),interpolation=cv2.INTER_AREA)>20).astype(np.uint8),7,cv2.INPAINT_TELEA).astype(np.float32);lo=cv2.resize(cv2.GaussianBlur(lo,(0,0),2),(W,H),interpolation=cv2.INTER_CUBIC)
la=cv2.GaussianBlur(lm.astype(np.float32)/255,(0,0),4)[...,None];out=out*(1-la)+(lo+n*1.2)*la
kz=(soft(zy-kt(zx)+2,6)*soft(kb(zx)+2-zy,6)*np.clip((zx-120)/30,0,1)*np.clip((1330-zx)/10,0,1))[...,None];g_=out.mean(2,keepdims=True);out=out*(1-kz*.7)+(g_*np.float32([1.03,1,.99]))*kz*.7
dz=(soft(zy-kb(zx)-1,4)*soft(fe(zx)-2-zy,4)*np.clip((zx-330)/80,0,1)*np.clip((1200-zx)/60,0,1))[...,None]*(1-cv2.GaussianBlur(gr.astype(np.float32)/255,(0,0),2)[...,None]);g_=out.mean(2,keepdims=True);out=out*(1-dz*.85)+(g_*(ref/ref.mean()))*dz*.85
res=im.copy();res[OY:OY+HX,OX:OX+WX]=cv2.resize(out,(WX,HX),interpolation=cv2.INTER_AREA)
cv2.imwrite('S711b.png',np.clip(res,0,255).astype(np.uint8));cv2.imwrite('z2.png',cv2.resize(np.clip(res,0,255).astype(np.uint8)[640:1200,560:1728],None,fx=1.5,fy=1.5))
