import sys,numpy as np
from PIL import Image,ImageFilter
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    d=g-np.maximum(r,b)               # greenness
    alpha=np.clip(1-(d-20)/80,0,1)
    g2=np.minimum(g,np.maximum(r,b))  # despill
    out=np.dstack([r,g2,b,alpha*255]).astype(np.uint8)
    im=Image.fromarray(out,'RGBA'); im=im.crop(im.getbbox())
    # soft dark glow for legibility on any background
    sh=Image.new('RGBA',(im.width+120,im.height+120),(0,0,0,0))
    al=im.split()[3].filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(min(255,v*1.6)*0.85))
    blk=Image.new('RGBA',im.size,(255,247,228,255)); blk.putalpha(al)
    sh.alpha_composite(blk,(60,60)); sh=sh.filter(ImageFilter.GaussianBlur(6))
    sh.alpha_composite(im,(60,60)); sh.save(f.replace('E','K'))
    print(f,sh.size)
