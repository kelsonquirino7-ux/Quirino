# Monta o fundo 3840x2160 da TV a partir das artes do card (sem gerar imagem nova).
# Requer numpy + pillow. Uso: python tv-fundo.py -> tv-fundo.jpg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H,S=3840,2160,1817/1080
def base(w,h):
    y,x=np.mgrid[0:h,0:w]; x=x/w*2-1; y=y/h*2-1
    return np.stack([x**i*y**j for i in range(4) for j in range(4-i)],-1)
def caixas(tam,cx,pena):
    m=Image.new('L',tam,0); d=ImageDraw.Draw(m)
    for c in cx: d.rectangle([v*S for v in c],fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(pena*S)),np.float32)/255
def cola(tela,res,esc,ox,oy):       # soma a diferença em relação ao fundo, sem emenda
    h,w=res.shape[:2]; k=esc/S
    for c in range(3):
        im=Image.fromarray(res[...,c].astype(np.float32),mode='F')
        im=im.transform((W,H),Image.AFFINE,(1/k,0,-ox/k,0,1/k,-oy/k),Image.BICUBIC) if k>.95 else \
           im.resize((round(w*k),round(h*k)),Image.LANCZOS).transform((W,H),Image.AFFINE,(1,0,-ox,0,1,-oy))
        tela[...,c]+=np.asarray(im)
# br = enfeite do canto; some = restos a apagar em volta da estrela
for n,br,some in ((4,[(960,945,1100,1400),(700,1130,1100,1400)],[(925,1020,1100,1400),(650,1080,1100,1400),(720,-60,920,115),(995,150,1100,1100),(865,110,1100,390),(-60,760,85,1050)]),):
    a=np.asarray(Image.open(f'../2026-12-30-feliz-ano-novo/magnific-{n}.jpg').convert('RGB'),np.float32); h,w=a.shape[:2]
    p=np.asarray(Image.fromarray(a.astype(np.uint8)).resize((216,270)),np.float32).reshape(-1,3); B=base(216,270).reshape(-1,10)
    ok=(p.min(1)>215)&(p.max(1)-p.min(1)<14)
    for _ in range(8):
        k=np.linalg.lstsq(B[ok],p[ok],rcond=None)[0]; ok=np.abs(p-B@k).max(1)<7
    res=a-base(w,h)@k
    tl=caixas((w,h),[(-60,-60,415,265),(-60,-60,250,452)],8); bd=caixas((w,h),br,8)
    fora=caixas((w,h),some,14); dentro=caixas((w,h),[(-200,45,1300,1300)],18)
    tela=(base(W,H)@k).astype(np.float32)
    cola(tela,res*((1-tl)*(1-bd)*(1-fora)*dentro)[...,None],2,200,-160)
    E,G=1.8,2.2; DX,DY=W-1080*G,H-(h/S)*G
    TL,BR=res*tl[...,None],res*bd[...,None]
    cola(tela,TL,E,0,0)                      # canto superior esquerdo
    cola(tela,BR,G,DX,DY)                    # canto inferior direito
    Image.fromarray(tela.clip(0,255).astype(np.uint8)).save('tv-fundo.jpg',quality=94)
