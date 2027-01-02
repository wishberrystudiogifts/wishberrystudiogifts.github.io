exec(open('/home/claude/ny/_wip/new-year/tools/tel.py').read())
import sys
cv2.imwrite('/tmp/ph.png',cv2.resize(cv2.imread(S0+'hf-701.webp'),(1170,2730))[100:2632])
o=bg(int(sys.argv[1]),int(sys.argv[2]))
r=np.random.default_rng(9)
for _ in range(26): o=star(o,r.uniform(80,W-80),r.uniform(80,H-80),r.uniform(16,34),r.uniform(0,6))
F,A=phone('/tmp/ph.png',900);o=put(o,F,A,420,330);o=put(o,F,A,1390,330)
cv2.imwrite('/tmp/p.jpg',np.clip(o,0,255).astype(np.uint8),[1,90])
