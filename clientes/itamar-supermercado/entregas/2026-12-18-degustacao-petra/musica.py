# Trilha "sextou" sintetizada (sem direitos de terceiros): 128 bpm, groove pagodão/eletrônico
import numpy as np, wave, sys
SR=44100; BPM=128; beat=60/BPM; dur=float(sys.argv[2]); N=int(SR*dur)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(7)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g; L[i:i+len(s)]+=s*(1-pan)/1; R[i:i+len(s)]+=s*(1+pan)/1
def env(n,a=0.002,d=0.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def kick():
    n=int(.35*SR);t=np.arange(n)/SR;f=50+120*np.exp(-t*35)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.001,.12)
def clap():
    n=int(.25*SR);return rng.standard_normal(n)*env(n,.001,.06)*.5
def hat(o=False):
    n=int((.18 if o else .05)*SR);x=rng.standard_normal(n);x=np.diff(x,prepend=0)
    return x*env(n,.001,.05 if o else .012)*.25
def tone(f,d,wave='saw',dec=.15):
    n=int(d*SR);t=np.arange(n)/SR
    if wave=='saw': x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,8))
    elif wave=='sq': x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9,2))
    else: x=np.sin(2*np.pi*f*t)
    return x*env(n,.004,dec)
def hz(m): return 440*2**((m-69)/12)
prog=[(57,[69,73,76]),(64,[68,71,76]),(66,[69,73,78]),(62,[69,74,78])]  # A E F#m D
bar=4*beat; nb=int(dur/bar)+1
mel=[81,None,78,81,None,83,81,78, 76,None,76,78,None,81,None,None]
for b in range(nb):
    t0=b*bar; root,ch=prog[b%4]
    intro = b<1
    for q in range(4):
        add(kick(),t0+q*beat,g=.9)
        if q%2==1: add(clap(),t0+q*beat,g=.7)
        add(hat(True),t0+q*beat+beat/2,pan=.3,g=.8)
        for s in range(4):
            sw=0.03*beat if s%2 else 0
            add(hat(),t0+q*beat+s*beat/4+sw,pan=-.3,g=.6 if s%2 else .9)
        # baixo sincopado
        for off,m in [(0,root),(.75,root),(1.5,root+12)][:3]:
            if q in (0,2): add(tone(hz(m-12),beat*.4,'sq',.12),t0+q*beat+off*beat/1.5,g=.35)
        # acordes em contratempo
        if not intro:
            for m in ch: add(tone(hz(m),beat*.3,'saw',.07),t0+q*beat+beat/2,pan=.15,g=.06)
    if b>=2:
        for i,m in enumerate(mel):
            if m and (b//4)%2==0: add(tone(hz(m+12 if b%2 else m),beat*.4,'sine',.12),t0+i*beat/4*2*0.5*2,pan=-.2,g=.12)
x=np.stack([L,R],1); 
fo=int(1.5*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]
x=x/np.abs(x).max()*0.9
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((x*32767).astype('<i2').tobytes());w.close()
