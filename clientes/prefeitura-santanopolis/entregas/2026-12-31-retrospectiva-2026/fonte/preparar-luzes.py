"""Luzes geradas no Magnific (fundo preto) -> camadas suaves em luzes/. Uso: preparar-luzes.py <l1> <l2> <l3>
O desfoque forte transforma a fumaça/raio do original em clarão difuso; o preto é zerado."""
import sys,os,cv2,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/luzes/'
for arq,nome,sg in zip(sys.argv[1:],('clarao','reflexo','brilho'),(.16,.012,.12)):
    c=cv2.VideoCapture(arq);fr=[]
    while 1:
        ok,f=c.read()
        if not ok: break
        f=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)
        f=np.clip(f-34,0,None)*255/221;fr.append(cv2.GaussianBlur(f,(0,0),sg*270,borderType=cv2.BORDER_REPLICATE))
    m=np.percentile(np.stack([f.max(2) for f in fr]),99.7);w=cv2.VideoWriter(D+nome+'.avi',cv2.VideoWriter_fourcc(*'MJPG'),24,(270,480));w.set(cv2.VIDEOWRITER_PROP_QUALITY,97)
    for f in fr: w.write(np.clip(f*245/m,0,255).astype(np.uint8))
    w.release()
