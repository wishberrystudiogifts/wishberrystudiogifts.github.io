"""Preview of the sound as the guest hears it (levels as in the browser). Usage: mix.py SNDDIR OUT.wav SECONDS BULBS_AT(s)"""
import numpy as np, sys; from scipy.io import wavfile
d,out,sec,at=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); SR=44100; N=int(sec*SR); y=np.zeros((N,2)); L=lambda n:(lambda x:x if x.ndim==2 else np.stack([x,x],1))(wavfile.read(f'{d}/{n}.wav')[1].astype(float)/32768)
def add(x,t,g): a=int(t*SR); n=min(len(x),N-a); y[a:a+n]+=x[:n]*g
amb=L('ambijent'); add(np.vstack([amb]*(int(sec/20)+1)),0,.34); add(L('zvono'),.4,.30); add(L('serenada'),1.6,.75)
t=np.arange(int(1.1*SR))/SR
for i,m in enumerate((74,76,78,81,83,86,88,90,93,95)): f=440*2**((m-69)/12); s=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t))*np.exp(-t*9)*np.clip(t/.004,0,1); add(np.stack([s*(1-.07*i),s*(.3+.07*i)],1),at+i*.09,.055)
for k,(f,o) in enumerate(((2100,.0),(2900,.055))): s=sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*a for r,q,a in ((1,5,1),(2.32,8,.5),(4.25,14,.25)))*np.clip(t/.002,0,1); add(np.stack([s,s],1),at+1.25+o,.045)
f=int(1.5*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; y[:4000]*=np.linspace(0,1,4000)[:,None]; y=np.tanh(y*1.1); print('peak',abs(y).max()); wavfile.write(out,SR,(y*32767*.95/max(1,abs(y).max())).astype(np.int16))
