# listing video 4:3, one whole phone: film8.py <frames 780x1624> <out.mp4> [max frames]
import sys,glob,subprocess
exec(open('/home/claude/gp/_wip/galentines-2/tools/slike8.py').read().split("S={}")[0].replace("D,O=sys.argv[1:3];want=[int(x) for x in sys.argv[3:]] or list(range(2,9));",""))
F_=sorted(glob.glob(sys.argv[1]+'/*.jpg'))[:int(sys.argv[3])];vw,vh=1440,1080;bw=960;x,y=870,58;D='/tmp/g2t'
cv2.imwrite('/tmp/g2t/cr.png',np.zeros((1624,780,3),np.uint8));cv2.imwrite('/tmp/g2t/be.png',np.full((1624,780,3),255,np.uint8));w0=wall()
B=cv2.resize(ph(w0.copy(),'cr',bw,x,y),(vw,vh),interpolation=cv2.INTER_AREA);X=cv2.resize(ph(w0.copy(),'be',bw,x,y),(vw,vh),interpolation=cv2.INTER_AREA);M=np.clip((X-B)/235.,0,1)
m=M.mean(2);xs=np.where(m.max(0)>.5)[0];ys=np.where(m.max(1)>.5)[0];x0,x1,y0=xs[0],xs[-1]+1,ys[0];k=(x1-x0)/780.
pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{vw}x{vh}','-r','30','-i','-','-vf','format=yuv420p','-c:v','libx264','-crf','19','-movflags','+faststart','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',sys.argv[2]],stdin=subprocess.PIPE)
for f in F_:
    s=cv2.warpAffine(cv2.imread(f).astype(np.float32),np.float32([[k,0,x0],[0,k,y0]]),(vw,vh),flags=cv2.INTER_AREA);pr.stdin.write(np.clip(B+M*s,0,255).astype(np.uint8).tobytes())
pr.stdin.close();pr.wait();print(len(F_)/30)
