# Feltro + foto polaroid + laco (Blender/bpy 4.5). Uso: python cena-natal.py foto.png saida.png largura amostras
import bpy,math,sys,os
import numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw
foto,out,W,SPP=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);TMP=os.path.splitext(out)[0]
rng=np.random.default_rng(3)
# ---- estampa da fita: ponto-cruz com casinhas, losangos e estrelas (desenho proprio)
CW,CL,S=44,132,18;WINE,RED,CRE,GOLD=(122,6,18),(206,16,14),(246,232,208),(240,176,52)
g=np.zeros((CL,CW,3))+WINE;g[:,:7]=RED;g[:,-7:]=RED;g[:,7]=CRE;g[:,-8]=CRE
for r in range(CL):
    for c in range(9,CW-9):
        if (r%6==0 and (c+(r//6)*3)%6==2):g[r,c]=CRE
        elif r%6==3 and c%2==0:g[r,c]=(142,26,36)
def stamp(rows,r0,c0,col):
    for i,l in enumerate(rows):
        for j,ch in enumerate(l):
            if ch=='#':g[(r0+i)%CL,c0+j]=col
house=["...#...","..###..",".#####.","#######",".##.##.",".#...#.",".#...#."]
dia=["...#...","..#.#..",".#...#.","#..#..#",".#...#.","..#.#..","...#..."]
star=["..#..","#.#.#",".###.","#.#.#","..#.."]
def band(r0,mot):
    g[r0-3:r0+10,8:-8]=WINE;g[r0-3,8:-8]=CRE;g[r0+9,8:-8]=CRE
    for k in range(3):stamp(mot,r0,10+k*8+(0 if k<3 else 0),CRE)
band(12,house[::-1]);band(78,dia)
for r0 in(14,47,80,113):stamp(star,r0,1,GOLD);stamp(star,r0,CW-6,GOLD)
im=np.repeat(np.repeat(g,S,0),S,1);yy,xx=np.mgrid[0:CL*S,0:CW*S];u,v=(xx%S)/S-.5,(yy%S)/S-.5
im*=(1-.42*(np.maximum(abs(u),abs(v))*2)**5)[...,None]*(.94+.10*np.sin((xx+yy)*.9))[...,None]*(1+.05*rng.normal(size=(CL,CW)).repeat(S,0).repeat(S,1))[...,None]
Image.fromarray(np.clip(im,0,255).astype('uint8')).save(TMP+'-fita.png')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c=(1,1,1),r=.6,tex=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    if tex:
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex);m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    return m,N,m.node_tree.links,b
def bump(N,L,b,sc_,st,dist,vec=None,det=6):
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=det
    if vec:L.new(vec,n.inputs['Vector'])
    p=N.new('ShaderNodeBump');p.inputs['Strength'].default_value=st;p.inputs['Distance'].default_value=dist;L.new(n.outputs[0],p.inputs['Height'])
    if b.inputs['Normal'].links:L.new(b.inputs['Normal'].links[0].from_socket,p.inputs['Normal'])
    L.new(p.outputs[0],b.inputs['Normal']);return n
# feltro
m,N,L,b=mat('feltro',(.012,.085,.05),.95);geo=N.new('ShaderNodeNewGeometry');pos=geo.outputs['Position']
bump(N,L,b,4,.35,.10,pos);n=bump(N,L,b,17,.75,.05,pos,10)
cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.003,.034,.018,1);cr.color_ramp.elements[1].color=(.014,.098,.050,1);cr.color_ramp.elements[0].position=.3;cr.color_ramp.elements[1].position=.72
L.new(n.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],b.inputs['Base Color']);b.inputs['Sheen Weight'].default_value=.06;b.inputs['Sheen Tint'].default_value=(.3,.8,.55,1)
bpy.ops.mesh.primitive_plane_add(size=30);bpy.context.object.data.materials.append(m)
# foto polaroid levemente curvada
def grid(n_,fn,nu,nv,m,uvf,thick=0):
    vs=[];uv=[]
    for j in range(nv):
        for i in range(nu):
            a,c=i/(nu-1),j/(nv-1);vs.append(fn(a,c));uv.append(uvf(a,c))
    fs=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    me=bpy.data.meshes.new(n_);me.from_pydata(vs,[],fs);ul=me.uv_layers.new()
    for l in me.loops:ul.data[l.index].uv=uv[l.vertex_index]
    me.polygons.foreach_set('use_smooth',[True]*len(fs));o=bpy.data.objects.new(n_,me);sc.collection.objects.link(o);me.materials.append(m)
    if thick:s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick;s.offset=0
    return o
ROT=math.radians(-4);PC=(-1.12,.70);PW,PH=5.0,4.85
def lift(x,y):return .06+.05*((x/2.5)**2)+.05*max(0,-x/2.5)*max(0,y/2.4)
def pl(x,y,dz=0):return(PC[0]+x*math.cos(ROT)-y*math.sin(ROT),PC[1]+x*math.sin(ROT)+y*math.cos(ROT),lift(x,y)+dz)
paper,N,L,b=mat('papel',(.86,.84,.79),.7);bump(N,L,b,60,.12,.01)
grid('papel',lambda a,c:pl((a-.5)*PW,(c-.5)*PH),30,30,paper,lambda a,c:(a,c),.035)
IW=4.56;IH=IW/1.157;IY=.27
ph,N,L,b=mat('foto',r=.38,tex=foto);L.new(b.inputs['Base Color'].links[0].from_socket,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.28
grid('foto',lambda a,c:pl((a-.5)*IW,(c-.5)*IH+IY,.021),30,30,ph,lambda a,c:(a,c))
# ---- fitas
fm,N,L,b=mat('fita',r=.42,tex=TMP+'-fita.png');b.inputs['Sheen Weight'].default_value=.04;b.inputs['Specular IOR Level'].default_value=.45
tc=N.new('ShaderNodeTexCoord');bump(N,L,b,90,.18,.01,tc.outputs['UV'],2)
RL=3.0*1.12
def ribbon(name,center,wid,widv,n=160,nu=36,cut=0,fold=None,off=0):
    """center(t)->xyz, wid(t), widv(t)->vetor de largura; cut = corte em V na ponta"""
    ts=np.linspace(0,1,600);C=np.array([center(t) for t in ts]);S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];LT=S_[-1]
    def pt(a,c):
        s=c*(LT-cut*(1-abs(2*a-1)));t=np.interp(s,S_,ts);p=np.array(center(t),float);w=np.array(widv(t),float);w/=np.linalg.norm(w)
        p=p+w*(a-.5)*wid(t)
        if fold:p[2]+=fold(a,t)
        return p
    return grid(name,lambda a,c:tuple(pt(a,c)),nu,n,fm,lambda a,c:(a,off+c*(LT-cut*(1-abs(2*a-1)))/RL),.014)
def bez(*p):
    p=[np.array(q,float) for q in p]
    def f(t):
        q=p
        while len(q)>1:q=[x*(1-t)+y*t for x,y in zip(q,q[1:])]
        return q[0]
    return f
def perp(f):
    def w(t):
        e=1e-3;d=f(min(1,t+e))-f(max(0,t-e));return(-d[1],d[0],0)
    return w
sm=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
K=np.array([2.13,-.93,.42])
pinch=lambda a,q,A=.07:A*q*math.cos(a*math.pi*5)      # franzido perto do no
f1=bez((1.05,5.5,.22),(1.45,3.0,.30),(1.75,1.0,.42),K);ribbon('vert',f1,lambda t:1.22-.62*sm((t-.45)/.55),perp(f1),fold=lambda a,t:pinch(a,sm((t-.7)/.3)))
f2=bez((-4.5,-1.80,.20),(-2.0,-1.45,.26),(.6,-1.25,.40),K);ribbon('horiz',f2,lambda t:1.08-.5*sm((t-.5)/.5),perp(f2),fold=lambda a,t:pinch(a,sm((t-.75)/.25)),off=.15)
def tail(n_,*p,w0=.42,w1=1.12,cut=.0,off=0,am=.06,ph_=0):
    f=bez(K-np.array([0,.1,.12]),*p)
    c=lambda t:f(t)+np.array([0,0,am*math.sin(t*7+ph_)*sm(t*2)])
    ribbon(n_,c,lambda t:w0+(w1-w0)*sm(t/.55),perp(f),cut=cut,fold=lambda a,t:pinch(a,1-sm(t/.45),.09),off=off)
tail('p2',(2.3,-2.6,.35),(2.6,-4.2,.2),(2.75,-5.8,.15),off=.3,w1=1.15,ph_=1)
tail('p1',(1.85,-1.9,.55),(1.35,-2.9,.35),(.72,-4.05,.26),cut=.42,off=.1)
tail('p3',(2.75,-1.6,.6),(3.5,-2.6,.4),(4.35,-3.9,.3),cut=.42,off=.55,ph_=2)
def loop(n_,ang,ln,tilt,off,wmax=1.12,hgt=.62):
    o=np.array([math.cos(ang),math.sin(ang),0]);s=np.array([-o[1],o[0],0]);up=np.array([0,0,1.])
    sg=1 if o[0]>0 else -1;s=s*sg                       # s aponta para cima na tela
    ax=s*math.cos(tilt)+up*math.sin(tilt);nn=up*math.cos(tilt)-s*math.sin(tilt)
    def c(t):
        a=2*math.pi*t;r=ln*(1-math.cos(a))/2;h=-hgt*math.sin(a)*(math.sin(a/2)**1.1)
        return K+np.array([0,0,.12+.30*math.sin(a/2)])+o*r+nn*h
    ribbon(n_,c,lambda t:.40+(wmax-.40)*sm(math.sin(math.pi*t)*1.25),lambda t:ax,n=220,fold=lambda a,t:pinch(a,1-sm(math.sin(math.pi*t)*1.6),.06),off=off)
loop('l1',math.radians(180),1.86,math.radians(38),.0);loop('l2',math.radians(24),1.95,math.radians(38),.45)
# no
kn,N,L,b=mat('no',(.60,.008,.006),.28);b.inputs['Sheen Weight'].default_value=.3;tc=N.new('ShaderNodeTexCoord')
def kf(a,c):
    th=2*math.pi*c;x=(a-.5)*(.56+.05*math.cos(th));e=1-.18*(2*abs(a-.5))**3
    y=.33*e*math.copysign(abs(math.cos(th))**.8,math.cos(th));z=.30*e*math.copysign(abs(math.sin(th))**.75,math.sin(th))+.012*math.cos(a*math.pi*9+math.sin(th))
    r=math.radians(6);return(K[0]+x*math.cos(r)-y*math.sin(r),K[1]+x*math.sin(r)+y*math.cos(r),K[2]+.20+z)
grid('no',kf,60,90,kn,lambda a,c:(a,c),.02)
# ---- luz
def look(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(p,t,e,s,c):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=p;look(o,t)
area((-7,8,9),(0,0,0),1500,1.3,(1,.91,.78));area((5,-3,12),(0,0,0),150,9,(.85,.93,1))
# sombras suaves na diagonal
gm=mat('g',(0,0,0))[0]
for x,wd in((-3.6,.9),(-1.4,.5)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x-1.9,6.6,4.2),rotation=(0,0,math.radians(-38)));o=bpy.context.object;o.scale=(wd,5,1);o.data.materials.append(gm);o.visible_camera=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.9,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.17
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;co.location=(0,0,30);cd.sensor_fit='VERTICAL';cd.angle=2*math.atan(5/30)
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
sc.render.resolution_x=W;sc.render.resolution_y=W*5//4;sc.view_settings.view_transform='Standard'
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
