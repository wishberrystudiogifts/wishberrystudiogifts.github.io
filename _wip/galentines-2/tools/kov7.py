import cv2,numpy as np
D='/tmp/claude-tool-results/e667a38d-31ae-5200-be5d-2f619298e128/mcp-claude-artifacts-blob-1798696899514-'
a=cv2.imread(D+'rwidwo-f6c83ace.webp').astype(np.float32)
a=a[88:88+2200,16:16+1056]                     # bez ivice stola gore
g=a/255; g=np.clip(g,0,1)**.84; hsv=None
L=g@np.array([.114,.587,.299],np.float32); g=L[...,None]+(g-L[...,None])*1.16; g=g*np.array([1.0,1.0,1.045]); g=np.clip(g,0,1)
o=cv2.resize((g*255).astype(np.float32),(1290,int(2200*1290/1056)),interpolation=cv2.INTER_LANCZOS4); o=np.clip(o+.35*(o-cv2.GaussianBlur(o,(0,0),1.6)),0,255); cv2.imwrite('ekran-kov7.png',o.astype(np.uint8)); print(o.shape)
# pecat sa fotografije 513 na slozenoj koverti
b=cv2.imread(D+'cv45j5-1782cc38.webp').astype(np.float32); s=b[1070:1365,415:695].copy()
hsv=cv2.cvtColor(np.clip(s,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); m=np.zeros(s.shape[:2],np.uint8)
gc=np.full(s.shape[:2],cv2.GC_BGD,np.uint8); cv2.circle(gc,(139,146),131,cv2.GC_PR_FGD,-1); cv2.circle(gc,(139,146),100,cv2.GC_FGD,-1)
cv2.grabCut(s.astype(np.uint8),gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); m=((gc==1)|(gc==3)).astype(np.float32)
m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))),(0,0),1.0); cv2.imwrite('/tmp/k/sm.png',(np.hstack([m,m])*255))
np.savez('/tmp/k/seal.npz',s=s,m=m)
