# hands.py IN OUT : calms the orange hands of the T804 photo and lifts the dark right half a little
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]).convert('RGB'); k=im.width/2212
m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
P=[[(60,1659),(210,1180),(330,860),(400,700),(462,720),(462,1330),(560,1330),(1000,1330),(1000,800),(1060,800),(1130,960),(1215,1160),(1225,1659)],[(1000,660),(1100,655),(1100,780),(1000,815)]]
for p in P: d.polygon([(x*k,y*k) for x,y in p],fill=255)
d.rounded_rectangle([452*k,248*k,1000*k,1330*k],70*k,fill=0)
a=np.asarray(im).astype(float); m=np.asarray(m.filter(ImageFilter.GaussianBlur(10)))/255.
skin=np.clip((a[...,0]-a[...,2]-25)/50,0,1)*m; L=a@[.299,.587,.114]
n=L[...,None]+(a-L[...,None])*.78; n[...,1]+=3; o=a+(n*1.09-a)*skin[...,None]
r=Image.new('L',im.size,0); ImageDraw.Draw(r).rectangle([1080*k,430*k,2212*k,1080*k],fill=255)
r=np.asarray(r.resize((im.width//8,im.height//8)).filter(ImageFilter.GaussianBlur(16)).resize(im.size,Image.BICUBIC))/255.
o=o+(255*(o.clip(0,255)/255)**.86-o)*r[...,None]
Image.fromarray(o.clip(0,255).astype('uint8')).save(sys.argv[2],quality=95,subsampling=0)
