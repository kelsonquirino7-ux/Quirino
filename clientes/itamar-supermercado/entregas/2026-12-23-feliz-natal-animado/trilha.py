# Caixinha de musica: "Noite Feliz" (F. Gruber, 1818, dominio publico), sintetizada. uso: python3 trilha.py trilha.wav
import numpy as np,wave,sys
S=44100;N=int(12.5*S);x=np.zeros((N+S*4,2));B=.46;rg=np.random.default_rng(3)
def nota(m,t,v,pan=.5,d=1.5):
    f=440*2**((m-69)/12);n=int(S*3.2);k=np.arange(n)/S
    y=sum(a*np.sin(2*np.pi*f*h*k)*np.exp(-k*q/d) for h,a,q in((1,1,2.2),(2.0,.32,3.5),(3.01,.16,6),(5.4,.09,14)))*np.minimum(1,k/.003)
    i=int(t*S);x[i:i+n,0]+=y[:len(x)-i]*v*(1-pan);x[i:i+n,1]+=y[:len(x)-i]*v*pan
G,A,E,D,b,C=79,81,76,86,83,84
mel=[(G,1.5),(A,.5),(G,1),(E,3),(G,1.5),(A,.5),(G,1),(E,3),(D,2),(D,1),(b,3),(C,2),(C,1),(G,3)]
t=.4
for m,q in mel:nota(m,t,.30,.55);nota(m+12,t+.004,.05,.35);t+=q*B
for i,ac in enumerate([(48,64,67)]*4+[(55,62,65)]*2+[(48,64,67)]*2):
    for j,m in enumerate(ac):nota(m,.4+(i*3+j)*B,.13 if j else .2,.4,2)
def guizo(t,v):
    n=int(S*.22);k=np.arange(n)/S;y=sum(np.sin(2*np.pi*f*k+rg.uniform(0,6)) for f in(5200,6350,7480,8810,9900))*np.exp(-k*26)*np.minimum(1,k/.002);i=int(t*S);x[i:i+n]+=(y*v)[:,None]
for i in range(24):guizo(.4+i*B,.016 if i%3 else .03)
w=x.copy()
for d,g in((.067,.30),(.113,.24),(.181,.19),(.293,.14),(.43,.10)):
    k=int(d*S);w[k:]+=x[:-k,::-1]*g
w=w[:N];w[-int(1.1*S):]*=np.linspace(1,0,int(1.1*S))[:,None]**1.3;w*=.8/np.abs(w).max()
o=wave.open(sys.argv[1],'wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(S);o.writeframes((w*32767).astype('<i2').tobytes());o.close()
