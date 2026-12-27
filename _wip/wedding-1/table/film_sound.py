"""The sound of the filmed guest path, mixed as sound.js plays it in the browser (same files, same levels, same small live sounds).
Usage: film_sound.py SNDDIR EVENTS.json OUT.wav"""
import numpy as np, sys, json; from scipy.io import wavfile; from scipy.signal import butter, sosfilt
d,ev,out=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3]; SR=44100; N=int(ev['end']*SR); y=np.zeros((N,2)); rng=np.random.default_rng(3)
L=lambda n:(lambda x:x if x.ndim==2 else np.stack([x,x],1))(wavfile.read(f'{d}/{n}.wav')[1].astype(float)/32768)
def add(x,t,g):
    x=x if x.ndim==2 else np.stack([x,x],1); a=int(t*SR); n=min(len(x),N-a)
    if n>0: y[a:a+n]+=x[:n]*g
def hiss(t,sec,f0,f1,g,q=.8):                                             # band of noise that slides upward: paper
    n=int(sec*SR); x=rng.uniform(-1,1,n); o=np.zeros(n); K=8
    for i in range(K): a,b=i*n//K,(i+1)*n//K; f=f0*(f1/f0)**((i+.5)/K); o[a:b]=sosfilt(butter(1,[f/(1+.5/q),min(f*(1+.5/q),20000)],'band',fs=SR,output='sos'),x)[a:b]
    u=np.arange(n)/n; e=np.where(u<.3,g**(u/.3)*1e-4**(1-u/.3),g*(1e-4/g)**((u-.3)/.7)); add(o*e,t,1)
def tone(t,f,sec,g,to=None):
    n=int((sec+.05)*SR); u=np.arange(n)/SR; fr=f*(to/f)**np.clip(u/sec,0,1) if to else np.full(n,f); e=np.where(u<.004,g*u/.004,g*(1e-4/g)**np.clip((u-.004)/(sec-.004),0,1)); add(np.sin(2*np.pi*np.cumsum(fr)/SR)*e,t,1)
T,C=ev['tap'],.3; amb=L('ambijent'); a=np.vstack([amb]*(int(ev['end']/20)+1)); a[:int(2.5*SR)]*=np.linspace(0,1,int(2.5*SR))[:,None]; add(a,T,.34)
hiss(T,.05,3200,2200,.5,.7); tone(T,90,.09,.4,60); hiss(T+C+.95,.38,1500,5000,.11); hiss(T+C+1.7,.7,1200,3800,.09); hiss(T+C+3.3,.3,2200,4200,.06); hiss(T+C+3.85,.35,1800,4600,.06)
add(L('zvono'),T+.5,.16); add(L('serenada'),T+C+1.9,.24)
t=ev['send']+.75; P=[74,76,78,81,83,86,88,90,93,95]
for i,m in enumerate(P): f=440*2**((m-69)/12); tone(t+i*.09,f,.5,.05); tone(t+i*.09,f*2,.3,.018)
for f0,o in ((2100,1.35),(2900,1.41)):
    for k,r in enumerate((1,2.32,4.25)): tone(t+o,f0*r,.9/(1+k),.035/(1+k))
f=int(1.8*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; print('peak',round(float(abs(y).max()),2)); wavfile.write(out,SR,(np.clip(y*1.5,-1,1)*32767).astype(np.int16))
