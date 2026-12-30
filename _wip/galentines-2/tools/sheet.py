import sys,glob
from PIL import Image
out,h=sys.argv[1],int(sys.argv[2]); ims=[Image.open(p).convert('RGB') for p in sys.argv[3:]]
ims=[i.resize((round(i.width*h/i.height),h)) for i in ims]
w=Image.new('RGB',(sum(i.width+8 for i in ims),h),'white'); x=0
for i in ims: w.paste(i,(x,0)); x+=i.width+8
w.save(out,quality=88); print(w.size)
