# phones lying on champagne satin, from tel.py (Surprise 40th cover). exec this file, then: o=bg(523); F,A=phone(png,width); o=put(o,F,A,x,y)
import cv2,numpy as np
S0='/home/claude/gp/_wip/galentines-2/src/telefon/'
W,H=2700,2025;rng=np.random.default_rng(4)
def bg(n=523,flip=0,tone=(.80,.93,1.0),gain=1.0,gam=1.25):
    w=cv2.imread(S0+f'svila-{n}.webp').astype(np.float32)
    if flip: w=w[:,::-1]
    w=cv2.resize(w,(W,H),interpolation=cv2.INTER_LANCZOS4);v=(w/255)**gam;l=v.mean(2,keepdims=True)
    v=(l*.55+v*.45)*np.array(tone)*gain;v=v+(l**6)*.10
    return np.clip(v*255,0,255)
def star(o,x,y,r,a,seed=0):
    """one gold foil star, with its shadow"""
    m=int(r*3);y0,x0=int(y)-m,int(x)-m
    if x0<0 or y0<0 or x0+2*m>=W or y0+2*m>=H: return o
    q=4;c=np.zeros((2*m*q,2*m*q),np.float32);p=[]
    for k in range(10):
        R=r if k%2==0 else r*.42;t=a+k*np.pi/5;p.append([(m+R*np.sin(t))*q,(m-R*np.cos(t))*q])
    cv2.fillPoly(c,[np.int32(p)],1.);c=cv2.resize(c,(2*m,2*m),interpolation=cv2.INTER_AREA)
    sh=cv2.GaussianBlur(np.roll(c,(int(r*.22),int(r*.18)),(0,1)),(0,0),r*.16);R=o[y0:y0+2*m,x0:x0+2*m];R=R*(1-.32*sh[...,None])
    yy,xx=np.mgrid[0:2*m,0:2*m].astype(np.float32);th=np.arctan2(xx-m,-(yy-m))-a;f=.62+.38*np.cos(th*5+1.1)*np.sign(np.sin(th*5))*.5+.30*np.cos(th-2.2+a*3)
    col=np.array([92,186,240.])*np.clip(f,.55,1.25)[...,None]+np.array([60,70,60.])*np.clip(f-1.02,0,1)[...,None]*2
    o[y0:y0+2*m,x0:x0+2*m]=R*(1-c[...,None])+np.clip(col,0,255)*c[...,None];return o
# telefon: srednji sa fotografije 503
p=cv2.imread(S0+'telefon-503.webp').astype(np.float32);X0,Y0,X1,Y1=590,84,1168,1206;P=p[Y0:Y1,X0:X1].copy();P[150:1000,:70]=P[640:760,:70].mean(0);P[150:1000,-70:]=P[640:760,-70:].mean(0)
def rr(sh,x0,y0,x1,y1,r,soft=.5):
    y,x=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32);qx=np.abs(x-(x0+x1)/2)-(x1-x0)/2+r;qy=np.abs(y-(y0+y1)/2)-(y1-y0)/2+r
    return np.clip(.5-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)/(2*soft),0,1)
def phone(scr,bw,dy=0):
    S=bw/556.;F=cv2.resize(P,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4);F=np.clip(F+.5*(F-cv2.GaussianBlur(F,(0,0),1.3)),0,255);lu=F.mean(2,keepdims=True);F=np.clip(F*(1+.24*np.clip((lu-45)/60,0,1))*(1-np.clip((lu-45)/60,0,1)*np.array([.10,.05,-.06])),0,255);sh=F.shape[:2]
    c=lambda v,o:(v-o)*S
    A=rr(sh,c(600.5,X0),c(93.5,Y0),c(1156,X0),c(1197.5,Y0),92*S)
    # ekran iz zelene boje, glatko
    gm=np.clip(((P[...,1]-np.maximum(P[...,0],P[...,2]))-28)/40,0,1);gm=cv2.GaussianBlur(cv2.resize(gm,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC),(0,0),.9);gm=np.clip((gm-.5)*1.8+.5,0,1)
    x0,x1,y0,y1=[c(v,o) for v,o in((625,X0),(1131.5,X0),(118,Y0),(1171.5,Y0))]
    s=cv2.imread(scr).astype(np.float32);k=(x1-x0)/s.shape[1];s=cv2.resize(s,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    
    im=np.zeros((sh[0],sh[1],3),np.float32);M=np.float32([[1,0,x0],[0,1,y0+dy]]);im=cv2.warpAffine(s,M,(sh[1],sh[0]),borderMode=cv2.BORDER_REPLICATE)
    gm=gm*rr(sh,x0-5*S,y0-5*S,x1+5*S,y1+5*S,66*S)
    inn=cv2.dilate((gm>.02).astype(np.uint8),np.ones((5,5)))[...,None];F=np.where((inn>0)&(gm[...,None]<1),np.array([10,8,9.])*1.0,F)  # bez zelenog ruba
    yy,xx=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32);gl=np.clip(1-(xx*.9+yy*.42)/(sh[1]*.95),0,1)[...,None]*7
    F=F*(1-gm[...,None])+np.clip(im+gl*(1-im/255),0,255)*gm[...,None];return F,A
def put(o,F,A,x,y,k=1.):
    h,w_=A.shape;full=np.zeros((H,W),np.float32);yb=min(H,y+h);xa,xb=max(0,x),min(W,x+w_);full[y:yb,xa:xb]=A[:yb-y,xa-x:xb-x]
    for dx,dy,sg,kk in((46,40,46,.34),(18,16,18,.26),(5,6,6,.22)):
        q=cv2.GaussianBlur(cv2.warpAffine(full,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg);o=o*(1-k*kk*q[...,None]*np.array([.95,.86,.76]))
    a=full[...,None];im=np.zeros((H,W,3),np.float32);im[y:yb,xa:xb]=F[:yb-y,xa-x:xb-x];return o*(1-a)+im*a
