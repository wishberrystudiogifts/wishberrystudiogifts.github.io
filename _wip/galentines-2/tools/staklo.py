# 2 Jan 2027: a real mirror. Cuts the painted glass out of mirror-top/foot and prepares the reflected room (src/soba-7112.webp, Z-Image Turbo, seed 7112).
#   python3 _wip/galentines-2/tools/staklo.py <folder with the old mirror-*.webp> <assets folder> [debug folder]
import sys,cv2,numpy as np
from PIL import Image
I,O=sys.argv[1:3];D=sys.argv[3] if len(sys.argv)>3 else None
def rd(n): return np.array(Image.open(f'{I}/{n}').convert('RGBA')).astype(np.float32)
X0,X1,Y0=226.5,1061.5,171;R=(X1-X0)/2;CX=(X0+X1)/2    # measured on the photo (2 Jan)
Z=1669/1284                # the pictures are 1.3 x the stage
def arch(h,w,y0,grow):     # the glass as an arch in stage units, soft edge; y0 = where this picture starts
    y,x=np.mgrid[0:h,0:w].astype(np.float32);x=(x+.5)/Z;y=(y+.5)/Z+y0;cy=Y0+R
    d=np.where(y<cy,np.hypot(x-CX,y-cy)-R,np.abs(x-CX-grow)-R-grow);return np.clip(.5-d*Z/1.6,0,1)
for n,y0 in(('mirror-top.webp',0),('mirror-foot.webp',1100)):
    a=rd(n);h,w=a.shape[:2];g=arch(h,w,y0,1. if 'foot' in n else 0.)
    if 'foot' in n:
        rgb=a[...,:3].astype(np.uint8);bgr=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
        m=np.full((h,w),cv2.GC_BGD,np.uint8);k=g>.5
        m[k]=cv2.GC_FGD                                             # glass for sure, except near the bag, the flowers and the lower frame
        bot=1775;m[bot+8:]=cv2.GC_BGD;m[bot-30:bot+8][k[bot-30:bot+8]]=cv2.GC_PR_FGD
        bag=np.zeros_like(m);cv2.fillPoly(bag,[np.array([[270,1590],[500,1590],[570,1830],[270,1830]])],1);m[(bag>0)&k&(np.arange(h)[:,None]<bot+8)]=cv2.GC_PR_FGD
        fl=np.zeros_like(m);cv2.fillPoly(fl,[np.array([[1400,1570],[1235,1570],[1180,1830],[1400,1830]])],1);m[(fl>0)&k&(np.arange(h)[:,None]<bot+8)]=cv2.GC_PR_FGD
        cv2.grabCut(bgr,m,None,np.zeros((1,65)),np.zeros((1,65)),8,cv2.GC_INIT_WITH_MASK)
        q=np.where((m==1)|(m==3),255,0).astype(np.uint8);c,l,s,_=cv2.connectedComponentsWithStats(q);q=np.where(l==1+np.argmax(s[1:,4]),255,0).astype(np.uint8)
        q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((9,9)));q=cv2.dilate(q,np.ones((3,3)));q=cv2.GaussianBlur(q.astype(np.float32),(0,0),1.1)/255;g=np.minimum(g,q)
    a[...,3]*=1-g;Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{O}/{n}',quality=90,method=6)
    if D: t=np.zeros_like(a[...,:3])+np.array([0,200,0]);al=a[...,3:]/255;Image.fromarray((a[...,:3]*al+t*(1-al)).astype(np.uint8)).save(f'{D}/{n[:-5]}.png')
# the room: mirrored (it is a reflection), the far-away softness of a reflection, a touch of blush silver, lighter where the words go
s=np.array(Image.open('_wip/galentines-2/src/soba-7112.webp').convert('RGB')).astype(np.float32)
q=np.zeros(s.shape[:2],np.uint8);cv2.fillPoly(q,[np.array([[712,1375],[785,1375],[785,1460],[712,1460]])],255);s=cv2.inpaint(s.astype(np.uint8),q,9,cv2.INPAINT_TELEA).astype(np.float32)   # the balloon weight
s=cv2.resize(s,None,fx=1.25,fy=1.25,interpolation=cv2.INTER_CUBIC);s=cv2.GaussianBlur(s,(0,0),3.6)
s=(s-205)*1.06+201
L=cv2.GaussianBlur(s.mean(2),(0,0),9);s+=(np.clip(196-L,0,200)*.62)[...,None]*np.array([1.04,.98,.97])   # no dark corner under the lipstick (the date stands over the armchair)
Image.fromarray(np.clip(s,0,255).astype(np.uint8)).save(f'{O}/room.webp',quality=84,method=6);print(s.shape)
