"""Scene data for evening.js: masks (R = catches candle light, G = arch and leaves, B = open sky), flame sheet, spec. Coordinates = pixels of the 1152x2048 scene."""
import cv2, numpy as np, json
im=cv2.imread('art/scena-u.png'); H,W=im.shape[:2]; f=im.astype(np.float32); L=f.min(2); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
poly=lambda p:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.int32(p)],255,cv2.LINE_AA)/255.; ell=lambda x,y,a,b:np.clip((1.04-np.hypot((xx-x)/a,(yy-y)/b))/.08,0,1)
s=((f.mean(2)>158)&(L>128)&(yy<540)).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(s,connectivity=4); sky=np.isin(lab,[i for i in range(1,n) if st[i,4]>2500]).astype(np.uint8)
sky=cv2.morphologyEx(sky,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); sky[:300][:, 60:1090]=1; sky=G(sky,1.2)
arch=(ell(571,655,318,312)*(yy<=655)+((abs(xx-571)<318)&(yy>655)&(yy<880)))*(1-(ell(571,655,112,185)*(yy<=655)+((abs(xx-571)<112)&(yy>655))))*(1-sky)
arch=np.clip(arch,0,1)*np.clip((875-yy)/60,0,1)
g1=f.mean(2); det=G(abs(g1-G(g1,2.2)),5); hard=(det>3.0).astype(np.uint8); hard=cv2.morphologyEx(hard,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); hard=cv2.erode(hard,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))   # flowers are sharp, the hills behind are not
arch=arch*G(hard,2.5)
flow=np.clip(ell(560,1085,165,120)+ell(545,1190,170,95),0,1)*(yy>945)*(1-np.clip(1.6-abs(xx-549)/14,0,1)); g=np.clip(G(arch,3)+G(flow,9),0,1)
top=poly([(330,858),(808,858),(1000,1130),(1152,1470),(1152,1905),(0,1905),(0,1440),(130,1130)]); obj=poly([(300,850),(395,785),(560,740),(735,785),(830,850),(1010,1130),(990,1290),(130,1290),(110,1130)])*np.clip((G(f.mean(2),1)-60)/60,0,1)
cloth=poly([(170,1850),(935,1850),(955,2048),(140,2048)])*.42; r=np.clip(np.maximum(np.maximum(G(top,4),G(obj,2)),G(cloth,3)),0,1); m=(np.dstack([sky,g,r])*255).astype(np.uint8); m=cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA); cv2.imwrite('art/scena-u-maska.webp',m,[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('/tmp/mv.jpg',np.hstack([m,cv2.addWeighted(cv2.resize(im,(W//2,H//2)),.5,m,.5,0)]))
# flames: x, foot y, height (measured on a 500 % crop). Behind each: the photo with the flame painted out
FL=[(493.4,890,26),(516.8,813,21),(549.8,764,21),(549.8,905,40),(588.4,797,22),(607.8,893,25)]; w,h,b=32,60,8; foot=h-b; sheet=np.zeros((h*len(FL),w,3),np.uint8); back=im.copy()
hot=((f[...,2]>205)&(f[...,2]-f[...,0]>18)|(L>226)).astype(np.uint8)
for x,y,q in FL:
    m2=np.zeros((H,W),np.uint8); cv2.ellipse(m2,(round(x),round(y-q*.47)),((12,round(q*.78)) if y<850 else (9,round(q*.6))),0,0,360,1,-1,cv2.LINE_4); m2[round(y)-5:round(y)+1,round(x)-4:round(x)+5]=1; m2[round(y)+1:]=0; back=cv2.inpaint(back,m2,3,cv2.INPAINT_TELEA)
back=np.minimum(back,im)
for i,(x,y,q) in enumerate(FL): x0,y0=round(x)-w//2,round(y)-foot; sheet[i*h:(i+1)*h]=back[y0:y0+h,x0:x0+w]
cv2.imwrite('art/plamenovi.webp',sheet,[cv2.IMWRITE_WEBP_QUALITY,101]); cv2.imwrite('/tmp/back.png',cv2.resize(back[720:920,440:660],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
json.dump({"sceneW":W,"sceneH":H,"w":w,"h":h,"below":b,"flames":[dict(x=x,y=y,height=q) for x,y,q in FL],"bulbs":[[21.8,223.4],[131.4,264.9],[243.2,295.8],[355.8,318],[477.5,330.7],[603.4,333.9],[733.6,321.7],[862.8,296.7],[984.6,263.6],[1104.7,222.1]],
 "windows":[[919.2,549.7,12,17],[1093.5,566,11,11]],"dark_window":[896,543.5,7,12],"light":[556,1125,400,560,230],"arch":[430,860],"horizon":505,"camera":[560,1010],"meadow":[610,900]},open('scena-u.json','w'),indent=1)
