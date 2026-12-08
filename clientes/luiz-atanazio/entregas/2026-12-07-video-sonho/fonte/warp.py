# Mapeamento foto12 -> vista: homografia + correção TPS ancorada nos piquetes reais da vista.
import numpy as np, cv2, json
def U(r): return np.where(r>0,r*r*np.log(r+1e-12),0)
class Warp:
    def __init__(self,src,dst,lam=1.0):
        src=np.float64(src); dst=np.float64(dst)
        self.H,_=cv2.findHomography(src,dst,0)
        base=cv2.perspectiveTransform(src[None],self.H)[0]; res=dst-base
        self.c=src; n=len(src); s=1000.0; self.s=s
        K=U(np.linalg.norm(src[:,None]/s-src[None]/s,axis=2))+lam*1e-3*np.eye(n)
        Pm=np.hstack([np.ones((n,1)),src/s])
        A=np.zeros((n+3,n+3)); A[:n,:n]=K; A[:n,n:]=Pm; A[n:,:n]=Pm.T
        b=np.zeros((n+3,2)); b[:n]=res
        self.w=np.linalg.solve(A,b)
    def __call__(self,pts):
        p=np.float64(pts).reshape(-1,2); n=len(self.c)
        base=cv2.perspectiveTransform(p[None],self.H)[0]
        K=U(np.linalg.norm(p[:,None]/self.s-self.c[None]/self.s,axis=2))
        Pm=np.hstack([np.ones((len(p),1)),p/self.s])
        return base+K@self.w[:n]+Pm@self.w[n:]
