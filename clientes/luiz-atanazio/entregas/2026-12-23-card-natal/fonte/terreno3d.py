# Terreno 3D (Blender/bpy 4.5) com a divisao REAL dos lotes. Uso: python terreno3d.py saida.png largura amostras
import bpy,json,math,sys,os
import numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); out,W,SPP=os.path.abspath(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
TMP=os.path.splitext(out)[0]
g=json.load(open(H+'/lotes-geometria.json')); rng=np.random.default_rng(7)
X0,X1,Y0,Y1=1.5,35.5,-24.0,1.6            # placa de terra (1 un = 100 px da foto aerea)
P=lambda p:(p[0]/100,-p[1]/100)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,r=.8,em=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
    return m
def mesh(n,v,f,m,smooth=False):
    me=bpy.data.meshes.new(n);v=np.asarray(v,np.float32);f=np.asarray(f,np.int32)
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    k=f.shape[1];me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f))*k)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);me.materials.append(m);return o
# ---- textura do topo: grama + estradas de terra
R=90;tw,th=int((X1-X0)*R),int((Y1-Y0)*R)
px=lambda p:((p[0]-X0)*R,(Y1-p[1])*R)
def noise(s):
    a=Image.fromarray((rng.random((max(2,int(th/s)),max(2,int(tw/s))))*255).astype('uint8')).resize((tw,th),Image.BICUBIC);return np.asarray(a)/255.
big=.5*noise(260)+.3*noise(110)+.2*noise(35);fine=.5*noise(9)+.5*noise(3)
m=Image.new('L',(tw,th),0);d=ImageDraw.Draw(m)
def road(pts,w):
    q=[px(P(p)) for p in pts];d.line(q,fill=255,width=int(w*R),joint='curve')
    for a in q:d.ellipse([a[0]-w*R/2,a[1]-w*R/2,a[0]+w*R/2,a[1]+w*R/2],fill=255)
road([(0,-20),(600,15),(1300,80),(2000,165),(2600,235),(3150,250),(3700,190)],1.7)
road([(3130,250),(3220,900),(3300,1600),(3370,2500)],1.35)
d.polygon([px(P(p)) for p in g['rua']],fill=255)
s=np.asarray(m.filter(ImageFilter.GaussianBlur(16)))/255.
road_m=np.clip((s-.5+(fine-.5)*.5+(big-.5)*.35)*5+.5,0,1)
gr=np.array([[78,108,30],[138,160,52]]);G=gr[0]+(gr[1]-gr[0])*np.clip((big-.3)*2.4,0,1)[...,None]
RD=np.array([176,112,68])*(.82+.3*fine)[...,None]*(.9+.2*big)[...,None]
col=(G*(.75+.45*fine)[...,None])*(1-road_m[...,None])+RD*road_m[...,None]
Image.fromarray(np.clip(col,0,255).astype('uint8')).save(TMP+'-topo.png')
hmap=lambda x,y:.10*np.sin(x*.33+1)*np.cos(y*.41)+.05*np.sin(x*.9+y*.7)
# ---- placa: topo
nx,ny=340,256;xs,ys=np.linspace(X0,X1,nx),np.linspace(Y0,Y1,ny);A,B=np.meshgrid(xs,ys)
v=np.stack([A.ravel(),B.ravel(),hmap(A,B).ravel()],1);i=np.arange(nx*ny).reshape(ny,nx)
f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
mt=mat('topo',(1,1,1),.95);nt=mt.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TMP+'-topo.png')
nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
top=mesh('topo',v,f,mt,True);uv=top.data.uv_layers.new();lv=v[f.ravel()]
uv.data.foreach_set('uv',np.stack([(lv[:,0]-X0)/(X1-X0),(lv[:,1]-Y0)/(Y1-Y0)],1).astype(np.float32).ravel())
# ---- laterais: corte do solo
ms=mat('solo',(1,1,1),.95);nt=ms.node_tree;N=nt.nodes;L=nt.links;bs=N['Principled BSDF']
geo=N.new('ShaderNodeNewGeometry');sep=N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sep.inputs[0])
nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.9;nz.inputs['Detail'].default_value=8;L.new(geo.outputs['Position'],nz.inputs['Vector'])
ma=N.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=1.3;L.new(nz.outputs[0],ma.inputs[0]);L.new(sep.outputs['Z'],ma.inputs[2])
mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=-3.4;mr.inputs['From Max'].default_value=.75;L.new(ma.outputs[0],mr.inputs[0])
cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(.16,.06,.03,1);e[1].color=(.05,.085,.015,1);e[1].position=.98
for p,c in((.3,(.34,.12,.05,1)),(.55,(.46,.19,.08,1)),(.74,(.27,.10,.045,1)),(.9,(.075,.035,.018,1))):
    q=e.new(p);q.color=c
L.new(mr.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],bs.inputs['Base Color'])
bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.9;bp.inputs['Distance'].default_value=.25
n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=3.5;n2.inputs['Detail'].default_value=10;L.new(geo.outputs['Position'],n2.inputs['Vector']);L.new(n2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],bs.inputs['Normal'])
per=[(x,Y0) for x in np.linspace(X0,X1,300)]+[(X1,y) for y in np.linspace(Y0,Y1,220)][1:]+[(x,Y1) for x in np.linspace(X1,X0,300)][1:]+[(X0,y) for y in np.linspace(Y1,Y0,220)][1:-1]
per=np.array(per);cx,cy=(X0+X1)/2,(Y0+Y1)/2;K=26;n=len(per);vv=[]
w=np.convolve(np.r_[rng.normal(size=n)]*1.,np.ones(9)/9,'same')
for k in range(K):
    q=k/(K-1);wob=np.convolve(rng.normal(size=n),np.ones(7)/7,'same')*.16*min(1,q*5)+w*.35*q
    ins=(.02+.09*q**2);z=hmap(per[:,0],per[:,1])*(1-q)-q*3.3+(w*.9*q if k else 0)
    vv.append(np.stack([cx+(per[:,0]-cx)*(1-ins*q)+wob*np.sign(per[:,0]-cx),cy+(per[:,1]-cy)*(1-ins*q)+wob*np.sign(per[:,1]-cy),z],1))
vv[0]=np.c_[per,hmap(per[:,0],per[:,1])]
ii=np.arange(K*n).reshape(K,n);jj=np.roll(ii,-1,1)
mesh('solo',np.concatenate(vv),np.stack([ii[1:],jj[1:],jj[:-1],ii[:-1]],-1).reshape(-1,4),ms,True)
# ---- grama (laminas)
def sample(img,x,y):return img[np.clip(((Y1-y)*R).astype(int),0,th-1),np.clip(((x-X0)*R).astype(int),0,tw-1)]
NB=620000;x=rng.uniform(X0,X1,NB);y=rng.uniform(Y0,Y1,NB);k=sample(road_m,x,y)<rng.uniform(.05,.6,NB);x,y=x[k],y[k];z=hmap(x,y)
a=rng.uniform(0,6.283,len(x));h=rng.uniform(.06,.17,len(x))*(.7+.7*sample(big,x,y));l=rng.normal(0,.05,(len(x),2));bw=.014
v=np.empty((len(x),3,3));v[:,0]=np.c_[x-np.cos(a)*bw,y-np.sin(a)*bw,z];v[:,1]=np.c_[x+np.cos(a)*bw,y+np.sin(a)*bw,z];v[:,2]=np.c_[x+l[:,0],y+l[:,1],z+h]
def leafmat(n,c1,c2):
    m=mat(n,c1,.6);nt=m.node_tree;g_=nt.nodes.new('ShaderNodeNewGeometry');r=nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);b=nt.nodes['Principled BSDF']
    nt.links.new(g_.outputs['Random Per Island'],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color']);return m
mesh('grama',v.reshape(-1,3),np.arange(len(x)*3).reshape(-1,3),leafmat('grama',(.10,.19,.025),(.36,.46,.09)))
# ---- linhas dos lotes
white=mat('linha',(1,1,.97),.5,.55);terr=mat('contorno',(.72,.15,.035),.45,.35)
def bar(a,b,w,hh,m):
    a,b=np.array(a),np.array(b);n=max(2,int(np.hypot(*(b-a))/.4));q=np.linspace(0,1,n)[:,None];c=a+(b-a)*q
    t=(b-a)/np.hypot(*(b-a));s=np.array([-t[1],t[0]])*w/2;z=hmap(c[:,0],c[:,1])
    r=[np.c_[c+s,z-.1],np.c_[c+s,z+hh],np.c_[c-s,z+hh],np.c_[c-s,z-.1]];i=np.arange(4*n).reshape(4,n)
    f=np.concatenate([np.stack([i[k,:-1],i[k,1:],i[(k+1)%4,1:],i[(k+1)%4,:-1]],-1) for k in range(4)]+[i[:,0][None],i[::-1,-1][None]])
    mesh('l',np.concatenate(r),f,m)
for s_ in g['divisas']:
    for a,b in zip(s_[:-1],s_[1:]):bar(P(a),P(b),.13,.2,white)
for s_ in g['linhas']:
    for a,b in zip(s_[:-1],s_[1:]):bar(P(a),P(b),.13,.2,white)
c=g['contorno']
for a,b in zip(c,c[1:]+c[:1]):bar(P(a),P(b),.22,.27,terr)
for p in g['piquetes']+c:
    q=P(p);bpy.ops.mesh.primitive_cylinder_add(radius=.085,depth=.6,location=(*q,hmap(*q)+.25));bpy.context.object.data.materials.append(white)
# ---- arvores e coqueiros
bark=mat('tronco',(.16,.10,.06),.9);lm=leafmat('folha',(.018,.055,.012),(.10,.19,.035));pm=leafmat('palma',(.035,.09,.018),(.17,.26,.05))
def tree(x,y,s):
    z=hmap(x,y);bpy.ops.mesh.primitive_cone_add(radius1=.17*s,radius2=.09*s,depth=1.5*s,location=(x,y,z+.7*s));bpy.context.object.data.materials.append(bark)
    n=int(9000*s);cs=np.c_[rng.normal(0,.5,(9,2)),rng.uniform(1.2,2.1,9)]*s;rs=rng.uniform(.5,.85,9)*s;k=rng.integers(0,9,n)
    u=rng.normal(size=(n,3));u/=np.linalg.norm(u,axis=1)[:,None];c=cs[k]+u*(rs[k]*rng.uniform(.75,1.05,n))[:,None]+[x,y,z]
    a=rng.normal(size=(n,3));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(a,rng.normal(size=(n,3)));b/=np.linalg.norm(b,axis=1)[:,None]
    a*=.075;b*=.045;mesh('copa',np.stack([c-a,c+b,c+a,c-b],1).reshape(-1,3),np.arange(n*4).reshape(-1,4),lm)
def palm(x,y,s):
    z=hmap(x,y);t=np.linspace(0,1,14);ln=rng.normal(0,.35,2)*s;cc=np.c_[x+ln[0]*t**2,y+ln[1]*t**2,z+3.1*s*t]
    an=np.arange(10)*.6283;v=np.concatenate([c_+np.c_[np.cos(an),np.sin(an),an*0]*(.13-.06*q)*s for c_,q in zip(cc,t)]);i=np.arange(140).reshape(14,10);j=np.roll(i,-1,1)
    mesh('tronco',v,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4),bark,True);V=[]
    for k in range(17):
        az=k*2.4+rng.normal(0,.15);el=rng.uniform(.1,1.1);L_=rng.uniform(1.5,1.95)*s;q=np.linspace(0,1,34)
        rr=L_*q*math.cos(el*.6);zz=L_*(math.sin(el)*q-1.05*q**2);dr=np.array([math.cos(az),math.sin(az)]);sd=np.array([-dr[1],dr[0]])
        sp=cc[-1]+np.c_[rr[:,None]*dr,zz]
        for sg in(-1,1):
            ll=(.5*np.sin(np.pi*np.clip(q*.88+.1,0,1))*s)[:,None];tip=sp+np.c_[sd*sg*ll+dr*ll*.45,-.35*ll]
            o=np.r_[dr*.035*s,0];V.append(np.stack([sp-o,sp+o,tip],1))
    V=np.concatenate(V).reshape(-1,3);mesh('palma',V,np.arange(len(V)).reshape(-1,3),pm)
for a in((2.7,-3.2,1.25),(3.2,-6.2,1.0),(2.6,-9.6,.8),(3.0,-15.2,.75),(2.9,-20.5,.9),(34.4,-7.5,.8),(34.7,-13.0,1.0),(34.6,-18.6,.7),(9,.95,.55),(15.5,.6,.5),(25,.9,.75),(33.8,.4,.8)):tree(*a)
for a in((2.4,-1.2,1.15),(3.6,-4.8,.95),(2.3,-12.3,1.1),(3.3,-17.8,1.0),(20,.8,.9),(34.6,-3.4,1.15),(34.8,-22,.95)):palm(*a)
# ---- pino de localizacao
def pin(x,y,s):
    z0=hmap(x,y)+.15;pr=[(0,0),(.10,.12),(.34,.75),(.68,1.45),(.93,2.0),(1.0,2.45),(.93,2.86),(.72,3.18),(.38,3.40),(0,3.46)]
    n=48;t=np.arange(n)*2*math.pi/n;v=np.concatenate([np.c_[x+r*s*np.cos(t),y+r*s*np.sin(t),np.full(n,z0+h*s)] for r,h in pr]);i=np.arange(len(v)).reshape(-1,n);j=np.roll(i,-1,1)
    o=mesh('pino',v,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4),mat('pino',(.78,.13,.03),.25,.12),True)
    q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2
    az,el=math.radians(-113),math.radians(45);d=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.5*s,location=tuple(np.array([x,y,z0+2.45*s])+d*.68*s));bpy.context.object.data.materials.append(white);bpy.ops.object.shade_smooth()
pin(19.0,-5.2,1.25)
# ---- ceu, sol, camera
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;bg=N['Background'];tc=N.new('ShaderNodeTexCoord')
sp=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Window'],sp.inputs[0]);cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements
e[0].color=(.80,.50,.30,1);e[0].position=.30;e[1].color=(.035,.13,.24,1);e[1].position=1;q=e.new(.62);q.color=(.30,.36,.40,1);L.new(sp.outputs['Y'],cr.inputs[0])
mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,4.2,1);L.new(tc.outputs['Window'],mp.inputs[0])
cn=N.new('ShaderNodeTexNoise');cn.inputs['Scale'].default_value=1.7;cn.inputs['Detail'].default_value=9;cn.inputs['Roughness'].default_value=.56;L.new(mp.outputs[0],cn.inputs['Vector'])
c2=N.new('ShaderNodeValToRGB');c2.color_ramp.elements[0].position=.46;c2.color_ramp.elements[1].position=.74;L.new(cn.outputs[0],c2.inputs[0])
mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(c2.outputs[0],mx.inputs[0]);L.new(cr.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.95,.72,.52,1)
lp=N.new('ShaderNodeLightPath');m2=N.new('ShaderNodeMix');m2.data_type='RGBA';L.new(lp.outputs['Is Camera Ray'],m2.inputs[0]);m2.inputs[6].default_value=(.45,.55,.68,1);L.new(mx.outputs[2],m2.inputs[7]);L.new(m2.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=.8
sl=bpy.data.lights.new('sol','SUN');sl.energy=5.4;sl.angle=.02;sl.color=(1,.80,.58);so=bpy.data.objects.new('sol',sl);sc.collection.objects.link(so);so.rotation_euler=(math.radians(52),0,math.radians(-58))
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;cd.lens=62
T=Vector((18.5,-11.5,-1.0));az=math.radians(-113);el=math.radians(45);co.location=T+Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))*70
co.rotation_euler=(T-co.location).to_track_quat('-Z','Y').to_euler();cd.shift_y=.072;cd.shift_x=.012
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
sc.render.resolution_x=W;sc.render.resolution_y=int(W/1.157);sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.5
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
