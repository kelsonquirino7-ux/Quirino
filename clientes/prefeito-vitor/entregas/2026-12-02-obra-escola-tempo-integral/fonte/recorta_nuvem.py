import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,binary_dilation
src,out=sys.argv[1:3]
I=np.array(Image.open(src).convert('RGB'),np.float32)
R=I[...,0]
cloud=R>110; Hh=R.shape[0]; cloud[:int(Hh*0.28)]=False; cloud[int(Hh*0.70):]=False
cl=binary_dilation(cloud,iterations=25)
w=(~cl).astype(np.float32)
sky=np.stack([gaussian_filter(I[...,c]*w,60)/np.maximum(gaussian_filter(w,60),1e-3) for c in range(3)],-1)
a=np.clip((R-sky[...,0]-6)/(235-sky[...,0]),0,1)
a=np.where(cl,a,0); a=gaussian_filter(a,0.6)
C=np.clip((I-(1-a[...,None])*sky)/np.maximum(a[...,None],1e-3),0,255)
C=np.where(a[...,None]>0.02,C,255)
# crop letters bbox
ys,xs=np.nonzero(a>0.15); y0,y1,x0,x1=max(0,ys.min()-30),ys.max()+30,max(0,xs.min()-30),xs.max()+30
img=np.dstack([C,a[...,None]*255])[y0:y1,x0:x1].astype(np.uint8)
Image.fromarray(img,'RGBA').save(out); print(img.shape)
