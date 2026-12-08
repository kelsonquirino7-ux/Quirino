# Geometria dos lotes passando exatamente pelos piquetes detectados na foto 12 (4000x2250).
# Coordenadas "c" = recorte meia-resolução (x=300+2c, y=2c). Limites externos pelo croqui do dono.
import numpy as np, json
P=np.load('ov/pts12.npy')[:,:2]
R=dict(A=[1,5,6,7,11,14,18,22,24],B=[53,54,55,56,57,58,59,61,62],C=[95,96,100,101,103,104,105,106],
       D=[109,111,113,114,115,116,118,119],E=[26])
S={k:[tuple(P[i]) for i in v] for k,v in R.items()}
# piquetes do fim das fileiras, na beira da estrada lateral (conferidos no zoom da foto 12)
S['B'].append((3030.,932.)); S['C'].append((3125.,1460.)); S['D'].append((3150.,1640.))
f=lambda x,y:(300+2*x,2*y)
LEFT=[f(115,38),f(90,355),f(120,745),f(104,1130)]           # cerca esquerda (croqui)
RIGHT=S['E']+[S['B'][-1],S['C'][-1],S['D'][-1],(3150+30/450*(2260-1640),2260.)]           # piquetes da borda + croqui (estrada lateral)
b1,b2=P[141],P[165]                                           # cerca de baixo: estacas 141 e 165
def inter(p,q,poly):  # interseção da reta p->q (infinita) com polilinha
    p=np.array(p,float); d=np.array(q,float)-p; best=None
    for a,b in zip(poly[:-1],poly[1:]):
        a=np.array(a,float); e=np.array(b,float)-a; M=np.array([d,-e]).T
        if abs(np.linalg.det(M))<1e-9: continue
        t,u=np.linalg.solve(M,a-p)
        if -0.05<=u<=1.05 and (best is None or abs(t)<abs(best[0])): best=(t,tuple(p+t*d))
    return best[1]
BOT=[inter(b1,b2,LEFT),inter(b1,b2,RIGHT)]
def row(pts):  # polilinha pelos piquetes, prolongada até as bordas
    return [inter(pts[1],pts[0],LEFT)]+pts
A=[inter(S['A'][1],S['A'][0],LEFT)]+S['A']+[S['E'][0]]       # frente: termina no piquete de canto (20)
Br,Cr,Dr=row(S['B']),row(S['C']),row(S['D'])
def cut(poly,p0,p1):  # trecho de uma polilinha (borda) entre dois pontos dela
    import math
    def pos(p):
        best=None;acc=0
        for i,(a,b) in enumerate(zip(poly[:-1],poly[1:])):
            a=np.array(a);b=np.array(b);e=b-a;t=np.clip(np.dot(np.array(p)-a,e)/np.dot(e,e),0,1)
            dd=np.linalg.norm(a+t*e-np.array(p))
            if best is None or dd<best[0]: best=(dd,i,t)
        return best
    _,i0,t0=pos(p0);_,i1,t1=pos(p1)
    return [p0]+[tuple(poly[j]) for j in range(i0+1,i1+1)]+[p1]
contorno=A+cut(RIGHT,S['E'][0],BOT[1])[1:]+[BOT[0]]+cut(LEFT,A[0],BOT[0])[::-1][1:-1]
div=[[S['A'][i],S['B'][i]] for i in range(9)]+[[S['B'][j+1],S['C'][j]] for j in range(8)]
fence=[tuple(P[i]) for i in [141,131,160,161,165]+list(range(142,170))]
for j in range(8):
    c,d=np.array(S['C'][j]),np.array(S['D'][j]); e=inter(c,d,[b1,b2]+[]) if False else inter(c,d,[BOT[0],BOT[1]])
    near=[q for q in fence if np.hypot(q[0]-e[0],q[1]-e[1])<30]
    if near: e=min(near,key=lambda q:np.hypot(q[0]-e[0],q[1]-e[1]))
    div.append([S['D'][j],tuple(e)])
rua=Cr+Dr[::-1]
J=lambda L:[[float(x),float(y)] for x,y in L]
json.dump(dict(contorno=J(contorno),linhas=[J(Br),J(Cr),J(Dr)],divisas=[J(d) for d in div],rua=J(rua),
  piquetes=J(sum([S[k] for k in 'ABCDE'],[])),nomes=[f'{k}{i}' for k in 'ABCD' for i in range(len(S[k]))]+['E0']),open('ov/lotes12.json','w'),indent=0)
