import numpy as np,cv2,sys
U='/mnt/user-data/uploads/ComfyUI-Shared/output/gal2/'
v=cv2.imread(U+'vB_00001_.png'); H,W=v.shape[:2]
# staklo: tamno-crvena/roze povrsina unutar luka
m=np.zeros((H,W),np.uint8); x0,x1,yt,yb=228,860,118,1612; r=(x1-x0)//2; cx=(x0+x1)//2
cv2.circle(m,(cx,yt+r),r,255,-1); cv2.rectangle(m,(x0,yt+r),(x1,yb),255,-1)
dbg=v.copy(); cv2.drawContours(dbg,cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],-1,(0,255,0),2)
cv2.imwrite('dbg.png',dbg[40:1840,110:966])
rng=np.random.default_rng(3)
n=sum(cv2.resize(rng.random((max(2,H//s),max(2,W//s))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for s,w in((400,.5),(160,.3),(60,.2)))
n=(n-n.min())/(n.max()-n.min())
yy=np.arange(H)[:,None]/1.; fade=np.clip((1440-yy)/230,0,1)
d=cv2.distanceTransform(m,cv2.DIST_L2,5); edge=np.clip(d/90,0,1)**.7
a=(m/255.)*(.80+.16*n)*fade*(.72+.28*edge); a=cv2.GaussianBlur(a.astype(np.float32),(5,5),0)*(m/255.)
soft=cv2.GaussianBlur(v,(0,0),75).astype(np.float32)
fog=np.array([205,208,240],np.float32)  # BGR blush
o=v*(1-a[...,None])+(.12*soft+.88*fog)*a[...,None]
o=np.clip(o+rng.normal(0,1.6,o.shape)*(a[...,None]>0),0,255).astype(np.uint8)
c=o[40:1840,110:966]; cv2.imwrite('mir.png',cv2.resize(c,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_LANCZOS4)); print(c.shape)
s=cv2.imread(U+'vC_00001_.png'); print(s.shape); cv2.imwrite('strip.png',s[132:1530,120:928])
