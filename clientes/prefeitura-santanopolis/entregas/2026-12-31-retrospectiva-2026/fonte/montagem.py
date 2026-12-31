#!/usr/bin/env python3
"""Retrospectiva 2026 - Prefeitura de Santanópolis. Montagem no ritmo da trilha (100 BPM).
Uso: montagem.py <pasta px> <saida> <quadro_ini> <quadro_fim>   -> trecho .mp4 sem áudio
     montagem.py <pasta px> still <seg> [<seg> ...]             -> still_<seg>.jpg (conferência)
A ordem, a duração (em batidas), as legendas e as transições estão em ROTEIRO."""
import sys,os,math,subprocess
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
AQUI=os.path.dirname(os.path.abspath(__file__));REPO=os.path.abspath(AQUI+'/../../../../..')
W,H,FPS=1080,1920,30
B0,B=.08,.6                         # fase e duração da batida da trilha
T=lambda n:B0+B*n
NAVY,AZUL,CLARO,BRANCO=(0x67,0x2F,0),(0x8F,0x4F,0x1D),(0xF8,0xEE,0xE7),(255,255,255)  # BGR do brief
PX=sys.argv[1]
F=lambda w,s:ImageFont.truetype(f'{REPO}/ferramentas/fontes/ttf/gloock-latin-400-normal.ttf',s)

# (batida, tipo, mídias, legenda, transição[, título])  mídia: 'nome' ou 'nome@início'
CASA='Novos veículos para o município'
ROTEIRO=[
(0,'abertura',[],None,None),
(14,'cheio',['53'],'Pavimentação de ruas da sede','janela','Infraestrutura'),
(21,'faixas',['03','v54','55'],'Pavimentação de ruas da sede',None),
(27, 'bento', ['04', '57', '56'], 'Pavimentação da Serra do Cruzeiro', 'colunas'),
(34,'grade',['52','51','58','59'],['Pavimentação do Mocambo','Pavimentação do Mocambo','Pavimentação do Sobrado','Pavimentação do Sobrado'],None),
(40,'faixas',['48','49','50@1'],'Pavimentação asfáltica rumo ao Alto Alegre',None),
(46, 'pilha', ['v43', '07', '62'], ['Manutenção das estradas', 'Água encanada', 'Extensão da rede de água'], 'painel'),
(52,'cartoes',['47','46'],'Nova praça da Boa Espera',None),
(57,'cheio',['01'],'Construção da nova escola municipal','quadros','Educação'),
(63,'cartoes',['27','02'],'Construção da nova escola municipal',None),
(68, 'bento', ['63', '65', '66', '67', '68'], 'Reforma das escolas', 'borrao'),
(76,'terco',['v61'],None,'luz'),
(82, 'indice', ['v87'], None, 'moldura'),
(88, 'cheio', ['26'], 'Circo para os estudantes', 'ponto'),
(92, 'cheio', ['83'], 'UBS da sede', 'blocos', 'Saúde'),
(98, 'bento', ['82', '81', '39', '40', '41'], 'UBS da sede', 'moldura'),
(106,'cartoes',['74','64'],'Reforma da UBS da sede',None),
(111, 'cartoes', ['28', '29'], 'Construção da UBS Jurema dos Milagres', 'borrao'),
(116,'faixas',['71','70','69'],'Reforma do posto de saúde da Queimada Grande',None),
(122,'grade',['72','75','73','v76'],['Reforma da USF da Boa Espera','Reforma da USF da Boa Espera','Reforma dos PSFs','Sala de raio-X'],None),
(129,'faixas',['S3','S2','S1'],'Equipamentos da Sala Vermelha',None),
(135, 'bento', ['10', '79', '78', '12', '77'], 'Ambulância e base descentralizada do SAMU', 'colunas'),
(143, 'cheio', ['23'], 'Novos veículos para o município', 'painel', 'Frota nova'),
(149,'carrossel',['25','19','20','24','v21','22'],CASA,None),
(158, 'cheio', ['mA'], 'Campeonato Municipal', 'ponto', 'Esporte'),
(165, 'cheio', ['mB'], 'Campeonato Municipal', 'borrao'),
(169,'cheio',['mCs'],'Campeonato Municipal','fusao'),
(171.5,'pilha',['v13b','i30a','i30b'],['Campeonato de futebol','Copa Jotamar','Copa Jotamar'],None),
(176.5, 'cheio', ['i31b'], 'Intermunicipal|Copa Portal do Sertão', 'moldura'),
(182.5,'grade',['32','33@1','34','60'],['Corrida Bom Sucesso','Corrida Santanópolis','Corrida Santanópolis','Pedala Santanópolis'],None),
(188, 'cheio', ['06'], '7 de Setembro', 'onda', 'Cultura e tradição'),
(194,'grade',['42','45','v35','11'],['Lavagem da Igreja Senhor do Bomfim','Nossa Páscoa','Dia das Crianças','Aniversário da cidade'],None),
(200.5, 'cartoes', ['08', '09'], 'Alecrim Fest', 'luz'),
(205,'grade',['80','14@.5','16','17'],['São Pedro nas comunidades','Candeal Fest','Carnalavagem Murici','Carnalavagem Rodeador'],None),
(211.5, 'pilha', ['44', '05', '84'], ['São João antecipado', 'Lavagem da Boa Espera', 'Virada do ano na Queimada Grande'], 'borrao'),
(218, 'mensagem', [], None, 'onda'),
(243,'cheio',['s36'],None,'janela'),
(250,'cheio',['s38'],None,'luz'),
(255, 'cheio', ['s37@0.6'], None, 'moldura'),
(261,'cheio',['s86'],None,'luz'),
(266,'cheio',['s85'],None,'fusao'),
(271,'cheio',['s18'],None,'fusao'),
(276,'cheio',['s15'],None,'luz'),
(281, 'logo', [], None, 'ponto'),
(300,None,[],None,None)]
FIM=175.6
DUR={'janela':1.4,'fusao':1.2,'luz':1.4,'quadros':2.1,'blocos':2.2,'painel':1.8,'ponto':1.9,'onda':2.1,'moldura':1.7,'colunas':1.6,'borrao':1.2,None:0}
LENTAS={'quadros','blocos','painel','ponto','onda'}

clamp=lambda x:max(0.,min(1.,x))
io=lambda x:(lambda x:x*x*(3-2*x))(clamp(x))      # curva suave, sem arranque
out=lambda x:1-(1-clamp(x))**3

# ---- cor de cinema: contraste suave, sombras frias, altas luzes quentes ----
_x=np.arange(256)/255.
_s=_x+.055*np.sin(2*np.pi*(_x-.5))*1.0
_sh=(1-_x)**2*_x*4; _hi=_x**2*(1-_x)*4
LUT=np.stack([_s+.035*_sh-.045*_hi,_s+.008*_sh,_s-.03*_sh+.035*_hi],1)
LUT=(np.clip(LUT,0,1)*255).astype(np.uint8).reshape(1,256,3)
_l=np.array([.114,.587,.299]);SAT=1.13*np.eye(3)-.13*np.tile(_l,(3,1))
_yy,_xx=np.mgrid[0:H,0:W];_r=np.hypot((_xx-W/2)/(W*.75),(_yy-H/2)/(H*.72))
VIN=(255*(1-.24*np.clip(_r-.35,0,1)**1.6)).astype(np.uint8);VIN=cv2.merge([VIN]*3)
def cor(im,nome):
    if nome=='09': im=cv2.convertScaleAbs(im,alpha=1.75,beta=-58); im=cv2.transform(im,1.6*np.eye(3)-.6*np.tile(_l,(3,1)))
    return cv2.LUT(cv2.transform(im,SAT),LUT)

# ---- mídia ----
CAP={}
VEL={}
def quadro(m,t):
    nome,_,o=m.partition('@');o=float(o or 0)
    p=f'{PX}/{nome}.jpg'
    if os.path.exists(p):
        if nome not in CAP: CAP[nome]=cor(cv2.imread(p),nome)
        return CAP[nome]
    c=CAP.get(nome)
    if c is None:
        v=cv2.VideoCapture(f'{PX}/{nome}.mp4');assert v.isOpened(),nome
        c=CAP[nome]=[v,-1,{},int(v.get(cv2.CAP_PROP_FRAME_COUNT))]
    vel=min(1.,(c[3]/FPS-o-.05)/VEL.get(m,1.));k=(o+max(0,t)*vel)*FPS
    if vel>.97: return _q(c,int(round(k)),nome)
    a=int(k);r=k-a;x=_q(c,a,nome)
    return x if r<.12 else _q(c,a+1,nome) if r>.88 else cv2.addWeighted(x,1-r,_q(c,a+1,nome),r,0)
def _q(c,k,nome):
    k=min(k,c[3]-1)
    if k in c[2]: return c[2][k]
    if k<=c[1] or k>c[1]+40: c[0].set(cv2.CAP_PROP_POS_FRAMES,k);c[1]=k-1
    while c[1]<k:
        ok=c[0].grab();c[1]+=1
        assert ok,(nome,k)
    c[2]={i:v for i,v in c[2].items() if i>=k-2};c[2][k]=cor(c[0].retrieve()[1],nome)
    return c[2][k]
def cobre(im,w,h,z=1.,fx=.5,fy=.5):
    ih,iw=im.shape[:2];s=max(w/iw,h/ih)*z
    x=(iw-w/s)*fx;y=(ih-h/s)*fy
    if s<.75: im=cv2.resize(im,None,fx=.5*(1 if s<.5 else 2*s),fy=.5*(1 if s<.5 else 2*s),interpolation=cv2.INTER_AREA);k=im.shape[1]/iw;x*=k;y*=k;s/=k
    M=np.float32([[s,0,-x*s],[0,s,-y*s]])
    return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)

# ---- desenho ----
def cola(f,im,a,x,y,alfa=1.,clip=None):
    """cola im (BGR) com máscara a (float HxW) em x,y; clip=(y0,y1)"""
    x,y=int(round(x)),int(round(y));h,w=a.shape
    x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if clip: y0,y1=max(y0,int(clip[0])),min(y1,int(clip[1]))
    if x1<=x0 or y1<=y0 or alfa<=0: return
    m=a[y0-y:y1-y,x0-x:x1-x,None]*alfa
    s=im if im.ndim==1 else im[y0-y:y1-y,x0-x:x1-x]
    r=f[y0:y1,x0:x1];r[:]=(r*(1-m)+s*m+.5).astype(np.uint8)
_tx={}
def texto(s,tam,peso=800):
    k=(s,tam,peso)
    if k not in _tx:
        ft=F(peso,tam);b=ft.getbbox(s,anchor='ls');w=int(ft.getlength(s))+8;asc=int(tam*1.05);h=int(tam*1.35)
        im=Image.new('L',(w,h));ImageDraw.Draw(im).text((4,asc),s,255,font=ft,anchor='ls');_tx[k]=np.asarray(im)/255.
    return _tx[k]
_ma={}
def ret(w,h,r):
    k=(w,h,r)
    if k not in _ma:
        im=Image.new('L',(w*2,h*2));ImageDraw.Draw(im).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255)
        if len(_ma)>60:_ma.clear()
        _ma[k]=np.asarray(im.resize((w,h),Image.BOX))/255.
    return _ma[k]
def quebra(s,tam,larg):
    if '|' in s: return s.split('|')
    ft=F(0,tam);w=s.split()
    if ft.getlength(s)<=larg or len(w)==1:return [s]
    for n in(2,3,4):
        if n>len(w):break
        import itertools
        ops=[[' '.join(w[i:j]) for i,j in zip((0,)+c,c+(len(w),))] for c in itertools.combinations(range(1,len(w)),n-1)]
        # evita terminar linha em preposição
        b=min(ops,key=lambda o:max(ft.getlength(x) for x in o)+sum(90 for x in o[:-1] if len(x.split()[-1])<3))
        if max(ft.getlength(x) for x in b)<=larg:return b
    return b
_so={}
def sombra(f,ls,tam,xc,y,ent,al,forca=.62):
    """escurece de leve a imagem em volta das letras: contraste sem caixa"""
    if al<=0:return
    k=(tuple(ls),tam,int(xc),int(y),ent)
    if k not in _so:
        m=np.zeros((H//4,W//4),np.float32)
        for i,l in enumerate(ls):
            w=F(0,tam).getlength(l);yy=y+i*ent
            cv2.rectangle(m,(int((xc-w/2-20)/4),int((yy+tam*.15)/4)),(int((xc+w/2+20)/4),int((yy+tam*1.3)/4)),1.,-1)
        m=np.clip(cv2.GaussianBlur(m,(0,0),max(8,tam*.13))*1.35,0,1);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
        r=np.where(m.max(1)>.004)[0]
        if not len(r):return
        _so[k]=(r[0],r[-1]+1,m[r[0]:r[-1]+1,:,None])
    a,b,m=_so[k];f[a:b]=(f[a:b]*(1-forca*al*m)+.5).astype(np.uint8)
SAIDA=[1.]                          # o texto da cena some antes da próxima entrar
def letra(f,ls,tam,xc,y,t,al=1.,c=BRANCO,ent=1.08,passo=.12,escurece=True,dur=.9):
    """lettering: cada linha sobe de trás de uma máscara, sem pressa"""
    e=int(tam*ent);al*=SAIDA[0]
    if t<=0 or al<=0:return
    if escurece: sombra(f,ls,tam,xc,y,e,al*clamp(t/dur))
    for i,l in enumerate(ls):
        p=out((t-i*passo)/(dur*1.2))
        if p<=0: continue
        a=texto(l,tam);h=a.shape[0];cola(f,np.array(c),a,xc-F(0,tam).getlength(l)/2-4,y+i*e+(1-p)*h*.55,al*clamp(p*1.3),(y+i*e,y+i*e+h))
def linha(f,P,a,b,c,esp):
    """traço liso com pontas redondas; P = pontos densos, mostra o trecho [a,b]"""
    n=len(P);i,j=int(a*(n-1)),int(b*(n-1))
    if j-i<2:return
    ov=np.zeros((H//1,W),np.uint8)
    cv2.polylines(ov,[np.round(P[i:j+1]*16).astype(np.int32)],False,255,esp,cv2.LINE_AA,4)
    for q in(P[i],P[j]): cv2.circle(ov,tuple(int(v) for v in np.round(q*16)),int(esp/2*16),255,-1,cv2.LINE_AA,4)
    ys=np.where(ov.any(1))[0]
    if len(ys): cola(f,np.array(c),ov/255.,0,0,1,(ys[0],ys[-1]+1))
def spline(pts,n=700):
    pts=np.array(pts,float);P=np.vstack([2*pts[0]-pts[1],pts,2*pts[-1]-pts[-2]]);o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,120,endpoint=False)[:,None];a,b,c,d=P[i-1:i+3]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    o=np.vstack(o+[pts[-1:]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))];u=np.linspace(0,s[-1],n)
    return np.stack([np.interp(u,s,o[:,0]),np.interp(u,s,o[:,1])],1)
L_F=[spline(q) for q in([(-60,430),(180,300),(430,420),(700,560),(930,400),(1140,250)],[(-60,250),(190,120),(450,230),(720,370),(930,220),(1140,60)],[(-60,70),(200,-50),(470,60),(700,170),(860,60),(960,-60)])]
_X=np.linspace(-80,1160,900)
def onda_y(A,x=_X): v=(x-540)/1080*2*math.pi; return 960+A*np.sin(v*.95)*.92
def L_G(A): return np.stack([_X,onda_y(A)],1)
L_M=spline([(-60,1560),(230,1450),(500,1560),(780,1670),(980,1530),(1140,1390)])
def logo_rgba(p,w):
    i=Image.open(f'{REPO}/clientes/prefeitura-santanopolis/identidade/{p}').convert('RGBA');i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    a=np.asarray(i).astype(float);return a[:,:,2::-1],a[:,:,3]/255.
LG=logo_rgba('logo-prefeitura-azul-transparente.png',860)
WM=logo_rgba('logo-prefeitura-branco.png',330)
_p=np.pad(WM[1],14);WMS=cv2.GaussianBlur(_p,(0,0),4)
def fundo(c): f=np.empty((H,W,3),np.uint8);f[:]=c;return f

# ---- cenas: recebem t local e duração d ----
def pal(f,s,tam,x,y,al=1.,c=BRANCO): cola(f,np.array(c),texto(s,tam),x-4,y,al)
def abertura(t,d,s):
    """como no modelo: título e contador, as sílabas se reorganizam, linhas orgânicas, e a linha grossa vira janela"""
    f=fundo(NAVY);G=lambda s,z:F(0,z).getlength(s)
    sobe_=io((t-4.75)/.9);oy=-int(1500*sobe_)
    if t<5.7:
        for k,P in enumerate(L_F): 
            q=io((t-3.3-.18*k)/1.05)
            if q>0: linha(f,P+[0,oy],0,q,AZUL,15)
        a=118;b=330;x0=(W-G('Retrospectiva',a))/2;y0=770;yn=890;xn=(W-G('2026',b))/2
        w20=G('20',b);x26=xn+G('2026',b)-G('26',b)
        p1,p2,p3,p4=io((t-2.2)/.6),io((t-2.5)/.6),io((t-2.85)/.6),io((t-3.3)/.65)
        # Retros fica; pectiva desce para baixo dela depois que o 20 abriu espaço
        y20=yn+140*p1-290*p4;X=x26
        cut=G('Retros',a);sh=-40*p3
        for i,ch in enumerate('Retrospectiva'):
            al=io((t-.1-.06*i)/.45)
            if i<6: pal(f,ch,a,x0+G('Retrospectiva'[:i],a)+sh,y0+oy,al)
            else:
                xi=x0+G('Retrospectiva'[:i],a);xf=x0+G('pectiva'[:i-6],a)
                pal(f,ch,a,xi+(xf-xi)*p3+sh,y0+118*io((t-2.72)/.42)+oy,al)
        v=int(round(2026*out((t-.6)/1.35)));al=io((t-.6)/.8)
        if v<2026: n=str(v);pal(f,n,b,W/2-G(n,b)/2,yn+oy,al*.85)
        else:
            pal(f,'20',b,xn+(X-xn)*p2+30*p4,y20+oy,1);pal(f,'26',b,X+30*p4,y20+300*p1+oy,1)
    if t>5.1: linha(f,L_G(330-90*io((t-5.1)/4.5)),0,io((t-5.1)/2.3),CLARO,54)
    return f
def cheio(t,d,s,leg=True):
    im=quadro(s[2][0],t);par=ROTEIRO.index(s)%2;u=clamp(t/(d+1.));z=1.02+.05*(u if par else 1-u)
    f=cv2.multiply(cobre(im,W,H,z),VIN,scale=1/255.)
    if len(s)>5:
        ls=quebra(s[5],190,960);tam=190
        while max(F(0,tam).getlength(l) for l in ls)>940: tam-=2
        letra(f,ls,tam,W/2,900-len(ls)*tam*.55,t-(DUR[s[4]]-.45 if s[4] in LENTAS else 1.1),dur=1.2)
    return f
def rotulo(f,s,xc,ybase,larg,tam,t,maxl=3):
    ls=quebra(s,tam,larg);letra(f,ls,tam,xc,ybase-len(ls)*int(tam*1.08)-int(tam*.25),t)
def faixas(t,d,s):
    """três faixas independentes; a do meio carrega o lettering"""
    ms=s[2];n=len(ms);g=12;f=ANT(s,t);hs=[610,676,610];y=0
    for i,m in enumerate(ms):
        p=io((t-i*.2)/1.);hh=hs[i];u=clamp(t/(d+1))
        if p>0:
            pan=(.15+.7*u) if i%2 else (.85-.7*u)
            tile=cobre(quadro(m,t),W,hh,1.12,min(1,max(0,pan+(1-p)*(.25 if i%2 else -.25))),.5+.12*(u-.5));y1=min(H,y+hh+g)
            x=np.arange(W)/W;x=x if i%2 else 1-x;mk=np.clip((p*1.9-x)/.9,0,1);mk=(mk*mk*(3-2*mk)).astype(np.float32)[None,:,None]
            novo=np.empty((y1-y,W,3),np.uint8);novo[:]=CLARO;novo[:hh]=tile;f[y:y1]=(f[y:y1]*(1-mk)+novo*mk+.5).astype(np.uint8)
        y+=hh+g
    partes=s[3].split('|');ls=quebra(partes[0],104,960);tam=104;e=int(tam*1.08);tot=len(ls)*e+(76 if len(partes)>1 else 0);y=int(960-tot/2-10)
    letra(f,ls,tam,W/2,y,t-.75)
    if len(partes)>1: letra(f,[partes[1]],60,W/2,y+len(ls)*e+14,t-1.05)
    return f
def pilha(t,d,s):
    """três cartões empilhados, cada um com o seu nome"""
    return _cartoes(t,d,s,[(28,28+i*631,1024,603) for i in range(3)])
def cartoes(t,d,s): return _cartoes(t,d,s,[(28,28,1024,918),(28,974,1024,918)])
def grade(t,d,s): return _cartoes(t,d,s,[(24+(i%2)*522,24+(i//2)*948,510,924) for i in range(4)])
def _cartoes(t,d,s,cx):
    f=ANT(s,t);p=io(t/1.1);u=clamp(t/(d+1));f=cv2.addWeighted(fundo(CLARO),p,f,1-p,0)
    for i,(m,(x,y,w,hh)) in enumerate(zip(s[2],cx)):
        q=out((t-.35-.18*i)/1.2)
        if q<=0: continue
        tile=cobre(quadro(m,t),w,hh,1.03+.05*(u if i%2 else 1-u));yy=y+(1-q)*90;cola(f,tile,ret(w,hh,34),x,yy,io((t-.35-.18*i)/.9))
        if isinstance(s[3],list): rotulo(f,s[3][i],x+w/2,y+hh-28,w-50,54 if w<600 else 72,t-.95-.16*i)
    if isinstance(s[3],str): rotulo(f,s[3],W/2,cx[-1][1]+cx[-1][3]-60,900,84,t-1.)
    return f
B3=[(40,590,1000,620),(40,1230,490,620),(550,1230,490,620)];TB3=(40,270,1000,300)
B5=[(550,620,490,800),(40,620,490,390),(40,1030,490,390),(700,270,340,330),(40,1440,1000,410)];TB5=(40,270,640,330)
def bento(t,d,s):
    """a primeira cena ocupa a tela e encolhe até o seu lugar na grade (transição do modelo)"""
    n=len(s[2]);cx,tx=(B3,TB3) if n==3 else (B5,TB5);t0=.65+.1*d;f=fundo(NAVY);u=clamp(t/(d+1));p=io((t-t0)/1.5)
    if p>0:
        for i in range(1,n):
            q=out((t-t0-.75-.15*i)/1.);x,y,w,h=cx[i]
            if q>0: cola(f,cobre(quadro(s[2][i],t),w,h,1.03+.05*u),ret(w,h,30),x,y+(1-q)*80,clamp(q*1.2))
        q=out((t-t0-.95)/.9);x,y,w,h=tx
        if q>0:
            cola(f,np.array(AZUL),ret(w,h,30),x,y+(1-q)*-60,clamp(q*1.4))
            tam=78 if n==3 else 66;ls=quebra(s[3],tam,w-70)
            while len(ls)*tam*1.08>h-70: tam-=2;ls=quebra(s[3],tam,w-70)
            e=int(tam*1.08);letra(f,ls,tam,x+w/2,int(y+h/2-len(ls)*e/2-tam*.08),t-t0-1.15,escurece=False)
    x,y,w,h=cx[0];x,y=x*p,y*p;w=int(round(W+(w-W)*p));h=int(round(H+(h-H)*p));im=cobre(quadro(s[2][0],t),w,h,1.03+.04*u)
    if p<=0: return im
    cola(f,im,ret(w,h,int(30*min(1,p*3))),x,y);return f
def carrossel(t,d,s):
    f=ANT(s,t);p=io(t/1.1);u=clamp(t/(d+1));f=cv2.addWeighted(fundo(AZUL),p,f,1-p,0)
    w,hh,g=560,640,28
    for i,m in enumerate(s[2]):
        r,k=divmod(i,3);q=out((t-.35-.12*k-.15*r)/1.);tot=3*w+2*g
        if q<=0: continue
        lim=tot-W+2*g;x=g-lim*u if r==0 else g-lim*(1-u)
        x+=k*(w+g)+(1-q)*160*(1 if r==0 else -1);y=290+r*(hh+g)
        if x>W or x<-w: continue
        cola(f,cobre(quadro(m,t),w,hh,1.04),ret(w,hh,34),x,y,clamp(q*1.2))
        if m=='v21': rotulo(f,'Carro da Saúde Bucal',int(x+w/2),y+hh-24,w-60,56,t-1.2)
    letra(f,quebra(s[3],78,960),78,W/2,1655,t-.8,escurece=False);return f
def cartao(f,t,linhas,h):
    p=out((t-.6)/.9);y=H-int((h+130)*p)
    cola(f,np.array(NAVY),ret(W-120,h,40),60,y,.94);yy=y+58
    for i,(l,tam,c) in enumerate(linhas):
        a=texto(l,tam);cola(f,np.array(c),a,W/2-F(0,tam).getlength(l)/2-4,yy,clamp((t-1.-.16*i)/.5));yy+=int(tam*1.3)
def indice(t,d,s):
    f=cheio(t,d,s);v=53.65*out((t-.9)/1.7);x=f'{v:.2f}%'.replace('.',',')
    cartao(f,t,((x,210,BRANCO),('Índice de crianças',74,CLARO),('alfabetizadas',74,CLARO)),560);return f
def terco(t,d,s):
    f=cheio(t,d,s);cartao(f,t,(('Pagamento do',62,CLARO),('terço de férias',140,BRANCO),('para os professores',62,CLARO),('efetivos da educação',62,CLARO)),530);return f
MSG=[(.4,4.9,['Em 2026,','cumprimos nossa','obrigação com','Santanópolis.'],112),(4.9,7.7,['E com','excelência.'],176),(7.7,11.9,['Nosso','diferencial?','Nunca paramos','por aí:'],122),(11.9,99,['sempre','fazemos mais.'],150)]
def mensagem(t,d,s):
    f=fundo(NAVY);linha(f,L_M+[0,120],0,io((t-1.2)/2.6),AZUL,20)
    for a,b,ls,tam in MSG:
        if a<=t<b: e=int(tam*1.1);letra(f,ls,tam,W/2,880-len(ls)*e//2,t-a,1-io((t-b+.45)/.42),ent=1.1,passo=.3,escurece=False,dur=1.)
    return f
def logo(t,d,s):
    """linhas-guia constroem a área da logo, como no modelo, e somem quando ela aparece"""
    f=fundo(BRANCO);im,a=LG;h,w=a.shape;x0,y0=(W-w)//2,(H-h)//2;g=1-io((t-2.5)/.7)
    if g>0:
        for i,yy in enumerate((y0-14,y0+h//2,y0+h+14)):
            q=io((t-.75-.1*i)/1.);L=int((w+160)*q)
            if L>4: cola(f,np.array(AZUL),np.ones((2,L)),x0-80,yy,.45*g)
        for i in range(7):
            q=io((t-.95-.08*i)/.9);L=int((h+120)*q)
            if L>4: cola(f,np.array(AZUL),np.ones((L,2)),x0-14+i*(w+28)//6,y0-60,.45*g)
    p=io((t-1.6)/1.3)
    if p>0:
        x=np.arange(w);m=a*np.clip((p*(w+260)-x)/260,0,1)[None];cola(f,im,m,x0,y0)
    return f
CENA=dict(abertura=abertura,cheio=cheio,faixas=faixas,pilha=pilha,cartoes=cartoes,grade=grade,bento=bento,carrossel=carrossel,indice=indice,terco=terco,mensagem=mensagem,logo=logo)
COM_MARCA=set(CENA)-{'abertura','mensagem','logo'}
def idx(t):
    i=0
    while ROTEIRO[i+1][0] is not None and T(ROTEIRO[i+1][0])<=t+1e-6 and ROTEIRO[i+1][1]: i+=1
    return i
def ini(i): return 0. if i==0 else T(ROTEIRO[i][0])
def cena(i,t):
    s=ROTEIRO[i];d=ini(i+1)-ini(i)
    for m in s[2]: VEL[m]=d+max(DUR[ROTEIRO[i+1][4]],1.3)
    SAIDA[0]=1-io((t-ini(i)-d+.45)/.4);f=CENA[s[1]](t-ini(i),d,s);SAIDA[0]=1.;return f
def ANT(s,t):
    """quadro da cena anterior, enquanto a nova ainda está cobrindo a tela"""
    if s[4]: return fundo(AZUL if s[1]=='carrossel' else CLARO)   # a transição já cuida da passagem
    i=ROTEIRO.index(s)
    return cena(i-1,ini(i)+t).copy() if t<1.35 else fundo(CLARO)
def janela(antes,novo,p,cx=W/2,cy=960):
    w=int(round(60+(W-60)*p));h=int(round(60+(H-60)*p));w+=w%2;h+=h%2
    if p>=.999:return novo
    x=int(round(cx-w/2+(W/2-cx)*p));y=int(round(cy-h/2+(H/2-cy)*p));r=int(round(30+30*math.sin(math.pi*p)*(1-p)))if p<.98 else 0
    z=1+.0*p;f=antes.copy()
    k=max(w/W,h/H);n=cv2.resize(novo,(max(w,int(W*k)),max(h,int(H*k))),interpolation=cv2.INTER_AREA)
    ox,oy=(n.shape[1]-w)//2,(n.shape[0]-h)//2;cola(f,n[oy:oy+h,ox:ox+w],ret(w,h,min(r,w//2,h//2)),x,y);return f
def quadros(an,novo,p):
    """retângulos concêntricos coloridos abrindo do centro (transição do modelo)"""
    f=an.copy();x=p*1.75
    for k,c in enumerate((AZUL,CLARO,NAVY)):
        q=io(x-.22*k)
        if q>0: w,h=max(2,int(W*q)//2*2),max(2,int(H*q)//2*2);cola(f,np.array(c),ret(w,h,int(min(w,h)*.06*(1-q)+.5)),(W-w)/2,(H-h)/2)
    q=io(x-.75)
    return f if q<=0 else novo if q>=.999 else janela(f,novo,q)
def borrao(an,novo,x,horiz):
    """varrido de movimento: as duas cenas se fundem dentro de um borrão direcional"""
    p=io(x);L=int(150*math.sin(math.pi*x)**1.5)*2+1
    f=cv2.addWeighted(novo,p,an,1-p,0)
    if L<4: return f
    g=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA);k=(L,1) if horiz else (1,L)
    g=cv2.blur(cv2.blur(g,k,borderType=cv2.BORDER_REFLECT),k,borderType=cv2.BORDER_REFLECT);g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    m=clamp((L-1)/40);return cv2.addWeighted(g,m,f,1-m,0)
def colunas(an,novo,x):
    """quatro colunas se revelam alternadas, com borda difusa"""
    f=an.copy();n=4;w=W//n;y=np.arange(H)/H
    for i in range(n):
        p=io((x-.13*i)/.6);yy=y if i%2 else 1-y;m=np.clip((p*1.5-yy)/.5,0,1);m=(m*m*(3-2*m)).astype(np.float32)[:,None,None]
        s=slice(i*w,(i+1)*w);d=int((1-p)*70)*(1 if i%2==0 else -1);c=np.roll(novo[:,s],d,0) if d else novo[:,s]
        if d>0: c[:d]=novo[:1,s]
        elif d<0: c[d:]=novo[-1:,s]
        f[:,s]=(f[:,s]*(1-m)+c*m+.5).astype(np.uint8)
    return f
def painel(an,novo,x):
    """painéis de cor sobem em sequência e entregam a próxima cena"""
    f=an.copy();y=[int(round(H*(1-io((x-.16*k)/.62)))) for k in range(3)]
    for yy,c in zip(y[:2],(AZUL,CLARO)): f[yy:]=c
    if y[2]<H:
        d=int(y[2]*.12);f[y[2]:]=cv2.warpAffine(novo,np.float32([[1,0,0],[0,1,d]]),(W,H),borderMode=cv2.BORDER_REPLICATE)[y[2]:] if d else novo[y[2]:]
    return f
def moldura(an,novo,x):
    """a próxima cena nasce num quadro sobre a anterior desfocada e cresce até ocupar a tela"""
    k=io(x/.4);g=cv2.resize(an,(W//4,H//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(g,(0,0),.6+7*k);g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    f=cv2.addWeighted(g,k*.72,an,1-k,0) if k<1 else cv2.convertScaleAbs(g,alpha=.72)
    q=io((x-.34)/.66);e=.5+.04*io(x/.4);z=e+(1-e)*q
    if q>=.999:return novo
    w,h=int(W*z)//2*2,int(H*z)//2*2;n=cv2.resize(novo,(w,h),interpolation=cv2.INTER_AREA)
    cola(f,n,ret(w,h,max(1,int(44*(1-q)))),(W-w)/2,(H-h)/2,io((x-.08)/.32));return f
_rc=np.hypot(np.arange(W)[None]-W/2+.5,np.arange(H)[:,None]-H/2+.5).astype(np.float32)
def ponto(an,novo,x,cor_=None):
    """um ponto surge no centro e se abre em círculo"""
    f=an
    r0=26*out(x/.18)
    for c,ini_ in((cor_ or CLARO,.16),(None if cor_ else AZUL,.24),('n',.34)):
        if c is None: continue
        q=clamp((x-ini_)/(1-ini_));R=(r0 if c!='n' and ini_==.16 else 0)+1130*(q*q*(3-2*q))
        if R<=.5: continue
        m=np.clip(R-_rc+.5,0,1)[...,None];f=(f*(1-m)+(novo if isinstance(c,str) else np.array(c,np.float32))*m+.5).astype(np.uint8)
    return f
def blocos(an,novo,x):
    """três blocos crescem lado a lado, viram colunas de cor e se abrem para a cena"""
    f=an.copy();w=W//3
    for i,c in enumerate((AZUL,CLARO,NAVY)):
        a1=io((x-.07*i)/.3);b=io((x-.3-.05*i)/.32);z=io((x-.62-.06*i)/.27)
        if a1<=0: continue
        l=int(230*a1+(w-230)*b);h=int(230*a1+(H-230)*b);cx=w*i+w/2
        if l<2: continue
        if b>=.999:
            f[:,w*i:w*(i+1)]=c
            if z>0:
                hh=int(H*z)//2*2;y0=(H-hh)//2
                if hh: f[y0:y0+hh,w*i:w*(i+1)]=novo[y0:y0+hh,w*i:w*(i+1)]
        else: cola(f,np.array(c),ret(l,h,int(34*(1-b))),cx-l/2,(H-h)/2)
    return f
def onda(an,novo,x,c):
    """a linha da abertura volta: atravessa a tela inteira, engrossa até cobrir tudo e revela a cena"""
    A=300-60*x;q=io(x/.42);g=io((x-.36)/.34)
    f=an.copy()
    if g<=0: linha(f,L_G(A),0,q,c,54);return f
    X=np.arange(W);y=onda_y(A*(1-.75*g),X);dy=np.gradient(y);h=(27+1500*g*g)*np.sqrt(1+dy*dy*(1-g))
    d=h[None]-np.abs(np.arange(H)[:,None]-y[None]);m=np.clip(d+.5,0,1)[...,None]
    f=(f*(1-m)+np.array(c,np.float32)*m+.5).astype(np.uint8);z=io((x-.62)/.38)
    return cv2.addWeighted(novo,z,f,1-z,0) if z>0 else f
# luzes de cinema (Magnific) somadas por cima das passagens: batida -> (camada, espelha, força)
LUZES={76:('clarao',0,.85),169:('brilho',1,.7),200.5:('clarao',1,.85),250:('reflexo',0,.8),261:('clarao',0,.85),266:('brilho',0,.75),271:('reflexo',1,.8),276:('clarao',1,.85)}
_LZ={}
def luzes(f,t):
    for b,(nome,esp,k) in LUZES.items():
        x=(t-(T(b)-.6))/2.6                       # o pico cai no meio da fusão
        if not 0<x<1: continue
        if nome not in _LZ:
            c=cv2.VideoCapture(f'{AQUI}/luzes/{nome}.avi');v=[]
            while 1:
                ok,q=c.read()
                if not ok: break
                v.append(q)
            _LZ[nome]=v
        v=_LZ[nome];n=x*(80 if nome!='brilho' else 60);i=int(n);r=n-i
        g=cv2.addWeighted(v[i],1-r,v[i+1],r,0);g=g[:,::-1] if esp else g
        g=cv2.resize(np.ascontiguousarray(g),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)*(k*math.sin(math.pi*x)**1.3/255)
        z=f.astype(np.float32);f=np.clip(z+(255-z)*g+.5,0,255).astype(np.uint8)
    return f
def legendas(f,i,t):
    s=ROTEIRO[i]
    if s[1]!='cheio' or not s[3]: return
    tit=len(s)>5;partes=s[3].split('|');ta=ini(i)+(DUR[s[4]]+(.1 if tit else -.4) if s[4] in LENTAS else 1.7 if tit else 1.)
    # legenda igual em cenas seguidas atravessa o corte sem piscar
    if ROTEIRO[i-1][1]=='cheio' and ROTEIRO[i-1][3]==s[3]: ta=ini(i)-9
    al=1. if ROTEIRO[i+1][1]=='cheio' and ROTEIRO[i+1][3]==s[3] else 1-clamp((t-(ini(i+1)-.3))/.28)
    tam=78 if len(partes)==1 else 104;ls=quebra(partes[0],tam,900);y=1560-len(ls)*int(tam*1.08)
    letra(f,ls,tam,W/2,y,t-ta,al)
    if len(partes)>1: letra(f,[partes[1]],64,W/2,1570,t-ta-.3,al)
def compor(t):
    i=idx(t);s=ROTEIRO[i];u=t-ini(i);tr=s[4];D=DUR[tr]
    f=cena(i,t);mk=1. if s[1] in COM_MARCA else 0.
    if D and u<D:
        an=cena(i-1,t);x=u/D;p=io(x);ma=1. if ROTEIRO[i-1][1] in COM_MARCA else 0.;mk=ma+(mk-ma)*p
        if tr=='janela': f=janela(an,f,p)
        elif tr in('fusao','luz'): f=cv2.addWeighted(f,p,an,1-p,0)
        elif tr=='borrao': f=borrao(an,f,x,ROTEIRO[i][0] in(111,165))
        elif tr=='onda': f=onda(an,f,x,NAVY if s[1]=='mensagem' else AZUL)
        elif tr=='ponto': f=ponto(an,f,x,BRANCO if s[1]=='logo' else None)
        else: f=dict(quadros=quadros,blocos=blocos,painel=painel,moldura=moldura,colunas=colunas)[tr](an,f,x)
    f=luzes(f,t);legendas(f,i,t)
    if mk>0:
        x,y=(W-WM[1].shape[1])/2,118
        cola(f,np.array((40,22,5)),WMS,x-14,y-14,.42*mk);cola(f,np.array(BRANCO),WM[1],x,y,.58*mk)
    return f
if __name__=='__main__':
    if sys.argv[2]=='still':
        for x in sys.argv[3:]: cv2.imwrite(f'still_{float(x):07.2f}.jpg',cv2.resize(compor(float(x)),(540,960),interpolation=cv2.INTER_AREA))
        sys.exit()
    o,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','20','-maxrate','5200k','-bufsize','10M','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for k in range(a,b): p.stdin.write(compor(k/FPS).tobytes())
    p.stdin.close();sys.exit(p.wait())
