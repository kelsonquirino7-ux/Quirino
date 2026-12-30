# Quadros-chave da animação (3840x2160): quadro-1 = só a estrela; quadro-2 = estrela + enfeites
# e camadas transparentes das letras/faixa já na posição da tela. Requer numpy + pillow.
import re, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src=open('tv-fundo.py').read(); exec(src[:src.index('for n,br,some in')])     # base, caixas, cola
def fundo(a):
    h,w=a.shape[:2]; p=np.asarray(Image.fromarray(a.astype(np.uint8)).resize((216,270)),np.float32).reshape(-1,3); B=base(216,270).reshape(-1,10)
    ok=(p.min(1)>215)&(p.max(1)-p.min(1)<14)
    for _ in range(8): k=np.linalg.lstsq(B[ok],p[ok],rcond=None)[0]; ok=np.abs(p-B@k).max(1)<7
    return k,a-base(w,h)@k
A=np.asarray(Image.open('../2026-12-30-feliz-ano-novo/magnific-4.jpg').convert('RGB'),np.float32); h,w=A.shape[:2]
E=np.asarray(Image.open('estrela-limpa.jpg').resize((w,h)),np.float32); L=Image.open('letras-faixa.png').convert('RGBA').resize((w,h))
k,ra=fundo(A); _,re_=fundo(E)
V=[(300,83),(371,255),(552,271),(412,390),(458,582),(300,466),(143,582),(192,392),(48,271),(230,255)]
m=Image.new('L',(w,h),0); ImageDraw.Draw(m).polygon([(x*w/600,y*h/752) for x,y in V],fill=255)
al=L.getchannel('A').point(lambda v:255 if v>20 else 0); m.paste(255,mask=al)
q=m.resize((w//8,h//8)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(2.5)).resize((w,h),Image.BICUBIC)
heroi=np.asarray(q,np.float32)[...,None]/255
br=[(960,945,1100,1400),(700,1130,1100,1400)]; some=[(925,1020,1100,1400),(650,1080,1100,1400),(720,-60,920,115),(995,150,1100,1100),(865,110,1100,390),(-60,760,85,1050)]
tl=caixas((w,h),[(-60,-60,415,265),(-60,-60,250,452)],8)[...,None]; bd=caixas((w,h),br,8)[...,None]
fora=caixas((w,h),some,14)[...,None]; den=caixas((w,h),[(-200,45,1300,1300)],18)[...,None]
B=(base(W,H)@k).astype(np.float32); lim=caixas((w,h),[(20,60,1060,1300)],14)[...,None]
def salva(t,n): Image.fromarray(t.clip(0,255).astype(np.uint8)).save(n,quality=95)
salva(B,'quadro-0.jpg')
q1=B.copy(); cola(q1,re_*lim,2,200,-160); salva(q1,'quadro-1.jpg')
q2=B.copy(); cola(q2,(re_*heroi*lim+ra*(1-heroi)*(1-tl)*(1-bd)*(1-fora)*den),2,200,-160)
cola(q2,ra*tl,1.8,0,0); cola(q2,ra*bd,2.2,W-1080*2.2,H-(h/S)*2.2); salva(q2,'quadro-2.jpg')
# estrela em 4K com fundo transparente (fica nítida por cima do vídeo) e enfeites separados para a entrada
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*1.8*2+200,y*2272/752/S*2-160) for x,y in V],fill=255)
m=m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)); e=Image.open('quadro-1.jpg').convert('RGB'); e.putalpha(m); e.save('estrela-4k.png')
def meia(r,esc,ox,oy): t=np.zeros((H,W,3),np.float32); cola(t,r,esc,ox,oy); return t.reshape(H//2,2,W//2,2,3).mean((1,3)).astype(np.float16)
np.savez(__import__('sys').argv[1],limpo=B[::2,::2].astype(np.float16),tl=meia(ra*tl,1.8,0,0),br=meia(ra*bd,2.2,W-1080*2.2,H-(h/S)*2.2),conf=meia(ra*(1-heroi)*(1-tl)*(1-bd)*(1-fora)*den,2,200,-160),fundo=meia(re_*lim,2,200,-160)+B[::2,::2].astype(np.float16))
