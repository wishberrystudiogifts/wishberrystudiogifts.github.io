import cv2,numpy as np,os,sys
from PIL import Image
U='/mnt/user-data/uploads/ComfyUI-Shared/output/gal2/'; O='site/assets/'
# karmin: izrez sa zelene podloge
v=cv2.imread(U+'lip_00001_.png'); h,w=v.shape[:2]
m=np.full((h,w),cv2.GC_BGD,np.uint8); poly=np.array([[425,130],[600,120],[1010,1070],[720,1190],[560,840],[420,300]]); poly2=np.array([[480,165],[545,300],[600,420],[930,1040],[760,1130],[610,800],[500,450],[440,260]])
cv2.fillPoly(m,[poly],cv2.GC_PR_FGD); cv2.fillPoly(m,[np.array([[480,200],[560,330],[610,430],[880,1030],[770,1080],[640,790],[540,470],[450,270]])],cv2.GC_FGD)
cv2.grabCut(v,m,None,np.zeros((1,65)),np.zeros((1,65)),8,cv2.GC_INIT_WITH_MASK)
a=np.where((m==1)|(m==3),255,0).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(a); a=np.where(l==1+np.argmax(s[1:,4]),255,0).astype(np.uint8)
a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((7,7))); a=cv2.erode(a,np.ones((3,3))); a=cv2.GaussianBlur(a,(0,0),1.1)
f=v.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]; hsv_y=(r+g)/2
lum=.3*r+.59*g+.11*b; t=np.clip((60-(r-g))/30,0,1); hi=np.clip((lum-150)/90,0,1)
f[...,2]=t*lum*(1.17-.07*hi)+(1-t)*r; f[...,1]=t*lum*(.92+.06*hi)+(1-t)*np.minimum(g,r*.95); f[...,0]=t*lum*(.56+.30*hi)+(1-t)*b
a[1140:]=0
o=np.dstack([np.clip(f,0,255).astype(np.uint8),a]); ys,xs=np.where(a>10); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
im=Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGRA2RGBA)); im=im.resize((im.width*620//im.height,620),Image.LANCZOS); im.save(O+'lipstick.webp',quality=92); print('lip',im.size, 'vrh', np.where(np.array(im)[...,3][:4].max(0)>40)[0][[0,-1]])
# ogledalo
src=U+'m2_00001_.png'; i=Image.open(src).convert('RGB'); k=i.width/1088
i=i.crop((round(44*k),0,round(1032*k),round(2060*k))); i=i.resize((1284,round(1284*i.height/i.width)),Image.LANCZOS)
def edges(im,foot):
    x=np.arange(im.width)[None,:]; y=np.arange(im.height)[:,None]; r=165-(105*np.clip((y-1000)/200,0,1) if foot else 0*y)
    al=np.clip(x/66,0,1)*np.clip((im.width-1-x)/r,0,1); al=al*al*(3-2*al); q=im.convert('RGBA'); q.putalpha(Image.fromarray((al*255).astype(np.uint8))); return q
edges(i.crop((0,0,1284,1500)),0).save(O+'mirror-top.webp',quality=88); edges(i.crop((0,1100,1284,2677)),1).save(O+'mirror-foot.webp',quality=88)
from PIL import ImageFilter
z=np.array(i).astype(np.float32)
c=z[:,2:22].mean(1,keepdims=True); e=np.repeat(c,64,1)*np.linspace(.70,1,64)[None,:,None]
e=np.clip(e+np.random.default_rng(1).normal(0,1.2,e.shape),0,255).astype(np.uint8); Image.fromarray(e[:1500]).save(O+'wall-top.webp',quality=92); Image.fromarray(e[1100:]).save(O+'wall-foot.webp',quality=92)
k=cv2.imread(U+'kiss_00001_.png').astype(np.float32); bg=np.median(k[:150].reshape(-1,3),0); d=np.clip((bg[1]-k[...,1]-14)/120,0,1); col=np.zeros_like(k); col[:]=(34,8,142); mix=np.clip((k[...,2:3]-60)/150,0,1); col=col*(1-mix)+np.array([62,34,196],np.float32)*mix
o=np.dstack([col,d*255]).astype(np.uint8)[290:820,85:925]; Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGRA2RGBA)).resize((560,353),Image.LANCZOS).save(O+'kiss.webp',quality=90)
s=Image.open(U+'vC2_00001_.png').convert('RGB'); s=s.crop((255,140,843,2256)); s.crop((0,0,588,1700)).resize((500,1446),Image.LANCZOS).save(O+'strip.webp',quality=88)
