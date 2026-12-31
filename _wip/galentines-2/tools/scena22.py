"""Naslovna 22: q1 (laptop, seme 901): drugarice gledaju u pozivnicu; dva telefona. scena20.py razmera x0 y0 xv xm Platno 2700x2024."""
import cv2,numpy as np
from chroma import comp
U='/mnt/user-data/uploads/ComfyUI-Shared/output/gal2/'; W,H=2700,2024
up=lambda a,s,i=cv2.INTER_LANCZOS4: cv2.resize(a,None,fx=s,fy=s,interpolation=i)
# --- telefon: leva polovina ivice (bez prstiju) preslikana i na desnu
ph=cv2.imread('d20bez.png'); x0,x1,y0,y1=505,973,186,1147; P=ph[y0:y1,x0:x1].copy(); n=62; P[:,-n:]=P[:,:n][:,::-1]
r0,r1,rr=9,P.shape[1]-9,72; m=np.zeros(P.shape[:2],np.uint8); a,b=10,P.shape[0]-10
cv2.rectangle(m,(r0+rr,a),(r1-rr,b),255,-1);cv2.rectangle(m,(r0,a+rr),(r1,b-rr),255,-1)
for cx in(r0+rr,r1-rr):
    for cy in(a+rr,b-rr): cv2.circle(m,(cx,cy),rr,255,-1,cv2.LINE_AA)
from chroma import quad
Q=quad(P,0)[0]; qx0,qx1=Q[[0,3],0].mean(),Q[[1,2],0].mean(); qy0,qy1=Q[[0,1],1].mean(),Q[[2,3],1].mean()
def phone(scr,S):
    F=up(P,S).astype(np.float32); h,w=F.shape[:2]; X0,X1,Y0,Y1=[v*S for v in(qx0,qx1,qy0,qy1)]
    k=4; y,x=np.mgrid[0:h,0:w].astype(np.float32); R=54*S
    def rbox(x0,x1,y0,y1,R): 
        qx=np.abs(x-(x0+x1)/2)-(x1-x0)/2+R; qy=np.abs(y-(y0+y1)/2)-(y1-y0)/2+R; return np.clip(.5-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-R),0,1)
    rim0=F.mean(2,keepdims=True); F=np.clip(rim0/110.,.35,1.9)*np.array([122,158,205])      # ruzicasto zlatan obod
    blk=rbox(X0-8*S,X1+8*S,Y0-8*S,Y1+8*S,R+6*S)[...,None]; F=F*(1-blk)+np.array([14,11,12])*blk
    sc=cv2.imread(scr); sh,sw=sc.shape[:2]; M=np.float32([[(X1-X0)/sw,0,X0],[0,(Y1-Y0)/sh,Y0]]); im=cv2.warpAffine(sc,M,(w,h),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32) if (X1-X0)/sw>.6 else cv2.warpAffine(cv2.resize(sc,(round(X1-X0),round(Y1-Y0)),interpolation=cv2.INTER_AREA),np.float32([[1,0,X0],[0,1,Y0]]),(w,h),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    sm=rbox(X0,X1,Y0,Y1,R)[...,None]; F=F*(1-sm)+im*sm
    cx=(X0+X1)/2; pw,phh=54*S,28*S; pl=rbox(cx-pw,cx+pw,Y0+9*S,Y0+9*S+phh,phh/2)[...,None]; F=F*(1-pl)+np.array([12,9,10])*pl
    lens=np.hypot(x-(cx+pw-phh/2),y-(Y0+9*S+phh/2)); F+=np.clip(1-lens/(6*S),0,1)[...,None]*np.array([46,26,20])
    return F,cv2.GaussianBlur(up(m,S,cv2.INTER_CUBIC).astype(np.float32)/255,(0,0),.9)
def put(out,o,al,x,y,rot,blur,k):
    h,w=al.shape; M=cv2.getRotationMatrix2D((w/2,h/2),rot,1); M[:,2]+=(x,y)
    im=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC); aa=cv2.warpAffine(al,M,(W,H),flags=cv2.INTER_LINEAR)
    for dx,dy,sg,kk in((-46,40,blur*1.25,k),(-16,12,17,k*.95)):
        q=cv2.GaussianBlur(cv2.warpAffine(aa,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg)[...,None]; out=out*(1-kk*q*np.array([.88,.84,.70]))
    return out*(1-aa[...,None])+im*aa[...,None]
# --- fotografija
import sys
A_=[float(v) for v in sys.argv[1:]] or [1.72,52,52,1356,2132]
K,CX,CY,XV,XM=A_
p=cv2.imread(U+'q1_00001_.png'); p=p.astype(np.float32)
def klon(crtaj,dx,dy,sg):
    global p
    mk=np.zeros(p.shape[:2],np.float32); crtaj(mk); mk=cv2.GaussianBlur(mk,(0,0),sg)[...,None]; p=p*(1-mk)+np.roll(p,(dy,dx),(0,1))*mk
klon(lambda k_:cv2.circle(k_,(402,340),19,1,-1),-14,-62,3)                       # zlatni kolutic u kosi
# crni procep: vodoravni prelaz izmedju dve ivice zavese, meko u kosu
f=p.copy(); xa,xb=547,581
for y in range(0,132):
    a,b=f[y,xa-5:xa].mean(0),f[y,xb:xb+5].mean(0); w=np.clip((133-y)/8.,0,1); t=np.linspace(0,1,xb-xa)[:,None]
    p[y,xa:xb]=f[y,xa:xb]*(1-w)+w*(a*(1-t)+b*t+np.random.default_rng(y).normal(0,1.2,(xb-xa,1)))
p=np.clip(p,0,255).astype(np.uint8); d=np.zeros(p.shape[:2],np.uint8)
cv2.line(d,(427,0),(431,40),255,16); cv2.line(d,(431,40),(443,98),255,15); cv2.circle(d,(454,105),15,255,-1)
cv2.line(d,(630,0),(624,45),255,18); cv2.line(d,(624,45),(618,128),255,17); cv2.circle(d,(632,97),21,255,-1)
cv2.circle(d,(709,556),14,255,-1)
q=cv2.inpaint(p,d,9,cv2.INPAINT_TELEA).astype(np.float32); dm=cv2.GaussianBlur(cv2.dilate(d,np.ones((5,5))).astype(np.float32)/255,(0,0),1.5)[...,None]
q=q+np.random.default_rng(5).normal(0,1.4,p.shape[:2])[...,None]; p=np.clip(p*(1-dm)+q*dm,0,255).astype(np.uint8)
p=p.astype(np.float32)
klon(lambda k_:cv2.circle(k_,(453,106),15,1,-1),42,4,4)      # ostatak lampice u kosi -> uvojci pored
klon(lambda k_:cv2.rectangle(k_,(548,110),(582,132),1,-1),-40,2,4)      # tamna mrlja na temenu
klon(lambda k_:cv2.circle(k_,(724,548),21,1,-1),40,-6,5)      # narandzasti trag pored ramena
klon(lambda k_:cv2.ellipse(k_,(676,104),(26,24),0,0,360,1,-1),66,-6,8)   # narandzasti odsjaj
p=np.clip(p,0,255).astype(np.uint8)
F=cv2.resize(p,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4).astype(np.float32); F=np.clip(F+.4*(F-cv2.GaussianBlur(F,(0,0),1.8)),0,255)
bg=cv2.warpAffine(F,np.float32([[1,0,-CX*K],[0,1,-CY*K]]),(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32); bg=255*(bg/255)**.84
foto=bg.copy(); o,al=phone('ekran-d42.png',1.86); pre=bg; bg=put(bg,o,al,XV,34,0,52,.55)
# dodirna senka telefona na kosi, ramenu i haljini (samo levo od ivice)
hh,ww=al.shape; full=np.zeros((H,W),np.float32); full[34:min(H,34+hh),int(XV):int(XV)+ww]=al[:min(H,34+hh)-34]
cs_=np.clip(cv2.GaussianBlur(np.roll(full,-26,1),(0,0),15)-full,0,1)[...,None]; bg=bg*(1-.40*cs_*np.array([.92,.88,.76]))
# uvojci prelaze preko ivice telefona
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); R_=cv2.GaussianBlur(foto,(0,0),.8); sat=R_[...,2]-.5*(R_[...,1]+R_[...,0])
kosa=np.clip((46-sat)/16,0,1)*np.clip((150-R_[...,2])/30,0,1)*(xx>1190)*(xx<1580)
jez=cv2.morphologyEx((cv2.GaussianBlur(kosa.astype(np.float32),(0,0),3)>.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))); nn,ll,st_,_=cv2.connectedComponentsWithStats(jez); 
big=np.isin(ll,[i for i in range(1,nn) if st_[i,4]>6000]).astype(np.uint8); blizu=cv2.GaussianBlur(cv2.dilate(big,np.ones((23,23))).astype(np.float32),(0,0),5)
sm=(CX-6)*K; ob=np.zeros((H,W),np.float32); cv2.fillPoly(ob,[np.int32([(750+a_-sm,b_) for a_,b_ in[(400,60),(560,95),(645,140),(705,205),(748,240),(764,320),(782,390),(780,470),(760,530),(764,600),(757,650),(728,705),(706,760),(702,845),(640,880),(400,900)]])],1); oblik=cv2.GaussianBlur(ob,(0,0),4)
ak=(kosa*blizu*oblik)[...,None].astype(np.float32); np.save('/tmp/ak.npy',ak)
sen=cv2.GaussianBlur(np.roll(ak[...,0],(14,16),(0,1)),(0,0),13)[...,None]*full[...,None]; pass
o,al=phone('ekran-hvala5.png',1.17); bg=put(bg,o,al,XM,742,0,40,.5)
out=np.clip(bg+np.random.default_rng(3).normal(0,1.2,(H,W,1)),0,255).astype(np.uint8); cv2.imwrite('fs22.png',out)
