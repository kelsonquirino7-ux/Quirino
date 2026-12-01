# Mockup do uniforme Itamar: logo oficial opaco, centralizado na parte superior das costas.
from PIL import Image
D='clientes/itamar-supermercado/entregas/2026-12-01-uniforme'
S=2  # amplia 2x para impressão
base=Image.open(D+'/mockup-original.jpg').convert('RGB')
base=base.resize((base.width*S,base.height*S),Image.LANCZOS)
logo=Image.open('clientes/itamar-supermercado/identidade/logo-itamar-3d-transparente.png').convert('RGBA')
w=300*S; h=round(logo.height*w/logo.width)
logo=logo.resize((w,h),Image.LANCZOS)
cx,cy=1165*S,420*S   # centro horizontal das costas, parte superior (abaixo da gola)
out=base.copy(); out.paste(logo,(cx-w//2,cy-h//2),logo)
out.save(D+'/itamar-uniforme-costas.png')
W,H=3508,2480        # A4 deitado, 300 dpi
page=Image.new('RGB',(W,H),'white')
r=min((W-240)/out.width,(H-240)/out.height)
im=out.resize((round(out.width*r),round(out.height*r)),Image.LANCZOS)
page.paste(im,((W-im.width)//2,(H-im.height)//2))
page.save(D+'/itamar-uniforme.pdf','PDF',resolution=300,quality=95)
