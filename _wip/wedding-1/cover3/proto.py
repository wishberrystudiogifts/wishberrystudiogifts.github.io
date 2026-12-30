import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B=np.asarray(Image.open("out/c1-big.jpg").convert("RGB")).astype(np.float32)
FD="/home/claude/naslovna/_wip/wedding-1/fonts-ttf/della-respira-latin-400-normal.ttf"
QL=np.float32([(189,159),(1013,159),(1016,605),(188,606)]); QP=np.float32([(143,396),(272,404),(245,733),(106,729)])
def rmask(q,r):
    m=np.zeros(B.shape[:2],np.uint8); cv2.fillPoly(m,[q.astype(np.int32)],255); return m
def put(img,shot,q,m):
    s=np.asarray(Image.open(shot).convert("RGB")).astype(np.float32); h,w=s.shape[:2]
    W=cv2.warpPerspective(s,cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q),(1200,900),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    k=(cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)/255)[...,None]; return img*(1-k)+W*k
white=(B.min(2)>225).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(white,8); o=1+np.argsort(st[1:,4])[::-1]
mL,mP=[cv2.dilate(cv2.morphologyEx((lab==k).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((9,9))),np.ones((7,7))) for k in o[:2]]
def make(l,p,out):
    im=put(B.copy(),l,QL,mL); im=put(im,p,QP,mP); im=Image.fromarray(np.clip(im,0,255).astype(np.uint8))
    v=Image.new("L",(1200,900),0); d=ImageDraw.Draw(v)
    for y in range(150): d.line((0,y,1200,y),fill=int(215*(1-max(0,y-95)/55)))
    im.paste(Image.new("RGB",(1200,900),(255,244,226)),(0,0),v)
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FD,84); g=ImageFont.truetype(FD,33)
    d.text((600,78),"WEDDING WEBSITE",font=f,fill=(62,40,30),anchor="ms"); d.text((600,122),"ANIMATED INVITATION  +  RSVP",font=g,fill=(168,70,34),anchor="ms",stroke_width=0)
    im.save(out,quality=92); return im
a=[("shots4/w820-16-photo-c.png","shots2/phone-12-letter.png","out/P1.jpg"),("shots4/w700-00-arrive.png","shots2/phone-12-letter.png","out/P2.jpg"),("shots4/w700-16-photo-c.png","shots2/phone-12-letter.png","out/P3.jpg")]
ims=[make(*x) for x in a]
S=Image.new("RGB",(1810,1370),(255,255,255))
for i,im in enumerate(ims): S.paste(im.resize((900,675)),((i%2)*910,(i//2)*685))
for i,im in enumerate(ims+[Image.open("out/FIN-view.jpg")]): S.paste(im.resize((190,143),Image.LANCZOS),(920+i*205,700))
S.save("out/proto.jpg",quality=88)
g=Image.open("out/mreza-konkurenti.jpg").copy()
for im,(x,y) in [(ims[0],(340,153)),(ims[1],(672,298))]: g.paste(im.resize((160,120),Image.LANCZOS).crop((0,0,160,120)),(x,y+3))
g.save("out/mreza2.jpg",quality=92)
