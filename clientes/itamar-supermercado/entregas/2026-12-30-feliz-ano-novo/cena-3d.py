# Cena 3D do card (Blender/Cycles, gratuito). Requer Python 3.11 + pip install bpy==4.5.18
# Uso: python cena-3d.py [amostras] [escala%]   -> gera cena-3d.jpg (1 unidade = 100 px)
import bpy, math, random, sys, os
from mathutils import Vector
AQUI=os.path.dirname(os.path.abspath(__file__))
FONTE=os.path.join(AQUI,'../../../../ferramentas/fontes/ttf/OleoScript-Bold.ttf')
AM=int(sys.argv[1]) if len(sys.argv)>1 else 96
ESC=int(sys.argv[2]) if len(sys.argv)>2 else 100
random.seed(27)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (1,3,5)))+(1,)
def mat(n,cor,metal=0,rug=.4,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(cor); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rug; b.inputs['Coat Weight'].default_value=coat; return m
OURO=mat('ouro','#F2B21E',1,.2); BRANCO=mat('branco','#FFFAF0',0,.35,.4); MARFIM=mat('marfim','#FBF3E2',0,.5)
VERM=mat('vermelho','#FF291E',0,.3,.6); AMAR=mat('amarelo','#FFD302',0,.35,.4); MARROM=mat('marrom','#280E01',0,.4)
FUNDO=mat('fundo','#FFFBF3',0,.8)
def add(o,m,loc=(0,0,0),rot=(0,0,0)):
    o.data.materials.append(m); o.location=loc; o.rotation_euler=rot; col.objects.link(o); return o
def estrela_pts(R,r): return [((R if i%2==0 else r)*math.sin(i*math.pi/5),(R if i%2==0 else r)*math.cos(i*math.pi/5)) for i in range(10)]
def contorno(nome,anéis,ext,bev):
    c=bpy.data.curves.new(nome,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4
    for pts in anéis:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,pts): p.co=(q[0],q[1],0,1)
    return bpy.data.objects.new(nome,c)
def malha(nome,v,f,liso=False):
    me=bpy.data.meshes.new(nome); me.from_pydata(v,[],f); me.update()
    if liso:
        for p in me.polygons: p.use_smooth=True
    return bpy.data.objects.new(nome,me)
# fundo
add(malha('fundo',[(-20,-20,-1.3),(20,-20,-1.3),(20,20,-1.3),(-20,20,-1.3)],[(0,1,2,3)]),FUNDO)
# estrela
CY=1.55; R=4.75; r=R*.47
add(contorno('moldura',[estrela_pts(R,r),estrela_pts(R*.86,r*.86)],.2,.07),OURO,(0,CY,0))
add(contorno('filete',[estrela_pts(R*.955,r*.955),estrela_pts(R*.915,r*.915)],.05,.03),OURO,(0,CY,.29))
N=360; v=[(0,0,.42)]; f=[]; P=estrela_pts(R*.88,r*.88)
for i in range(N):
    t=i*10/N; k=int(t); a,b=P[k],P[(k+1)%10]; u=t-k
    v.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,-.12+(.07 if i%6<3 else 0)))
for i in range(N): f.append((0,(i+1)%N+1,i+1))
add(malha('pregas',v,f),MARFIM,(0,CY,0))
# textos
fonte=bpy.data.fonts.load(os.path.abspath(FONTE))
def texto(t,tam,x,y,z,m,ext=.12,borda=.075,rot=0):
    for mt,off,e,dz in ((OURO,borda,ext,0),(m,0,.09,ext+.09)):
        c=bpy.data.curves.new(t,'FONT'); c.body=t; c.font=fonte; c.size=tam; c.align_x='CENTER'
        c.offset=off-.03; c.extrude=e; c.bevel_depth=.03; c.bevel_resolution=3; c.space_character=1.03
        add(bpy.data.objects.new(t,c),mt,(x,y,z+dz),(0,0,rot))
texto('Feliz',1.95,-.1,3.0,.75,BRANCO)
texto('Ano',3.0,-.2,1.22,.9,BRANCO)
texto('Novo',3.15,.1,-.82,1.1,VERM)
# faixa: caminho em (x,y,z), frente + dobras + pontas
cam=[]
def seg(a,b,n):
    for i in range(n): cam.append(tuple(a[j]+(b[j]-a[j])*i/n for j in range(3)))
def onda(x): return -1.72-.28*math.sin(x/3.5*math.pi*.9)
XF=3.35; ZF=1.25; ZT=.35; RD=(ZF-ZT)/2
seg((-4.55,-2.0,ZT-.25),(-2.3,-.95,ZT-.25),24)
for i in range(16):                       # dobra interna esquerda
    a=math.pi*i/16; cam.append((-2.3+.22*math.sin(a),-.95+.12*i/16,ZT-.25+.125*(1-math.cos(a))))
seg((-2.3,-.83,ZT),(-XF,onda(-XF)+.42,ZT),14)
for i in range(24):
    a=math.pi*i/24; cam.append((-XF-RD*math.sin(a),onda(-XF)+.42*(1-i/24),ZT+RD*(1-math.cos(a))))
for i in range(80):
    x=-XF+2*XF*i/80; cam.append((x,onda(x),ZF+.25*math.cos(x/XF*math.pi/2)))
for i in range(24):
    a=math.pi*i/24; cam.append((XF+RD*math.sin(a),onda(XF)+.42*i/24,ZF-RD*(1-math.cos(a))))
seg((XF,onda(XF)+.42,ZT),(2.3,-1.0,ZT),14)
for i in range(16):
    a=math.pi*i/16; cam.append((2.3-.22*math.sin(a),-1.0+.12*i/16,ZT-.125*(1-math.cos(a))))
seg((2.3,-.88,ZT-.25),(4.6,-.35,ZT-.25),25)
L=.56; v=[];f=[]; n=len(cam)
for i,(x,y,z) in enumerate(cam):
    v+= [(x,y+L,z),(x,y,z),(x,y-L,z)]
# pontas em V
for i in range(6):
    for idx,s in ((i,1),(n-1-i,-1)):
        x,y,z=v[idx*3+1]; v[idx*3+1]=(x+s*.45*(1-i/6),y,z)
for i in range(n-1):
    for k in (0,1): f.append((i*3+k,i*3+k+1,i*3+k+4,i*3+k+3))
fx=malha('faixa',v,f,True); add(fx,AMAR); fx.data.materials.append(OURO)
s=fx.modifiers.new('esp','SOLIDIFY'); s.thickness=.05; s.offset=0; s.material_offset=0
# 2027 na faixa
for ch,x in zip('2027',(-.93,-.31,.31,.93)):
    c=bpy.data.curves.new(ch,'FONT'); c.body=ch; c.font=fonte; c.size=1.05; c.align_x='CENTER'; c.extrude=.04; c.bevel_depth=.012
    inc=(onda(x+.05)-onda(x-.05))/.1
    add(bpy.data.objects.new(ch,c),MARROM,(x,onda(x)-.36,ZF+.25*math.cos(x/XF*math.pi/2)+.08),(0,0,math.atan(inc)))
# confetes e estrelinhas
def estrelinha(x,y,z,t,m,rot): add(contorno('e',[estrela_pts(t,t*.5)],t*.12,t*.06),m,(x,y,z),rot)
def rr(a): return tuple(random.uniform(-a,a) for _ in range(3))
CAMZ=24
for i in range(75):
    z=random.choice([random.uniform(-1,1),random.uniform(2,9)]); k=(CAMZ-z)/CAMZ
    x=random.uniform(-5.4,5.4)*k; y=random.uniform(-6.7,6.7)*k
    if abs(x)<4.4 and -6.4<y<4.9 and (z>1 or y>-2.4 or abs(x)<3.6): continue
    m=random.choice([OURO,OURO,VERM,AMAR])
    if i%3==0: estrelinha(x,y,z,random.uniform(.1,.2),m,rr(.6))
    else:
        w,h=.16,.07; add(malha('c',[(-w,-h,0),(w,-h,0.03),(w,h,0),(-w,h,.03)],[(0,1,2,3)]),m,(x,y,z),rr(1.1))
# elementos grandes desfocados em primeiro plano
for x,y,z,t,m in ((-3.6,4.4,8,1.35,OURO),(3.7,-4.3,8,1.5,OURO),(3.1,3.75,9,.85,VERM),(-3.0,-3.8,9,.95,VERM)):
    estrelinha(x,y,z,t,m,(random.uniform(-.3,.3),random.uniform(-.3,.3),random.uniform(-.4,.4)))
# luz e câmera
def area(loc,tam,en,cor=(1,1,1),alvo=(0,1,0)):
    l=bpy.data.lights.new('l','AREA'); l.size=tam; l.energy=en; l.color=cor; o=bpy.data.objects.new('l',l); col.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-8,10,12),4,1900,(1,.98,.94)); area((10,3,9),6,500,(1,.9,.75)); area((0,-12,8),5,350,(1,.95,.9))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=.6; wv.inputs['Distortion'].default_value=2
rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.28,.2,.12,1); rp.color_ramp.elements[1].color=(1,.97,.9,1)
nt.links.new(tc.outputs['Generated'],wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); col.objects.link(o); o.location=(0,0,CAMZ); sc.camera=o
c.sensor_fit='VERTICAL'; c.sensor_height=24; c.lens=24*CAMZ/13.5
c.dof.use_dof=True; c.dof.focus_distance=CAMZ-.9
c.dof.aperture_fstop=c.lens/1000/(2*.75)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=AM; cy.use_denoising=True; cy.max_bounces=6
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0
sc.render.resolution_x=1080; sc.render.resolution_y=1350; sc.render.resolution_percentage=ESC
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
sc.render.filepath=os.path.join(AQUI,'cena-3d.jpg'); bpy.ops.render.render(write_still=True)
