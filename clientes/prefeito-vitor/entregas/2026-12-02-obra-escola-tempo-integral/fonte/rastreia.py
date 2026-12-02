import sys,cv2,numpy as np,os
D=sys.argv[1]
cap=cv2.VideoCapture(f"{D}/abertura_src.mp4"); mk=cv2.VideoCapture(f"{D}/ceu_mask.mp4")
frames=[];masks=[]
while True:
    ok,f=cap.read(); ok2,m=mk.read()
    if not ok or not ok2: break
    frames.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)); masks.append((cv2.cvtColor(m,cv2.COLOR_BGR2GRAY)>128).astype(np.uint8)*255)
A=np.eye(3); Ts=[A.copy()]
for i in range(1,len(frames)):
    m=cv2.erode(masks[i-1],np.ones((15,15),np.uint8))
    p0=cv2.goodFeaturesToTrack(frames[i-1],600,0.005,12,mask=m)
    p1,st,_=cv2.calcOpticalFlowPyrLK(frames[i-1],frames[i],p0,None,winSize=(31,31),maxLevel=4)
    g=st.ravel()==1
    M,inl=cv2.estimateAffinePartial2D(p0[g],p1[g],method=cv2.RANSAC,ransacReprojThreshold=2.0)
    A=np.vstack([M,[0,0,1]])@A; Ts.append(A.copy())
    if i%15==0: print(i,len(p0),int(inl.sum()),np.round(np.degrees(np.arctan2(A[1,0],A[0,0])),2),np.round(A[:2,2],1))
np.save(f"{D}/track.npy",np.array(Ts))
nuv=cv2.imread(f"{D}/nuvem_1000.png",cv2.IMREAD_UNCHANGED)
nuv=cv2.resize(nuv,(930,int(930*nuv.shape[0]/nuv.shape[1])),interpolation=cv2.INTER_AREA)
base=np.zeros((1920,1080,4),np.uint8); y0=150; x0=(1080-930)//2
base[y0:y0+nuv.shape[0],x0:x0+930]=nuv
os.makedirs(f"{D}/ceu2",exist_ok=True)
pm=cv2.cvtColor(base[...,:3],cv2.COLOR_BGR2RGB)
for i,T in enumerate(Ts):
    # premultiplied warp
    b=base.astype(np.float32); a=b[...,3:]/255; pre=np.dstack([b[...,:3]*a,b[...,3:]])
    w=cv2.warpAffine(pre,T[:2],(1080,1920),flags=cv2.INTER_CUBIC,borderValue=0)
    al=np.clip(w[...,3:],0,255); col=np.where(al>0,w[...,:3]/np.maximum(al/255,1e-3),0)
    cv2.imwrite(f"{D}/ceu2/{i:05d}.png",np.dstack([np.clip(col,0,255),al]).astype(np.uint8))
