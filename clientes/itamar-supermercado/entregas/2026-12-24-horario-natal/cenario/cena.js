// Cenário natalino 3D da Quirino (three.js, licença MIT). Coordenadas em px do card 1080x1440.
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
let sd=7;const R=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};const rr=(a,b)=>a+(b-a)*R();
const V=(x,y,z=0)=>new T.Vector3((x-540)/100,(720-y)/100,z);
const ST=location.search.includes('story'); // story: 1080x1920, 240 px a mais em cima e embaixo
const S=2,W=1080,H=ST?1920:1440;
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(S);r.setSize(W,H);document.body.append(r.domElement);
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=.92;
const sc=new T.Scene();const pm=new T.PMREMGenerator(r);sc.environment=pm.fromScene(new RoomEnvironment(),.03).texture;sc.environmentIntensity=.42;
const cam=new T.OrthographicCamera(-5.4,5.4,H/200,-H/200,.1,60);cam.position.z=30;
const sun=new T.DirectionalLight(0xfff0d8,3.1);sun.position.set(-6,9,13);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);Object.assign(sun.shadow.camera,{left:-8,right:8,top:ST?12:9,bottom:ST?-12:-9,near:1,far:40});sun.shadow.radius=5;sun.shadow.bias=-.0006;sun.shadow.normalBias=.02;sc.add(sun);
const M=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.5,side:T.DoubleSide,...o});
const gold=M(0xd9952f,{metalness:.85,roughness:.32}),satin=M(0x9c060d,{roughness:.36,sheen:1,sheenColor:new T.Color(0xff5a4a),sheenRoughness:.4,clearcoat:.15}),
 gsatin=M(0xc47a1c,{roughness:.33,metalness:.35,sheen:1,sheenColor:new T.Color(0xffe0a0)}),red=M(0x8a0509,{roughness:.75,specularIntensity:.3});
const add=(g,m,p=sc)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;p.add(o);return o};
// fundo de feltro
{const c=document.createElement('canvas');c.width=1024;c.height=1024;const x=c.getContext('2d');x.fillStyle='#07301a';x.fillRect(0,0,1024,1024);
for(let i=0;i<90000;i++){x.strokeStyle=R()<.5?'rgba(0,20,6,.25)':'rgba(60,130,70,.16)';const a=rr(0,1024),b=rr(0,1024);x.beginPath();x.moveTo(a,b);x.lineTo(a+rr(-5,5),b+rr(-5,5));x.stroke()}
const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;add(new T.PlaneGeometry(14,ST?22:17),M(0xffffff,{map:t,roughness:1}))}
// fita genérica: linha central + direção da largura
function fita(pts,wid,dir,{n=140,k=14,mat=satin,edge=gold,notch=0,off=null,ew=.07,parent=sc}={}){
 const cv=new T.CatmullRomCurve3(pts);
 const mk=(v0,v1,kk,m)=>{const P=[],I=[];for(let i=0;i<=n;i++)for(let j=0;j<=kk;j++){const v=v0+(v1-v0)*j/kk;let s=i/n*(1-notch*(1-Math.abs(v)));const p=cv.getPoint(s);const d=dir(s).clone().normalize();p.addScaledVector(d,v*wid(s)/2);if(off)p.add(off(s,v));P.push(p.x,p.y,p.z)}
 for(let i=0;i<n;i++)for(let j=0;j<kk;j++){const a=i*(kk+1)+j,b=a+kk+1;I.push(a,b,a+1,b,b+1,a+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();add(g,m,parent)};
 mk(-1+ew,1-ew,k*2,mat);if(edge){mk(-1,-1+ew,1,edge);mk(1-ew,1,1,edge)}}
// laço frontal
function laco(cx,cy,z,s,rot,mat,edge,o={}){const g=new T.Group();g.position.copy(V(cx,cy,z));g.scale.setScalar(s);g.rotation.z=rot;sc.add(g);const v=(x,y,z)=>new T.Vector3(x,y,z);
 for(const d of[-1,1]){
  if(o.caudas!==false)fita([v(0,-.05,.12),v(d*.45,-.42,.2),v(d*.95,-.72,.3),v(d*1.75,-1.05,.14)],s=>.3+.42*Math.min(1,s*1.6),s=>v(d*.55,1,.12),{mat,edge,notch:.17,parent:g,off:(s,w)=>v(0,0,.07*Math.sin(s*7+w*1.5))});
  fita([v(0,.02,.2),v(d*.4,.2,.26),v(d*1,.38,.2),v(d*1.5,.36,.22),v(d*1.62,.25,.5),v(d*1.4,.1,.78),v(d*.85,.02,.82),v(d*.35,0,.6),v(0,0,.42)],s=>.28+.75*Math.pow(Math.sin(Math.PI*s),.8),s=>v(-d*.1,1,0),
   {mat,edge,parent:g,off:(s,w)=>{const q=Math.pow(Math.abs(s-.5)*2,1.5);return v(0,0,.07*q*Math.sin(w*9)+.05*Math.sin(w*3+s*5))}})}
 const kn=new RoundedBoxGeometry(.42,.5,.4,6,.14);const m=add(kn,mat,g);m.position.z=.55;
 if(edge)for(const d of[-1,1]){const e=add(new RoundedBoxGeometry(.045,.53,.42,3,.02),edge,g);e.position.set(d*.17,0,.56)}}
// galho de pinheiro
const agG=new T.ConeGeometry(.017,1,5);agG.translate(0,.5,0);const agM=M(0xffffff,{roughness:.7,specularIntensity:.35});const ag=[];
const casca=M(0x4a2c16,{roughness:.9});
function galho(x,y,ang,L,z=.25,sub=true){const a=ang*Math.PI/180,d=new T.Vector3(Math.cos(a),Math.sin(a),0),p0=V(x,y,z),perp=new T.Vector3(-d.y,d.x,0),b=rr(-.12,.12)*L;
 const cv=new T.QuadraticBezierCurve3(p0,p0.clone().addScaledVector(d,L/2).addScaledVector(perp,b),p0.clone().addScaledVector(d,L).add(new T.Vector3(0,0,.12)));
 add(new T.TubeGeometry(cv,20,.028,6),casca);const n=Math.floor(L*210);
 for(let i=0;i<n;i++){const t=.03+.97*i/n,p=cv.getPoint(t),tg=cv.getTangent(t),ph=rr(0,6.283),nn=new T.Vector3(-tg.y,tg.x,0),lean=rr(.75,1.15)*(t>.95?.6:1);
  const q=tg.clone().multiplyScalar(1/lean).addScaledVector(nn,Math.cos(ph)).add(new T.Vector3(0,0,Math.sin(ph)*.75)).normalize();
  const m=new T.Matrix4().compose(p,new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),q),new T.Vector3(1,rr(.36,.52)*(1-.35*t),1));
  ag.push([m,new T.Color().setHSL(rr(.27,.35),rr(.6,.8),rr(.045,.15))])}
 if(sub)for(const t of[.25,.45,.65]){for(const s of[-1,1]){const p=cv.getPoint(t);galho(p.x*100+540,720-p.y*100,ang+s*rr(32,46),L*(.62-.35*t),z-.05,false)}}}
function bola(x,y,rad,z=.9){const c=document.createElement('canvas');c.width=64;c.height=512;const k=c.getContext('2d');k.fillStyle='#b00a10';k.fillRect(0,0,64,512);k.fillStyle='#d08a28';for(let i=0;i<5;i++)k.fillRect(0,70+i*86,64,34);k.fillStyle='#ffe09a';for(let i=0;i<5;i++){k.fillRect(0,68+i*86,64,3);k.fillRect(0,103+i*86,64,3)}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const g=new T.Group();g.position.copy(V(x,y,z));g.rotation.set(.35,0,.22);sc.add(g);
 add(new T.SphereGeometry(rad,64,64),M(0xffffff,{map:t,roughness:.24,metalness:.3,clearcoat:1,clearcoatRoughness:.08}),g);
 const cp=add(new T.CylinderGeometry(rad*.22,rad*.24,rad*.24,28),gold,g);cp.position.y=rad*1.05;const an=add(new T.TorusGeometry(rad*.15,rad*.03,10,30),gold,g);an.position.y=rad*1.3}
const bm=M(0xa8060d,{roughness:.2,clearcoat:1,clearcoatRoughness:.1});
function frutas(x,y,l){for(const[a,b,q]of l){const p=V(x+a,y+b,.75);const m=add(new T.SphereGeometry(q/100,32,32),bm);m.position.copy(p);const e=add(new T.SphereGeometry(.028,8,8),casca);e.position.copy(p).add(new T.Vector3(.05,.06,q/100*.96));
 add(new T.TubeGeometry(new T.QuadraticBezierCurve3(p,V(x+a/2,y+b/2,.6),V(x,y,.3)),8,.02,6),casca)}}
function pinha(x,y,s,rx,rz){const g=new T.Group();g.position.copy(V(x,y,.75));g.rotation.set(rx,0,rz);g.scale.setScalar(s);sc.add(g);
 const co=add(new T.SphereGeometry(.5,20,20),M(0x2a1408,{roughness:1}),g);co.scale.set(.75,1.1,.75);
 const sh=new T.Shape();sh.moveTo(-.05,0);sh.quadraticCurveTo(-.2,.24,-.13,.36);sh.quadraticCurveTo(0,.46,.13,.36);sh.quadraticCurveTo(.2,.24,.05,0);
 const ge=new T.ExtrudeGeometry(sh,{depth:.03,bevelEnabled:true,bevelSize:.02,bevelThickness:.02,bevelSegments:2,curveSegments:8});
 const cs=[];const po=ge.attributes.position;for(let i=0;i<po.count;i++){const yy=po.getY(i),c=new T.Color(0x2c1206).lerp(new T.Color(0x9a6236),T.MathUtils.smoothstep(yy,.27,.42));cs.push(c.r,c.g,c.b)}ge.setAttribute('color',new T.Float32BufferAttribute(cs,3));
 const N=120,im=new T.InstancedMesh(ge,M(0xffffff,{vertexColors:true,roughness:.75}),N);im.castShadow=im.receiveShadow=true;
 for(let i=0;i<N;i++){const t=i/(N-1),yy=-.62+1.3*t,rad=.5*Math.pow(Math.sin(Math.PI*(.12+.8*t)),.7),a=i*2.39996;const out=new T.Vector3(Math.cos(a),0,Math.sin(a)),up=-.15+1.15*t;
  const yv=out.clone().add(new T.Vector3(0,up,0)).normalize(),xv=new T.Vector3(-Math.sin(a),0,Math.cos(a)),zv=new T.Vector3().crossVectors(xv,yv);
  const m=new T.Matrix4().makeBasis(xv,yv,zv);m.scale(new T.Vector3().setScalar(.62+.5*Math.sin(Math.PI*t)));m.setPosition(out.x*rad*.62,yy,out.z*rad*.62);im.setMatrixAt(i,m)}g.add(im)}
function presente(cx,cy,w,h,rot,bx,by,bs){const g=new T.Group();g.position.copy(V(cx,cy,.55));g.rotation.z=rot;sc.add(g);add(new RoundedBoxGeometry(w,h,1.1,5,.05),red,g);
 for(const[a,b]of[[.42,h+.03],[w+.03,.42]]){add(new RoundedBoxGeometry(a,b,1.14,4,.04),gsatin,g).position.set(bx,by,0);if(a===.42)g.children.at(-1).position.y=0;else g.children.at(-1).position.x=0}
 const p=new T.Vector3(bx,by,0).applyAxisAngle(new T.Vector3(0,0,1),rot);laco(cx+p.x*100,cy-p.y*100,1.15,bs,rot+.35,gsatin,null)}
// placa
const placa=(m)=>{const l=95+m,t=202+m,rg=986-m,b=1330-m,s=new T.Shape();const X=x=>(x-540)/100,Y=y=>(720-y)/100;
 const c=52,q=58; // canto: arco convexo + recorte côncavo
 const L=(x,y)=>s.lineTo(X(x),Y(y)),Q=(a,b,x,y)=>s.quadraticCurveTo(X(a),Y(b),X(x),Y(y));
 s.moveTo(X(l+c+q),Y(t));L(rg-c-q,t);Q(rg-c-4,t+2,rg-c,t+q-6);Q(rg-2,t+q+2,rg,t+c+q);L(rg,b-c-q);Q(rg-2,b-q-2,rg-c,b-q+6);Q(rg-c-4,b-2,rg-c-q,b);L(l+c+q,b);Q(l+c+4,b-2,l+c,b-q+6);Q(l+2,b-q-2,l,b-c-q);L(l,t+c+q);Q(l+2,t+q+2,l+c,t+q-6);Q(l+c+4,t+2,l+c+q,t);return s};
{const c=document.createElement('canvas');c.width=900;c.height=1140;const x=c.getContext('2d');const gr=x.createRadialGradient(450,560,150,450,570,760);gr.addColorStop(0,'#fbe6c4');gr.addColorStop(.6,'#f3d5a6');gr.addColorStop(1,'#d9a766');x.fillStyle=gr;x.fillRect(0,0,900,1140);
 for(let i=0;i<120000;i++){x.fillStyle=R()<.5?'rgba(120,80,30,.07)':'rgba(255,255,255,.1)';x.fillRect(rr(0,900),rr(0,1140),1.5,1.5)}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.repeat.set(1/9,1/11.4);t.offset.set(.5,.5+.46/11.4);t.anisotropy=8;
 const g=new T.ExtrudeGeometry(placa(0),{depth:.16,bevelEnabled:true,bevelSize:.03,bevelThickness:.04,bevelSegments:4,curveSegments:24});
 const m=add(g,[M(0xffffff,{map:t,roughness:.95}),M(0xe0bb84,{roughness:.8})]);m.position.z=.62;
 for(const[d,w]of[[17,3.6],[25,1.6]]){const o=placa(d),h=placa(d+w);o.holes.push(new T.Path(h.getPoints(24)));add(new T.ExtrudeGeometry(o,{depth:.012,bevelEnabled:false,curveSegments:24}),M(0x9a5a0c,{metalness:.5,roughness:.4})).position.z=.82}}
// lampião
{const g=new T.Group();g.position.copy(V(1022,215,1.0));g.rotation.set(.18,0,-.12);sc.add(g);const br=M(0x6b4526,{metalness:.9,roughness:.36}),lt=(p,m)=>add(new T.LatheGeometry(p.map(q=>new T.Vector2(...q)),64),m,g);
 lt([[0,-1.35],[.82,-1.35],[.86,-1.28],[.8,-1.15],[.84,-1.05],[.84,-.86],[.74,-.76],[.42,-.68],[.36,-.55],[.44,-.5],[.44,-.44],[0,-.44]],br);
 lt([[.42,.72],[.5,.74],[.5,.84],[.4,.9],[.46,1],[.46,1.1],[.6,1.16],[.6,1.24],[.42,1.36],[.42,1.7],[.52,1.76],[.5,1.86],[.2,2.05],[0,2.05]],br);
 const gl=add(new T.LatheGeometry([[.4,-.44],[.58,-.2],[.66,.08],[.6,.38],[.45,.72]].map(q=>new T.Vector2(...q)),64),new T.MeshPhysicalMaterial({color:0xffb03a,transparent:true,opacity:.3,roughness:.05,emissive:0xff7a10,emissiveIntensity:.5,clearcoat:1,side:T.DoubleSide,depthWrite:false}),g);gl.castShadow=false;
 const wr=(ps,q=.026)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(ps.map(a=>new T.Vector3(...a))),50,q,8),br,g);
 wr([[-.44,-.45,.3],[-.1,-.2,.68],[.3,.15,.7],[.5,.6,.35]]);wr([[.44,-.45,.3],[.1,-.2,.68],[-.3,.15,.7],[-.5,.6,.35]]);
 for(const d of[-1,1])wr([[d*.74,-.95,0],[d*1,-.7,0],[d*1,.4,0],[d*.96,1.05,0],[d*.72,1.3,0],[d*.4,1.32,0]],.075);
 const sp=(w,h,y,st,z)=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),q=x.createRadialGradient(128,128,0,128,128,128);st.forEach(([a,b])=>q.addColorStop(a,b));x.fillStyle=q;x.fillRect(0,0,256,256);const s=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(c),blending:T.AdditiveBlending,depthTest:false,transparent:true,toneMapped:false}));s.scale.set(w,h,1);s.position.set(0,y,z);s.renderOrder=9;g.add(s)};
 sp(3,3,0,[[0,'rgba(255,150,40,.6)'],[.35,'rgba(255,110,20,.25)'],[1,'rgba(255,90,0,0)']],.1);sp(1.1,1.2,0,[[0,'rgba(255,190,80,.9)'],[1,'rgba(255,120,0,0)']],.1);
 const f=new T.Shape();f.moveTo(0,-.32);f.bezierCurveTo(.24,-.25,.16,.05,.02,.38);f.bezierCurveTo(-.06,.1,-.24,-.15,0,-.32);const fm=new T.Mesh(new T.ShapeGeometry(f,24),new T.MeshBasicMaterial({color:0xfff3c0,toneMapped:false,depthTest:false,transparent:true}));fm.renderOrder=10;fm.position.set(0,.02,.2);g.add(fm);
 const pl=new T.PointLight(0xff9a3c,9,5,1.8);pl.position.copy(V(1000,230,2.4));sc.add(pl)}
// composição
[[250,-20,205,2.3],[60,30,-25,2.2],[-30,70,8,2.2],[180,70,-5,1.6],[640,-30,-25,1.9],[720,-40,215,1.4],[930,60,200,1.8],[880,-20,-60,1.8],[-40,260,-18,1.4],[-40,350,12,1.4],[-30,400,-30,1.2],[-50,860,-8,1.7],[-40,960,20,1.6],[-40,900,-35,1.5],[-40,1210,10,1.6],[-50,1190,-28,1.5],[-30,1330,-12,1.9],[20,1460,28,1.7],[1130,640,165,1.6],[1120,600,205,1.5],[1130,700,185,1.4],[1130,1170,160,1.6],[1130,1230,185,1.6],[1130,1160,205,1.4],[860,1470,140,1.9],[760,1470,165,1.7],[700,1480,115,1.1],[1110,330,190,1.2],...(ST?[[-40,-60,5,2.4],[-40,-170,-12,2.5],[120,-270,-50,2.2],[330,-280,-70,2.1],[520,-290,-105,2],[1120,-60,178,2.3],[1120,-170,195,2.5],[960,-280,235,2.2],[760,-280,250,2.1],[-40,1500,-8,2.3],[-40,1610,15,2.5],[140,1710,55,2.2],[340,1720,75,2.1],[560,1720,100,2],[1120,1560,185,2.4],[1120,1640,165,2.3],[960,1710,125,2.2],[760,1720,105,2.1]]:[])].forEach(a=>galho(...a,rr(.15,.4)));
{const im=new T.InstancedMesh(agG,agM,ag.length);im.castShadow=im.receiveShadow=true;ag.forEach(([m,c],i)=>{im.setMatrixAt(i,m);im.setColorAt(i,c)});sc.add(im)}
bola(78,178,.77);
frutas(810,80,[[-30,-28,17],[5,-14,16],[-28,10,17],[2,32,16],[32,26,16]]);frutas(85,32,[[0,0,17]]);frutas(25,430,[[-32,-14,18],[0,-16,17],[-2,32,18],[34,14,17],[-30,28,15]]);frutas(35,1375,[[-18,-6,18],[24,-20,18],[14,24,17],[-28,34,17]]);
pinha(1062,498,.92,-.5,.35);pinha(32,1062,.95,-.5,-.25);
presente(-42,650,2.5,3.1,.42,-.15,.35,.62);presente(985,1400,3.0,2.2,.33,.2,.15,.72);
if(ST){bola(300,-95,.62);bola(880,-120,.5);frutas(560,-110,[[-30,-14,18],[8,-26,17],[30,8,18],[-8,22,17]]);pinha(90,-90,.85,-.5,.5);bola(190,1590,.72);pinha(480,1585,.9,-.5,-.4);frutas(700,1580,[[-30,-14,18],[8,-26,17],[30,8,18],[-8,24,17]]);bola(930,1610,.55)}
const solta=(p,w=.55,a0=.6,a1=1.8)=>fita(p,()=>w,s=>{const a=a0+(a1-a0)*s;return new T.Vector3(.5*Math.cos(a),Math.cos(a),Math.sin(a))},{n:200});
solta([V(400,190,.5),V(320,175,.6),V(240,185,.6),V(170,235,.45)],.5,.2,.5);solta([V(680,190,.5),V(770,175,.6),V(850,185,.6),V(910,235,.45)],.5,.2,.5);
fita([V(1120,770,.5),V(1050,800,.7),V(1015,860,.8),V(1035,930,.6),V(1068,1000,.5),V(1040,1075,.7),V(960,1120,.4)],()=>.62,s=>new T.Vector3(1,.55-.4*s,.45+.5*Math.sin(s*6)),{n:220});
fita([...(ST?[V(-60,1530,.4),V(60,1520,.5)]:[]),V(150,1480,.4),V(210,1405,.7),V(300,1375,.8),V(380,1405,.6),V(430,1480,.4),...(ST?[V(520,1490,.5),V(640,1440,.6),V(780,1440,.4),V(930,1450,.3)]:[])],()=>.6,s=>new T.Vector3(.7*(s-.5)*2,1,.5),{n:200});
laco(540,157,.95,.97,0,satin,gold);
r.render(sc,cam);window.pronto=1;
