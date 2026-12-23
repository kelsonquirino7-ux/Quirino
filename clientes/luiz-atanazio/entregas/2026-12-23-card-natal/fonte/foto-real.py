# Limpa a foto aerea real e redesenha a divisao dos lotes. Uso: python foto-real.py saida.jpg foto-limpa.jpg
import cv2,json,sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));im=cv2.imread(H+'/foto-aerea-marcada.jpg').astype(np.float32);g=json.load(open(H+'/lotes-geometria.json'))
g['contorno'][14]=[3227,2195]   # canto conferido na foto
h,w=im.shape[:2];P=lambda a:np.round(np.array(a)/2*8).astype(np.int32)      # geometria a 4000 px; sub-pixel /8
def line(m,a,c,t):cv2.polylines(m,[P(a)],c,255,t,cv2.LINE_AA,3)
# 1) tira o verde da rua interna (inverte a mistura)
m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[P(g['rua'])],255,cv2.LINE_AA,3)
inn=cv2.erode(m,np.ones((9,9)))>0;ref=(cv2.dilate(m,np.ones((75,75)))>0)&(cv2.dilate(m,np.ones((15,15)))==0);xx=np.arange(w)[None].repeat(h,0);ref&=(xx>400)&(xx<1480);sel=inn&(xx>400)&(xx<1480)
A=m[...,None]/255.;k=im[ref].std(0)/im[sel].std(0);fix=(im-im[sel].mean(0))*np.minimum(k,2.2)+im[ref].mean(0);im=im*(1-A)+fix*A
# 2) tira linhas e circulos
lm=np.zeros((h,w),np.uint8)
for s in g['divisas']+g['linhas']:line(lm,s,False,7)
line(lm,g['contorno'],True,11);line(lm,g['rua'],True,7)
for p in g['piquetes']:cv2.circle(lm,tuple(int(v) for v in P(p)),8*8,255,7,cv2.LINE_AA,3)
im=cv2.inpaint(np.clip(im,0,255).astype(np.uint8),(lm>40).astype(np.uint8)*255,4,cv2.INPAINT_TELEA).astype(np.float32)
rng=np.random.default_rng(1);n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),.8);im+=(n/n.std()*7*(cv2.GaussianBlur(lm,(5,5),0)/255.))[...,None]
# 3) imperfeicoes: copia chao limpo vizinho, casando o tom
def heal(cx,cy,rx,ry,dx,dy):
    global im
    m=np.zeros((h,w),np.float32);cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,1,-1);m=cv2.GaussianBlur(m,(0,0),9)[...,None]
    src=np.roll(im,(-dy,-dx),(0,1));ring=(m[...,0]>.02)&(m[...,0]<.3);src=src+(im[ring].mean(0)-src[ring].mean(0));im=im*(1-m)+src*m
heal(908,612,88,82,-190,8);heal(838,253,72,44,4,82);heal(1428,264,62,52,-128,14);heal(314,270,18,18,26,40);heal(935,143,26,14,0,40);heal(1105,533,34,20,-60,34);heal(1400,575,16,22,-40,20);heal(793,23,40,20,-110,4)
# 4) cor: mais quente e viva
im=np.clip(im,0,255);lab=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
lab[...,0]=lab[...,0]+cv2.createCLAHE(1.6,(6,6)).apply(lab[...,0].astype(np.uint8))*.35-lab[...,0]*.35
lab[...,1]=128+(lab[...,1]-128)*1.6+2.5;lab[...,2]=128+(lab[...,2]-128)*1.6+6;lab[...,0]=128+(lab[...,0]-128)*1.2-9
im=cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR);cv2.imwrite(sys.argv[2],im,[1,95])
# 5) divisao dos lotes
def draw(im,segs,closed,col,t):
    sh=np.zeros((h,w),np.uint8);ln=sh.copy()
    for s in segs:line(sh,s,closed,t+3);line(ln,s,closed,t)
    sh=cv2.GaussianBlur(sh,(0,0),3)[...,None]/255.*.6;ln=ln[...,None]/255.;return (im*(1-sh))*(1-ln)+np.array(col)*ln
limpa=im.astype(np.float32);im=draw(limpa,g['divisas']+g['linhas'],False,(250,254,255),5);im=draw(im,[g['contorno']],True,(30,84,216),8)
for p in g['piquetes']:cv2.circle(im,tuple(int(v) for v in P(p)),5*8,(255,255,255),-1,cv2.LINE_AA,3)
# 6) enquadra (1,157) com faixa verde no alto para o titulo
T,B=150,75;ext=cv2.copyMakeBorder(limpa,T,B,0,0,cv2.BORDER_REFLECT_101);ext[T:T+h]=im;im=ext;HH=h+T+B;W2=round(HH*1.157);x0=930-W2//2;im=im[:,x0:x0+W2]
a=np.clip((T+55-np.arange(HH))/55.,0,1);a=(a*a*(3-2*a))[:,None,None];im=im*(1-a)+np.array((44,62,20))*a
cv2.imwrite(sys.argv[1],np.clip(im,0,255).astype(np.uint8),[1,95]);print(im.shape)
