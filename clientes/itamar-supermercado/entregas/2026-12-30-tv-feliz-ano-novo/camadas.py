# Separa letras-faixa.png em camadas: feliz, ano, novo, faixa (preenche a faixa atrás do N). numpy+pillow+scipy
import json, os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label
os.makedirs('camadas',exist_ok=True)
I=np.asarray(Image.open('letras-faixa.png').convert('RGBA')).copy(); h,w=I.shape[:2]
l,n=label(I[...,3]>10); g=[l[y,x] for y,x in ((800,1000),(1000,640),(1000,1000),(1550,900),(1300,1000))]
# componente mais perto de cada ponto (os pontos podem cair em vão de letra)
def comp(x0,y0,x1,y1): b=l[y0:y1,x0:x1]; b=b[b>0]; return np.bincount(b).argmax()
feliz=l==comp(860,680,1240,840); A=l==comp(520,800,840,1100); no=l==comp(860,900,1290,1060); nf=l==comp(500,1500,1300,1600); ovo=l==comp(810,1150,1390,1340)
m=Image.new('L',(w,h),0)
ImageDraw.Draw(m).polygon([(437,1384),(438,1395),(440,1405),(444,1414),(450,1424),(457,1433),(465,1440),(475,1447),(485,1451),(498,1453),(512,1456),(620,1432),(800,1425),(1000,1000),(420,1000),(420,1384)],fill=255)
N=nf&(np.asarray(m)>0); F=I.copy(); fx=nf&~N
for x in range(434,498):
    topo=int(1388-.066*(x-437)); curva=1424-.13*(x-450)
    for y in range(topo,1458):
        if N[max(0,y-3):y+4,x-3:x+4].any():
            F[y,x]=I[1462,x] if y>curva else I[min(int(y+.1*(x-430)),1423),428]; F[y,x,3]=255; fx[y,x]=True
def salva(nome,src,mk):
    o=src.copy(); o[~mk]=0; ys,xs=np.where(mk); b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    Image.fromarray(o).crop(b).save(f'camadas/{nome}.png'); k=1080/w      # posição na tela 1920x1080
    pos[nome]=[round(float(v),2) for v in (b[0]*k+100,b[1]*k-80,(b[2]-b[0])*k,(b[3]-b[1])*k)]
pos={}; salva('feliz',I,feliz); salva('ano',I,A|no); salva('novo',I,N|ovo); salva('faixa',F,fx)
json.dump(pos,open('camadas/pos.json','w')); print(pos)
