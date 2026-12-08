# Ajuste por vista: piquetes identificados à mão (nome -> ponto na vista) + polígono do campo (cercas/estrada) para recorte.
import numpy as np, cv2, json, pickle, sys
sys.path.insert(0,'.'); import warp
g=json.load(open('ov/lotes12.json')); NM={n:p for n,p in zip(g['nomes'],g['piquetes'])}
def fit(view,M,field,img_path,lam=2.0):
    src=np.float64([NM[k] for k in M]); dst=np.float64(list(M.values()))
    W=warp.Warp(src,dst,lam=lam); W.field=np.float32(field)
    pickle.dump(W,open(f'tr/W{view}.pkl','wb'))
    r=np.linalg.norm(W(src)-dst,axis=1); print(view,'erro max %.1f px'%r.max())
    img=cv2.imread(img_path); out=img.copy()
    for L in [g['contorno']+[g['contorno'][0]]]+g['divisas']+g['linhas']:
        pts=[]
        for a,b in zip(L[:-1],L[1:]):
            for t in np.linspace(0,1,24): pts.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        cv2.polylines(out,[np.int32(W(pts))],False,(0,0,255),3,cv2.LINE_AA)
    cv2.polylines(out,[np.int32(field)],True,(0,255,0),3)
    for v in M.values(): cv2.circle(out,(int(v[0]),int(v[1])),10,(255,255,0),3)
    return out
