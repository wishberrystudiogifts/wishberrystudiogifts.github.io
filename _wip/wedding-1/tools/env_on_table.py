#!/usr/bin/env python3
"""Lays OUR envelope (table/art/closed-SL.webp, the very one from the page) on the table of a photo, with the photo's camera, light, blur and grain.
usage: env_on_table.py PHOTO OUT  (28 Dec 2026, for T-naslovna-foto-281211)"""
import sys, numpy as np, cv2
ph=cv2.imread(sys.argv[1]).astype(np.float32); H,W=ph.shape[:2]; E=cv2.imread('_wip/wedding-1/table/art/closed-SL.webp',-1).astype(np.float32)
f,cx,cy,yh=2400.,W/2,H/2,250.; th=np.arctan((cy-yh)/f); hc=14.3                       # camera read from the photo: horizon of the hills, width of the phone
def ground(u,v):                                                                       # pixel -> cm on the table (x right, z away)
    d=np.array([(u-cx)/f,(v-cy)/f,1.]); y=d[1]*np.cos(th)+d[2]*np.sin(th); z=-d[1]*np.sin(th)+d[2]*np.cos(th); k=hc/y; return np.array([d[0]*k,z*k])
def pix(p,up=0.):
    x,z=p; y=hc-up; Y=y*np.cos(th)-z*np.sin(th); Z=y*np.sin(th)+z*np.cos(th); return [cx+f*x/Z,cy+f*Y/Z]
c=ground(1235,992); a=np.radians(7.); ex=np.array([np.cos(a),np.sin(a)]); ez=np.array([-np.sin(a),np.cos(a)]); w,h=11.3,8.07
G=[c-ex*w/2+ez*h/2,c+ex*w/2+ez*h/2,c+ex*w/2-ez*h/2,c-ex*w/2-ez*h/2]                    # far left, far right, near right, near left
K=3; q=lambda up,g=G:np.float32([pix(p,up) for p in g])*K
def warp(im,quad,s=(1400,1000)): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32([[0,0],[s[0],0],[s[0],s[1]],[0,s[1]]]),quad),(W*K,H*K),flags=cv2.INTER_AREA)
big=cv2.resize(ph,(W*K,H*K),interpolation=cv2.INTER_CUBIC)
def shade(big,g,up,s,k):
    m=np.zeros((H*K,W*K),np.uint8); cv2.fillPoly(m,[np.round(q(up,g)).astype(np.int32)],255); m=cv2.GaussianBlur(cv2.resize(m,(W,H)).astype(np.float32)/255,(0,0),s); return big*(1-k*cv2.resize(m,(W*K,H*K)))[...,None]+cv2.resize(m,(W*K,H*K))[...,None]*k*np.array([10,12,20])
off=lambda dx,dz:[p+np.array([dx,dz]) for p in G]
big=shade(big,off(.0,-.75),0,11,.46); big=shade(big,off(.03,-.16),0,2.6,.62)              # sky behind: the wide shadow comes toward the camera; the thin one where the paper touches
al=E[...,3:]/255; side=warp(np.dstack([np.full(E.shape[:2],v,np.float32) for v in (34,52,112)]+[E[...,3]]),q(0.02)); top=warp(E,q(.13))
def over(b,l): a=l[...,3:]/255; return b*(1-a)+l[...,:3]*a
for up in np.linspace(.01,.12,5): 
    e=warp(np.dstack([np.full(E.shape[:2],v*(.62+1.4*up),np.float32) for v in (40,62,132)]+[E[...,3]]),q(up)); big=over(big,e)
t=top.copy(); yy=np.linspace(0,1,H*K)[:,None]; xx=np.linspace(0,1,W*K)[None,:]
lin=t[...,:3]*np.array([.86,.75,.74]); lin=lin*(1+.10*np.clip((xx-.55)*2,0,1))[...,None]; t[...,:3]=lin; t=cv2.GaussianBlur(t,(0,0),K*.55); big=over(big,t)
res=cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA); m=cv2.resize(top[...,3],(W,H))[...,None]/255; res+=np.random.default_rng(5).normal(0,2.2,(H,W))[...,None]*m
cv2.imwrite(sys.argv[2],np.clip(res,0,255).astype(np.uint8)); print('corners',(q(.13)/K).round().tolist())
