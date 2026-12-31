import cv2,numpy as np,sys
W,H=1080,1920;y,x=np.mgrid[0:H,0:W].astype(np.float32)
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (4,2,0)],np.float32)
def sm(a,b,v):
    t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
# faixas de luz diagonais
d=y+x*.62
L=.15+.85*sm(330,620,d)*(1-sm(900,1180,d))+.75*sm(1330,1560,d)*(1-sm(1900,2150,d))
L=np.clip(L,0,1)[...,None]
wall=rgb('CDB99E')*(1-L)+rgb('E9DDCB')*L
wall*=(1-.07*sm(300,1080,x)*(1-sm(0,900,y)))[...,None]
hz=1440
f=sm(hz,1920,y)[...,None];floor=rgb('EADCC6')*(1-f)+rgb('DDC9AC')*f
k=sm(hz-14,hz+22,y)[...,None];im=wall*(1-k)+floor*k
# sombra do cartao no chao, para a direita
def shadow(poly,blur,a):
    global im
    m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.array(poly,np.int32)],1.)
    m=cv2.GaussianBlur(m,(0,0),blur)[...,None]*a;im=im*(1-m)+rgb('7A5430')*m
shadow([(1000,1488),(1080,1440),(1080,1474),(1034,1502)],9,.55)
shadow([(470,1494),(1034,1494),(1034,1506),(470,1506)],7,.5)
shadow([(1020,640),(1050,680),(1050,1490),(1020,1490)],16,.22)
# cartao
cx0,cy0,cx1,cy1=470,560,1030,1498
t=((x-cx0)/(cx1-cx0)*.35+(y-cy0)/(cy1-cy0)*.65)[...,None]
card=rgb('F4ECDF')*(1-t)+rgb('E9D9C0')*t
card+=(np.random.default_rng(2).normal(0,1.6,(1,W,1))+np.sin(x[...,None]*1.6)*.9)
# sombra do relogio sobre o cartao
s=cv2.resize(cv2.imread(sys.argv[1],-1)[...,3],(530,709)).astype(np.float32)/255
m=np.zeros((H,W+400),np.float32);m[850:1559,100+48:630+48]=s;m=cv2.GaussianBlur(m[:,:W],(0,0),24)[...,None]*.42
card=card*(1-m)+rgb('A87C4C')*m
im[cy0:cy1,cx0:cx1]=card[cy0:cy1,cx0:cx1]
im[cy0:cy0+2,cx0:cx1]=rgb('FFF9EE');im[cy0:cy1,cx1-2:cx1]=rgb('DCC7A6')
# pes do relogio: contato + reflexo
for c in (223,528):
    m=np.exp(-(((x-c)/40)**2+((y-1530)/8)**2))[...,None]*.6;im=im*(1-m)+rgb('7A5430')*m
m=np.exp(-(((x-375)/190)**2+((y-1528)/16)**2))[...,None]*.38;im=im*(1-m)+rgb('8A6236')*m
im+=np.random.default_rng(1).normal(0,1.3,(H,W,1))
cv2.imwrite(sys.argv[2],np.clip(im,0,255).astype(np.uint8),[1,95])
