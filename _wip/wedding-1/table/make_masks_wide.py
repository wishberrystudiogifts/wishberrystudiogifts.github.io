"""The wide scene (270512, 2048x1152): masks, flame sheet, spec for evening.js; same meaning as make_masks.py."""
import cv2, numpy as np, json
im=cv2.imread('src/scena-s-270512_00001_.png'); H,W=im.shape[:2]; f=im.astype(np.float32); L=f.min(2); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s); g1=f.mean(2)
poly=lambda p:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.int32(p)],255,cv2.LINE_AA)/255.; ell=lambda x,y,a,b:np.clip((1.04-np.hypot((xx-x)/a,(yy-y)/b))/.08,0,1)
s=((g1>140)&(L>115)&(yy<450)).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(s,connectivity=4); sky=np.isin(lab,[i for i in range(1,n) if st[i,4]>2500]).astype(np.uint8); sky=G(cv2.morphologyEx(sky,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),1.2)
det=G(abs(g1-G(g1,2.2)),5); hard=cv2.erode(cv2.morphologyEx((det>3).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
arch=(ell(862,440,270,232)*(yy<=440)+((abs(xx-862)<270)&(yy>440)&(yy<655)))*(1-(ell(862,440,112,150)*(yy<=440)+((abs(xx-862)<112)&(yy>440))))*(1-sky)*np.clip((650-yy)/50,0,1)*G(hard,2.5)
flow=np.clip(ell(880,770,125,72),0,1)*(yy>690)
top=poly([(640,625),(1090,625),(1330,840),(1668,1040),(1668,1090),(90,1090),(90,1040),(420,840)]); cloth=poly([(530,1085),(1228,1085),(1240,1152),(520,1152)])*.42; obj=poly([(600,625),(760,520),(1000,520),(1120,625),(1340,840),(420,840)])*np.clip((G(g1,1)-60)/60,0,1)
r=np.clip(np.maximum(np.maximum(G(top,4),G(obj,2)),G(cloth,3)),0,1); m=(np.dstack([sky,np.clip(G(arch,2)+G(flow,8),0,1),r])*255).astype(np.uint8); m=cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA); cv2.imwrite('art/scena-s-maska.webp',m,[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('/tmp/mvs.jpg',cv2.addWeighted(cv2.resize(im,(W//2,H//2)),.55,m,.45,0))
B=[(47,88),(264,140),(436,174),(588,197),(736,212),(892,217),(1037,213),(1183,201),(1324,184),(1433,164),(1558,139),(1701,109),(1853,69)]
# bulbs and flames: centre of the bright core, measured
def core(x,y,rx,ry,thr):
    p=f[max(0,y-ry):y+ry,max(0,x-rx):x+rx]; w=(p[...,1]>thr)*np.clip(p[...,1]-thr,0,None); Y,X=np.nonzero(w); w=w[Y,X]; return max(0,x-rx)+(X*w).sum()/w.sum(),max(0,y-ry)+(Y*w).sum()/w.sum(),max(0,y-ry)+Y.min(),max(0,y-ry)+Y.max()
bulbs=[[round(v,1) for v in core(x,y,16,18,205)[:2]] for x,y in B]; FL=[]
for x,y in ((808,544),(870,516),(940,555)): cx,cy,t,b=core(x,y,12,34,225); FL.append((round(cx,1),int(b)+1,int(b-t)))
print('bulbs',bulbs); print('flames',FL)
w,h,b=36,72,8; foot=h-b; back=im.copy(); sheet=np.zeros((h*len(FL),w,3),np.uint8)
for x,y,q in FL:
    q=min(q,46); m2=np.zeros((H,W),np.uint8); cv2.ellipse(m2,(round(x),round(y-q*.47)),(12,round(q*.72)),0,0,360,1,-1); m2[round(y)-6:round(y)+1,round(x)-5:round(x)+6]=1; m2[round(y)+1:]=0; back=cv2.inpaint(back,m2,3,cv2.INPAINT_TELEA)
back=np.minimum(back,im)
for i,(x,y,q) in enumerate(FL): x0,y0=round(x)-w//2,round(y)-foot; sheet[i*h:(i+1)*h]=back[y0:y0+h,x0:x0+w]
cv2.imwrite('art/plamenovi-s.webp',sheet,[cv2.IMWRITE_WEBP_QUALITY,101]); cv2.imwrite('/tmp/bs.png',cv2.resize(np.hstack([im[470:620,770:980],back[470:620,770:980]]),None,fx=3,fy=3))
json.dump({"sceneW":W,"sceneH":H,"w":w,"h":h,"below":b,"flames":[dict(x=x,y=y,height=min(q,46)) for x,y,q in FL],"bulbs":bulbs,"windows":[[1255,448,11,15]],"dark_window":[1213.6,447.8,4.5,9],"light":[872,800,520,300,150],"arch":[330,630],"horizon":415,"camera":[870,620],"meadow":[470,640]},open('scena-s.json','w'),indent=1)
