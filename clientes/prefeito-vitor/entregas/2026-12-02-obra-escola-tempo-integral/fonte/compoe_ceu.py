import sys,cv2,numpy as np,subprocess
D=sys.argv[1]; WID=int(sys.argv[2]); Y0=int(sys.argv[3]); FIXO=len(sys.argv)>4 and sys.argv[4]=='fixo'
Ts0=np.load(f"{D}/track.npy")
import math
ang=np.array([math.atan2(T[1,0],T[0,0]) for T in Ts0]); tr=Ts0[:,:2,2]*0.3
k=np.ones(9)/9; sm=lambda v: np.convolve(np.pad(v,4,mode='edge'),k,'valid')
ang=sm(ang); tx=sm(tr[:,0]); ty=sm(tr[:,1])
Ts=[]
cap=cv2.VideoCapture(f"{D}/abertura_src.mp4"); mk=cv2.VideoCapture(f"{D}/ceu_mask.mp4")
nuv=cv2.imread(f"{D}/nuvem_1000.png",cv2.IMREAD_UNCHANGED).astype(np.float32)
nuv=cv2.resize(nuv,(WID,int(WID*nuv.shape[0]/nuv.shape[1])),interpolation=cv2.INTER_AREA)
base=np.zeros((1920,1080,4),np.float32); x0=(1080-WID)//2
cx,cy=540,Y0+nuv.shape[0]/2
for a_,x_,y_ in zip(ang,tx,ty):
    M=cv2.getRotationMatrix2D((cx,cy),-0.75*math.degrees(a_),1.0); M[:,2]+=[x_*0.1,y_]
    if FIXO: M=np.float64([[1,0,0],[0,1,0]])
    Ts.append(np.vstack([M,[0,0,1]]))
base[Y0:Y0+nuv.shape[0],x0:x0+WID]=nuv
a=base[...,3:]/255; pre=np.dstack([base[...,:3]*a,a])
# zona de limpeza: letreiro dilatado e borrado
zone0=cv2.GaussianBlur(cv2.dilate(a[...,0],np.ones((41,41),np.uint8)),(0,0),45)
zone0=np.clip(zone0*1.8,0,1)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-",
  "-vf","eq=contrast=1.07:saturation=1.2,curves=preset=medium_contrast,format=yuv420p","-c:v","libx264","-crf","15",f"{D}/abertura_comp.mp4"],stdin=subprocess.PIPE)
rng=np.random.default_rng(1)
for i,T in enumerate(Ts):
    ok,f=cap.read(); ok2,m=mk.read()
    if not ok: break
    F=f.astype(np.float32)
    S=cv2.GaussianBlur((cv2.cvtColor(m,cv2.COLOR_BGR2GRAY)>128).astype(np.float32),(0,0),1.5)
    Bc,Gc,Rc=F[...,0],F[...,1],F[...,2]
    blue=((Bc-Rc)>45)&(S>0.9)
    # campo azul suave (convolução normalizada) em baixa resolução
    sm=lambda x: cv2.resize(cv2.GaussianBlur(cv2.resize(x,(135,240),interpolation=cv2.INTER_AREA),(0,0),9),(1080,1920))
    wb=sm(blue.astype(np.float32)); field=np.dstack([sm(F[...,c]*blue)/np.maximum(wb,1e-3) for c in range(3)])
    cloud=np.clip((Rc-field[...,2]-15)/70,0,1)
    zone=cv2.warpAffine(zone0,T[:2],(1080,1920))
    w=(S*zone*cloud*0.92)[...,None]
    noise=rng.normal(0,2.2,F.shape).astype(np.float32)
    F=F*(1-w)+(field+noise)*w
    # letreiro rastreado, atras da obra
    wp=cv2.warpAffine(pre,T[:2],(1080,1920),flags=cv2.INTER_CUBIC)
    al=np.clip(wp[...,3:],0,1)*S[...,None]*0.97
    col=wp[...,:3]/np.maximum(wp[...,3:],1e-3)
    col=cv2.GaussianBlur(col,(0,0),0.6)
    F=F*(1-al)+col*al
    p.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
