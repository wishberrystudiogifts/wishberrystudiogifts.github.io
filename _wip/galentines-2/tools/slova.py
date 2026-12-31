# letters.js from a real script font: outlines (crisp shapes) + the way a hand would write them (skeleton of each letter, traced left to right).
# slova.py <font.woff2> <letters.js> "<font credit>"
import sys,json,math
import numpy as np,cv2
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import BasePen
from skimage.morphology import skeletonize
from scipy import ndimage as ND
f=TTFont(sys.argv[1]);cm=f.getBestCmap();gs=f.getGlyphSet();E=1000/f['head'].unitsPerEm;hm=f['hmtx']
CH=' !"#$%&\'()*+,-./0123456789:;=?@ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖØÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöøùúûüýßŠšŽžČčĆćĐđ’'
class Flat(BasePen):
    def __init__(s,g):super().__init__(g);s.c=[];s.d=[]
    def _moveTo(s,p):s.c.append([p]);s.d.append('M%d %d'%(round(p[0]*E),round(p[1]*E)))
    def _lineTo(s,p):s.c[-1].append(p);s.d.append('L%d %d'%(round(p[0]*E),round(p[1]*E)))
    def _curveToOne(s,a,b,c):
        o=s.c[-1][-1]
        for i in range(1,13):
            t=i/12;u=1-t;s.c[-1].append(tuple(u**3*o[k]+3*u*u*t*a[k]+3*u*t*t*b[k]+t**3*c[k] for k in(0,1)))
        s.d.append('C'+' '.join(str(round(v*E)) for q in(a,b,c) for v in q))
    def _closePath(s):s.d.append('Z')
R=.5;PAD=60
def trace(sk,dist):
    P=set(zip(*np.nonzero(sk)));N=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if(a or b) and(p[0]+a,p[1]+b) in P]
    J={p for p in P if len(N(p))>2};E1={p for p in P if len(N(p))==1}
    lab,n=ND.label(np.isin(np.arange(sk.size).reshape(sk.shape),[a*sk.shape[1]+b for a,b in J]),np.ones((3,3)));cen={i:tuple(np.mean(np.argwhere(lab==i),0)) for i in range(1,n+1)}
    node=lambda p:('J',lab[p]) if p in J else ('E',p)
    seg=[];used=set()
    for s in list(E1)+list(J):
        for q in N(s):
            if q in J or (s,q) in used: 
                continue
            path=[s,q];used.add((s,q));prev=s
            while path[-1] not in J and path[-1] not in E1:
                nx=[r for r in N(path[-1]) if r!=prev and r not in path[-4:]]
                if not nx: break
                jj=[r for r in nx if r in J];r=jj[0] if jj else nx[0];prev=path[-1];path.append(r)
            used.add((path[-1],path[-2]));seg.append([node(path[0]),node(path[-1]),path])
    seen={p for s in seg for p in s[2]}|J
    left=P-seen
    while left:                                       # closed loops without a junction (o, 0)
        a=min(left,key=lambda p:(p[0],p[1]));path=[a];left.discard(a)
        while True:
            nx=[r for r in N(path[-1]) if r in left]
            if not nx: break
            path.append(nx[0]);left.discard(nx[0])
        if len(path)>6:path.append(path[0]);seg.append([('L',a),('L',a),path])
    # short spurs out
    out=[]
    for s in seg:
        L=len(s[2]);e=[k for k in(0,1) if s[k][0]=='E']
        if len(e)==1 and L<dist[s[2][len(s[2])//2]]*1.25+3: continue
        out.append(s)
    return out,cen
def order(seg,cen):
    strokes=[];un=list(range(len(seg)));cur=None
    pos=lambda nd,p:cen[nd[1]] if nd[0]=='J' else p
    while un:
        c=[]
        for i in un:
            for d in(0,1):
                nd=seg[i][d];p=seg[i][2][0 if d==0 else -1];free=0 if nd[0]=='E' else 60
                c.append(((math.hypot(p[0]-cur[0],p[1]-cur[1]) if cur else p[1]*1.0+p[0]*.25)+free,i,d))
        _,i,d=min(c);line=[]
        while True:
            un.remove(i);pt=seg[i][2] if d==0 else seg[i][2][::-1];a=seg[i][d];b=seg[i][1-d]
            pt=[pos(a,pt[0])]+pt[1:-1]+[pos(b,pt[-1])];line+=pt[(1 if line else 0):]
            if b[0]!='J': break
            v=np.array(line[-1])-np.array(line[max(0,len(line)-9)]);best=None
            for j in un:
                for e in(0,1):
                    if seg[j][e]==b:
                        q=seg[j][2] if e==0 else seg[j][2][::-1];w=np.array(q[min(8,len(q)-1)])-np.array(cen[b[1]]);an=math.acos(max(-1,min(1,float(v@w)/(np.linalg.norm(v)*np.linalg.norm(w)+1e-6))))
                        if best is None or an<best[0]:best=(an,j,e)
            if best is None or best[0]>2.2: break
            i,d=best[1],best[2]
        strokes.append(line);cur=line[-1]
    return strokes
def rdp(p,e):
    if len(p)<3:return p
    a,b=p[0],p[-1];d=b-a;l=np.hypot(*d)
    D=np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/l if l>1e-6 else np.hypot(*(p-a).T);i=int(np.argmax(D))
    return np.vstack([rdp(p[:i+1],e)[:-1],rdp(p[i:],e)]) if D[i]>e else np.vstack([a,b])
o={}
for ch in CH:
    if ord(ch) not in cm: continue
    g=cm[ord(ch)];pen=Flat(gs);gs[g].draw(pen);adv=round(hm[g][0]*E)
    if not pen.c:o[ch]=[adv,'',[],0];continue
    al=np.vstack([np.array(c) for c in pen.c])*E;x0,y0=al.min(0)-PAD;x1,y1=al.max(0)+PAD;W,H=int((x1-x0)*R),int((y1-y0)*R);m=np.zeros((H,W),np.int32)
    for c in pen.c:                                   # nonzero winding, by adding signed areas
        q=np.array(c)*E;ar=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]);t=np.zeros((H,W),np.uint8);cv2.fillPoly(t,[np.int32(np.stack([(q[:,0]-x0)*R,(y1-q[:,1])*R],1)*16)],1,cv2.LINE_8,4);m+=t.astype(np.int32)*(1 if ar>0 else -1)
    m=(m!=0).astype(np.uint8);dist=cv2.distanceTransform(m,cv2.DIST_L2,5);sk=skeletonize(m>0);S,cen=trace(sk,dist)
    if not S:
        a=np.argwhere(sk);S=[[('E',0),('E',1),[tuple(a[0]),tuple(a[-1])]]]
    st=[]
    for l in order(S,cen):
        l=np.array(l,float);k=min(5,len(l)//4)
        if k>1:
            z=np.pad(l,((k,k),(0,0)),'edge');kr=np.ones(2*k+1)/(2*k+1);s=np.stack([np.convolve(z[:,i],kr,'valid') for i in(0,1)],1);s[0],s[-1]=l[0],l[-1];l=s
        l=rdp(l,1.2);st.append([int(v) for a in l for v in(round(a[1]/R+x0),round(y1-a[0]/R))])
    big=[s for s in st if len(s)>2] or st
    o[ch]=[adv,''.join(pen.d),st,round(float(dist.max())/R*2*1.28)]
js='/* '+sys.argv[3]+' Each letter: [advance, outline, strokes in writing order, width of the hand]; 1000 units = the font size. Made by tools/slova.py. */\nwindow.LETTERS='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+';\n'
open(sys.argv[2],'w').write(js);print(len(o),'slova',len(js)//1024,'KB');print({c:len(o[c][2]) for c in 'Olivia,bemyGntF137p?'})
