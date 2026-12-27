"""Our own sound for the site, computed from nothing (no samples, no foreign music). Usage: sound.py OUTDIR [glasna]
ambijent: summer evening loop (20 s, no seam). serenada: mandolin + guitar from melodija.json (6/8; beat = eighth)."""
import numpy as np, json, sys, os, subprocess
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
from scipy.io import wavfile
SR=44100; rng=np.random.default_rng(5); out=sys.argv[1]; os.makedirs(out,exist_ok=True)
band=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); low=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x)
def room(x,sec=1.6,wet=.18,seed=3):                                      # small stone courtyard
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; out=[]
    for c in (0,1): h=r.standard_normal(n)*np.exp(-t*4.3/sec); h[:int(.011*SR)]=0; h=low(h,5200); h/=np.sqrt((h**2).sum()); out.append(np.r_[x,np.zeros(n)]+wet*fftconvolve(np.r_[x,np.zeros(n)],h)[:len(x)+n])
    return np.stack(out,1)
def pluck(f,dur,bright=.5,decay=.996,pick=.13,vel=1.,seed=0):              # Karplus-Strong with pick position and fractional tuning
    r=np.random.default_rng(seed); n=int(dur*SR); P=SR/f; N=int(P-.5); fr=P-.5-N; x=np.zeros(n); b=r.uniform(-1,1,N); b=lfilter([1-.55*(1-bright)],[1,-.55*(1-bright)],b); d=max(1,int(pick*N)); b=b-np.roll(b,d); x[:min(N,n)]=b[:n]
    g=decay**(220/f*.5 if f>220 else 1); s=.5; a=np.zeros(N+3); a[0]=1; a[N]-=g*(1-s)*(1-fr); a[N+1]-=g*((1-s)*fr+s*(1-fr)); a[N+2]-=g*s*fr
    y=lfilter([1],a,x); return y*vel/ (np.abs(y).max()+1e-9)
body=lambda y,F:y*.55+sum(g*band(y,f*.86,f*1.16,1) for f,g in F)
MB=((480,.6),(860,.45),(1900,.35)); GB=((105,.7),(215,.6),(430,.3))
def mando(m,dur,vel,trem,seed):
    f=440*2**((m-69)/12); n=int((dur+1.2)*SR); y=np.zeros(n)
    hits=[(0,1.)] if not trem else [(k/12.2+rng.normal(0,.004),(.72+.28*np.sin(np.pi*min(1,k/12.2/dur)))*(1 if k%2==0 else .84)) for k in range(int(dur*12.2))]
    for i,(t,v) in enumerate(hits):
        a=max(0,int(t*SR)); L=min(n-a,int((.32 if trem and i<len(hits)-1 else 1.3)*SR))
        for c in (-2,2): p=pluck(f*2**(c/1200),L/SR,.62,.9955,.11,v*vel*(1+rng.normal(0,.04)),seed*131+i*7+c); k=min(300,L); p[-k:]*=np.linspace(1,0,k); y[a+(0 if c<0 else int(.0025*SR)):][:L]+=p[:max(0,n-a-(0 if c<0 else int(.0025*SR)))][:L] if True else 0
    e=np.ones(n); a=int(dur*SR); e[a:]=np.exp(-np.arange(n-a)/SR*(9 if trem else 3)); return body(y*e,MB)*.5
def guitar(m,dur,vel,seed): f=440*2**((m-69)/12); return body(pluck(f,min(dur+1.4,3.2),.28,.9972,.21,vel,seed),GB)*np.exp(-np.arange(int(min(dur+1.4,3.2)*SR))/SR*.9)
def song(j):
    e=60/j['eighths_per_minute']; tot=max(n[0]+n[1] for v in ('mandolin','guitar') for n in j[v])*e+2.6; y=np.zeros(int(tot*SR)); g=y.copy()
    for i,n in enumerate(j['mandolin']): s=mando(n[2],n[1]*e*.98,n[3],bool(n[4]) if len(n)>4 else False,i+1); a=int((n[0]*e+rng.normal(0,.006)+.03)*SR); y[a:a+len(s)]+=s[:len(y)-a]
    for i,n in enumerate(j['guitar']): s=guitar(n[2],n[1]*e,n[3],i+500); a=int((n[0]*e+rng.normal(0,.005)+.03)*SR); g[a:a+len(s)]+=s[:len(g)-a]
    return room(y*.62+g*.8)

# ---- TIHA verzija (27. dec 15:23, Nikola: "Muzika mi se nikako ne svidja ... previse jako udara sa ovim instrumentima", "nesto jos tise") ----
# Ista nasa melodija, ali: bez trzanja zica i bez tremola (to je "udaralo"); mek ton kao harfa iza zida (spor ulaz, malo visih tonova),
# samo glavni tonovi melodije, sporije (150 osmina u minuti umesto 240), jedan tih bas po polutaktu, vise prostora.
SOFT_EPM = 150
def soft(m, dur, vel, bass=False):
    f = 440 * 2 ** ((m - 69) / 12); n = int((dur + 3.2) * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, a in ((1, 1.), (2, .38 if not bass else .45), (3, .16), (4, .06)):
        if bass and k > 2: break
        for c in (-3, 3): y += a * np.sin(2 * np.pi * f * k * 2 ** (c / 1200) * t + k) * np.exp(-t / ((2.6 if not bass else 3.2) / k ** .8))
    att = .030 if not bass else .09; e = np.clip(t / att, 0, 1); e = .5 - .5 * np.cos(np.pi * e)                    # spor, okrugao ulaz: nema udarca
    rel = np.ones(n); a = int(dur * SR); rel[a:] = np.exp(-(t[a:] - dur) * 1.5)                                     # posle svog trajanja ton se gasi, ne sece
    return low(y * e * rel, 2200 if not bass else 700) * (.42 + .30 * vel)
def song_soft(j):
    e = 60 / SOFT_EPM; mel = [n for n in j['mandolin'] if n[1] >= 2 or n[0] % 3 == 0]                             # glavni tonovi; prelazne osmine otpadaju
    tot = max(n[0] + n[1] for n in j['mandolin']) * e + 4.5; y = np.zeros(int(tot * SR)); g = y.copy()
    for i, n in enumerate(mel):
        nxt = mel[i + 1][0] if i + 1 < len(mel) else n[0] + n[1]; s = soft(n[2], (nxt - n[0]) * e, n[3]); a = int((n[0] * e + .05) * SR); y[a:a + len(s)] += s[:len(y) - a]
    for n in j['guitar']:
        if n[1] >= 3: s = soft(n[2], 3 * e, n[3], True); a = int((n[0] * e + .05) * SR); g[a:a + len(s)] += s[:len(g) - a]
    return room(y * .5 + g * .26, 2.8, .34)
def save(name,x,peak,kb):
    x=x/np.abs(x).max()*peak; wavfile.write(f'{out}/{name}.wav',SR,(x*32767).astype(np.int16)); subprocess.run(['ffmpeg','-v','error','-y','-i',f'{out}/{name}.wav','-ac','1','-c:a','aac','-b:a',f'{kb}k','-movflags','+faststart',f'{out}/{name}.m4a'],check=True); print(name,round(len(x)/SR,2),'s',os.path.getsize(f'{out}/{name}.m4a')//1024,'KB')
# summer evening
N=20*SR; t=np.arange(N)/SR; L=lambda x:np.real(np.fft.ifft(np.fft.fft(x)))
def loopnoise(shape): f=np.fft.rfftfreq(N,1/SR); s=shape(np.maximum(f,1))*np.exp(2j*np.pi*rng.random(len(f))); y=np.fft.irfft(s,N); return y/y.std()    # periodic in 20 s by construction
wind=loopnoise(lambda f:1/f*(f>60)*(f<900))*(.55+.45*np.sin(2*np.pi*t/20*2+1)*np.sin(2*np.pi*t/20*3))
amb=.050*wind+.006*loopnoise(lambda f:(f>2500)*(f<7000)*1.)
for f0,rate,ph,g,per,duty in ((4350,17.5,.0,.030,20/16,.52),(4720,19.,.4,.020,20/13,.46),(4060,15.8,.7,.016,20/11,.60),(5100,21.,.2,.008,20/19,.38)):
    r=round(rate*20)/20; pulse=np.clip(np.sin(2*np.pi*r*t),0,1)**1.6; on=((t/per+ph)%1); env=np.clip(np.minimum(on/.06,(duty-on)/.10),0,1); fq=round(f0*20)/20; amb+=g*np.sin(2*np.pi*fq*t+1.5*np.sin(2*np.pi*r*t))*pulse*env
save('ambijent',amb,.5,64)
bell=sum(a*np.exp(-np.arange(7*SR)/SR*d)*np.sin(2*np.pi*392*k*np.arange(7*SR)/SR) for k,a,d in ((.5,.5,.55),(1,1,.8),(1.19,.55,1.1),(1.5,.35,1.5),(2,.5,1.8),(2.74,.18,2.8),(3.76,.10,4))); bell=low(bell*np.clip(np.arange(7*SR)/(.012*SR),0,1),1500); save('zvono',room(bell,2.6,.5),.4,48)
if os.path.exists('melodija.json'):
    j=json.load(open('melodija.json'))
    if len(sys.argv)>2 and sys.argv[2]=='glasna': save('serenada',song(j),.8,96)      # prva verzija (mandolina + gitara), Nikola je odbio 27. dec
    else: save('serenada',song_soft(j),.8,56)
