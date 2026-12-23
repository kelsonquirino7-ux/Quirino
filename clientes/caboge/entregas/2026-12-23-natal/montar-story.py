"""Monta o fundo 9:16 (base-story.png) a partir da imagem 4:5, sem IA.
Uso: python montar-story.py   (precisa de opencv, numpy; máscara do Caboge em mascara-caboge.png)"""
import cv2, numpy as np, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
K=1.5; W,H=int(1080*K),int(1920*K)
im=cv2.imread(D+'base-magnific.png').astype(np.float32); S=im.shape[1]/1080
pm=cv2.imread(D+'mascara-caboge.png',0).astype(np.float32)/255
h,w=pm.shape; yy,xx=np.mgrid[0:h,0:w]/S
# fundo verde limpo: remove pessoa e tudo que é claro, preenche e suaviza
bad=((im[...,2]>62)|(pm>.02)|((xx>640)&(yy>980))).astype(np.uint8)
bad=cv2.dilate(bad,np.ones((45,45)))
sm=cv2.resize(cv2.inpaint(cv2.resize(im,(270,338),interpolation=cv2.INTER_AREA).astype(np.uint8),
   cv2.resize(bad,(270,338),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA),(270,480))
out=cv2.resize(cv2.GaussianBlur(sm.astype(np.float32),(0,0),14),(W,H),interpolation=cv2.INTER_CUBIC)
def put(a,s,dx,dy,src=None):
    """a: alfa na base; s: escala; (dx,dy): onde cai a origem, em px do story"""
    global out
    M=np.float32([[s*K/S,0,dx*K],[0,s*K/S,dy*K]])
    f=cv2.INTER_AREA if s*K/S<1 else cv2.INTER_CUBIC
    A=cv2.warpAffine(a.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR)[...,None]
    I=cv2.warpAffine(im if src is None else src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    out=out*(1-A)+I*A
def sm01(x): x=np.clip(x,0,1); return x*x*(3-2*x)
R=im[...,2]
nop=1-cv2.GaussianBlur(cv2.dilate(pm,np.ones((15,15))),(0,0),5)
n=int(420*S)  # recorte do canto sem a data, para ela não aparecer duas vezes
tx=((im[:n,:n].min(axis=2)>105)&(xx[:n,:n]>145)&(yy[:n,:n]>238)).astype(np.uint8)
semdata=im.copy(); semdata[:n,:n]=cv2.inpaint(im[:n,:n].astype(np.uint8),cv2.dilate(tx,np.ones((15,15))),7,cv2.INPAINT_TELEA)
put(sm01((300-xx)/110)*sm01((380-yy)/70),1.1,0,0,semdata)                       # pinheiro e bola
put(sm01((xx-650)/60)*sm01((345-yy)/110)*np.where((yy>285)&(xx<1000),nop,1)*(1-sm01((905-xx)/20)*sm01((yy-190)/14)),1.1,-108,0)  # dourado topo
s=1.05; ox,oy=1080-1080*s,1920-1350*s
put(sm01((430-xx)/60)*sm01((yy-840)/60),s,0,oy)                                  # dourado base
key=sm01((R-70)/70)*((yy>195)&(yy<812)&(xx>75)&(xx<728))*(pm<.02)*((xx<560)|(yy<740))*((xx<700)|(yy>350))
put(key,1.25,-35,-35)                                                            # título e estrelas
er=cv2.GaussianBlur(cv2.erode(pm,np.ones((3,3))),(0,0),1)
pine=sm01((xx-925)/40)*sm01((yy-1000)/50)
low=sm01((xx-760)/60)*sm01((yy-1255)/30)
put(np.maximum(er,np.maximum(pine,low)),s,ox,oy)                                # Caboge + pinheiro
out+=np.random.default_rng(1).normal(0,1.2,out.shape[:2])[...,None]
cv2.imwrite(D+'base-story.png',np.clip(out,0,255).astype(np.uint8))
