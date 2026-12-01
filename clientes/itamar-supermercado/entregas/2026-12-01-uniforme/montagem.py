from PIL import Image, ImageFilter, ImageChops, ImageOps
S=2  # upscale for print
base=Image.open('clientes/itamar-supermercado/entregas/2026-12-01-uniforme/mockup-original.jpg').convert('RGB')
base=base.resize((base.width*S,base.height*S),Image.LANCZOS)
logo=Image.open('clientes/itamar-supermercado/identidade/logo-itamar-3d-transparente.png').convert('RGBA')
w=330*S; h=round(logo.height*w/logo.width)
logo=logo.resize((w,h),Image.LANCZOS).rotate(-3,resample=Image.BICUBIC,expand=True)
cx,cy=1225*S,445*S
x,y=cx-logo.width//2, cy-logo.height//2
# fabric shading: local luminance relative to blurred mean
reg=base.crop((x,y,x+logo.width,y+logo.height)).convert('L')
mean=reg.filter(ImageFilter.GaussianBlur(60))
sh=ImageChops.add(ImageChops.subtract(reg,mean,1,0),ImageChops.constant(reg,0))
shade=Image.eval(ImageChops.subtract(reg.filter(ImageFilter.GaussianBlur(6)),mean.filter(ImageFilter.GaussianBlur(6)),1,128),lambda v:max(0,min(255,int(255+(v-128)*0.8))) )
lr=Image.merge('RGB',[ImageChops.multiply(c,shade) for c in logo.convert('RGB').split()])
lr.putalpha(logo.getchannel('A'))
out=base.copy(); out.paste(lr,(x,y),lr)
out.save('clientes/itamar-supermercado/entregas/2026-12-01-uniforme/itamar-uniforme-costas.png')
# A4 landscape 300dpi page, white bg, image centred with margin
W,H=3508,2480
page=Image.new('RGB',(W,H),'white')
r=min((W-240)/out.width,(H-240)/out.height)
im=out.resize((round(out.width*r),round(out.height*r)),Image.LANCZOS)
page.paste(im,((W-im.width)//2,(H-im.height)//2))
page.save('clientes/itamar-supermercado/entregas/2026-12-01-uniforme/itamar-uniforme.pdf','PDF',resolution=300,quality=95)
