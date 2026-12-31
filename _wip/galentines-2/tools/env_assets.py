# slojevi koverte za stranicu gosta: postava, dzep, preklop, 4 trake, masna (5 delova u jednoj slici 1024x1024), pecat
import numpy as np,cv2,json,os
from PIL import Image
z=np.load('env/s.npz');m,rib,env0,flap,Fm=[z[k] for k in('m','rib','env0','flap','Fm')];H,W=m.shape;Q=1.0
OUT='/home/claude/g2w/_wip/galentines-2/site/assets/';os.makedirs(OUT,exist_ok=True)
def save(n,bgr,a=None,q=86,k=Q):
    if a is None: im=Image.fromarray(np.clip(bgr,0,255).astype(np.uint8)[...,::-1])
    else: im=Image.fromarray(np.dstack([np.clip(bgr,0,255)[...,::-1],np.clip(a,0,1)*255]).astype(np.uint8),'RGBA')
    im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);im.save(OUT+n,quality=q,method=6);print(n,im.size,os.path.getsize(OUT+n)//1024,'KB')
def poly(p,bl=.8,off=0):
    M=np.zeros((H,W),np.float32);p=np.array(p,float);p[:,1]+=off;cv2.fillPoly(M,[np.int32(p*8)],1,cv2.LINE_AA,3);return cv2.GaussianBlur(M,(0,0),bl) if bl else M
def curve(P,Q_,C,n=60):
    t=np.linspace(0,1,n)[:,None];P,Q_,C=map(np.array,(P,Q_,C));return ((1-t)**2*P+2*t*(1-t)*C+t*t*Q_).tolist()
cx=W/2;tip=1560
# dzep: isti papir, izrez u obliku slova V malo iznad ivice preklopa
th=[[-20,H+20],[-20,285]]+curve((-20,285),(cx-70,tip-96),(cx*.60,1075))+curve((cx-70,tip-96),(cx+70,tip-96),(cx,tip-30),20)+curve((cx+70,tip-96),(W+20,285),(W-cx*.60,1075))+[[W+20,H+20]]
P=poly(th,.9);e=env0*(1+.13*np.clip(P-np.roll(P,-5,0),0,1))[...,None] if 0 else env0.copy()
up=np.clip(P-np.roll(P,5,0),0,1);e*=(1+.10*up)[...,None]
save('env-pocket.webp',e,P,84)
save('env-flap.webp',flap[:1640],Fm[:1640],84)
# postava: visnja papir sa sitnim prugama ton u ton i senkom ispod ivice
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(3)
n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.1);n/=n.std()
st=.5+.5*np.tanh(6*np.sin((xx)*2*np.pi/64));li=np.array([38,16,128.])*(1+.0*xx[...,None])+(st[...,None]*np.array([16,10,40]))+n[...,None]*1.6
sh=cv2.GaussianBlur(P,(0,0),46);sh2=cv2.GaussianBlur(P,(0,0),10);li*=(1-.50*sh-.18*sh2)[...,None];li*=(.62+.38*np.clip(yy/700,0,1))[...,None]
save('env-liner.webp',li[:1640],None,80)
# trake
L=[(290,122),(430,165),(530,225),(568,272),(564,380),(512,418),(405,478),(272,510),(204,346),(300,322),(210,288)]
R=[(962,116),(1042,294),(925,332),(1044,376),(962,548),(855,503),(780,462),(690,398),(680,385),(682,272),(720,235),(800,185)]
LT=[(395,482),(405,476),(512,416),(560,398),(602,440),(602,490),(578,565),(502,694),(430,808),(300,1050),(272,1082),(235,957),(96,988),(205,790),(335,600)]
RT=[(690,396),(668,418),(660,500),(696,600),(780,745),(890,935),(990,1098),(1032,982),(1164,1006),(1010,758),(925,600),(895,525),(855,501),(780,460)]
Kn=[(556,264),(684,268),(686,414),(554,408)]
part={k:poly(v,.7,300) for k,v in dict(L=L,R=R,LT=LT,RT=RT,K=Kn).items()}
bow=np.clip(sum(part.values()),0,1);solid=cv2.dilate((bow>.5).astype(np.uint8),np.ones((9,9)))>0
def withsh(col,a,box,name,q=84):   # traka + njena meka senka u istoj slici
    s=np.zeros((H,W),np.float32)
    for dx,dy,sg,kk in((12,20,18,.34),(4,6,5,.30)): s=np.maximum(s,kk*cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REPLICATE),(0,0),sg))
    A=a+s*(1-a);C=(col*a[...,None]+np.array([20,8,34.])*(s*(1-a))[...,None])/np.maximum(A,1e-4)[...,None];x0,y0,x1,y1=box
    save(name,C[y0:y1,x0:x1],A[y0:y1,x0:x1],q);return dict(x=x0,y=y0,w=x1-x0,h=y1-y0)
G={}
oy,ox=np.mgrid[0:H,0:W].astype(np.float32);occ=1-0*np.exp(-(((ox-621)/175)**2+((oy-640)/120)**2)**1.5)
rib0=rib.copy();rib=rib*occ[...,None]
# uspravna: prirodna od y=1330; gore dopunjena ogledalom; vrh prirodan
src=rib[1330:2700,500:740];sa=m[1330:2700,500:740];rows=np.arange(H);k=(1330-rows)%(2*1200);k=np.where(k>=1200,2399-k,k)
vc=np.where((rows>=1330)[:,None,None],rib[:,500:740],src[np.clip(k,0,1369)]);va=np.where((rows>=1330)[:,None],m[:,500:740],sa[np.clip(k,0,1369)])
nat=np.zeros((H,240),bool);nat&=~solid[:,500:740]
wn=cv2.GaussianBlur(nat.astype(np.float32),(0,0),9)*nat;vc=vc*(1-wn[...,None])+rib[:,500:740]*wn[...,None]
C=np.zeros((H,W,3),np.float32);A=np.zeros((H,W),np.float32);C[:,500:740]=vc;A[:,500:740]=va*(rows[:,None]>640);
for y in range(640,652): A[y]*=(y-640)/12
G['down']=withsh(C,A,(460,600,790,H),'env-down.webp')
A[:,500:740]=va*(rows[:,None]<652)
G['top']=withsh(C,A,(460,0,790,652),'env-top.webp')
C[:]=0;A[:]=0;C[:640,500:740]=rib[:640,500:740];A[:640,500:740]=m[:640,500:740]*(1-part['L'][:640,500:740])*(1-part['R'][:640,500:740])
A*=poly([(500,-9),(740,-9),(722,300),(702,480),(688,575),(688,662),(580,662),(577,560),(533,300),(518,200)],.8);
kk=np.arange(560,660);C[560:660,500:740]=rib[559-(kk-560),500:740];A[560:660,500:740]=m[559-(kk-560),500:740]
G['up']=withsh(C,A,(480,0,760,690),'env-up.webp')
# vodoravna: jedna traka preko cele sirine, boja se prelije iz leve u desnu
x=np.arange(W);r=x%380;xl=np.where(r>=190,379-r,r)+2;r=(W-1-x)%200;xr=W-1-(np.where(r>=100,199-r,r)+2);wr=np.clip((x-250)/800.,0,1);wr=(wr*wr*(3-2*wr))[None,:,None]
C=np.zeros((H,W,3),np.float32);A=np.zeros((H,W),np.float32);C[540:755]=(rib0[540:755][:,xl]*(1-wr)+rib0[540:755][:,xr]*wr)*occ[540:755,:,None];A[540:755]=np.maximum(m[540:755][:,xl]*(1-wr[...,0]),0)+m[540:755][:,xr]*wr[...,0]
G['left']=withsh(C,A,(0,505,646,800),'env-left.webp');G['right']=withsh(C,A,(646,505,W,800),'env-right.webp')
rib=rib0
# masna u atlasu 1024
at=np.zeros((2048,2048,4),np.float32);pos={};S=1.25;cur=[(0,0),(0,0)]
bx={}
for n_,M in part.items():
    a=M*m;ys,xs_=np.where(a>.02);bx[n_]=(max(xs_.min()-40,0),max(ys.min()-40,0),xs_.max()+41,ys.max()+41)
place=dict(LT=(8,8),RT=(760,8),L=(8,1010),R=(620,1010),K=(1520,8));
for n_,(x0,y0,x1,y1) in bx.items():
    a=(part[n_]*m)[y0:y1,x0:x1];c=rib[y0:y1,x0:x1];w,h=round((x1-x0)*S),round((y1-y0)*S);pm=np.dstack([c*a[...,None]/255,a]);pm=cv2.resize(pm,(w,h),interpolation=cv2.INTER_CUBIC);X,Y=place[n_];print(n_,X,Y,w,h);assert X+w<=2048 and Y+h<=2048,(n_,X+w,Y+h)
    assert at[Y:Y+h,X:X+w,3].max()==0,n_
    at[Y:Y+h,X:X+w]=pm;pos[n_]=dict(b=[int(v) for v in(x0,y0,x1,y1)],t=[X/2048,Y/2048,(X+w)/2048,(Y+h)/2048])
al=at[...,3];un=at[...,:3]/np.maximum(al,1e-3)[...,None]*255
# boja preko ivice da nema tamnog ruba
kn=(al>.5).astype(np.uint8);f=un.copy();bl=cv2.GaussianBlur(un*kn[...,None],(0,0),6)/np.maximum(cv2.GaussianBlur(kn.astype(np.float32),(0,0),6),1e-3)[...,None];f=np.where((al<.03)[...,None],bl,un)
save('env-bow.webp',f,al,88,1)
s=np.load('/tmp/k/seal.npz');D=440;k=D/s['s'].shape[1];ss=cv2.resize(s['s'],None,fx=k,fy=k,interpolation=cv2.INTER_AREA);a=np.clip(cv2.resize(s['m'],None,fx=k,fy=k,interpolation=cv2.INTER_AREA),0,1);ss=ss*np.array([.98,.60,1.04]);h=a.shape[0]
pd=60;C=np.zeros((h+2*pd,D+2*pd,3),np.float32);A=np.zeros((h+2*pd,D+2*pd),np.float32);C[pd:-pd,pd:-pd]=ss;A[pd:-pd,pd:-pd]=a;sh=np.zeros_like(A)
for dx,dy,sg,kk in((12,20,18,.42),(4,7,5,.40)): sh=np.maximum(sh,kk*cv2.GaussianBlur(np.roll(A,(dy,dx),(0,1)),(0,0),sg))
B=A+sh*(1-A);C=(C*A[...,None]+np.array([20,8,34.])*(sh*(1-A))[...,None])/np.maximum(B,1e-4)[...,None];save('env-seal.webp',C,B,88);G['seal']=dict(x=int(620-D*.5)-pd,y=tip-215-pd,w=D+2*pd,h=h+2*pd)
json.dump(dict(G=G,bow=pos),open('env/geom.json','w'));print(json.dumps(dict(G=G,bow=pos)))
