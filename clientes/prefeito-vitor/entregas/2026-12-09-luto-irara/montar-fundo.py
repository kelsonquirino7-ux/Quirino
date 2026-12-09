import sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageOps
src,out=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS)
a=np.asarray(im).astype(np.float32)
# 1) apaga a fita original com o papel do lado direito espelhado
base=a.copy()
right=np.concatenate([a[:,620:1080,:][:,::-1,:],a[:,620:780,:]],axis=1)
mask=np.ones(620,np.float32); mask[570:]=np.linspace(1,0,50)
base[:, :620, :]=right*mask[None,:,None]+a[:, :620, :]*(1-mask[None,:,None])
# perfil vertical de brilho do papel (coluna direita lisa)
prof=a[:, 760:1080, :].mean(axis=(1,2))
prof=np.convolve(prof,np.ones(61)/61,mode='same')
# 2) fita reposicionada e escalada, com ganho por linha
W,H,s,ox,oy=600,1080,0.84,0,250
rib=np.asarray(im.crop((0,0,W,H)).resize((int(W*s),int(H*s)),Image.LANCZOS)).astype(np.float32)
src_rows=(np.arange(rib.shape[0])/s).astype(int)
gain=(prof[oy:oy+rib.shape[0]]/prof[src_rows])[:,None,None]
rib=rib*gain
f=50;m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rectangle((-100,f,W-f,H-f),fill=255)
m=np.asarray(m.filter(ImageFilter.GaussianBlur(f/2)).resize((rib.shape[1],rib.shape[0]))).astype(np.float32)[...,None]/255
reg=base[oy:oy+rib.shape[0], ox:ox+rib.shape[1]]
base[oy:oy+rib.shape[0], ox:ox+rib.shape[1]]=rib*m+reg*(1-m)
Image.fromarray(np.clip(base,0,255).astype(np.uint8)).save(out)
