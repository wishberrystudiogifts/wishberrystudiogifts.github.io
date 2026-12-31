import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); cx,cy,R=map(int,sys.argv[3:6]); K=3; n=2*R*K+60; b=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(b); o=n//2
d.ellipse([o-R*K,o-R*K,o+R*K,o+R*K],fill=(250,243,230,255)); r=int(R*K*.915); d.ellipse([o-r,o-r,o+r,o+r],outline=(164,74,38,255),width=5)
def t(s,f,sz,y,c):
    F=ImageFont.truetype('/home/claude/'+f+'.ttf',int(sz*K)); d.text((o,o+int(y*K)),s,font=F,fill=c,anchor='mm')
ink=(52,30,34,255); ru=(150,58,26,255); q=R/200
t('YOU TYPE',      'DR',44*q,-86*q,ink); t('your details','CO',92*q,-22*q,ru); t('READY IN MINUTES','DR',27*q,48*q,ink); t('no Canva needed','CI',35*q,94*q,ink)
b=b.resize((n//K,n//K),Image.LANCZOS); w=b.size[0]; sh=Image.new('RGBA',im.size,(0,0,0,0)); s=Image.new('RGBA',b.size,(0,0,0,0)); s.putalpha(b.getchannel('A').point(lambda v:int(v*.42))); sh.paste(s,(cx-w//2+6,cy-w//2+12)); sh=sh.filter(ImageFilter.GaussianBlur(14))
im=Image.alpha_composite(im.convert('RGBA'),sh); im.alpha_composite(b,(cx-w//2,cy-w//2)); im=im.convert('RGB'); im.save(sys.argv[2],quality=95,subsampling=0); im.resize((1200,900),Image.LANCZOS).save(sys.argv[2][:-4]+'-1200.jpg',quality=93)
