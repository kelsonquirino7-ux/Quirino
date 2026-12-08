import numpy as np, cv2, json, sys
g=json.load(open('ov/lotes12.json')); ST=np.float32(g['piquetes'])
def detect(img):
    gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32); hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    th=((gray-cv2.GaussianBlur(gray,(0,0),8))>32)&(hsv[...,1]<55)&(hsv[...,2]>170)
    mk=cv2.morphologyEx(th.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    n,l,s,c=cv2.connectedComponentsWithStats(mk)
    return np.float32([c[i] for i in range(1,n) if 8<=s[i,4]<=700])  # piquete: mais alto que largo
def match(img,H,r=45):
    B=detect(img); pr=cv2.perspectiveTransform(ST[None],H)[0]; pairs=[]
    for it in range(3):
        pairs=[]
        for i,p in enumerate(pr):
            d=np.linalg.norm(B-p,axis=1); j=d.argmin()
            if d[j]<r: 
                # mútuo: o blob j não está mais perto de outra projeção
                if np.linalg.norm(pr-B[j],axis=1).argmin()==i: pairs.append((i,B[j]))
        if len(pairs)>=8:
            H2,_=cv2.findHomography(ST[[i for i,_ in pairs]],np.float32([b for _,b in pairs]),cv2.RANSAC,r/3)
            pr=cv2.perspectiveTransform(ST[None],H2)[0]
    return B,pairs
if __name__=='__main__':
    img=cv2.imread(sys.argv[1]); H=np.load(sys.argv[2]); B,pairs=match(img,H)
    out=img.copy()
    for p in B: cv2.circle(out,(int(p[0]),int(p[1])),8,(255,255,0),2)
    for i,b in pairs: cv2.circle(out,(int(b[0]),int(b[1])),16,(0,0,255),3); cv2.putText(out,str(i),(int(b[0])+12,int(b[1])-12),0,1,(0,0,255),2)
    print(len(B),'blobs',len(pairs),'pares de',len(ST))
    cv2.imwrite(sys.argv[3],cv2.resize(out[800:2100,400:3400],(2000,867)))
