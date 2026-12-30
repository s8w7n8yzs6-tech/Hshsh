import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {clamp,lerp,hash,seg} from './engine.js';
const V=(x,y,z)=>new T.Vector3(x,y,z);
const MC={};export const mat=(c,o={})=>{const k=c+JSON.stringify(o);return MC[k]??=new T.MeshStandardMaterial({color:c,roughness:.62,...o})};
export const mesh=(g,m,p,s,r)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;if(p)o.position.set(...p);if(s)typeof s==='number'?o.scale.setScalar(s):o.scale.set(...s);if(r)o.rotation.set(...r);return o};
export const SPH=new T.SphereGeometry(1,28,20),SPL=new T.SphereGeometry(1,14,10),CYL=new T.CylinderGeometry(1,1,1,24);
const A=.275,B=.285,C=.262;
const wf=v=>1+.075*Math.exp(-Math.pow((v+.38)/.38,2))-.05*Math.max(0,v), df=v=>1+.03*Math.exp(-Math.pow((v+.3)/.4,2));
const surf=(u,s=1)=>V(A*wf(u.y)*u.x*s,B*u.y*s,C*df(u.y)*u.z*s);
export const faceZ=(x,y)=>{const v=clamp(y/B,-.99,.99),q=1-v*v-Math.pow(x/(A*wf(v)),2);return C*df(v)*Math.sqrt(Math.max(.0004,q))};
export const faceP=(x,y,o=0)=>{const z=faceZ(x,y),e=.004,n=V(-(faceZ(x+e,y)-faceZ(x-e,y))/(2*e),-(faceZ(x,y+e)-faceZ(x,y-e))/(2*e),1).normalize();return{p:V(x,y,z).addScaledVector(n,o),n}};
const headGeo=(()=>{const g=new T.SphereGeometry(1,48,36),p=g.attributes.position;for(let i=0;i<p.count;i++){const q=surf(V().fromBufferAttribute(p,i));p.setXYZ(i,q.x,q.y,q.z)}g.computeVertexNormals();return g})();
const dir=(pol,az)=>V(Math.sin(pol)*Math.sin(az),Math.cos(pol),Math.sin(pol)*Math.cos(az)); // az 0 = frente
function capGeo(lim,s,thick=.95,na=64,nr=16){const P=[],I=[];for(let j=0;j<=nr;j++)for(let i=0;i<=na;i++){const az=i/na*2*Math.PI,k=j/nr,pm=lim(az>Math.PI?az-2*Math.PI:az),q=surf(dir(pm*k,az),k>.93?lerp(s,thick,(k-.93)/.07):s);P.push(q.x,q.y,q.z)}
  for(let j=0;j<nr;j++)for(let i=0;i<na;i++){const a=j*(na+1)+i,b=a+na+1;I.push(a,b,a+1,b,b+1,a+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g}
function clump(w,l,h,bend){const g=new T.SphereGeometry(1,10,10),p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const k=(y+1)/2,tp=Math.pow(1-k*.96,.55)*(.55+.45*Math.min(1,k*3));p.setXYZ(i,x*w*tp*1.15,k*l-.15*l,z*h*tp*1.15+bend*k*k*l)}g.deleteAttribute('uv');g.computeVertexNormals();return g}
function placed(g,pos,flow,n){const y=flow.clone().normalize(),x=V().crossVectors(y,n).normalize(),z=V().crossVectors(x,y);const m=new T.Matrix4().makeBasis(x,y,z).setPosition(pos);return g.applyMatrix4(m)}
function hairClumps(list){return mergeGeometries(list.map(h=>{const d=dir(h.pol,h.az),pos=surf(d,h.s??1.03),n=V(d.x/A,d.y/B,d.z/C).normalize();
  const down=V(0,-1,0).addScaledVector(n,n.y).normalize(),side=V().crossVectors(n,down);const fl=down.multiplyScalar(Math.cos(h.dir)).addScaledVector(side,Math.sin(h.dir)).addScaledVector(n,h.lift??.3);return placed(clump(h.w,h.l,h.h,h.bend??.1),pos,fl,n)}))}
const P={open:[[.12,.15],[.1,.12],[.1,.14],[.16,.2],.2],relax:[[.45,.4],[.5,.5],[.55,.55],[.6,.6],.35],fist:[[1.45,1.5],[1.5,1.5],[1.5,1.5],[1.5,1.5],1.1],grip:[[1.1,1.2],[1.15,1.2],[1.2,1.25],[1.25,1.3],.9],point:[[.03,.05],[1.45,1.5],[1.5,1.5],[1.5,1.5],1.1],pinch:[[.8,.7],[.85,.75],[1.0,.9],[1.1,1.],.7],press:[[.35,.3],[1.1,1.2],[1.2,1.3],[1.3,1.3],.8]};
class Hand{constructor(skin,side){this.g=new T.Group();this.side=side;this.g.add(mesh(SPL,skin,[0,.042,0],[.046,.052,.024]));this.f=[];const seg=new T.CapsuleGeometry(.0145,.03,4,10);
    for(let i=0;i<4;i++){const a=new T.Group();a.position.set((i-1.5)*.023*-side,.078-(i==3?.012:i==0?.004:0),0);const L=i==3?.8:i==1?1.08:1;const m1=mesh(seg,skin,[0,.017*L,0],[1,L,1]);const b=new T.Group();b.position.y=.034*L;b.add(mesh(seg,skin,[0,.015*L,0],[.95,.9*L,.95]));a.add(m1,b);this.g.add(a);this.f.push([a,b])}
    const t=new T.Group();t.position.set(.036*-side,.028,.006);t.add(mesh(seg,skin,[0,.022,0],[1.15,1.15,1.15]));this.g.add(t);this.t=t}
  pose(n){const p=typeof n==='string'?P[n]:n;this.f.forEach(([a,b],i)=>{a.rotation.x=p[i][0];b.rotation.x=p[i][1]});this.t.rotation.set(p[4]*.9,0,this.side*(1.0-p[4]*.55))}}
export const DEF={x:0,y:0,z:0,ry:0,s:1,hip:.5,lean:0,side:0,twist:0,hx:0,hy:0,hz:0,sq:1,a:[-.3,.52,.12],b:[.3,.52,.12],ap:'relax',bp:'relax',lid:.12,low:0,look:[0,0],wide:1,pup:1,brow:[0,0],bra:[0,0],brb:[0,0],m:{o:0,s:.3,w:1,k:0},blink:1};
export class Char{
  constructor(o){this.o=o;const R=this.root=new T.Group(),sk=this.skin=mat(o.skin,{roughness:.55,emissive:o.skin,emissiveIntensity:.06}),sh=mat(o.shirt,{roughness:.85}),pn=mat(o.pants,{roughness:.85});
    const f=o.fat||1;this.body=new T.Group();R.add(this.body);
    const pr=[[0,-.03],[.15,-.025],[.178,.03],[.182,.15],[.19,.28],[.196,.36],[.185,.425],[.145,.475],[.085,.515],[0,.53]].map(([r,y])=>new T.Vector2(r*(y<.35?f:1+(f-1)*.4),y));
    const lg=new T.LatheGeometry(new T.SplineCurve(pr).getPoints(30).map(p=>{p.x=Math.max(0,p.x);return p}),36);lg.scale(1.06,1,.8);this.torso=mesh(lg,sh);this.body.add(this.torso);
    this.body.add(mesh(new T.TorusGeometry(.082,.016,10,28),o.trim?mat(o.trim,{roughness:.6}):sh,[0,.515,.004],[1.05,.9,1],[Math.PI/2-.12,0,0]));
    this.body.add(mesh(CYL,sk,[0,.55,0],[.062,.1,.06]));
    R.add(this.pelvis=mesh(SPH,o.dress?sh:pn,null,[.182*f,.12,.15*f]));
    const H=this.head=new T.Group();H.position.set(0,.8,.012);this.body.add(H);H.add(mesh(headGeo,sk));
    for(const s of[-1,1]){const e=new T.Group();e.position.set(s*A*1.02,-.01,-.012);e.rotation.y=s*-.35;e.add(mesh(SPL,sk,null,[.028,.056,.042]),mesh(SPL,mat(o.skin2||0xd98f6a),[s*.014,.002,.008],[.018,.034,.024]));H.add(e);if(o.earring)H.add(mesh(SPL,mat(0xf0d9a0,{metalness:.4,roughness:.3}),[s*A*1.07,-.075,-.005],.017))}
    this.nose=mesh(SPH,mat(o.nose||o.skin2,{roughness:.5}),[0,-.045,faceZ(0,-.045)+.008],[(o.noseW||.036),.03,.036]);H.add(this.nose);
    // bochechas
    for(const s of[-1,1]){const q=faceP(s*.15,-.075,.0015),b=new T.Mesh(new T.CircleGeometry(.04,24),new T.MeshStandardMaterial({color:o.cheek||0xf08a5a,transparent:true,opacity:.28,roughness:.8,depthWrite:false}));b.position.copy(q.p);b.lookAt(q.p.clone().add(q.n));b.receiveShadow=true;H.add(b);
      if(o.bags){const cv=[];for(let i=0;i<=12;i++){const x=s*(.106+(-.036+i/12*.072)),y=-.056-.011*Math.sin(i/12*Math.PI);cv.push(faceP(x,y,-.0058).p)}H.add(mesh(new T.TubeGeometry(new T.CatmullRomCurve3(cv),16,.0085,6),mat(0xdf9f80,{roughness:.6})))}
      if(o.old){const cv=[];for(let i=0;i<=10;i++){const k=i/10;cv.push(faceP(s*(.062+.035*k),-.06-.075*k,0).p)}H.add(mesh(new T.TubeGeometry(new T.CatmullRomCurve3(cv),14,.004,6),mat(0xcf8d6e)));}}
    // olhos
    this.eyes=[-1,1].map(s=>{const g=new T.Group(),z=faceZ(.095,.03);g.position.set(s*.096,.032,z-.034);g.rotation.y=s*.16;const sc=new T.Group();g.add(sc);const r=.072;const w=mesh(SPH,mat(0xfffdf8,{roughness:.18}),null,r);const ir=new T.Group();
      const cap=(a,m,k)=>{const q=mesh(new T.SphereGeometry(r*k,28,8,0,2*Math.PI,0,a),m);q.rotation.x=Math.PI/2;q.castShadow=false;return q};
      this.irisM=mat(o.iris||0x6b3f22,{roughness:.2});ir.add(cap(.6,this.irisM,1.008));const pu=cap(.36,mat(0x120c0a,{roughness:.12}),1.014);ir.add(pu);
      const hl=new T.Mesh(SPL,new T.MeshBasicMaterial({color:0xffffff}));hl.position.set(-.022,.026,r*.93);hl.scale.setScalar(.0115);
      const lm=mat(o.lid||o.skin,{roughness:.55});const up=new T.Group(),lo=new T.Group();up.add(mesh(new T.SphereGeometry(r*1.09,28,14,0,2*Math.PI,0,Math.PI/2),lm));lo.add(mesh(new T.SphereGeometry(r*1.075,28,14,0,2*Math.PI,Math.PI/2,Math.PI/2),lm));
      sc.add(w,ir,hl,up,lo);H.add(g);return{g,sc,ir,pu,up,lo,s}});
    this.brows=[-1,1].map(s=>{const pts=[];for(let i=0;i<=8;i++){const k=i/8-.5;pts.push(V(k*.105,-.05*k*k*4*.35,-.12*k*k))}const g=new T.TubeGeometry(new T.CatmullRomCurve3(pts),14,.0135*(o.browW||1),8),p=g.attributes.position;for(let i=0;i<p.count;i++){const k=Math.abs(p.getX(i)/.0525);const c=1-.55*k*k;p.setY(i,p.getY(i)*1+(-.0135*.0));p.setZ(i,p.getZ(i)*c)}const m=new T.Group();m.add(mesh(g,mat(o.brow||o.hair,{roughness:.8})),mesh(SPL,mat(o.brow||o.hair,{roughness:.8}),[-.0525,-.0175,-.03],.0135*(o.browW||1)),mesh(SPL,mat(o.brow||o.hair,{roughness:.8}),[.0525,-.0175,-.03],.0135*(o.browW||1)));H.add(m);return{m,s}});
    // boca dinâmica
    const strip=(m,n)=>{const g=new T.BufferGeometry(),I=[];g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3*3),3));for(let j=0;j<2;j++)for(let i=0;i<n-1;i++){const a=j*n+i;I.push(a,a+n,a+1,a+n,a+n+1,a+1)}g.setIndex(I);const o=new T.Mesh(g,m);o.receiveShadow=true;o.frustumCulled=false;H.add(o);return o};
    const N=this.N=25,DS=T.DoubleSide;this.mo={in:strip(mat(0x4a1f1c,{side:DS,roughness:.7}),N),to:strip(mat(0xe08a6a,{side:DS,roughness:.4}),N),te:strip(mat(0xfffaf0,{side:DS,roughness:.25}),N),l1:strip(mat(o.lip||0x8a4a34,{side:DS}),N),l2:strip(mat(o.lip||0x8a4a34,{side:DS}),N)};
    // braços e pernas
    const limb=(r0,r1,m)=>{const g=new T.CylinderGeometry(r1,r0,1,20,1);g.translate(0,.5,0);const o=mesh(g,m);R.add(o);return o};
    const ball=(r,m)=>{const o=mesh(SPL,m,null,r);R.add(o);return o};
    this.arm=[-1,1].map(s=>{const h=new Hand(sk,s);R.add(h.g);return{s,h,up:limb(.045,.04,sk),fo:limb(.04,.031,sk),el:ball(.0405,sk),sl:limb(.069*(f>1?1.05:1),.068,sh),so:ball(.0695*(f>1?1.05:1),sh),cu:o.trim&&!o.long?(()=>{const g=new T.TorusGeometry(.0675,.0085,8,24);g.rotateX(Math.PI/2);const m=mesh(g,mat(o.trim));R.add(m);return m})():null}});
    this.leg=[-1,1].map(s=>{const shoe=new T.Group();shoe.add(mesh(SPH,mat(o.shoe||0xf3ead9),[0,.045,.045],[.062,.052,.115]),mesh(SPH,mat(o.sole||0xffffff),[0,.016,.045],[.066,.017,.12]));R.add(shoe);return{s,shoe,th:limb(.092,.078,pn),sh:limb(.078,.066,pn),kn:ball(.079,pn)}});
    if(o.build)o.build(this);
  }
  limb(o,a,b,k0=0,k1=1){const d=V().subVectors(b,a),l=d.length();o.position.copy(a).addScaledVector(d,k0);o.quaternion.setFromUnitVectors(V(0,1,0),d.multiplyScalar(1/l));o.scale.set(1,l*(k1-k0),1)}
  ik(S,H,l1,l2,pole){const d=V().subVectors(H,S);let L=d.length();const m=(l1+l2)*.995;if(L>m){const k=Math.min(L/m,1.22);l1*=k;l2*=k;if(L>(l1+l2)*.995){d.multiplyScalar((l1+l2)*.995/L);H=S.clone().add(d);L=d.length()}}
    const n=d.clone().normalize(),x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));const p=pole.clone().addScaledVector(n,-pole.dot(n)).normalize();return[S.clone().addScaledVector(n,x).addScaledVector(p,h),H]}
  set(q,t=0){const p={...DEF,...q},R=this.root;this.p=p;R.position.set(p.x,p.y,p.z);R.rotation.y=p.ry;R.scale.setScalar(p.s);
    const br=Math.sin(t*2.6+this.o.seed)*.006;this.pelvis.position.set(0,p.hip,p.pz||0);
    const b=this.body;b.position.set(0,p.hip,p.pz||0);b.rotation.set(p.lean,p.twist,p.side,'YXZ');b.scale.set(1/Math.sqrt(p.sq),p.sq*(1+br),1/Math.sqrt(p.sq));
    this.head.rotation.set(p.hx-p.lean*.6,p.hy,p.hz+Math.sin(t*1.7+this.o.seed)*.012,'YXZ');this.head.position.set(p.hdx||0,.8+(p.hdy||0),.012+(p.hdz||0));this.head.scale.set(1,1,1);
    const bt=(t+this.o.seed*1.7)%2.9,bl=p.blink?Math.max(0,1-Math.abs(bt-.1)/.09):0;
    for(const e of this.eyes){const lid=clamp(p.lid+(e.s<0?p.lida||0:p.lidb||0)+bl*1.1,-.2,1),w=p.wide;e.sc.scale.set(w*1.0,w*1.16,.72);e.up.rotation.x=lerp(-.95,.62,lid);e.lo.rotation.x=lerp(.75,-.62,Math.max(p.low,lid>.75?(lid-.75)*3.2:0));e.ir.rotation.set(-p.look[1]*.62,p.look[0]*.62-e.s*.13,0,'YXZ');e.pu.scale.setScalar(p.pup);e.pu.scale.y=1}
    for(const w of this.brows){const e=w.s<0?p.bra:p.brb,h=p.brow[0]+e[0],an=p.brow[1]+e[1],y=.146+(h>0?h*.03:h*.05)+(p.wide-1)*.09,f=faceP(w.s*.1,Math.min(y,.19),.012+Math.max(0,y-.15)*.75);w.m.position.copy(f.p);w.m.rotation.set(-.35,w.s*.38,w.s*-an*.55,'YXZ')}
    this.mouth(p.m,t);
    b.updateMatrix();
    const side=[['a',-1],['b',1]];side.forEach(([k,s],i)=>{const m=this.arm[i],f=this.o.fat||1,S=V(s*(.172+(f-1)*.05),.405,0).applyMatrix4(b.matrix);let H=V(...p[k]);const pole=V(...(p[k+'k']||[s*.7,-1,-.5]));const[E,W]=this.ik(S,H,.225,.215,pole);
      this.limb(m.up,S,E);this.limb(m.fo,E,W);m.el.position.copy(E);this.limb(m.sl,S,E,0,this.o.long?.98:.62);m.so.position.copy(S);if(m.cu){m.cu.position.copy(S).lerp(E,.62);m.cu.quaternion.copy(m.up.quaternion)}
      const y=p[k+'d']?V(...p[k+'d']).normalize():V().subVectors(W,E).normalize();let z=V(...(p[k+'n']||[-s*.6,-.5,.3]));z.addScaledVector(y,-z.dot(y)).normalize();const x=V().crossVectors(y,z);m.h.g.position.copy(W);m.h.g.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z));m.h.pose(p[k+'p']);m.W=W;m.y=y;m.z=z});
    [['fa',-1],['fb',1]].forEach(([k,s],i)=>{const l=this.leg[i],S=V(s*.095,p.hip-.02,p.pz||0),F=V(...(p[k]||(p.sit?[s*.12,0,.4]:[s*.11,0,.02])));const an=F.clone().add(V(0,.085,0));const[K,W]=this.ik(S,an,.235,.225,V(s*.12,p.sit?.6:0,1));this.limb(l.th,S,K);this.limb(l.sh,K,W);l.kn.position.copy(K);l.shoe.position.copy(F);l.shoe.rotation.set(p[k+'x']||0,s*.15+(p[k+'y']||0),0)});
    if(this.o.post)this.o.post(this,p,t)}
  // ponto do mundo da palma (frente dos dedos)
  palm(i,f=.05,n=.03){const m=this.arm[i];return this.root.localToWorld(m.W.clone().addScaledVector(m.y,f).addScaledVector(m.z,n))}
  mouth(m,t){const n=this.N,W=.074*m.w,y0=-.128+(m.y||0),o=clamp(m.o),s=m.s;const F={in:[],to:[],te:[],l1:[],l2:[]},off=this.o.mo||0;
    for(let i=0;i<n;i++){const u=-1+2*i/(n-1),r=Math.sqrt(Math.max(0,1-u*u)),x=u*W+(m.x||0),y=y0+s*.04*(u*u-.35)+(m.k||0)*.022*u+(m.z?Math.sin(u*9)*.006*m.z:0),U=y+o*.022*r,L=y-o*.088*r*(1+.25*Math.max(0,s)),h=U-L;
      F.in.push([x,U,(U+L)/2,L,.003]);F.to.push([x,Math.min(U,L+h*.42*r),L+h*.2*r,L,.0045]);F.te.push([x,U,U-Math.min(h*.5,.012),U-Math.min(h*.6,.024),.0055]);
      const e=.0052*(1-.45*Math.abs(u)**6);F.l1.push([x,U+e,U,U-e,.0075]);F.l2.push([x,L+e,L,L-e,.0075])}
    for(const k in F){const g=this.mo[k].geometry,p=g.attributes.position;F[k].forEach(([x,a,b,c,z],i)=>{[a,b,c].forEach((y,j)=>{p.setXYZ(j*n+i,x,y,faceZ(x,y)+z+off)})});p.needsUpdate=true;g.computeVertexNormals();this.mo[k].visible=(k==='l1'||k==='l2')||o>.04}}
}
// ---------- personagens ----------
const hl=(f,s,b,sb=0)=>az=>{const a=Math.abs(az),k=a<1.35?lerp(f,s,Math.pow(a/1.35,3)):lerp(s,b,Math.min(1,(a-1.35)/1.0));return k+(Math.abs(a-1.38)<.2?sb*(1-Math.abs(a-1.38)/.2):0)};
const flower=()=>{const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.fillStyle='#f6ead2';g.fillRect(0,0,512,512);const col=['#e58a4e','#8fae7a','#e9b44c','#c98aa6','#6f9fb0'];
  for(let i=0;i<30;i++){const x=(i%6)*86+43+(Math.floor(i/6)%2?43:0),y=Math.floor(i/6)*102+51,q=col[(i*7)%5];for(const dx of[0,-512]){g.fillStyle='#8fae7a';g.beginPath();g.ellipse(x+dx+20,y+26,14,6,.7,0,7);g.fill();g.fillStyle=q;for(let k=0;k<5;k++){g.beginPath();g.ellipse(x+dx+Math.cos(k*1.257)*14,y+Math.sin(k*1.257)*14,12,9,k*1.257,0,7);g.fill()}g.fillStyle='#fff3c4';g.beginPath();g.arc(x+dx,y,7,0,7);g.fill()}}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;return t};
export function VOCE(o={}){const hair=0x6a3f22;return new Char({brow:0x4f2c17,browW:1.15,seed:.7,skin:0xf0b48c,skin2:0xe39a74,shirt:0xd8835a,pants:0x6d6a72,hair,bags:1,iris:0x6b4326,shoe:0xe9dcc6,cheek:0xee8d5c,mo:o.beard?.012:0,build(c){const H=c.head,M=mat(hair,{roughness:.72});
    H.add(mesh(capGeo(hl(.7,1.55,2.05,.22),1.045),M));const L=[];for(let i=0;i<95;i++){const r=hash(i*3+1),q=hash(i*5+2),w=hash(i*7+3);let az=(i*2.39996)%(2*Math.PI)-Math.PI,pol=Math.acos(1-(i+.5)/95*1.25);const mx=hl(.72,1.45,1.9)(az),fr=Math.abs(az)<1.05&&pol>.42;if(pol>mx-.05)pol=mx-.05-.15*r;L.push({pol,az,dir:(q-.5)*2.2,lift:(fr?.55:.25)+.6*w,w:.038+.02*r,l:fr?.075+.03*q:.105+.06*q,h:.024,bend:-.15+.2*w})}
    for(let i=0;i<9;i++){const az=-.85+i*.21;L.push({pol:.6,az,dir:(hash(i+50)-.5)*1.7,lift:.5+.3*hash(i+9),w:.045,l:.085+.035*hash(i),h:.028,bend:-.35,s:1.04})}H.add(mesh(hairClumps(L),M));
    if(o.beard){const g=new T.BufferGeometry(),P=[],I=[],na=40,nr=12;for(let j=0;j<=nr;j++)for(let i=0;i<=na;i++){const az=lerp(-1.62,1.62,i/na),a=Math.abs(az),top=a<.55?1.83:lerp(1.83,1.42,Math.min(1,(a-.55)/.9)),k=j/nr,pol=lerp(top,2.75,k),e=Math.min(1,k*6)*Math.min(1,(1.62-a)*8),q=surf(dir(pol,az),lerp(.985,1.035,e));P.push(q.x,q.y,q.z)}for(let j=0;j<nr;j++)for(let i=0;i<na;i++){const a=j*(na+1)+i,b=a+na+1;I.push(a,b,a+1,b,b+1,a+1)}g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();H.add(mesh(g,M));
      const Q=[];for(let i=0;i<70;i++){const az=-1.45+2.9*hash(i*3.3),a=Math.abs(az),pol=lerp(a<.5?2.12:lerp(2.1,1.6,Math.min(1,(a-.5)/.9)),2.6,hash(i*1.9));Q.push({pol,az,dir:(hash(i)-.5)*.9,lift:.22,w:.026,l:.07+.03*hash(i+4),h:.018,bend:.0,s:1.02})}H.add(mesh(hairClumps(Q),M))}
    if(o.stache){c.st=new T.Group();for(const s of[-1,1]){const g=clump(.034,.115,.03,-.12);g.rotateZ(s*-1.75);const m=mesh(g,mat(0x1c1512,{roughness:.7}),[s*.004,0,0]);c.st.add(m)}const f=faceP(0,-.088,.012);c.st.position.copy(f.p);H.add(c.st)}
  }})}
export function THIAGO(){const hair=0x231a18;return new Char({seed:2.1,skin:0xe3a67c,skin2:0xd48e66,shirt:0x1c2027,trim:0x2dd4bf,pants:0x39455a,hair,iris:0x4a2f1f,shoe:0xeef2f4,browW:1.1,cheek:0xdd7f56,build(c){const H=c.head,M=mat(hair,{roughness:.6});
    H.add(mesh(capGeo(hl(.8,1.5,2.0,.3),1.04),M));const L=[];for(let i=0;i<70;i++){const q=hash(i*5+2);let az=(i*2.39996)%(2*Math.PI)-Math.PI,pol=Math.acos(1-(i+.5)/70*.8);const mx=hl(.8,1.2,1.5)(az);if(pol>mx-.05)pol=mx-.08;L.push({pol,az,dir:Math.abs(az)<1.2?Math.PI+az*.5+(q-.5)*.5:(q-.5)*.5,lift:.3,w:.042,l:.085+.02*q,h:.026,bend:-.1,s:1.02})}
    for(let i=0;i<9;i++){const az=-.72+i*.18;L.push({pol:.76,az,dir:Math.PI-.5+az*.3,lift:.62,w:.042,l:.105,h:.028,bend:-.12,s:1.015})}H.add(mesh(hairClumps(L),M));
    const g=new T.CapsuleGeometry(.009,.05,4,10);g.rotateZ(Math.PI/2);c.body.add(mesh(g,mat(0x2dd4bf,{emissive:0x2dd4bf,emissiveIntensity:.25}),[.085,.36,.148],1,[-.08,.42,0]))}})}
export function SOGRA(){const hair=0xb9b6b8;return new Char({seed:4.3,skin:0xf0b896,skin2:0xe29f80,shirt:0x9a7fa0,dress:1,pants:0x9a7fa0,hair,brow:0x8d888c,iris:0x5b6b4a,fat:1.2,old:1,earring:1,noseW:.043,shoe:0xa5714a,sole:0x7a4f33,cheek:0xee8570,lip:0xa85a48,build(c){const H=c.head,M=mat(hair,{roughness:.6});
    H.add(mesh(capGeo(hl(.82,1.42,2.0),1.05),M));H.add(mesh(SPH,M,[0,B*1.18,-.07],[.105,.09,.1]));H.add(mesh(new T.TorusGeometry(.072,.018,10,26),mat(0xa19da0),[0,B*.99,-.055],1,[Math.PI/2+.25,0,0]));
    const L=[];for(let i=0;i<34;i++){const az=-Math.PI+i/34*2*Math.PI,mx=hl(.8,1.38,1.9)(az);L.push({pol:mx-.06,az,dir:Math.PI,lift:.03,w:.034,l:.19,h:.014,bend:-.42,s:1.045})}for(let i=0;i<22;i++){L.push({pol:.55,az:i/22*2*Math.PI,dir:Math.PI,lift:.0,w:.032,l:.13,h:.014,bend:-.3,s:1.05})}H.add(mesh(hairClumps(L),M));
    // avental
    const tx=flower();tx.repeat.set(1.3,.95);const am=new T.MeshStandardMaterial({map:tx,roughness:.9,side:T.DoubleSide});const pr=[[.232,-.05],[.236,.05],[.24,.18],[.243,.3],[.236,.37],[.215,.42]].map(a=>new T.Vector2(...a));const g=new T.LatheGeometry(pr,24,-.95,1.9);g.scale(1.06,1,.83);const ap=mesh(g,am);c.body.add(ap);
    for(const s of[-1,1])c.body.add(mesh(new T.CapsuleGeometry(.014,.14,4,8),mat(0xe58a4e),[s*.105,.46,.135],1,[-.75,0,s*.25]));
    c.gl=new T.Group();for(const s of[-1,1]){c.gl.add(mesh(new T.TorusGeometry(.078,.0075,8,32),mat(0x7a4a2e,{roughness:.3}),[s*.096,.02,.285],1,[0,s*.14,0]))}c.gl.add(mesh(new T.CapsuleGeometry(.006,.03,4,8),mat(0x7a4a2e),[0,.03,.293],1,[0,0,Math.PI/2]));c.gl.visible=false;H.add(c.gl)}})}
export function EXTRA(i){const S=[{skin:0xc98a60,skin2:0xb87750,shirt:0x7f9a83,hair:0x3a2a22},{skin:0xf3c09a,skin2:0xe2a47e,shirt:0xc9a24a,hair:0x9a5a30,brow:0x7a4526},{skin:0xe0a27a,skin2:0xcf8c66,shirt:0x4f8f7a,hair:0x2a201c}][i%3];return new Char({seed:5+i*1.3,pants:0x5a5560,...S,build(c){const M=mat(S.hair,{roughness:.7});
   if(i==2){c.head.add(mesh(new T.SphereGeometry(1,32,12,0,7,0,1.3),mat(0x3f7f6c),[0,.0,0],[A*1.09,B*1.17,C*1.1]),mesh(CYL,mat(0x346b5b),[0,.1,.25],[.17,.012,.15],[.12,0,0]));c.head.add(mesh(capGeo(hl(1.1,1.5,2.0),1.03),M));return}
   c.head.add(mesh(capGeo(i==1?hl(.75,1.75,2.5):hl(.82,1.45,2.0),1.05),M));const L=[];for(let k=0;k<50;k++){let az=(k*2.4)%6.283-3.14,pol=Math.min(Math.acos(1-(k+.5)/50*1.1),hl(.8,1.4,1.8)(az)-.1);L.push({pol,az,dir:(hash(k)-.5)*.8,lift:.18,w:.045,l:.12,h:.025,bend:-.1})}c.head.add(mesh(hairClumps(L),M))}})}
