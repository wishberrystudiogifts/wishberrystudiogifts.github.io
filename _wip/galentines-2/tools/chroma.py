"""Ubacuje kadar ekrana u fotografiju sa zelenim ekranom. chroma.py foto.png ekran.png izlaz.png"""
import sys,numpy as np,cv2
def quad(ph,nth=0):
    b,g,r=[ph[...,i].astype(int) for i in range(3)]
    m=((g-np.maximum(r,b))>45).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argsort(-st[1:,4])[nth]; comp=(l==k).astype(np.uint8)
    hull=cv2.convexHull(cv2.findContours(comp,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0])
    pts=hull[:,0].astype(np.float32); x,y,w,h=cv2.boundingRect(pts)
    c=pts.mean(0); sides=[]
    # po stranici: tacke omotaca u srednjem delu, prava najmanjih kvadrata
    P=cv2.findContours(comp,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]; P=max(P,key=len)[:,0].astype(np.float32)
    def line(sel,axis):
        q=P[sel]
        for _ in range(6):
            A=np.polyfit(q[:,1-axis],q[:,axis],1); e=q[:,axis]-np.polyval(A,q[:,1-axis]); 
            q=q[np.abs(e)<max(1.2,np.abs(e).std()*1.3)]
        return A
    fy=(P[:,1]-y)/h; fx=(P[:,0]-x)/w
    L=line((fx<.12)&(fy>.12)&(fy<.88),0); R=line((fx>.88)&(fy>.12)&(fy<.88),0)
    T=line((fy<.015)&(fx>.1)&(fx<.9),1); B=line((fy>.985)&(fx>.15)&(fx<.85),1)
    def X(V,H): # x=V0*y+V1 ; y=H0*x+H1
        yy=(H[0]*V[1]+H[1])/(1-H[0]*V[0]); return [V[0]*yy+V[1],yy]
    return np.float32([X(L,T),X(R,T),X(R,B),X(L,B)]),comp
def comp(photo,screen,nth=0):
    ph=cv2.imread(photo) if isinstance(photo,str) else photo; sc=cv2.imread(screen); q,m=quad(ph,nth); H0,W0=ph.shape[:2]; h,w=sc.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q)
    warp=cv2.warpPerspective(sc,M,(W0,H0),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    p=ph.astype(np.float32); b,g,r=p[...,0],p[...,1],p[...,2]
    ref=np.median((g-np.maximum(r,b))[cv2.erode(m,np.ones((15,15)))>0])
    a=np.clip((g-np.maximum(r,b)-6)/(ref*.8-6),0,1)
    near=cv2.dilate(m,np.ones((9,9))); a=a*near; a3=a[...,None]
    d=p.copy(); d[...,1]=np.where(cv2.dilate(m,np.ones((41,41)))>0,np.minimum(g,np.maximum(r,b)*1.02),g)
    band=(cv2.dilate((a>.03).astype(np.uint8),np.ones((9,9)))-cv2.erode((a>.97).astype(np.uint8),np.ones((3,3))))>0
    lim=(np.maximum(r,b)+b)/2*1.02; d[...,1]=np.where(band,np.minimum(d[...,1],lim),d[...,1])
    if nth: warp=cv2.GaussianBlur(warp,(0,0),.9); a3=cv2.GaussianBlur(a,(0,0),1.6)[...,None]
    out=d*(1-a3)+warp*a3
    return np.clip(out,0,255).astype(np.uint8),q
if __name__=='__main__':
    # chroma.py foto izlaz ekran1 [ekran2]  (ekran1 = najveci zeleni ekran, ekran2 = sledeci)
    foto,izl,*ek=sys.argv[1:]; ph=cv2.imread(foto); qs=[]
    for i in range(len(ek)): qs.append(quad(ph,i)[0])
    out=ph
    for i,e in enumerate(ek):
        o,q=comp(ph,e,i); mk=cv2.dilate(quad(ph,i)[1],np.ones((43,43)))[...,None]; out=np.where(mk>0,o,out)
        print(q.round(0).tolist(),'odnos',round(float(np.linalg.norm(q[1]-q[0])/np.linalg.norm(q[3]-q[0])),3))
    cv2.imwrite(izl,out)
