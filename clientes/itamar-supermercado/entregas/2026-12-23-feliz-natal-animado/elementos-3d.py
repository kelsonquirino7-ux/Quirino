# Elementos 3D do video de Natal (Blender/Cycles). uso: python natal.py guirlanda|coroa|festao|estrela|guizo saida.png [escala%] [angulo]
import bpy,sys,math,numpy as np
from mathutils import Vector
modo,out=sys.argv[1:3];pct=int(sys.argv[3]) if len(sys.argv)>3 else 100
rng=np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;r=sc.render
r.engine='CYCLES';sc.cycles.samples=40 if pct>=100 else 16;sc.cycles.use_denoising=True;r.film_transparent=True;r.threads_mode='FIXED';r.threads=2
RES={'coroa':(1240,1240),'guirlanda':(1240,1000),'festao':(1240,420),'estrela':(500,500),'guizo':(260,300)}[modo]
r.resolution_x,r.resolution_y=RES;r.resolution_percentage=pct;sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=max(RES)/100
co=bpy.data.objects.new('c',cam);co.location=(0,-40,0);co.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(co);sc.camera=co
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree
bg=next(x for x in nt.nodes if x.type=='BACKGROUND');bg.inputs[1].default_value=.55
# ambiente em degrade (reflexos no metal)
tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sp.inputs[0]);mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs[0])
e=rp.color_ramp.elements;e[0].color=(.10,.004,.006,1);e[1].color=(1,.82,.66,1);x=e.new(.5);x.color=(.35,.02,.02,1);x=e.new(.62);x.color=(.9,.45,.3,1)
def luz(loc,en,size,cor):
    l=bpy.data.lights.new('l','AREA');l.energy=en;l.size=size;l.color=cor;o=bpy.data.objects.new('l',l);o.location=loc
    o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
luz((-6,-9,9),1500,3,(1,.86,.70));luz((8,-6,3),650,4,(1,.45,.35));luz((0,6,8),900,5,(1,.6,.45))
def mat(n,col,rough,metal=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    for a,b in k.items():p.inputs[a.replace('_',' ')].default_value=b
    return m
def malha(V,F,m,liso=True):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]);me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[liso]*len(F));me.update();o=bpy.data.objects.new('m',me);sc.collection.objects.link(o);return o
def esfera(c,rad,m,seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rad,segments=seg,ring_count=seg//2,location=tuple(c));o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def curvas(Q,raio,m):
    n,k,_=Q.shape;h=bpy.data.hair_curves.new('h');h.add_curves([k]*n);h.attributes['position'].data.foreach_set('vector',Q.astype(np.float32).ravel())
    ra=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile(raio*np.array([.7,1,.9,.25]) if k==4 else np.linspace(raio,raio*.5,k),n).astype(np.float32))
    h.materials.append(m);o=bpy.data.objects.new('h',h);sc.collection.objects.link(o)
un=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def ramos(P,D,comp,ms,nag=110,agu=.30):
    G=rng.integers(0,len(ms),len(P));N=[[] for _ in ms];St=[]
    for p,d,g in zip(P,un(D),G):
        L=comp*rng.uniform(.75,1.2);b=un(rng.normal(size=3)*.3);s=np.linspace(.03,1,nag)[:,None]
        c=p+d*s*L+b*s**2*L*.8;St.append(p+d*np.linspace(0,1,4)[:,None]*L+b*np.linspace(0,1,4)[:,None]**2*L*.8)
        a=un(np.cross(d,[.3,.9,.2]));a2=np.cross(d,a);f=np.arange(nag)*2.4;q=np.cos(f)[:,None]*a+np.sin(f)[:,None]*a2
        dd=un(q*.85+d*.75);l=agu*rng.uniform(.8,1.1,(nag,1))*(1-.45*s**3);t=np.array([0,.33,.66,1])[None,:,None]
        N[g].append(c[:,None]+dd[:,None]*l[:,None]*t+d*.12*l[:,None]*t**2)
    for n,m in zip(N,ms):curvas(np.concatenate(n),.0135,m)
    curvas(np.array(St),.02,mat('caule',(.08,.04,.02),.8))
VD=[mat('v1',(.026,.085,.030),.5),mat('v2',(.045,.115,.038),.5),mat('v3',(.075,.130,.045),.55)]
def cipreste(p,ang,L,m):
    Q=[]
    def ram(o,a,l,n):
        d=np.array([math.cos(a),0,math.sin(a)]);t=np.linspace(0,1,4)[:,None];Q.append(o+d*l*t+np.array([0,-.12,0])*np.sin(t*3)*l)
        if n:
            for s in np.linspace(.12,.95,11 if n==2 else 7):
                for sg in(-1,1):ram(o+d*l*s,a+sg*.75,l*(.42 if n==2 else .34)*(1.08-s),n-1)
    ram(np.array(p,float),ang,L,2);curvas(np.array(Q),.017,m)
OURO=mat('ouro',(1,.60,.20),.20,1);VERM=mat('verm',(.62,.008,.012),.16,.25,Coat_Weight=1.);AMAR=mat('amar',(1,.55,.03),.22,.6,Coat_Weight=.8)
if modo in('guirlanda','coroa'):
    CO=modo=='coroa';C0=np.array([0,0,0 if CO else -4.25]);R=4.15;tb=.62       # centro: px (620, 925) da camada
    def toro(a,u,k=1.):
        rd=np.stack([np.cos(a),0*a,np.sin(a)],-1);n=rd*np.cos(u)[...,None]+np.array([0,-1,0])*np.sin(u)[...,None]
        return C0+rd*R+n*tb*k,n,np.stack([np.sin(a),0*a,-np.cos(a)],-1)
    n=1750 if CO else 900;a=rng.uniform(-np.pi,np.pi,n) if CO else rng.uniform(-.12,np.pi+.12,n);u=rng.uniform(-np.pi*.35,np.pi*1.35,n);P,Nn,T=toro(a,u,.5)
    ramos(P,Nn*.85+T*.8+rng.normal(size=(n,3))*.25,.85,VD,95)
    malha(*(lambda A,U:(toro(A.ravel(),U.ravel(),.62)[0],[(i*24+j,(i+1)*24+j,(i+1)*24+(j+1)%24,i*24+(j+1)%24) for i in range(79) for j in range(24)]))(*np.meshgrid(np.linspace(-.2,(2*np.pi if CO else np.pi)+.2,80),np.linspace(0,2*np.pi,24,endpoint=False),indexing='ij')),mat('nucleo',(.008,.02,.008),.9))
    fita=mat('fita',(.50,.006,.012),.42,0,Sheen_Weight=.2)
    for a0,sg in((.98,1),(2.35,-1))+(((-.75,-1),(-2.3,1)) if CO else ()):
        s=np.linspace(-.6,np.pi+.6,140);A=a0+sg*(s-np.pi/2)*.20;V=[]
        for o in np.linspace(-.5,.5,14):
            p,nn,_=toro(A+o*.115+.012*np.sin(s*5+o*2),s,1.62+.07*math.cos(o*6)+0);V.append(p)
        V=np.stack(V,1).reshape(-1,3);malha(V,[(i*14+j,(i+1)*14+j,(i+1)*14+j+1,i*14+j+1) for i in range(139) for j in range(13)],fita)
    s=np.linspace(-.5,np.pi+.5,30)
    for a0,sg in((1.42,-1),(.55,1),(1.98,1),(2.85,-1))+(((-1.25,1),(-.35,-1),(-1.85,-1),(-2.75,1)) if CO else ()):
        p,_,_=toro(a0+sg*(s-np.pi/2)*.13,s,1.70)
        for q in p:esfera(q,.052,VERM,20)
    for a0,u0,rd,m in((1.18,1.75,.30,OURO),(2.12,1.2,.31,VERM),(.62,1.5,.31,AMAR),(2.72,1.9,.33,VERM),(1.66,2.1,.24,AMAR),(.22,1.3,.30,VERM),(2.98,.9,.25,OURO))+(((-.55,1.4,.32,AMAR),(-1.05,1.9,.29,VERM),(-1.5,1.3,.31,OURO),(-2.02,1.7,.30,VERM),(-2.6,1.4,.32,AMAR)) if CO else ()):
        p,nn,_=toro(np.array([a0]),np.array([u0]),1.62);esfera(p[0],rd,m,64)
        bpy.ops.mesh.primitive_cylinder_add(radius=rd*.24,depth=rd*.3,location=tuple(p[0]+np.array([0,-.1,rd*1.02])));bpy.context.object.data.materials.append(OURO)
    cp=mat('cip',(.50,.30,.10),.4,.5)
    for a0,da in((2.42,.5),(1.86,-.4),(1.02,.55),(1.30,-.5),(2.62,-.6),(.44,.4),(.80,-.7))+(((-.3,.5),(-.95,-.5),(-1.3,.5),(-1.75,-.5),(-2.15,.6),(-2.85,-.5)) if CO else ()):
        p,_,_=toro(np.array([a0]),np.array([1.2]),1.45);cipreste(p[0],a0+da,.95,cp)
elif modo=='festao':
    P=[];D=[]
    for x0,x1,h in((-6.6,-.35,1.75),(-.35,6.6,2.0)):
        s=np.linspace(0,1,330);x=x0+(x1-x0)*s;z=1.85-h*4*s*(1-s)*.95;d=un(np.stack([np.gradient(x),0*x,np.gradient(z)],-1))
        c=np.stack([x,0*x,z],-1);P.append(c);D.append(d*.95+rng.normal(size=c.shape)*.62)
    ramos(np.vstack(P),np.vstack(D),.52,VD,60,.22)
    s=np.concatenate(P)[15::38]
    for i,q in enumerate(s):esfera(q+np.array([0,-.42,-.05]),.085,[OURO,VERM][i%2],24)
elif modo=='estrela':
    cobre=mat('cobre',(1,.50,.24),.30,1);ang=float(sys.argv[4]) if len(sys.argv)>4 else 0
    V=[(0,-.42,0),(0,.42,0)];n=16
    for i in range(n):
        a=math.pi/2+i*2*math.pi/n;q=2.35 if i%4==0 else(1.45 if i%2==0 else .50);V.append((q*math.cos(a),0,q*math.sin(a)))
    F=[f for i in range(n) for f in((0,2+i,2+(i+1)%n),(1,2+(i+1)%n,2+i))];o=malha(V,F,cobre,False);o.rotation_euler=(.0,0,math.radians(ang))
elif modo=='guizo':
    esc=mat('esc',(.01,.004,.002),.9);b=esfera((0,0,-.25),.92,OURO,128)
    # fenda e furos por booleana
    def corta(o):
        q=b.modifiers.new('x','BOOLEAN');q.object=o;q.operation='DIFFERENCE';q.solver='EXACT';o.hide_render=True
    s=b.modifiers.new('s','SOLIDIFY');s.thickness=.06
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.5,-.72));k=bpy.context.object;k.scale=(1.15,1.4,.10);corta(k)
    for x in(-.58,.58):
        bpy.ops.mesh.primitive_cylinder_add(radius=.14,depth=1.6,rotation=(math.pi/2,0,0),location=(x,-.6,-.72));corta(bpy.context.object)
    esfera((0,0,-.25),.80,esc)
    bpy.ops.mesh.primitive_torus_add(major_radius=.93,minor_radius=.05,major_segments=96,location=(0,0,-.22));bpy.context.object.data.materials.append(OURO);bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.05,location=(0,0,.80),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(OURO);bpy.ops.object.shade_smooth()
r.filepath=out;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True)
