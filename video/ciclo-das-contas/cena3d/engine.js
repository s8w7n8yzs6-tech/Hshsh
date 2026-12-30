import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,k)=>a+(b-a)*k;
export const seg=(t,a,b)=>{const k=clamp((t-a)/(b-a));return k*k*(3-2*k)};       // smoothstep entre a e b
export const lin=(t,a,b)=>clamp((t-a)/(b-a));
export const pop=(t,a,d=.35)=>{const k=clamp((t-a)/d);if(k<=0)return 0;if(k>=1)return 1;const c=1.9;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)}; // overshoot
export const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const mix=(a,b,k)=>{ // lerp profundo de poses
  if(b===undefined)return a;if(a===undefined)return b;
  if(typeof a==='number')return lerp(a,b,k);
  if(Array.isArray(a))return a.map((v,i)=>mix(v,b[i],k));
  if(typeof a==='object'){const o={};for(const q of new Set([...Object.keys(a),...Object.keys(b)]))o[q]=mix(a[q],b[q],k);return o}
  return k<.5?a:b};
export const keys=(t,...ks)=>{ // keys(t,[t0,pose],[t1,pose,dur]...)  cada pose entra em t_i com duração dur
  let p=ks[0][1];for(let i=1;i<ks.length;i++){const[a,q,d=.35]=ks[i];if(t>a)p=mix(p,{...p,...q},seg(t,a,a+d))}return p};

const vs=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export class Engine{
  constructor(w,h,n){this.w=w;this.h=h;this.n=n;
    const r=this.r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(w,h);
    r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.toneMapping=T.NoToneMapping;r.autoClear=true;
    document.body.appendChild(r.domElement);
    const pm=new T.PMREMGenerator(r);this.env=pm.fromScene(new RoomEnvironment(),.04).texture;
    const o={type:T.HalfFloatType,depthBuffer:true};
    this.rt=new T.WebGLRenderTarget(w,h,o);this.acc=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false});
    const bw=w>>2,bh=h>>2;this.b1=new T.WebGLRenderTarget(bw,bh,{type:T.HalfFloatType,depthBuffer:false});this.b2=this.b1.clone();
    this.qs=new T.Scene();this.qc=new T.OrthographicCamera(-1,1,1,-1,0,1);this.q=new T.Mesh(new T.PlaneGeometry(2,2));this.q.frustumCulled=false;this.qs.add(this.q);
    const M=(f,u,b)=>new T.ShaderMaterial({vertexShader:vs,fragmentShader:'varying vec2 u;'+f,uniforms:u,depthTest:false,depthWrite:false,...b});
    this.mAdd=M(`uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(6.))*k,1.);}`,{a:{value:this.rt.texture},k:{value:1/n}},{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,transparent:true});
    this.mBr=M(`uniform sampler2D a;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.)*px;c+=texture2D(a,u+o).rgb;}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.85,1.7,l),1.);}`,{a:{value:this.acc.texture},px:{value:new T.Vector2(1/w,1/h)}});
    this.mBl=M(`uniform sampler2D a;uniform vec2 d;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-9;i<=9;i++){float g=exp(-float(i*i)/32.);c+=texture2D(a,u+d*float(i)).rgb*g;s+=g;}gl_FragColor=vec4(c/s,1.);}`,{a:{value:null},d:{value:new T.Vector2()}});
    this.mOut=M(`uniform sampler2D a,b;uniform float ex,vg,gl,sat;uniform vec3 tint;
      vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){vec3 c=texture2D(a,u).rgb+texture2D(b,u).rgb*gl;vec2 q=u-.5;c*=1.-vg*dot(q*vec2(1.,.8),q*vec2(1.,.8))*1.6;c*=ex*tint;c=aces(c*.72);
      float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,sat);c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));
      gl_FragColor=vec4(c+(h(gl_FragCoord.xy)-.5)/255.,1.);}`,{a:{value:this.acc.texture},b:{value:this.b1.texture},ex:{value:1},vg:{value:.5},gl:{value:.6},sat:{value:1.12},tint:{value:new T.Vector3(1,1,1)}});
    const G=Math.PI*(3-Math.sqrt(5)),hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
    this.J=[];for(let i=0;i<n;i++){const l=(i*3+1)%n,k=(i*5+2)%n,d=i;
      this.J.push({px:hal(i+1,2)-.5,py:hal(i+1,3)-.5,lx:Math.sqrt((l+.5)/n)*Math.cos(l*G),ly:Math.sqrt((l+.5)/n)*Math.sin(l*G),
        kx:Math.sqrt((k+.5)/n)*Math.cos(k*G),ky:Math.sqrt((k+.5)/n)*Math.sin(k*G),dz:1-(d+.5)/n*.78,da:d*G})}
  }
  quad(m,rt){this.q.material=m;this.r.setRenderTarget(rt);this.r.render(this.qs,this.qc)}
  render(shot,t){ // t local
    const {r,n}=this,S=shot.scene,c=shot.cam,L=shot.L;
    r.setRenderTarget(this.acc);r.setClearColor(0,1);r.clear();
    const X=new T.Vector3(),Y=new T.Vector3(),Z=new T.Vector3(),e=new T.Vector3(),f=new T.Vector3(),up=new T.Vector3();
    for(let i=0;i<n;i++){const j=this.J[i];shot.tick(t+(i/n)*.45/30);
      const v=shot.view;c.fov=v.fov;c.aspect=this.w/this.h;c.setViewOffset(this.w,this.h,j.px,j.py,this.w,this.h);
      e.set(...v.eye);f.set(...v.at);Z.subVectors(f,e);const fd=v.focus||Z.length();Z.normalize();up.set(Math.sin(v.roll||0),Math.cos(v.roll||0),0);X.crossVectors(Z,up).normalize();Y.crossVectors(X,Z);
      const F=e.clone().addScaledVector(Z,fd),ap=v.ap??.03;
      c.position.copy(e).addScaledVector(X,j.lx*ap).addScaledVector(Y,j.ly*ap);c.up.copy(up);c.lookAt(F);
      c.updateProjectionMatrix();
      const at=L.at||[0,.8,0],K=L.keyDir||[.6,1,.8],kr=L.soft??.16;f.set(...at);
      e.set(...K).normalize();X.set(0,1,0).cross(e).normalize();Y.crossVectors(e,X);
      L.key.position.copy(f).addScaledVector(e,9).addScaledVector(X,j.kx*kr*9).addScaledVector(Y,j.ky*kr*9);L.key.target.position.copy(f);
      const sz=Math.sqrt(1-j.dz*j.dz);e.set(sz*Math.cos(j.da),j.dz,sz*Math.sin(j.da)*.6+.45).normalize();
      L.dome.position.copy(f).addScaledVector(e,9);L.dome.target.position.copy(f);
      r.setRenderTarget(this.rt);r.render(S,c);r.autoClear=false;this.quad(this.mAdd,this.acc);r.autoClear=true;}
    const o=shot.look||{};
    this.quad(this.mBr,this.b1);const w=this.w>>2,h=this.h>>2;
    for(let k=0;k<2;k++){const m=1+k*1.6;this.mBl.uniforms.a.value=this.b1.texture;this.mBl.uniforms.d.value.set(m/w,0);this.quad(this.mBl,this.b2);this.mBl.uniforms.a.value=this.b2.texture;this.mBl.uniforms.d.value.set(0,m/h);this.quad(this.mBl,this.b1)}
    const U=this.mOut.uniforms;U.ex.value=o.ex??1;U.vg.value=o.vg??.55;U.gl.value=o.glow??.7;U.sat.value=o.sat??1.12;
    this.quad(this.mOut,null);
  }
  pixels(){const g=this.r.getContext(),b=new Uint8Array(this.w*this.h*4);g.readPixels(0,0,this.w,this.h,g.RGBA,g.UNSIGNED_BYTE,b);return b}
}
export function mkShot(env,o={}){const s=new T.Scene();s.background=new T.Color(o.bg??0xe8c9a0);s.environment=env;s.environmentIntensity=o.env??.24;
  const L={at:o.at||[0,.8,0],keyDir:o.keyDir,soft:o.soft};
  const mk=(c,i,z)=>{const l=new T.DirectionalLight(c,i);l.castShadow=true;l.shadow.mapSize.set(z,z);const R=o.R||3.2,k=l.shadow.camera;k.left=k.bottom=-R;k.right=k.top=R;k.near=1;k.far=20;l.shadow.bias=-.0006;l.shadow.normalBias=.014;l.shadow.radius=2.5;s.add(l,l.target);return l};
  L.key=mk(o.key??0xffe2bd,o.keyI??2.3,2048);L.dome=mk(o.dome??0xffe9d6,o.domeI??1.15,1024);
  L.hemi=new T.HemisphereLight(o.sky??0xfff0e0,o.gnd??0x9a6a48,o.hemiI??.3);s.add(L.hemi);
  if(o.rim!==0){L.rim=new T.DirectionalLight(o.rimC??0xffd9a8,o.rim??1.2);L.rim.position.set(...(o.rimDir||[-3,3,-4]));L.rim.target.position.set(...L.at);s.add(L.rim,L.rim.target)}
  return{scene:s,cam:new T.PerspectiveCamera(35,.5625,.08,60),L,look:o.look,view:{eye:[0,1.3,4],at:[0,1,0],fov:34},tick(){}}}
