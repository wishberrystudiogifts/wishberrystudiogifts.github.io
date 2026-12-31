import sys, numpy as np
from PIL import Image, ImageEnhance
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)*np.float32([1.03,1.004,.965]); x=im/255; x=np.clip(x+(x-.5)*.09*(1-np.abs(x-.5)*2)*2,0,1)
o=ImageEnhance.Color(Image.fromarray((x*255).astype(np.uint8))).enhance(1.07); o.save(sys.argv[2],quality=95,subsampling=0); o.resize((1200,900),Image.LANCZOS).save(sys.argv[2][:-4]+'-1200.jpg',quality=93)
