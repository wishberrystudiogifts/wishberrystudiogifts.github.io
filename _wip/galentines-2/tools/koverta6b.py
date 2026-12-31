import cv2,numpy as np
G='/home/claude/g2/_wip/galentines-2/'
rd=lambda p,f=cv2.IMREAD_COLOR:cv2.imread(p,f)
a=rd(G+'src/vA.webp').astype(np.float32)
W,H=1290,2796;S=W/1088
a=cv2.resize(a,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4);a=np.vstack([a,a[-60:][::-1]])[:H] if a.shape[0]<H else a[:H]
if a.shape[0]<H: a=np.vstack([a,a[-(H-a.shape[0]):][::-1]])
lum=a@np.array([.114,.587,.299],np.float32)
lab=cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
base=cv2.GaussianBlur(lum,(0,0),1.2)
sm_=cv2.GaussianBlur(a,(0,0),1.3);ratio=(sm_[...,2]+4)/(sm_[...,1]+4)
print('ratio saten',np.median(ratio[2200:2400,100:300]),'senka',np.median(ratio[430:480,1010:1100]),'plis',np.median(ratio[900:1100,560:680]))
m=np.maximum(np.clip((ratio-1.95)/.45,0,1)*np.clip((150-base)/20,0,1),np.clip((38-base)/10,0,1))
# samo traka: zadrzi najvecu povezanu celinu, popuni rupe
b=(m>.45).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((7,7)));n,l,st,_=cv2.connectedComponentsWithStats(b);k=1+np.argmax(st[1:,4]);b=(l==k).astype(np.uint8)
inv=1-b;n,l,st,_=cv2.connectedComponentsWithStats(inv);
for i in range(1,n):
    if st[i,4]<1500:b[l==i]=1
near=cv2.dilate(b,np.ones((7,7)));m=np.maximum(m*near,cv2.erode(b,np.ones((7,7))));m[(ratio<2.9)&(base>62)&(cv2.erode(b,np.ones((13,13)))==0)]*=.0;m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.9)
cv2.imwrite('/tmp/k/m.png',(m*255).astype(np.uint8))
# papir
rng=np.random.default_rng(8)
def noise(sg,amp):
    n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),sg);return n/n.std()*amp
tex=noise(.8,1.6)+noise(2.5,1.3)+noise(14,1.2)+noise(90,2.2)
col=np.array([206,205,243],np.float32)       # ruz papir BGR
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
env=np.ones((H,W,3),np.float32)*col+tex[...,None]*1.15
light=1.03-.10*(yy/H)-.05*(xx/W);env*=light[...,None]
def poly(p,bl=1.0):
    M=np.zeros((H,W),np.float32);cv2.fillPoly(M,[np.int32(np.array(p)*8)],1,cv2.LINE_AA,3);return cv2.GaussianBlur(M,(0,0),bl)
def curve(P,Q,C,n=60):
    t=np.linspace(0,1,n)[:,None];P,Q,C=map(np.array,(P,Q,C));return ((1-t)**2*P+2*t*(1-t)*C+t*t*Q).tolist()
cx=W/2;tip=1560
# donji preklop (spojevi dzepa)
low=[[-20,H+20]]+curve((-20,H-40),(cx,1700),(cx*.86,1790))+curve((cx,1700),(W+20,H-40),(W-cx*.86,1790))+[[W+20,H+20]]
L=poly(low);sh=cv2.GaussianBlur(np.roll(L,-14,0),(0,0),16)*(1-L);env*=(1-.20*sh)[...,None];ed=np.clip(L-np.roll(L,5,0),0,1);env*=(1+.05*ed)[...,None];env=env*(1-L[...,None])+env*L[...,None]*1.012
# gornji preklop
fl=[[-20,-20],[-20,330]]+curve((-20,330),(cx-46,tip-26),(cx*.62,1130))+curve((cx-46,tip-26),(cx+46,tip-26),(cx,tip+22),20)+curve((cx+46,tip-26),(W+20,330),(W-cx*.62,1130))+[[W+20,-20]]
Fm=poly(fl)
for dy,sg,kk in((30,34,.34),(9,9,.30)):
    q=cv2.GaussianBlur(np.roll(Fm,dy,0),(0,0),sg)*(1-Fm);env*=(1-kk*q*1.0)[...,None]
flap=np.ones((H,W,3),np.float32)*col*1.015+(noise(.8,1.6)+noise(2.5,1.3)+noise(60,2))[...,None]*1.15
flap*=(1.05-.09*(yy/tip).clip(0,1))[...,None]
rim=np.clip(Fm-np.roll(Fm,-6,0),0,1);env=env*(1-Fm[...,None])+flap*Fm[...,None];env=env*(1+.10*rim[...,None])
# traka preko koverte: senka pa plis
for dx,dy,sg,kk in((16,26,24,.42),(5,8,6,.38)):
    q=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg);env*=(1-kk*q[...,None]*np.array([.82,.95,.80]))
rib=a.copy();rib=255*(np.clip((rib-14)*1.32+10,0,255)/255)**.86;xr=np.clip((np.arange(W)-930)/120.,0,1)[None,:]*np.clip(1-np.abs(np.arange(H)-645)/120.,0,1)[:,None]**.3;rib=rib*(1+.75*xr[...,None])+np.array([3,2,26.])*xr[...,None];rib*=np.array([.95,.80,1.36]);rib=np.clip(rib,0,255)   # zivlja tresnja
out=env*(1-m[...,None])+rib*m[...,None]
z=np.load('/tmp/k/seal.npz');D=440;k=D/z['s'].shape[1];ss=cv2.resize(z['s'],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);al=np.clip(cv2.resize(z['m'],None,fx=k,fy=k),0,1);ss=np.clip(ss*np.array([.98,.60,1.04]),0,255)
h=al.shape[0];py,px=tip-215,int(cx-D*.5+0);px=int(620-D*.5)
A=np.zeros((H,W),np.float32);A[py:py+h,px:px+D]=al
for dx,dy,sg,k_ in((12,20,18,.42),(4,7,5,.40)):
    q=cv2.GaussianBlur(np.roll(A,(dy,dx),(0,1)),(0,0),sg);out*=(1-k_*q[...,None])
R=out[py:py+h,px:px+D];out[py:py+h,px:px+D]=R*(1-al[...,None])+ss*al[...,None]
cv2.imwrite('ekran-koverta6.png',np.clip(out,0,255).astype(np.uint8))
