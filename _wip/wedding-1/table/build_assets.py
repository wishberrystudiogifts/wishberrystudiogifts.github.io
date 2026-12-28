"""Everything the guest downloads for "A Seat at the Long Table", from art/ and src/ into the product folder. Usage: build_assets.py PRODUCT_DIR SOUND_DIR"""
import cv2, sys, os, json, shutil
P,SND=sys.argv[1],sys.argv[2]; A=P+'/assets/'
def w(src,dst,width=None,q=80,aq=None):
    im=cv2.imread(src,cv2.IMREAD_UNCHANGED)
    if width: im=cv2.resize(im,(width,round(im.shape[0]*width/im.shape[1])),interpolation=cv2.INTER_AREA)
    cv2.imwrite(A+dst,im,[cv2.IMWRITE_WEBP_QUALITY,q]); print(dst,os.path.getsize(A+dst)//1024,'KB',im.shape[1::-1])
w('art/scena-u.png','scene.webp',q=82); w('src/scena-s-270512_00001_.png','scene-wide.webp',q=80)
for n in ('scena-u-maska','scena-s-maska','plamenovi','plamenovi-s'): shutil.copy('art/'+n+'.webp',A+{'scena-u-maska':'scene-mask','scena-s-maska':'scene-wide-mask','plamenovi':'flames','plamenovi-s':'flames-wide'}[n]+'.webp')
for n,q in (('env-back',62),('env-flap',78),('env-flapin',74),('env-pocket',78)): w('art/'+n+'.webp',n+'.webp',1080,q)
import numpy as np
s=cv2.resize(cv2.imread('art/seal.webp',-1),(330,293),interpolation=cv2.INTER_AREA).astype(np.float32); W,H=372,337; c=np.zeros((H,W,4),np.float32); c[22:22+293,23:23+330]=s; a=c[...,3]/255; B=lambda x,sg,dx,dy:cv2.GaussianBlur(np.roll(x,(dy,dx),(0,1)),(0,0),sg)
sh=np.clip(1-(1-.50*B(a,2.6,2,4))*(1-.34*B(a,7,5,8)),0,1)*(1-a); al=a+sh; c[...,:3]=(c[...,:3]*a[...,None]+np.array([10,20,52])*sh[...,None])/np.maximum(al,1e-3)[...,None]; c[...,3]=al*255; cv2.imwrite(A+'env-seal.webp',np.clip(c,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
z=cv2.resize(cv2.imread('art/sealback.webp',-1),(330,293),interpolation=cv2.INTER_AREA); c=np.zeros((H,W,4),np.uint8); c[H-22-293:H-22,23:23+330]=z; cv2.imwrite(A+'env-sealback.webp',c,[cv2.IMWRITE_WEBP_QUALITY,84])
open(P+'/evening-data.js','w').write('/* made by _wip/wedding-1/table/build_assets.py from scena-u.json and scena-s.json */\nwindow.WBScenes = '+json.dumps({'u':json.load(open('scena-u.json')),'s':json.load(open('scena-s.json'))},separators=(',',':'))+';\n')
shutil.copy('evening.js',P+'/evening.js')
for n in ('ambijent','zvono','serenada'): shutil.copy(SND+'/'+n+'.m4a',P+'/sound/'+{'ambijent':'evening','zvono':'bell','serenada':'serenade'}[n]+'.m4a')
