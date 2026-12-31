import cv2,numpy as np
D='/tmp/claude-tool-results/e667a38d-31ae-5200-be5d-2f619298e128/mcp-claude-artifacts-blob-1798697012359-'
D1='/tmp/claude-tool-results/e667a38d-31ae-5200-be5d-2f619298e128/mcp-claude-artifacts-blob-1798697012358-'
W,H=2700,2024;rng=np.random.default_rng(4)
# zid sa svetlom iz fotografije 501, bez telefona
w=cv2.imread(D1+'sn52o7-dbc279a6.webp').astype(np.float32);h0,w0=w.shape[:2]
mk=np.zeros((h0,w0),np.uint8);cv2.rectangle(mk,(262,300),(1470,h0),1,-1);cv2.rectangle(mk,(596,150),(1140,h0),1,-1)
wall=w.copy();wall[960:]=wall[930:960].mean(0)      # bez ivice stola
sm=cv2.resize(wall,(216,162),interpolation=cv2.INTER_AREA);m2=cv2.resize(mk,(216,162),interpolation=cv2.INTER_NEAREST)
f=cv2.inpaint(np.clip(sm,0,255).astype(np.uint8),m2,3,cv2.INPAINT_TELEA).astype(np.float32)
for _ in range(600):
    g=cv2.blur(f,(5,5));f=np.where(m2[...,None]>0,g,sm)
bg=cv2.GaussianBlur(cv2.resize(f,(W,int(W*h0/w0)),interpolation=cv2.INTER_CUBIC),(0,0),9)[:H]
if bg.shape[0]<H:bg=np.vstack([bg,np.repeat(bg[-1:],H-bg.shape[0],0)])
bg=255*(bg/255)**.42;bg=bg.mean(2,keepdims=True)*np.array([.905,.955,1.0]);bg=np.clip(bg,0,254);bg+=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.1)[...,None]*2.2
# telefon: srednji sa fotografije 503
p=cv2.imread(D+'t993hy-c79696e9.webp').astype(np.float32);X0,Y0,X1,Y1=590,84,1168,1206;P=p[Y0:Y1,X0:X1].copy();P[150:1000,:70]=P[640:760,:70].mean(0);P[150:1000,-70:]=P[640:760,-70:].mean(0)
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
    
    if 'd44' in scr:      # karmin: neravan pritisak i sitni prekidi, kao trag na staklu
        red=np.clip((s[...,2]-s[...,1]-55)/55,0,1);r2=np.random.default_rng(6);N=lambda a,b_:cv2.GaussianBlur(r2.normal(0,1,s.shape[:2]).astype(np.float32),(0,0),sigmaX=a,sigmaY=b_)
        n1=N(5,1.3);n1/=n1.std();n2=N(1.1,1.1);n2/=n2.std();n3=N(26,26);n3/=n3.std()
        sk=np.clip((n1*.62+n2*.5+n3*.15-1.45)/.8,0,1)*.42*red;base=cv2.GaussianBlur(s,(0,0),1)*0+np.array([222,222,238.]);s=s*(1-sk[...,None])+base*sk[...,None]
    im=np.zeros((sh[0],sh[1],3),np.float32);M=np.float32([[1,0,x0],[0,1,y0+dy]]);im=cv2.warpAffine(s,M,(sh[1],sh[0]),borderMode=cv2.BORDER_REPLICATE)
    inn=cv2.dilate((gm>.02).astype(np.uint8),np.ones((5,5)))[...,None];F=np.where((inn>0)&(gm[...,None]<1),np.array([10,8,9.])*1.0,F)  # bez zelenog ruba
    yy,xx=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32);gl=np.clip(1-(xx*.9+yy*.42)/(sh[1]*.95),0,1)[...,None]*16
    F=F*(1-gm[...,None])+np.clip(im+gl*(1-im/255),0,255)*gm[...,None];return F,A
def put(o,F,A,x,y,k=1.):
    h,w_=A.shape;full=np.zeros((H,W),np.float32);yb=min(H,y+h);xa,xb=max(0,x),min(W,x+w_);full[y:yb,xa:xb]=A[:yb-y,xa-x:xb-x]
    for dx,dy,sg,kk in((46,40,46,.34),(18,16,18,.26),(5,6,6,.22)):
        q=cv2.GaussianBlur(cv2.warpAffine(full,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg);o=o*(1-k*kk*q[...,None]*np.array([.95,.86,.76]))
    a=full[...,None];im=np.zeros((H,W,3),np.float32);im[y:yb,xa:xb]=F[:yb-y,xa-x:xb-x];return o*(1-a)+im*a
o=bg
F,A=phone('ekran-koverta6.png',836,0);o=put(o,F,A,58,540)
F,A=phone('ekran-hvala6.png',836,60);o=put(o,F,A,1782,540)
F,A=phone('ekran-d44.png',944,-34);o=put(o,F,A,861,408)
cv2.imwrite('fs8.png',np.clip(o,0,255).astype(np.uint8))
