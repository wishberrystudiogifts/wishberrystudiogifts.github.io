"""The envelope laid on the table (perspective, dusk tint, contact shadow) and the first/last frame for Wan. Usage: table_frames.py OUTDIR"""
import cv2, numpy as np, sys
QUAD=np.float32([(375,1581),(715,1569),(739,1741),(363,1755)])       # Fable's corners on the 1152x2048 photo
def lay(scene,env,quad=QUAD,k=.86,lift=0):
    H,W=scene.shape[:2]; h,w=env.shape[:2]; SS=3; S=np.diag([1/SS,1/SS,1]).astype(np.float64); M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),quad*SS)
    x0,y0=(quad.min(0)-90).astype(int); x1,y1=(quad.max(0)+90).astype(int); T=np.array([[1,0,-x0*SS],[0,1,-y0*SS],[0,0,1.]]); size=((x1-x0)*SS,(y1-y0)*SS)
    e=env.astype(np.float32); e[...,:3]*=e[...,3:]/255; small=cv2.GaussianBlur(e,(0,0),1.0)
    o=cv2.resize(cv2.warpPerspective(small,T@M,size,flags=cv2.INTER_AREA),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); a=o[...,3]/255
    r=scene[y0:y1,x0:x1].astype(np.float32); G=lambda s,dx,dy:cv2.GaussianBlur(np.roll(a,(dy,dx),(0,1)),(0,0),s)
    for s,dx,dy,q in ((1.6,1,2,.55),(6,3,7,.42),(20,4,12,.22)): r*=(1-q*G(s,dx,dy))[...,None]
    tint=np.array([.97,.93,1.0])*k*1.03; r=r*(1-a[...,None])+o[...,:3]*tint; rng=np.random.default_rng(4); r+=cv2.GaussianBlur(rng.standard_normal(r.shape[:2]).astype(np.float32),(0,0),.8)[...,None]*a[...,None]*3.2
    out=scene.copy(); out[y0:y1,x0:x1]=np.clip(r,0,255); return out
if __name__=='__main__':
    sc=cv2.imread('art/scena-u.png'); env=cv2.imread('art/closed-SL.webp',-1); on=lay(sc,env); cv2.imwrite(sys.argv[1]+'/scena-u-koverta.png',on)
    for n,i in (('dostava-prvi',sc),('dostava-poslednji',on)): cv2.imwrite(f'{sys.argv[1]}/{n}.png',cv2.resize(i[:1996],(960,1664),interpolation=cv2.INTER_AREA))
    # only the near end of the table is filmed (the rest stays the photo): 1152x664 from y=1262 -> 832x480, sharper than filming the whole picture
    for n,i in (('ruka-prvi',sc),('ruka-poslednji',on)): cv2.imwrite(f'{sys.argv[1]}/{n}.png',cv2.resize(i[1262:1926],(832,480),interpolation=cv2.INTER_AREA))
