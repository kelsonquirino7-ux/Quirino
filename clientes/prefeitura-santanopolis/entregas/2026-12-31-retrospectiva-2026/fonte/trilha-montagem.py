# emendas na batida: 0..95 | 63..95 | 79..206 | 218..fim, com cruzamento de 60 ms
import subprocess,numpy as np
sr=48000;x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','music.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
T=lambda b:int((.08+.6*b)*sr);n=int(.03*sr)
o=None
for a,b in((None,95),(63,95),(79,206),(218,None)):
    i=0 if a is None else T(a)-n;j=len(x) if b is None else T(b)+n;s=x[i:j].copy()
    if o is None:o=s
    else:
        w=np.sin(np.linspace(0,np.pi/2,2*n))[:,None];o[-2*n:]=o[-2*n:]*w[::-1]+s[:2*n]*w;o=np.vstack([o,s[2*n:]])
print(len(o)/sr);o.astype(np.float32).tofile('m2.f32')
