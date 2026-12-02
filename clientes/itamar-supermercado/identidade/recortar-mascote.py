from PIL import Image, ImageFilter
import numpy as np, sys
src=Image.open('identidade/mascote-itamar-original.png').convert('RGB')
I=np.asarray(src).astype(float); mn=I.min(2); mx=I.max(2); sat=mx-mn
H,W=mn.shape
def flood(cand,seeds):
    bg=np.zeros_like(cand); bg[0]=cand[0];bg[-1]=cand[-1];bg[:,0]=cand[:,0];bg[:,-1]=cand[:,-1]
    for (y,x) in seeds: bg[y,x]=cand[y,x]
    while True:
        g=bg.copy(); g[1:]|=bg[:-1]; g[:-1]|=bg[1:]; g[:,1:]|=bg[:,:-1]; g[:,:-1]|=bg[:,1:]; g&=cand
        if (g==bg).all(): return bg
        bg=g
yy=np.arange(H)[:,None]
cand=((mn>225)&(sat<20))|((mn>170)&(sat<30)&(yy>380))
bg=flood(cand,[(500,x) for x in range(235,245)])
wh=Image.fromarray((((mn>232)&(sat<16))*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
wh=np.asarray(wh)>0
# só manchas brancas fora do rosto/olhos/dentes (abaixo do queixo e nas laterais)
yy2=np.arange(H)[:,None]; xx2=np.arange(W)[None,:]
wh&=(yy2>250)&((xx2<170)|(xx2>310))
bg|=wh
fg=~bg
def erode(m,n):
    for _ in range(n):
        m=m.copy(); m[1:]&=m[:-1].copy(); m[:-1]&=m[1:].copy(); m[:,1:]&=m[:,:-1].copy(); m[:,:-1]&=m[:,1:].copy()
    return m
def dilate(m,n): return ~erode(~m,n)
# fecha buracos pequenos e tira pontas
fg=erode(dilate(fg,2),2); fg=dilate(erode(fg,1),1)
inner=erode(fg,3)
# estende a cor do interior para fora (preenche a faixa da borda)
C=I*inner[...,None]; Wt=inner.astype(float)
known=inner.copy()
for _ in range(8):
    S=np.zeros_like(C); N=np.zeros_like(Wt)
    for dy,dx in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)]:
        S+=np.roll(np.roll(C,dy,0),dx,1); N+=np.roll(np.roll(Wt,dy,0),dx,1)
    new=(~known)&(N>0)
    C[new]=S[new]/N[new][:,None]; Wt[new]=1; known|=new
band=fg&~inner
# alfa na faixa: quanto o pixel se afasta do branco em relação à cor interior
Wc=np.array([251.,251.,251.])
num=((I-Wc)*(C-Wc)).sum(2); den=((C-Wc)**2).sum(2)+1e-6
a=np.clip(num/den,0,1)
A=np.where(inner,1.0,np.where(band,a,0.0))
RGB=np.where(inner[...,None],I,C)  # borda usa a cor do interior (sem branco misturado)
S=4
rgb=Image.fromarray(RGB.clip(0,255).astype('uint8')).resize((W*S,H*S),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.5,70,2))
al=Image.fromarray((A*255).astype('uint8')).resize((W*S,H*S),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.5))
al=al.point(lambda v:0 if v<70 else 255 if v>185 else int((v-70)*255/115))
out=rgb.convert('RGBA'); out.putalpha(al)
out=out.crop(al.point(lambda v:255 if v>30 else 0).getbbox())
out.save('identidade/mascote-itamar-recorte.png'); print(out.size)
# remove as frestas brancas embaixo dos braços (coordenadas no recorte final)
a=np.asarray(Image.open('identidade/mascote-itamar-recorte.png')).astype(int)
mn=a[...,:3].min(2); sat=a[...,:3].max(2)-mn
z=np.zeros(mn.shape,bool)
for cx,cy in [(425,1060),(1010,1060)]: z[cy-90:cy+90,cx-90:cx+90]=True
k=Image.fromarray(((z&(mn>150)&(sat<60))*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))
a[...,3]=(a[...,3]*(1-np.asarray(k)/255)).astype(int)
Image.fromarray(a.astype('uint8'),'RGBA').save('identidade/mascote-itamar-recorte.png')
