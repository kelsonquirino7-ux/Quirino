import sys,numpy as np
from PIL import Image,ImageFilter
P=140
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    d=g-np.maximum(r,b)
    alpha=np.clip(1-(d-20)/80,0,1)
    g2=np.minimum(g,np.maximum(r,b))
    im=Image.fromarray(np.dstack([r,g2,b,alpha*255]).astype(np.uint8),'RGBA'); im=im.crop(im.getbbox())
    can=Image.new('RGBA',(im.width+2*P,im.height+2*P),(0,0,0,0)); can.alpha_composite(im,(P,P))
    al=can.split()[3].filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(min(255,v*1.6)*0.85))
    halo=Image.new('RGBA',can.size,(255,247,228,255)); halo.putalpha(al.filter(ImageFilter.GaussianBlur(6)))
    halo.alpha_composite(can); halo=halo.crop(halo.getbbox()); halo.save(f.replace('E','K')); print(f,halo.size)
