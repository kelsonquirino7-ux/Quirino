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
F=lambda w,s:ImageFont.truetype(f'{REPO}/ferramentas/fontes/ttf/exo-2-latin-{w}-normal.ttf',s)

# (batida, tipo, mídias, legenda, transição)  mídia: 'nome' ou 'nome@início'
ROTEIRO=[
(0,'abertura',[],None,None),
(9,'titulo',['infra',880],AZUL,'sobe'),
(12,'cheio',['53'],'Pavimentação de ruas da sede','janela'),
(15,'cheio',['03'],'Pavimentação de ruas da sede','fusao'),
(18,'cheio',['55'],'Pavimentação de ruas da sede','fusao'),
(21,'cheio',['v54'],'Pavimentação de ruas da sede','fusao'),
(24,'faixas',['57','04','56'],'Pavimentação da Serra do Cruzeiro','faixas'),
(27,'cheio',['52'],'Pavimentação do Mocambo','sobe'),
(29,'cheio',['51'],'Pavimentação do Mocambo',None),
(31,'cheio',['58'],'Pavimentação do Sobrado','lado'),
(33,'cheio',['59'],'Pavimentação do Sobrado',None),
(35,'cheio',['48'],'Pavimentação asfáltica rumo ao Alto Alegre','sobe'),
(37,'cheio',['49'],'Pavimentação asfáltica rumo ao Alto Alegre',None),
(39,'cheio',['50@1'],'Pavimentação asfáltica rumo ao Alto Alegre',None),
(41,'cheio',['v43'],'Manutenção das estradas','lado'),
(43,'cheio',['07'],'Água encanada','sobe'),
(45,'cheio',['62'],'Extensão da rede de água',None),
(47,'cheio',['47'],'Nova praça da Boa Espera','lado'),
(49,'cheio',['46'],'Nova praça da Boa Espera',None),
(51,'titulo',['educacao',820],NAVY,'sobe'),
(54,'cheio',['01'],'Construção da nova escola municipal','janela'),
(56,'cheio',['27@1'],'Construção da nova escola municipal',None),
(58,'cheio',['02'],'Construção da nova escola municipal',None),
(60,'faixas',['63','68'],'Reforma das escolas','faixas'),
(63,'cheio',['65'],'Reforma das escolas','sobe'),
(65,'cheio',['67'],'Reforma das escolas',None),
(67,'cheio',['66'],'Reforma das escolas',None),
(69,'terco',['v61'],None,'lado'),
(74,'indice',['v87'],None,'sobe'),
(78,'cheio',['26'],'Circo para os estudantes','lado'),
(80,'titulo',['saude',700],AZUL,'sobe'),
(83,'cheio',['83'],'UBS da sede','janela'),
(85,'faixas',['39','40','41'],'UBS da sede','faixas'),
(88,'cheio',['82@2.4'],'UBS da sede','sobe'),
(90,'cheio',['81'],'UBS da sede',None),
(92,'faixas',['74','64'],'Reforma da UBS da sede','faixas'),
(95,'cheio',['28@2.6'],'Construção da UBS Jurema dos Milagres','sobe'),
(97,'cheio',['29'],'Construção da UBS Jurema dos Milagres',None),
(99,'cheio',['71'],'Reforma do posto de saúde da Queimada Grande','lado'),
(101,'faixas',['70','69@1.6'],'Reforma do posto de saúde da Queimada Grande','faixas'),
(104,'faixas',['72','75'],'Reforma da USF da Boa Espera','faixas'),
(107,'cheio',['73'],'Reforma dos PSFs','sobe'),
(109,'cheio',['v76'],'Sala de raio-X','lado'),
(111,'faixas',['S3','S2','S1'],'Equipamentos da Sala Vermelha','faixas'),
(114,'cheio',['10'],'Ambulância do SAMU','sobe'),
(116,'cheio',['79'],'Base descentralizada do SAMU',None),
(118,'faixas',['78','12','77'],'Base descentralizada do SAMU','faixas'),
(121,'titulo',['frota',600],NAVY,'sobe'),
(124,'cheio',['23'],'Novos veículos para o município','janela'),
(126,'cheio',['25'],'Novos veículos para o município',None),
(128,'grade',['19','20@1','24','22'],'Novos veículos para o município','grade'),
(131,'cheio',['v21'],'Carro da Saúde Bucal','lado'),
(133,'titulo',['esporte',780],AZUL,'sobe'),
(136,'cheio',['v13'],'Campeonato de futebol','janela'),
(138,'cheio',['30'],'Copa Jotamar','sobe'),
(140,'cheio',['31'],'Copa Portal do Sertão','lado'),
(142,'grade',['32','33@1','34','60'],['Corrida Bom Sucesso','Corrida Santanópolis','Corrida Santanópolis','Pedala Santanópolis'],'grade'),
(145,'titulo',['cultura',800],NAVY,'sobe'),
(148,'cheio',['06'],'7 de Setembro','janela'),
(150,'cheio',['42'],'Lavagem da Igreja Senhor do Bomfim','lado'),
(152,'cheio',['45'],'Nossa Páscoa','sobe'),
(154,'cheio',['v35'],'Dia das Crianças','lado'),
(156,'faixas',['08@0.8','09'],'Alecrim Fest','faixas'),
(159,'grade',['05','14@2','16','17@2.4'],['Lavagem da Boa Espera','Candeal Fest','Carnalavagem Murici','Carnalavagem Rodeador'],'grade'),
(162,'cheio',['44'],'São João antecipado','sobe'),
(164,'cheio',['80'],'São Pedro nas comunidades','lado'),
(166,'cheio',['11'],'Aniversário da cidade','sobe'),
(168,'cheio',['84'],'Virada do ano na Queimada Grande',None),
(170,'mensagem',[],None,'sobe'),
(195,'cheio',['s36'],None,'janela'),
(203,'cheio',['s38'],None,'fusao'),
(208,'cheio',['s37@0.6'],None,'fusao'),
(214,'cheio',['s86'],None,'fusao'),
(218,'cheio',['s85'],None,'fusao'),
(222,'cheio',['s18'],None,'fusao'),
(227,'cheio',['s15'],None,'fusao'),
(232,'mural',[],None,'fusao'),
(245,'logo',[],None,'janela'),
(261,None,[],None,None)]
FIM=154.
DUR={'sobe':.5,'lado':.5,'janela':.7,'fusao':.5,'faixas':.0,'grade':.0,None:0}

clamp=lambda x:max(0.,min(1.,x))
io=lambda x:(lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2)(clamp(x))
out=lambda x:1-(1-clamp(x))**4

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
def quadro(m,t):
    nome,_,o=m.partition('@');o=float(o or 0)
    p=f'{PX}/{nome}.jpg'
    if os.path.exists(p):
        if nome not in CAP: CAP[nome]=cor(cv2.imread(p),nome)
        return CAP[nome]
    k=int(round((o+max(0,t))*FPS));c=CAP.get(nome)
    if c is None:
        v=cv2.VideoCapture(f'{PX}/{nome}.mp4');assert v.isOpened(),nome
        c=CAP[nome]=[v,-1,None,int(v.get(cv2.CAP_PROP_FRAME_COUNT))]
    k=min(k,c[3]-1)
    if k!=c[1]:
        if k<c[1] or k>c[1]+40: c[0].set(cv2.CAP_PROP_POS_FRAMES,k);c[1]=k-1
        while c[1]<k:
            ok=c[0].grab();c[1]+=1
            assert ok,(nome,k)
        c[2]=cor(c[0].retrieve()[1],nome)
    return c[2]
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
def palavra(f,s,tam,xc,y,c,t,sai=None,passo=.035,peso=800,esq=None):
    """letras sobem de trás de uma máscara, uma a uma"""
    ft=F(peso,tam);larg=ft.getlength(s);x=(xc-larg/2) if esq is None else esq;h=int(tam*1.35)
    for i,ch in enumerate(s):
        p=out((t-i*passo)/.45);q=io((t-sai-i*passo*.4)/.35) if sai is not None else 0
        if ch!=' ' and p>0 and q<1: cola(f,np.array(c),texto(ch,tam,peso),x+ft.getlength(s[:i])-4,y+(1-p)*h-q*h,1,(y,y+h))
        # posição de cada letra já inclui o kerning do prefixo
def pilula(f,s,y,p,tam=42,xc=W/2,alfa=1.):
    if p<=0:return
    a=texto(s,tam,700);th,tw=a.shape;w,h=tw+64,int(tam*1.75);wa=max(h,int(w*out(p)))
    x=xc-wa/2;cola(f,np.array(NAVY),ret(wa,h,h//2),x,y,.92*alfa)
    if p>.35: cola(f,np.array(BRANCO),a,xc-tw/2,y+(h-th)/2-tam*.03,clamp((p-.35)/.4)*alfa)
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
L_AB=spline([(-60,1640),(200,1520),(470,1640),(740,1740),(960,1600),(1140,1470)])
L_T=spline([(-60,1360),(200,1250),(470,1370),(740,1480),(960,1340),(1140,1210)])
L_M=spline([(-60,1560),(230,1450),(500,1560),(780,1670),(980,1530),(1140,1390)])
def logo_rgba(p,w):
    i=Image.open(f'{REPO}/clientes/prefeitura-santanopolis/identidade/{p}').convert('RGBA');i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    a=np.asarray(i).astype(float);return a[:,:,2::-1],a[:,:,3]/255.
LG=logo_rgba('logo-prefeitura-azul-transparente.png',860)
WM=logo_rgba('logo-prefeitura-branco.png',330)
_p=np.pad(WM[1],14);WMS=cv2.GaussianBlur(_p,(0,0),4)
def fundo(c): f=np.empty((H,W,3),np.uint8);f[:]=c;return f

# ---- cenas: recebem t local e duração d ----
_lt={}
def arte(nome,w=None):
    """lettering do Magnific: recorta a sobra e realça o filete interno no azul de apoio"""
    k=(nome,w)
    if k not in _lt:
        i=Image.open(f'{AQUI}/lettering/{nome}.png').convert('RGBA');i=i.crop(i.getchannel('A').point(lambda v:255*(v>40)).getbbox())
        if w: i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
        x=np.asarray(i).astype(float);al=x[:,:,3]/255.
        d=np.clip((255-x[:,:,0])/38.,0,1)*(al>.97)*.6
        _lt[k]=(255*(1-d[...,None])+np.array(AZUL)*d[...,None],al)
    return _lt[k]
def revela(f,A,xc,y,p,q=0.,alfa=1.):
    """entra num varrido suave da esquerda para a direita, subindo de leve; sai para cima esmaecendo"""
    if p<=0 or q>=1:return
    im,a=A;h,w=a.shape;m=a
    if p<1:
        d=np.arange(w)[None]+np.arange(h)[:,None]*.6;L=w+.6*h;m=a*np.clip((p*(L+300)-d)/300,0,1)
    cola(f,im,m,xc-w/2,y+(1-out(p))*36-q*60,(1-q)*alfa)
def _abre():
    im,a=arte('retro',860);h=a.shape[0];lin=a.max(1)<.05;g=[i for i in range(int(h*.25),int(h*.5)) if lin[i]]
    c=g[len(g)//2] if g else int(np.argmin(a[int(h*.3):int(h*.45)].sum(1)))+int(h*.3)
    col=a[c+20:].sum(0);m=360+int(np.argmin(col[360:500]))
    return (im[:c],a[:c]),(im[c:,:m],a[c:,:m]),(im[c:,m:],a[c:,m:]),c,m
def abertura(t,d,s):
    f=fundo(NAVY);R,V,X,c,m=_ab();p=io((t-2.1)/.55);e=io((t-2.5)/.6);q=io((t-4.75)/.45)
    linha(f,L_AB,0,io((t-2.7)/1.8),AZUL,22)
    revela(f,R,W/2,760-270*p,io((t-.1)/1.),q)
    z=1+.38*e;h=V[1].shape[0]
    for k,(A,x0,y1) in enumerate(((V,110+m/2,650),(X,110+m+(860-m)/2,1035))):
        B_=A if z==1 else (cv2.resize(A[0],None,fx=z,fy=z,interpolation=cv2.INTER_LINEAR),cv2.resize(A[1],None,fx=z,fy=z,interpolation=cv2.INTER_LINEAR))
        revela(f,B_,x0+(W/2-x0)*e,760+c+(y1-760-c)*p,io((t-.55-.25*k)/.8),q)
    return f
def _ab(m=[]):
    if not m: m.append(_abre())
    return m[0]
def titulo(t,d,s):
    f=fundo(s[3]);linha(f,L_T,0,io(t/1.3),NAVY if s[3]==AZUL else AZUL,20)
    A=arte(*s[2]);revela(f,A,W/2,880-A[1].shape[0]/2,io((t-.1)/.85));return f
def cheio(t,d,s,leg=True):
    im=quadro(s[2][0],t);par=(s[0]//2)%2;u=clamp(t/(d+.5));z=1.03+.05*(u if par else 1-u)
    return cv2.multiply(cobre(im,W,H,z),VIN,scale=1/255.)
def faixas(t,d,s):
    ms=s[2];n=len(ms);g=10;h=(H-g*(n-1))//n;f=None
    base=ANT(s,t);f=base
    for i,m in enumerate(ms):
        p=io((t-i*.09)/.5)
        if p<=0: continue
        z=1.02+.05*clamp(t/d);y=i*(h+g);hh=h if i<n-1 else H-y
        tile=cobre(quadro(m,t),W,hh,z,.5,.5 if n>2 else .55);dx=int(round((1-p)*W))
        # a borda clara acompanha a faixa e cobre o fundo por inteiro
        y1=min(H,y+hh+g)
        if i%2==0: f[y:y1,dx:]=CLARO;f[y:y+hh,dx:]=tile[:,:W-dx]
        else: f[y:y1,:W-dx]=CLARO;f[y:y+hh,:W-dx]=tile[:,dx:]
    return f
def grade(t,d,s):
    f=ANT(s,t);p=io(t/.4);h=int(round(H*p))
    if h>0: f[H-h:]=CLARO
    g=20;w=(W-3*g)//2;hh=(H-3*g)//2
    for i,m in enumerate(s[2]):
        q=out((t-.12-.08*i)/.5)
        if q<=0: continue
        x=g+(i%2)*(w+g);y=g+(i//2)*(hh+g);tile=cobre(quadro(m,t),w,hh,1.04+.04*clamp(t/d))
        cola(f,tile,ret(w,hh,28),x,y+(1-q)*(H-y))
        if isinstance(s[3],list): pilula(f,s[3][i],y+hh-92,(t-.5-.08*i)/.4,30,x+w/2)
    return f
def indice(t,d,s):
    f=cheio(t,d,s,False);p=out((t-.25)/.5);h=560;y=H-int((h+190)*p)
    cola(f,np.array(NAVY),ret(W-120,h-60,40),60,y,.94)
    v=53.65*out((t-.35)/1.1);x=f'{v:.2f}%'.replace('.',',')
    ft=F(800,200);w=ft.getlength('53,65%')
    a=texto(x,200);cola(f,np.array(BRANCO),a,W/2-a.shape[1]/2,y+50)
    for i,l in enumerate(('Índice de crianças','alfabetizadas')):
        a=texto(l,64,700);cola(f,np.array(CLARO),a,W/2-a.shape[1]/2,y+305+i*74)
    return f
def terco(t,d,s):
    f=cheio(t,d,s,False);p=out((t-.2)/.5);h=560;y=H-int((h+190)*p)
    cola(f,np.array(NAVY),ret(W-120,h-60,40),60,y,.94)
    for i,(l,tam,pe,c,dy) in enumerate((('Pagamento do',56,700,CLARO,48),('terço de férias',124,800,BRANCO,112),('para os professores efetivos',56,700,CLARO,300),('da educação',56,700,CLARO,372))):
        a=texto(l,tam,pe);cola(f,np.array(c),a,W/2-a.shape[1]/2,y+dy,clamp((t-.3-.1*i)/.3))
    return f
MSG=[(.15,4.7,'f1',880),(4.7,7.5,'f2',880),(7.5,11.7,'f3',800),(11.7,99,'f4',780)]
def mensagem(t,d,s):
    f=fundo(NAVY);linha(f,L_M,0,io(t/3.5),AZUL,20)
    for a,b,n,w in MSG:
        if a<=t<b: A=arte(n,w);revela(f,A,W/2,820-A[1].shape[0]/2,io((t-a)/1.),io((t-b+.4)/.38))
    return f
MUR=['57','47','01','23','v35','83','06','60','S3','52','v61','79','42','31','26','10','44','v87','75','30','20','34','v13','15','48','80','25','72','33','45']
_mu={}
def mural(t,d,s):
    f=fundo(CLARO);g=18;w=(W-4*g)//3;h=int(w*1.4);por=len(MUR)//3
    for c in range(3):
        off=t*62*(1 if c!=1 else -1)+c*140
        for k in range(por):
            y=((k*(h+g)-off)%(por*(h+g)))-h-g
            if y>H or y<-h: continue
            m=MUR[c*por+k]
            if m not in _mu: _mu[m]=cobre(quadro(m,1.2),w,h,1.)
            cola(f,_mu[m],ret(w,h,22),g+c*(w+g),y)
    return f
def logo(t,d,s):
    f=fundo(BRANCO);im,a=LG;h,w=a.shape;p=io((t-.45)/1.2)
    if p<=0:return f
    # revelação suave da esquerda para a direita
    x=np.arange(w);m=np.clip((p*(w+260)-x)/260,0,1);m=a*m[None]
    cola(f,im,m,(W-w)/2,(H-h)/2);return f
CENA=dict(abertura=abertura,titulo=titulo,cheio=cheio,faixas=faixas,grade=grade,indice=indice,terco=terco,mensagem=mensagem,mural=mural,logo=logo)
COM_MARCA={'cheio','faixas','grade','indice','terco'}
def idx(t):
    i=0
    while ROTEIRO[i+1][0] is not None and T(ROTEIRO[i+1][0])<=t+1e-6 and ROTEIRO[i+1][1]: i+=1
    return i
def ini(i): return 0. if i==0 else T(ROTEIRO[i][0])
def cena(i,t):
    s=ROTEIRO[i];return CENA[s[1]](t-ini(i),ini(i+1)-ini(i),s)
def ANT(s,t):
    """quadro da cena anterior, enquanto a nova ainda está cobrindo a tela"""
    i=ROTEIRO.index(s)
    return cena(i-1,ini(i)+t).copy() if t<.85 else fundo(CLARO)
def janela(antes,novo,p,cx=W/2,cy=960):
    w=int(round(60+(W-60)*p));h=int(round(60+(H-60)*p));w+=w%2;h+=h%2
    if p>=.999:return novo
    x=int(round(cx-w/2+(W/2-cx)*p));y=int(round(cy-h/2+(H/2-cy)*p));r=int(round(30+30*math.sin(math.pi*p)*(1-p)))if p<.98 else 0
    z=1+.0*p;f=antes.copy()
    k=max(w/W,h/H);n=cv2.resize(novo,(max(w,int(W*k)),max(h,int(H*k))),interpolation=cv2.INTER_AREA)
    ox,oy=(n.shape[1]-w)//2,(n.shape[0]-h)//2;cola(f,n[oy:oy+h,ox:ox+w],ret(w,h,min(r,w//2,h//2)),x,y);return f
def legendas(f,i,t):
    s=ROTEIRO[i];leg=s[3]
    if s[1] not in('cheio','faixas','grade') or not isinstance(leg,str): return
    # a mesma legenda atravessa cortes seguidos sem piscar
    a=i
    while ROTEIRO[a-1][3]==leg: a-=1
    b=i
    while ROTEIRO[b+1][3]==leg: b+=1
    ta,tb=ini(a),ini(b+1);p=(t-ta-.3)/.45;al=1-clamp((t-(tb-.16))/.14)
    partes=[leg]
    if F(700,42).getlength(leg)>860:
        w=leg.split();k=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:]))));partes=[' '.join(w[:k]),' '.join(w[k:])]
    y=1500-(len(partes)-1)*82
    for j,x in enumerate(partes): pilula(f,x,y+j*82,p-.12*j,42,W/2,al)
def compor(t):
    i=idx(t);s=ROTEIRO[i];u=t-ini(i);tr=s[4];D=DUR[tr]
    f=cena(i,t);mk=1. if s[1] in COM_MARCA else 0.
    if D and u<D:
        an=cena(i-1,t);p=io(u/D);ma=1. if ROTEIRO[i-1][1] in COM_MARCA else 0.;mk=ma+(mk-ma)*p
        if tr=='sobe':
            y=int(round(H*(1-p)));g=an.copy();dy=int(round(H*.28*p))
            g[:H-dy]=an[dy:];g[y:]=f[:H-y];f=g
        elif tr=='lado':
            x=int(round(W*(1-p)));dx=int(round(W*.28*p));g=an.copy();g[:,:W-dx]=an[:,dx:];g[:,x:]=f[:,:W-x];f=g
        elif tr=='janela': f=janela(an,f,p)
        elif tr=='fusao': f=cv2.addWeighted(f,p,an,1-p,0)
    if ROTEIRO[i][1]=='mensagem': mk=min(mk,1)
    legendas(f,i,t)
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
