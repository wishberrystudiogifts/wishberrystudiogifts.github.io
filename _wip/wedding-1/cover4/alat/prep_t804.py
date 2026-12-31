"""T-suton-jedan-telefon-311804: palms lifted, pine tree out of the sky, hills behind it continued."""
import cv2, numpy as np
o=cv2.imread('T804.webp').astype(np.float32); x=cv2.imread('T804x.png').astype(np.float32); a=(cv2.imread('m.png',0).astype(np.float32)/255)[...,None]
x=x*(1-a)+np.clip(x*np.float32([1.10,1.025,.955]),0,255)*a; h,w=x.shape[:2]; X0=1282
left=o[:,1180:1280]; n=left-cv2.GaussianBlur(left,(0,0),5); n=np.hstack([n,n[:,::-1]]*3)[:, :w-X0]
base=o[:270,1180:1275].mean(1); base[236:]=base[226:238].mean(0)[None]; base=np.stack([np.convolve(np.pad(base[:,c],15,'edge'),np.ones(31)/31,'valid') for c in range(3)],1); full=np.vstack([base,np.repeat(base[-1:],h-270,0)]); sky=np.repeat(full[:,None],w-X0,1)+n*(np.arange(h)[:,None,None]<250)
xs=np.arange(X0,w); hz=np.interp(xs,[1282,1330,1400,1450,1500,1560,1620,1680,1728],[262,286,297,300,294,287,290,300,304]); yy=np.arange(h)[:,None]
mk=np.clip((hz[None]-yy)/12+.5,0,1)*np.clip((xs-X0)/24,0,1)[None]; mk=cv2.GaussianBlur(mk.astype(np.float32),(0,0),2.5); x[:,X0:]=x[:,X0:]*(1-mk[...,None])+sky*mk[...,None]
T0=1575; mir=x[:,T0-(w-T0):T0][:,::-1]; k=np.zeros((h,w-T0),np.float32); k[296:606]=1; k=cv2.GaussianBlur(k,(0,0),5); k=np.minimum(k,np.clip(np.arange(w-T0)/16,0,1)[None]); x[:,T0:]=x[:,T0:]*(1-k[...,None])+mir*k[...,None]
def even(cx,cy,rx,ry):      # low-frequency blotch out, skin texture stays
    global x
    z=np.zeros((h,w),np.uint8); cv2.ellipse(z,(cx,cy),(rx,ry),-20,0,360,255,-1); lo=cv2.GaussianBlur(x,(0,0),6); hi=x-lo
    q=cv2.resize(lo.clip(0,255).astype(np.uint8),(w//4,h//4)); f=cv2.inpaint(q,cv2.resize(z,(w//4,h//4)),9,cv2.INPAINT_TELEA); f=cv2.GaussianBlur(cv2.resize(f,(w,h)).astype(np.float32),(0,0),8); m2=cv2.GaussianBlur(z.astype(np.float32)/255,(0,0),9)[...,None]; x=x*(1-m2*.85)+(f+hi)*m2*.85
even(882,1022,38,50); even(905,1085,30,34)
cv2.imwrite('T804y.png',np.clip(x,0,255).astype(np.uint8)); cv2.imwrite('ty.jpg',np.clip(x,0,255).astype(np.uint8)[0:500,1100:1728])
